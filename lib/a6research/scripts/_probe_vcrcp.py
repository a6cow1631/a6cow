"""Probe volume-change range coupling Spearman versus #1111 and #1113."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.volume_change_range_coupling_htf_v1 import load_m5
from a6research.wave34_family_strats_v1 import resample_ohlc
from a6research.volume_change_range_coupling_htf_strats_v1 import (
    compute_vcrcp_z_level,
)
from a6research.tick_volume_change_close_step_coupling_htf_strats_v1 import (
    compute_tvccsc_z_level,
)
from a6research.close_step_range_coupling_htf_strats_v1 import (
    compute_csrcp_z_level,
)


def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    mask = np.isfinite(a) & np.isfinite(b)
    x = a[mask]
    y = b[mask]
    if x.size < 8:
        return float("nan")
    rx = np.argsort(np.argsort(x)).astype(np.float64)
    ry = np.argsort(np.argsort(y)).astype(np.float64)
    rx -= rx.mean()
    ry -= ry.mean()
    den = float(np.sqrt(np.dot(rx, rx) * np.dot(ry, ry)))
    if den <= 0.0:
        return float("nan")
    return float(np.dot(rx, ry) / den)


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        _, lvl = compute_vcrcp_z_level(bars, 24)
        _, step = compute_tvccsc_z_level(bars, 24)
        _, rng = compute_csrcp_z_level(bars, 24)
        fin = np.isfinite(lvl)
        vals = lvl[fin]
        print(sym, "n", int(fin.sum()))
        print(" p40/p50/p60/p90", np.nanpercentile(vals, [40, 50, 60, 90]).tolist())
        for fl in (0.60, 0.64, 0.68, 0.70, 0.72, 0.74, 0.76, 0.78, 0.80):
            print("  frac>=", fl, float(np.mean(vals >= fl)))
        print(" unsigned_spearman_vs_1111", round(_spearman(lvl, step), 4))
        print(" unsigned_spearman_vs_1113", round(_spearman(lvl, rng), 4))


if __name__ == "__main__":
    main()
