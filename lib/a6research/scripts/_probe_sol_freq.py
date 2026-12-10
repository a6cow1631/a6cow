"""Structural frequency probe for session-overlap-liquidity thresholds (no OOS expectancy)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.session_overlap_liquidity_htf_strats_v1 import (  # noqa: E402
    IMP_FAIL,
    IMP_HI,
    LIQ_HI,
    OVERLAP_HOURS_H1,
    SOL_MIN_H1,
    THIN_HOURS_H1,
    THIN_LOOK_H1,
    is_thick_impulse,
    liq_atr_series,
    liq_x_series,
    overlap_impulse_series,
    sol_direction,
    thin_median_series,
)
from a6research.session_overlap_liquidity_htf_v1 import load_m5  # noqa: E402
from a6research.wave2_coarse_bt_v1 import (  # noqa: E402
    _hour_utc,
    _sma,
    _true_range,
    _ymd_utc,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research import session_overlap_liquidity_htf_strats_v1 as sol  # noqa: E402


class _DummyMb:
    @staticmethod
    def load_bars_cache(path):
        packed = np.load(path, allow_pickle=False)
        return packed["bars"], {}


def atr_series(bars: np.ndarray, atr_len: int = 14) -> np.ndarray:
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def main() -> None:
    # Bind hour helpers used by overlap_impulse_series
    class _W2:
        Trade = None
        _hour_utc = staticmethod(_hour_utc)
        _simulate_exits = None
        _sma = staticmethod(_sma)
        _true_range = staticmethod(_true_range)
        _ymd_utc = staticmethod(_ymd_utc)

    sol.bind_wave2_helpers(_W2)
    # overlap_impulse needs simulate bound only at trade time; patch require for probe
    sol._simulate_exits = lambda *a, **k: None  # type: ignore
    sol._Trade = object  # type: ignore

    sym = "EURUSD"
    m5, info = load_m5(_DummyMb(), sym)
    print("cache", info.get("npz_path"), "m5_n", info.get("m5_n"))
    h1 = resample_ohlc(m5, 60, min_children=4)
    atr = atr_series(h1, 14)
    liq = liq_atr_series(h1["high"], h1["low"], atr)
    thin_mask = np.array(
        [_hour_utc(int(t)) in THIN_HOURS_H1 for t in h1["time"]], dtype=bool
    )
    ov_mask = np.array(
        [_hour_utc(int(t)) in OVERLAP_HOURS_H1 for t in h1["time"]], dtype=bool
    )
    thin_med = thin_median_series(liq, thin_mask, THIN_LOOK_H1)
    lx = liq_x_series(liq, thin_med)
    imp = overlap_impulse_series(
        h1["open"], h1["close"], atr, h1["time"], OVERLAP_HOURS_H1
    )

    ov_lx = lx[ov_mask & np.isfinite(lx)]
    ov_imp = imp[ov_mask & np.isfinite(imp)]
    print(f"symbol={sym} H1 n={len(h1)} overlap_bars={int(ov_mask.sum())}")
    print(
        f"overlap liq_x p50={float(np.quantile(ov_lx, 0.50)):.4f} "
        f"p85={float(np.quantile(ov_lx, 0.85)):.4f} "
        f"p90={float(np.quantile(ov_lx, 0.90)):.4f}"
    )
    print(
        f"overlap |imp| p50={float(np.quantile(np.abs(ov_imp), 0.50)):.4f} "
        f"p85={float(np.quantile(np.abs(ov_imp), 0.85)):.4f} "
        f"p90={float(np.quantile(np.abs(ov_imp), 0.90)):.4f}"
    )
    print(f"locked LIQ_HI={LIQ_HI} IMP_HI={IMP_HI} FAIL={IMP_FAIL} MIN={SOL_MIN_H1}")

    cand_liq = round(float(np.quantile(ov_lx, 0.85)) * 20) / 20.0
    cand_imp = round(float(np.quantile(np.abs(ov_imp), 0.85)) * 20) / 20.0
    print(f"candidate LIQ_HI≈{cand_liq} IMP_HI≈{cand_imp} from overlap p85")

    for liq_hi, imp_hi in (
        (cand_liq, cand_imp),
        (LIQ_HI, IMP_HI),
        (max(cand_liq, 1.1), max(cand_imp, 0.35)),
    ):
        streak = 0
        arms = 0
        for i in range(len(h1)):
            if not ov_mask[i]:
                streak = 0
                continue
            if is_thick_impulse(
                float(lx[i]) if np.isfinite(lx[i]) else float("nan"),
                float(imp[i]) if np.isfinite(imp[i]) else float("nan"),
                liq_hi,
                imp_hi,
            ):
                streak += 1
                if streak == SOL_MIN_H1:
                    arms += 1
            else:
                streak = 0
        dirs = np.array(
            [
                sol_direction(float(imp[i]), imp_hi) if ov_mask[i] and np.isfinite(imp[i]) else 0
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
