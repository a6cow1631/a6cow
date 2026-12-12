"""Probe tick-volume change-sign-flip-run before any screen.

Frozen definition:
  Δtv[j] = tv[j] − tv[j−1].
  A sign-flip step is a pair of consecutive nonzero changes with opposite
  signs: prev != 0, cur != 0, and sign(cur) != sign(prev).
  A zero change, a missing bar, or a same-sign step ends the run.
  The rolling level is the look-window mean of the longest consecutive
  sign-flip run, divided by look length.

This uses the change series, not the volume level. It is not sealed
#1126 change-sign-run, which counts consecutive same nonzero signs.
It is not a flip share. A flip share would be nearly the complement of
sealed change-sign persist, because zero changes are rare. This series
is the longest flip streak, not that share.

Do not screen if the rolling level is nearly constant: standard
deviation <= 0.01, or interquartile range <= 0.02, or at least 95% of
finite bars within 0.01 of the median, on either EURUSD or XAUUSD H1.

State H1 Spearman and pair inversion versus sealed #1126, #1125,
#1123, #1124, and change-sign persist. Hold only a monotonic rescale,
a held counter, a nearly constant level, or a banned family.
Monotonic rescale means abs Spearman >= 0.995 and sampled pairwise
rank inversion <= 0.01.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.tick_volume_up_share_htf_v1 import load_m5
from a6research.tick_volume_up_share_htf_strats_v1 import rolling_mean
from a6research.tick_volume_change_sign_run_htf_strats_v1 import (
    compute_tvcsnr_z_level,
)
from a6research.tick_volume_change_rise_share_htf_strats_v1 import (
    compute_tvcrus_z_level,
)
from a6research.tick_volume_change_rise_run_htf_strats_v1 import (
    compute_tvcrr_z_level,
)
from a6research.tick_volume_change_fall_run_htf_strats_v1 import (
    compute_tvcfr_z_level,
)
from a6research.tick_volume_change_sign_persist_htf_strats_v1 import (
    compute_tvcsp_z_level,
)
from a6research.wave34_family_strats_v1 import resample_ohlc


LOOK = 24
EPS = 1e-12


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


def flip_run_level(bars: np.ndarray, look: int = LOOK) -> np.ndarray:
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look), 1)
    for i in range(look, n):
        j0 = i - look + 1
        best = 0
        run = 0
        tot = 0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
                run = 0
                continue
            prev = float(b) - float(a)
            cur = float(c) - float(b)
            tot += 1
            flip = (
                abs(prev) > EPS
                and abs(cur) > EPS
                and ((prev > 0.0 and cur < 0.0) or (prev < 0.0 and cur > 0.0))
            )
            if flip:
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        raw[i] = float(best) / float(span)
    return rolling_mean(raw, look)


def report_pair(sym: str, name: str, level: np.ndarray, other: np.ndarray) -> bool:
    rho = _spearman(level, other)
    inv = _pair_inversion(level, other)
    mono = bool(np.isfinite(rho) and np.isfinite(inv) and abs(rho) >= 0.995 and inv <= 0.01)
    print(sym, "unsigned_spearman_vs_" + name, round(rho, 4))
    print(sym, "pair_inversion_vs_" + name, round(inv, 4))
    print(sym, "monotonic_rescale_vs_" + name, mono)
    return mono


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    holds = []
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        level = flip_run_level(bars)
        _, sign_run = compute_tvcsnr_z_level(bars, LOOK)
        _, rise_share = compute_tvcrus_z_level(bars, LOOK)
        _, rise_run = compute_tvcrr_z_level(bars, LOOK)
        _, fall_run = compute_tvcfr_z_level(bars, LOOK)
        _, sign_persist = compute_tvcsp_z_level(bars, LOOK)
        fin = np.isfinite(level)
        vals = level[fin]
        med = float(np.median(vals))
        std = float(np.std(vals))
        p25, p75 = np.percentile(vals, [25, 75])
        iqr = float(p75 - p25)
        near = float(np.mean(np.abs(vals - med) <= 0.01))
        nearly = bool(std <= 0.01 or iqr <= 0.02 or near >= 0.95)
        print(sym, "n", int(fin.sum()))
        print(sym, "median", med, "std", std, "iqr", iqr, "near", near)
        print(sym, "p10_p50_p90", np.percentile(vals, [10, 50, 90]).tolist())
        print(sym, "nearly_constant", nearly)
        print(sym, "uses_change_series", True)
        print(sym, "definition", "longest consecutive opposite nonzero sign of delta tick volume / look")
        mono = False
        mono = report_pair(sym, "change_sign_run_1126", level, sign_run) or mono
        mono = report_pair(sym, "change_rise_share_1125", level, rise_share) or mono
        mono = report_pair(sym, "change_rise_run_1123", level, rise_run) or mono
        mono = report_pair(sym, "change_fall_run_1124", level, fall_run) or mono
        mono = report_pair(sym, "change_sign_persist", level, sign_persist) or mono
        holds.append(nearly or mono)
    print("do_not_screen", bool(any(holds)))


if __name__ == "__main__":
    main()
