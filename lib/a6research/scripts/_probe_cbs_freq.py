"""Structural freq probe for cross-beta-shock knobs (NOT OOS tuning)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.wave33_is_stable_v1 import resolve_cache  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.cross_beta_shock_htf_strats_v1 import (  # noqa: E402
    BETA_MIN,
    CBS_MIN_H1,
    CBS_PAIR,
    LOOK_H1,
    Z_HI,
    align_ref_closes,
    clear_ref_cache,
    compute_resid_z_and_beta,
    is_beta_shock_arm,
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
    ref = CBS_PAIR[symbol]
    m5 = _load_m5(symbol)
    ref_m5 = _load_m5(ref)
    bars = resample_ohlc(m5, 60, 4)
    ref_bars = resample_ohlc(ref_m5, 60, 4)
    clear_ref_cache()
    set_ref_bars(ref, "H1", ref_bars)
    key = f"{ref}|H1"
    ref_c = align_ref_closes(bars["time"], key)
    z, beta = compute_resid_z_and_beta(bars["close"], ref_c, LOOK_H1)
    arms = 0
    streak = 0
    armed_events = 0
    abs_z_hi = []
    abs_beta_hi = []
    for i in range(len(z)):
        zv = float(z[i]) if np.isfinite(z[i]) else float("nan")
        bv = float(beta[i]) if np.isfinite(beta[i]) else float("nan")
        if is_beta_shock_arm(zv, bv, Z_HI, BETA_MIN):
            streak += 1
            arms += 1
            abs_z_hi.append(abs(zv))
            abs_beta_hi.append(abs(bv))
            if streak == CBS_MIN_H1:
                armed_events += 1
        else:
            streak = 0
    span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
    out = {
        "symbol": symbol,
        "ref": ref,
        "tf": "H1",
        "look": LOOK_H1,
        "z_hi": Z_HI,
        "beta_min": BETA_MIN,
        "cbs_min": CBS_MIN_H1,
        "bars_n": int(len(bars)),
        "span_days": span_days,
        "arm_bars": arms,
        "arm_bar_frac": arms / max(len(bars), 1),
        "armed_events_at_min": armed_events,
        "armed_per_year": armed_events / max(span_days / 365.25, 1e-9),
        "abs_z_when_arm_p50": float(np.median(abs_z_hi)) if abs_z_hi else None,
        "abs_beta_when_arm_p50": float(np.median(abs_beta_hi)) if abs_beta_hi else None,
        "beta_finite_frac": float(np.mean(np.isfinite(beta))),
        "resid_z_finite_frac": float(np.mean(np.isfinite(z))),
        "note": "structural only; not OOS knob pick",
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
