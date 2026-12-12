"""Probe tick-volume up-run before any handoff.

Frozen before the numbers: up-run at a bar is the longest consecutive
run of tick-volume rises inside the look window, divided by look length.
A rise is a pair where tick volume is strictly higher than the prior bar.
The rolling level is the look-window mean of that run share.

This is run length, not sealed #1119 up-share, which is the fraction of
pairs that rise. It is not sealed #1081 quiet-run, which counts bars
whose tick volume sits below the window median. It is not sealed #1095
rise-fall.

Do not hand if the rolling level is nearly constant: standard deviation
<= 0.01, or interquartile range <= 0.02, or at least 95% of finite bars
within 0.01 of the median, on either EURUSD or XAUUSD H1.

Hold only if the level is a monotonic rescale of sealed #1119 up-share:
abs Spearman >= 0.995 and sampled pairwise rank inversion <= 0.01.
Also report Spearman versus sealed quiet-run, #1095 rise-fall, and
tick-volume momentum.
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
from a6research.tick_volume_up_share_htf_strats_v1 import (
    compute_tvus_z_level,
    rolling_mean,
)
from a6research.tick_volume_up_run_htf_strats_v1 import compute_tvur_z_level
from a6research.wave34_family_strats_v1 import resample_ohlc
from a6research.tick_volume_quiet_run_htf_strats_v1 import compute_tvqr_z_level
from a6research.close_step_volume_rise_fall_htf_strats_v1 import (
    compute_csvrf_z_level,
)
from a6research.tick_volume_momentum_htf_strats_v1 import compute_tvm_z_level


LOOK = 24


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


def up_run_level(bars: np.ndarray, look: int = LOOK) -> np.ndarray:
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look), 1)
    for i in range(look, n):
        j0 = i - look + 1
        best = 0
        run = 0
        tot = 0
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                run = 0
                continue
            tot += 1
            if float(b) > float(a):
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        raw[i] = float(best) / float(span)
    return rolling_mean(raw, look)


def flat_pair_share(bars: np.ndarray, look: int = LOOK) -> np.ndarray:
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        flat = 0
        tot = 0
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            tot += 1
            if float(b) == float(a):
                flat += 1
        if tot < 3:
            continue
        raw[i] = float(flat) / float(tot)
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
        level = up_run_level(bars)
        _, live = compute_tvur_z_level(bars, LOOK)
        live_fin = np.isfinite(live)
        live_med = float(np.median(live[live_fin])) if np.any(live_fin) else float("nan")
        print(sym, "live_level_median", live_med)
        print(sym, "live_vs_probe_median_abs", abs(live_med - float(np.median(level[np.isfinite(level)]))))
        _, up_share = compute_tvus_z_level(bars, LOOK)
        _, quiet = compute_tvqr_z_level(bars, LOOK)
        _, rise_fall = compute_csvrf_z_level(bars, LOOK)
        _, mom = compute_tvm_z_level(bars, LOOK)
        flat = flat_pair_share(bars)
        fin = np.isfinite(level)
        vals = level[fin]
        med = float(np.median(vals))
        std = float(np.std(vals))
        p25, p75 = np.percentile(vals, [25, 75])
        iqr = float(p75 - p25)
        near = float(np.mean(np.abs(vals - med) <= 0.01))
        nearly = bool(std <= 0.01 or iqr <= 0.02 or near >= 0.95)
        flat_fin = np.isfinite(flat)
        flat_vals = flat[flat_fin]
        flat_med = float(np.median(flat_vals)) if flat_vals.size else float("nan")
        flat_iqr = float(np.percentile(flat_vals, 75) - np.percentile(flat_vals, 25)) if flat_vals.size else float("nan")
        print(sym, "n", int(fin.sum()))
        print(sym, "median", med, "std", std, "iqr", iqr, "near", near)
        print(sym, "p10_p50_p90", np.percentile(vals, [10, 50, 90]).tolist())
        print(sym, "nearly_constant", nearly)
        print(sym, "flat_pair_share_median", flat_med, "iqr", flat_iqr)
        mono = report_pair(sym, "up_share_1119", level, up_share)
        report_pair(sym, "quiet_run_1081", level, quiet)
        report_pair(sym, "rise_fall_1095", level, rise_fall)
        report_pair(sym, "momentum", level, mom)
        holds.append(nearly or mono)
    print("do_not_hand", bool(any(holds)))


if __name__ == "__main__":
    main()
