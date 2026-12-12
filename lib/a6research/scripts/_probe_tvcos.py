"""Probe the live tick-volume-change odd-share level.

Flat share was held: exact zero tick-volume changes are rare, and the
rolling flat-share level is nearly constant. This probe checks the live
odd-share level from compute_tvcos_z_level. Do not hand if that rolling
level is nearly constant, or if it is a monotonic rescale of sealed
above-median share.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.tick_volume_change_odd_share_htf_v1 import load_m5
from a6research.wave34_family_strats_v1 import resample_ohlc
from a6research.tick_volume_change_odd_share_htf_strats_v1 import (
    compute_tvcos_z_level,
)
from a6research.tick_volume_change_above_median_share_htf_strats_v1 import (
    compute_tvcams_z_level,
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


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        _, lvl = compute_tvcos_z_level(bars, 24)
        _, above = compute_tvcams_z_level(bars, 24)
        fin = np.isfinite(lvl)
        vals = lvl[fin]
        med = float(np.median(vals))
        std = float(np.std(vals))
        p25, p75 = np.percentile(vals, [25, 75])
        iqr = float(p75 - p25)
        near = float(np.mean(np.abs(vals - med) <= 0.01))
        nearly = bool(std <= 0.01 or iqr <= 0.02 or near >= 0.95)
        rho = _spearman(lvl, above)
        inv = _pair_inversion(lvl, above)
        mono = bool(np.isfinite(rho) and np.isfinite(inv) and abs(rho) >= 0.995 and inv <= 0.01)
        print(sym, "n", int(fin.sum()))
        print(" median", med, "std", std, "iqr", iqr, "near", near)
        print(" p40/p50/p60/p90", np.nanpercentile(vals, [40, 50, 60, 90]).tolist())
        for fl in (0.46, 0.48, 0.49, 0.50, 0.52):
            print("  frac>=", fl, float(np.mean(vals >= fl)))
        print(" nearly_constant", nearly)
        print(" unsigned_spearman_vs_above_median", round(rho, 4))
        print(" pair_inversion_vs_above_median", round(inv, 4))
        print(" monotonic_rescale_vs_above_median", mono)


if __name__ == "__main__":
    main()
