"""Structural frequency probe for holding-cost-wall thresholds (no OOS expectancy)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.holding_cost_wall_htf_strats_v1 import (  # noqa: E402
    EURUSD_RTC_X1P5,
    HCW_LOOK_H1,
    HCW_MIN_H1,
    WALL_FAIL,
    WALL_FLOOR_ATR,
    WALL_HI,
    disp_atr_series,
    excess_series,
    hcw_direction,
    wall_atr_series,
)
from a6research.holding_cost_wall_htf_v1 import load_m5  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.wave2_coarse_bt_v1 import _sma, _true_range  # noqa: E402


class _DummyMb:
    @staticmethod
    def load_bars_cache(path):
        packed = np.load(path, allow_pickle=False)
        return packed["bars"], {}


def atr_series(bars: np.ndarray, atr_len: int = 14) -> np.ndarray:
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def main() -> None:
    sym = "EURUSD"
    m5, info = load_m5(_DummyMb(), sym)
    print("cache", info.get("npz_path"), "m5_n", info.get("m5_n"))
    h1 = resample_ohlc(m5, 60, min_children=4)
    atr = atr_series(h1, 14)
    wall = wall_atr_series(atr, EURUSD_RTC_X1P5, WALL_FLOOR_ATR)
    disp = disp_atr_series(h1["close"], atr, HCW_LOOK_H1)
    ex = excess_series(disp, wall)
    finite = ex[np.isfinite(ex)]
    print(f"symbol={sym} H1 n={len(h1)} excess_finite={len(finite)}")
    print(
        f"|excess| p90={float(np.quantile(np.abs(finite), 0.90)):.4f} "
        f"p10_signed={float(np.quantile(finite, 0.10)):.4f} "
        f"p90_signed={float(np.quantile(finite, 0.90)):.4f}"
    )
    qs = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95]
    print("quantiles:", {q: round(float(np.quantile(finite, q)), 4) for q in qs})
    print(
        f"locked HI={WALL_HI} FAIL={WALL_FAIL} LOOK={HCW_LOOK_H1} MIN={HCW_MIN_H1} "
        f"rtc={EURUSD_RTC_X1P5}"
    )
    med_wall = float(np.nanmedian(wall))
    print(f"wall_atr median={med_wall:.4f} floor={WALL_FLOOR_ATR}")

    # Candidate HI from |excess| p90 rounded to 0.05
    p90_abs = float(np.quantile(np.abs(finite), 0.90))
    cand = round(p90_abs * 20) / 20.0  # 0.05 grid
    print(f"candidate WALL_HI from |excess| p90 ≈ {cand}")

    for hi in (cand, WALL_HI, max(cand, 1.0), cand + 0.5):
        dirs = np.array([hcw_direction(float(x), hi) for x in ex], dtype=np.int8)
        streak = 0
        arms = 0
        for d in dirs:
            if d != 0:
                streak += 1
                if streak == HCW_MIN_H1:
                    arms += 1
            else:
                streak = 0
        bull = int(np.sum(dirs == 1))
        bear = int(np.sum(dirs == -1))
        print(f"HI={hi:.2f} skew_bars bull={bull} bear={bear} arms_at_min={arms}")


if __name__ == "__main__":
    main()
