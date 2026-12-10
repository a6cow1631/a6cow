"""Structural freq probe for risk-on-off-proxy knobs (NOT OOS tuning)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.wave33_is_stable_v1 import resolve_cache  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.risk_on_off_proxy_htf_strats_v1 import (  # noqa: E402
    CORR_HI,
    LOOK_H1,
    ROO_MIN_H1,
    ROO_PAIR,
    ROO_POLARITY,
    Z_HI,
    align_ref_closes,
    clear_ref_cache,
    is_risk_proxy_arm,
    polarity_scaled_closes,
    rolling_return_corr,
    rolling_zscore,
    set_ref_bars,
)


def _load_m5(symbol: str):
    cache = resolve_cache(symbol, "wave32")
    matches = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError(symbol)
    packed = np.load(matches[0], allow_pickle=False)
    return packed["bars"]


def main() -> None:
    symbol = "EURUSD"
    ref = ROO_PAIR[symbol]
    pol = ROO_POLARITY[symbol]
    m5 = _load_m5(symbol)
    ref_m5 = _load_m5(ref)
    bars = resample_ohlc(m5, 60, 4)
    ref_bars = resample_ohlc(ref_m5, 60, 4)
    clear_ref_cache()
    set_ref_bars(ref, "H1", ref_bars)
    key = f"{ref}|H1"
    ref_c = align_ref_closes(bars["time"], key)
    idx_log = np.full(len(ref_c), np.nan, dtype=np.float64)
    ok = np.isfinite(ref_c) & (ref_c > 0)
    idx_log[ok] = np.log(ref_c[ok])
    z = rolling_zscore(idx_log, LOOK_H1)
    scaled = polarity_scaled_closes(ref_c, pol)
    corr = rolling_return_corr(bars["close"], scaled, LOOK_H1)
    arms = 0
    streak = 0
    armed_events = 0
    abs_z_hi = []
    corr_hi_vals = []
    for i in range(len(z)):
        zv = float(z[i]) if np.isfinite(z[i]) else float("nan")
        cv = float(corr[i]) if np.isfinite(corr[i]) else float("nan")
        if is_risk_proxy_arm(zv, cv, Z_HI, CORR_HI):
            streak += 1
            arms += 1
            abs_z_hi.append(abs(zv))
            corr_hi_vals.append(cv)
            if streak == ROO_MIN_H1:
                armed_events += 1
        else:
            streak = 0
    span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
    out = {
        "symbol": symbol,
        "ref": ref,
        "polarity": pol,
        "tf": "H1",
        "look": LOOK_H1,
        "z_hi": Z_HI,
        "corr_hi": CORR_HI,
        "roo_min": ROO_MIN_H1,
        "bars_n": int(len(bars)),
        "span_days": span_days,
        "arm_bars": arms,
        "arm_bar_frac": arms / max(len(bars), 1),
        "armed_events_at_min": armed_events,
        "armed_per_year": armed_events / max(span_days / 365.25, 1e-9),
        "abs_z_when_arm_p50": float(np.median(abs_z_hi)) if abs_z_hi else None,
        "corr_when_arm_p50": float(np.median(corr_hi_vals)) if corr_hi_vals else None,
        "note": "structural only; not OOS knob pick",
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
