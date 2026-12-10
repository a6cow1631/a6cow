"""Probe why double-distribution produces zero trades."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap  # noqa: E402
from a6research.double_distribution_htf_strats_v1 import (  # noqa: E402
    D1_MIN_BARS_H1,
    D2_MIN_BARS_H1,
    MAX_D1_RANGE_ATR,
    MAX_IB_ATR,
    MAX_OPP_EXT_ATR,
    MIN_IB_ATR,
    MIN_MIG_ATR,
    RETEST_MAX_H1,
    TOUCH_BAND_ATR,
    bind_wave2_helpers,
    compute_day_ib_and_range,
    d1_balanced,
    double_distribution_arm,
    ib_medium_enough,
    strat_double_distribution_htf,
)
from a6research.double_distribution_htf_v1 import load_m5  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
import a6research.mt5_bars_v1 as mb  # noqa: E402


def main() -> None:
    mods = bootstrap()
    w2 = mods["wave2_coarse_bt_v1"]
    bind_wave2_helpers(w2)
    m5, _info = load_m5(mb, "EURUSD")
    h1 = resample_ohlc(m5, 60, min_children=4)
    print("H1 bars", len(h1))
    atr_len = 14
    tr = w2._true_range(h1["high"], h1["low"], h1["close"])
    atr = w2._sma(tr, atr_len)
    ibh, ibl, dhi, dlo, ready, bff = compute_day_ib_and_range(h1)
    n = len(h1)
    med_ib = 0
    bal_d1 = 0
    arm = 0
    days = set()
    d1_lock = None
    for e in range(atr_len + 2, n - 2):
        day = w2._ymd_utc(int(h1["time"][e]))
        a = float(atr[e])
        if not (a > 0 and ready[e] >= 0.5):
            continue
        days.add(day)
        if d1_lock is not None and d1_lock[2] != day:
            d1_lock = None
        ib_hi, ib_lo = float(ibh[e]), float(ibl[e])
        dh, dl = float(dhi[e]), float(dlo[e])
        bf = int(bff[e])
        if ib_medium_enough(ib_hi, ib_lo, MIN_IB_ATR, MAX_IB_ATR, a):
            med_ib += 1
        if (
            d1_lock is None
            and bf >= D1_MIN_BARS_H1
            and ib_medium_enough(ib_hi, ib_lo, MIN_IB_ATR, MAX_IB_ATR, a)
            and d1_balanced(dh, dl, MAX_D1_RANGE_ATR, a)
        ):
            d1_lock = (dh, dl, day)
            bal_d1 += 1
        if d1_lock is not None and d1_lock[2] == day:
            side, _neck = double_distribution_arm(
                ib_hi,
                ib_lo,
                d1_lock[0],
                d1_lock[1],
                dh,
                dl,
                MIN_IB_ATR,
                MAX_IB_ATR,
                MAX_D1_RANGE_ATR,
                MIN_MIG_ATR,
                MAX_OPP_EXT_ATR,
                a,
            )
            if side != 0:
                arm += 1

    trades = strat_double_distribution_htf(
        h1,
        {
            "mode_name": "DdBoth",
            "retest_max": RETEST_MAX_H1,
            "d1_min_bars": D1_MIN_BARS_H1,
            "d2_min_bars": D2_MIN_BARS_H1,
            "min_ib_atr": MIN_IB_ATR,
            "max_ib_atr": MAX_IB_ATR,
            "max_d1_range_atr": MAX_D1_RANGE_ATR,
            "min_mig_atr": MIN_MIG_ATR,
            "max_opp_ext_atr": MAX_OPP_EXT_ATR,
            "touch_band_atr": TOUCH_BAND_ATR,
            "atr_len": 14,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "stop_atr_mult": 2.0,
            "stop_distance_price": 0.0,
        },
    )
    print("unique days", len(days))
    print("bars medium IB", med_ib)
    print("D1 locks", bal_d1)
    print("arm hits (bar-level)", arm)
    print("trades", len(trades))

    widths = []
    for e in range(atr_len + 2, n - 2):
        if ready[e] < 0.5 or bff[e] != 1:
            continue
        a = float(atr[e])
        if a <= 0:
            continue
        w = (float(ibh[e]) - float(ibl[e])) / a
        if np.isfinite(w):
            widths.append(w)
    warr = np.array(widths)
    print(
        "IB/ATR at bff=1:",
        "n",
        len(warr),
        "p10",
        float(np.percentile(warr, 10)),
        "p50",
        float(np.percentile(warr, 50)),
        "p90",
        float(np.percentile(warr, 90)),
        "frac_in_[0.3,0.85]",
        float(np.mean((warr >= 0.3) & (warr <= 0.85))),
    )
    d1r = []
    for e in range(atr_len + 2, n - 2):
        if ready[e] < 0.5 or bff[e] != 4:
            continue
        a = float(atr[e])
        if a <= 0:
            continue
        r = (float(dhi[e]) - float(dlo[e])) / a
        if np.isfinite(r):
            d1r.append(r)
    rarr = np.array(d1r)
    print(
        "D1R/ATR at bff=4:",
        "n",
        len(rarr),
        "p10",
        float(np.percentile(rarr, 10)),
        "p50",
        float(np.percentile(rarr, 50)),
        "p90",
        float(np.percentile(rarr, 90)),
        "frac_<=0.80",
        float(np.mean(rarr <= 0.80)),
    )


if __name__ == "__main__":
    main()
