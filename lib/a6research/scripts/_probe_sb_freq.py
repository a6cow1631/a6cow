"""Structural frequency probe for mean-SB thresholds (no OOS expectancy)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.signed_body_trend_htf_strats_v1 import (  # noqa: E402
    SB_HI,
    SB_LO,
    SB_LOOK,
    SB_MIN_H1,
    bar_sb,
    sb_direction,
    mean_sb_series,
)
from a6research.signed_body_trend_htf_v1 import load_m5  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402


class _DummyMb:
    @staticmethod
    def load_bars_cache(path):
        packed = np.load(path, allow_pickle=False)
        return packed["bars"], {}


def main() -> None:
    sym = "EURUSD"
    m5, info = load_m5(_DummyMb(), sym)
    print("cache", info.get("npz_path"), "m5_n", info.get("m5_n"))
    h1 = resample_ohlc(m5, 60, min_children=4)
    sb = bar_sb(h1["open"], h1["high"], h1["low"], h1["close"])
    m = mean_sb_series(sb, SB_LOOK)
    finite = m[np.isfinite(m)]
    print(f"symbol={sym} H1 n={len(h1)} mean_sb_finite={len(finite)}")
    print(f"|mean| p90={float(np.quantile(np.abs(finite), 0.90)):.4f} p10_signed={float(np.quantile(finite, 0.10)):.4f} p90_signed={float(np.quantile(finite, 0.90)):.4f}")
    qs = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95]
    print("quantiles:", {q: round(float(np.quantile(finite, q)), 4) for q in qs})
    print(f"locked HI={SB_HI} LO={SB_LO} LOOK={SB_LOOK} MIN={SB_MIN_H1}")

    dirs = np.array([sb_direction(float(x), SB_HI, SB_LO) for x in m], dtype=np.int8)
    streak = 0
    arms = 0
    for d in dirs:
        if d != 0:
            streak += 1
            if streak == SB_MIN_H1:
                arms += 1
        else:
            streak = 0
    bull = int(np.sum(dirs == 1))
    bear = int(np.sum(dirs == -1))
    print(f"skew_bars bull={bull} bear={bear} arms_at_min={arms}")
    dirs2 = np.array([sb_direction(float(x), 0.45, -0.45) for x in m], dtype=np.int8)
    streak = 0
    arms2 = 0
    for d in dirs2:
        if d != 0:
            streak += 1
            if streak == SB_MIN_H1:
                arms2 += 1
        else:
            streak = 0
    print(f"strict ±0.45 arms_at_min={arms2}")


if __name__ == "__main__":
    main()
