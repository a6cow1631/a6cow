"""Probe signed volume-change range coupling versus #1114 and #1112."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.signed_volume_change_range_coupling_htf_v1 import load_m5
from a6research.wave34_family_strats_v1 import resample_ohlc
from a6research.signed_volume_change_range_coupling_htf_strats_v1 import (
    compute_svcrc_z_level,
)
from a6research.volume_change_range_coupling_htf_strats_v1 import (
    compute_vcrcp_z_level,
)
from a6research.signed_volume_change_close_step_htf_strats_v1 import (
    compute_svccs_z_level,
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


def _pair_inversion(a: np.ndarray, b: np.ndarray, sample: int = 4000) -> float:
    mask = np.isfinite(a) & np.isfinite(b)
    x = a[mask]
    y = b[mask]
    n = int(x.size)
    if n < 8:
        return float("nan")
    step = max(1, n // sample)
    xs = x[::step]
    ys = y[::step]
    m = int(xs.size)
    inv = 0
    tot = 0
    for i in range(m):
        for j in range(i + 1, m):
            dx = xs[j] - xs[i]
            dy = ys[j] - ys[i]
            if dx == 0.0 or dy == 0.0:
                continue
            tot += 1
            if dx * dy < 0.0:
                inv += 1
    if tot == 0:
        return float("nan")
    return float(inv) / float(tot)


def _monotonic_rescale(a: np.ndarray, b: np.ndarray) -> bool:
    rho = _spearman(a, b)
    inv = _pair_inversion(a, b)
    if not (np.isfinite(rho) and np.isfinite(inv)):
        return False
    return abs(rho) >= 0.995 and inv <= 0.01


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        _, lvl = compute_svcrc_z_level(bars, 24)
        _, abs_rng = compute_vcrcp_z_level(bars, 24)
        _, signed_step = compute_svccs_z_level(bars, 24)
        fin = np.isfinite(lvl)
        vals = lvl[fin]
        print(sym, "n", int(fin.sum()))
        print(" p40/p50/p60/p90", np.nanpercentile(vals, [40, 50, 60, 90]).tolist())
        for fl in (0.48, 0.50, 0.52, 0.54, 0.56, 0.58, 0.60):
            print("  frac>=", fl, float(np.mean(vals >= fl)))
        rho_1114 = _spearman(lvl, abs_rng)
        rho_1112 = _spearman(lvl, signed_step)
        inv_1114 = _pair_inversion(lvl, abs_rng)
        inv_1112 = _pair_inversion(lvl, signed_step)
        print(" unsigned_spearman_vs_1114", round(rho_1114, 4))
        print(" pair_inversion_vs_1114", round(inv_1114, 4))
        print(" monotonic_rescale_vs_1114", _monotonic_rescale(lvl, abs_rng))
        print(" unsigned_spearman_vs_1112", round(rho_1112, 4))
        print(" pair_inversion_vs_1112", round(inv_1112, 4))
        print(" monotonic_rescale_vs_1112", _monotonic_rescale(lvl, signed_step))


if __name__ == "__main__":
    main()
