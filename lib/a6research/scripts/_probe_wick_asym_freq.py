"""Structural frequency probe for WA_HI (EURUSD H1; not OOS-tuned)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.wave33_is_stable_v1 import install_a6cost, resolve_cache  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.wick_asymmetry_trend_htf_strats_v1 import (  # noqa: E402
    WA_LOOK,
    WA_MIN_H1,
    bar_wa_dir,
    bar_wick_asymmetry,
    is_asymmetric,
    mean_wa_series,
)
import a6research.mt5_bars_v1 as mb  # noqa: E402


def main() -> None:
    install_a6cost()
    sym = "EURUSD"
    cache = resolve_cache(sym, "wave32")
    npz = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{sym}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[0]
    try:
        bars, _ = mb.load_bars_cache(npz)
    except Exception:
        bars = np.load(npz, allow_pickle=False)["bars"]
    h1 = resample_ohlc(bars, 60, 4)
    wa = bar_wick_asymmetry(h1["open"], h1["close"], h1["high"], h1["low"])
    m = mean_wa_series(wa, WA_LOOK)
    finite = m[np.isfinite(m)]
    abs_m = np.abs(finite)
    print("n_h1", len(h1), "finite_mean", len(finite))
    for q in (50, 75, 80, 85, 90, 95):
        print(f"p{q}_abs", float(np.percentile(abs_m, q)))
    print("mean_abs", float(np.mean(abs_m)), "std", float(np.std(abs_m)))

    for hi in (0.12, 0.15, 0.18, 0.20, 0.22, 0.25, 0.30):
        streak = 0
        sdir = 0
        arms = 0
        for i in range(len(m)):
            mv = float(m[i]) if np.isfinite(m[i]) else float("nan")
            d = bar_wa_dir(mv) if np.isfinite(mv) else 0
            if is_asymmetric(mv, hi) and d != 0:
                if sdir == 0 or sdir == d:
                    streak += 1
                    sdir = d
                else:
                    streak = 1
                    sdir = d
            else:
                streak = 0
                sdir = 0
            if streak == WA_MIN_H1:
                arms += 1
                streak = 0
                sdir = 0
        print(f"hi={hi:.2f} arms_at_min≈{arms}")


if __name__ == "__main__":
    main()
