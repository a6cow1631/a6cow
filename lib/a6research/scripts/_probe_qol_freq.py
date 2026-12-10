"""Structural frequency probe for quarter-open-liquidity thresholds (no OOS expectancy)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.quarter_open_liquidity_htf_strats_v1 import (  # noqa: E402
    QOL_BARS_H1,
    QOL_MIN_H1,
    QUARTER_BOUNDARY_SENTINEL,
    IMP_FAIL,
    IMP_HI,
    LIQ_HI,
    QUIET_HOURS_H1,
    QUIET_LOOK_H1,
    quarter_open_impulse_series,
    quarter_open_mask,
    qol_direction,
    is_thick_impulse,
    liq_atr_series,
    liq_x_series,
    quiet_median_series,
)
from a6research.quarter_open_liquidity_htf_v1 import load_m5  # noqa: E402
from a6research.wave2_coarse_bt_v1 import (  # noqa: E402
    _hour_utc,
    _sma,
    _true_range,
    _ymd_utc,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research import quarter_open_liquidity_htf_strats_v1 as qol  # noqa: E402


class _DummyMb:
    @staticmethod
    def load_bars_cache(path):
        packed = np.load(path, allow_pickle=False)
        return packed["bars"], {}


def atr_series(bars: np.ndarray, atr_len: int = 14) -> np.ndarray:
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def main() -> None:
    class _W2:
        Trade = None
        _hour_utc = staticmethod(_hour_utc)
        _simulate_exits = None
        _sma = staticmethod(_sma)
        _true_range = staticmethod(_true_range)
        _ymd_utc = staticmethod(_ymd_utc)

    qol.bind_wave2_helpers(_W2)
    qol._simulate_exits = lambda *a, **k: None  # type: ignore
    qol._Trade = object  # type: ignore

    sym = "EURUSD"
    m5, info = load_m5(_DummyMb(), sym)
    print("cache", info.get("npz_path"), "m5_n", info.get("m5_n"))
    h1 = resample_ohlc(m5, 60, min_children=4)
    atr = atr_series(h1, 14)
    liq = liq_atr_series(h1["high"], h1["low"], atr)
    from a6research.quarter_open_liquidity_htf_strats_v1 import (  # noqa: E402
        QUIET_DOQ_LO,
        QUIET_DOQ_HI,
        day_of_quarter,
    )

    quiet_mask = np.array(
        [
            (_hour_utc(int(t)) in QUIET_HOURS_H1)
            and (QUIET_DOQ_LO <= day_of_quarter(int(t)) <= QUIET_DOQ_HI)
            for t in h1["time"]
        ],
        dtype=bool,
    )
    ev_mask = quarter_open_mask(h1["time"], QOL_BARS_H1)
    quiet_med = quiet_median_series(liq, quiet_mask, QUIET_LOOK_H1)
    lx = liq_x_series(liq, quiet_med)
    imp = quarter_open_impulse_series(
        h1["open"], h1["close"], atr, h1["time"], ev_mask
    )

    ev_lx = lx[ev_mask & np.isfinite(lx)]
    ev_imp = imp[ev_mask & np.isfinite(imp)]
    print(
        f"symbol={sym} H1 n={len(h1)} quarter_open_bars={int(ev_mask.sum())} "
        f"qol_bars={QOL_BARS_H1} quiet_doq={QUIET_DOQ_LO}-{QUIET_DOQ_HI}"
    )
    if len(ev_lx) < 10 or len(ev_imp) < 10:
        print("INSUFFICIENT quarter-open sample — abort probe")
        return
    print(
        f"quarter-open liq_x p50={float(np.quantile(ev_lx, 0.50)):.4f} "
        f"p85={float(np.quantile(ev_lx, 0.85)):.4f} "
        f"p90={float(np.quantile(ev_lx, 0.90)):.4f}"
    )
    print(
        f"quarter-open |imp| p50={float(np.quantile(np.abs(ev_imp), 0.50)):.4f} "
        f"p85={float(np.quantile(np.abs(ev_imp), 0.85)):.4f} "
        f"p90={float(np.quantile(np.abs(ev_imp), 0.90)):.4f}"
    )
    print(f"current LIQ_HI={LIQ_HI} IMP_HI={IMP_HI} FAIL={IMP_FAIL} MIN={QOL_MIN_H1}")

    cand_liq = round(float(np.quantile(ev_lx, 0.50)) * 20) / 20.0
    cand_imp = round(float(np.quantile(np.abs(ev_imp), 0.50)) * 20) / 20.0
    cand_liq85 = round(float(np.quantile(ev_lx, 0.85)) * 20) / 20.0
    cand_imp85 = round(float(np.quantile(np.abs(ev_imp), 0.85)) * 20) / 20.0
    print(f"candidate p50 LIQ_HI≈{cand_liq} IMP_HI≈{cand_imp}")
    print(f"candidate p85 LIQ_HI≈{cand_liq85} IMP_HI≈{cand_imp85}")

    for liq_hi, imp_hi in (
        (cand_liq, cand_imp),
        (LIQ_HI, IMP_HI),
        (max(cand_liq, 1.05), max(cand_imp, 0.35)),
        (1.25, 0.50),
        (1.15, 0.45),
        (cand_liq85, cand_imp85),
    ):
        streak = 0
        arms = 0
        for i in range(len(h1)):
            if not ev_mask[i]:
                streak = 0
                continue
            if is_thick_impulse(
                float(lx[i]) if np.isfinite(lx[i]) else float("nan"),
                float(imp[i]) if np.isfinite(imp[i]) else float("nan"),
                liq_hi,
                imp_hi,
            ):
                streak += 1
                if streak == QOL_MIN_H1:
                    arms += 1
            else:
                streak = 0
        dirs = np.array(
            [
                qol_direction(float(imp[i]), imp_hi)
                if ev_mask[i] and np.isfinite(imp[i])
                else 0
                for i in range(len(h1))
            ],
            dtype=np.int8,
        )
        print(
            f"LIQ={liq_hi:.2f} IMP={imp_hi:.2f} "
            f"bull={int(np.sum(dirs == 1))} bear={int(np.sum(dirs == -1))} "
            f"arms_at_min={arms}"
        )


if __name__ == "__main__":
    main()
