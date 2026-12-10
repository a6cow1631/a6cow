"""Structural freq probe for cross-corr-break knobs (NOT OOS tuning)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.wave33_is_stable_v1 import resolve_cache  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.cross_corr_break_htf_strats_v1 import (  # noqa: E402
    CCB_MIN_H1,
    CCB_PAIR,
    CORR_MAX,
    LOOK_H1,
    Z_HI,
    align_ref_closes,
    clear_ref_cache,
    compute_break_z_corr_book_z,
    is_corr_break_arm,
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
    ref = CCB_PAIR[symbol]
    m5 = _load_m5(symbol)
    ref_m5 = _load_m5(ref)
    bars = resample_ohlc(m5, 60, 4)
    ref_bars = resample_ohlc(ref_m5, 60, 4)
    clear_ref_cache()
    set_ref_bars(ref, "H1", ref_bars)
    key = f"{ref}|H1"
    ref_c = align_ref_closes(bars["time"], key)
    break_z, corr, book_z = compute_break_z_corr_book_z(bars["close"], ref_c, LOOK_H1)
    arms = 0
    streak = 0
    armed_events = 0
    break_z_hi = []
    corr_hi = []
    for i in range(len(break_z)):
        bz = float(break_z[i]) if np.isfinite(break_z[i]) else float("nan")
        cr = float(corr[i]) if np.isfinite(corr[i]) else float("nan")
        bk = float(book_z[i]) if np.isfinite(book_z[i]) else float("nan")
        if is_corr_break_arm(bz, cr, bk, Z_HI, CORR_MAX):
            streak += 1
            arms += 1
            break_z_hi.append(bz)
            corr_hi.append(cr)
            if streak == CCB_MIN_H1:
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
        "corr_max": CORR_MAX,
        "ccb_min": CCB_MIN_H1,
        "bars_n": int(len(bars)),
        "span_days": span_days,
        "arm_bars": arms,
        "arm_bar_frac": arms / max(len(bars), 1),
        "armed_events_at_min": armed_events,
        "armed_per_year": armed_events / max(span_days / 365.25, 1e-9),
        "break_z_when_arm_p50": float(np.median(break_z_hi)) if break_z_hi else None,
        "corr_when_arm_p50": float(np.median(corr_hi)) if corr_hi else None,
        "corr_finite_frac": float(np.mean(np.isfinite(corr))),
        "break_z_finite_frac": float(np.mean(np.isfinite(break_z))),
        "note": "structural only; not OOS knob pick",
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
