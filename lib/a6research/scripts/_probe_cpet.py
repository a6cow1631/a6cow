"""Probe close-path-extreme-timing level quantiles before scored scan."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.close_path_extreme_timing_htf_v1 import load_m5
from a6research.wave34_family_strats_v1 import resample_ohlc
from a6research.close_path_extreme_timing_htf_strats_v1 import compute_cpet_z_level


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        z, lvl = compute_cpet_z_level(bars, 24)
        fin = np.isfinite(lvl)
        vals = lvl[fin]
        print(sym, "n", int(fin.sum()))
        print(
            " p40/p50/p60/p90",
            np.nanpercentile(vals, [40, 50, 60, 90]).tolist(),
        )
        for fl in (0.35, 0.40, 0.45, 0.48, 0.50, 0.52, 0.55, 0.58, 0.60, 0.65, 0.70, 0.75):
            print("  frac>=", fl, float(np.mean(vals >= fl)))


if __name__ == "__main__":
    main()
