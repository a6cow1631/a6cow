"""Probe tick-volume change-rise-run before any handoff.

Frozen before the numbers: the series is the first difference of tick
volume, Δtv[j] = tv[j] − tv[j−1]. A rise of that change series is
Δtv[j] > Δtv[j−1]. The longest consecutive rise run inside the look
window is divided by look length. The rolling level is the look-window
mean of that run share.

This uses the change series, not the volume level. A consecutive run of
volume-level rises is sealed #1121 up-run and is a different series.
A consecutive run of change-series falls is not opened here.

Do not hand if the rolling level is nearly constant: standard deviation
<= 0.01, or interquartile range <= 0.02, or at least 95% of finite bars
within 0.01 of the median, on either EURUSD or XAUUSD H1.

Hold only if the level is a monotonic rescale of sealed #1121 up-run,
sealed #1122 down-run, or sealed #1119 up-share: abs Spearman >= 0.995
and sampled pairwise rank inversion <= 0.01.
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
from a6research.tick_volume_down_run_htf_strats_v1 import compute_tvdr_z_level
from a6research.tick_volume_change_rise_run_htf_strats_v1 import (
    compute_tvcrr_z_level,
)
from a6research.wave34_family_strats_v1 import resample_ohlc
from a6research.tick_volume_change_sign_persist_htf_strats_v1 import (
    compute_tvcsp_z_level,
)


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


def change_rise_run_level(bars: np.ndarray, look: int = LOOK) -> np.ndarray:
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
            if float(cur) > float(prev):
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        raw[i] = float(best) / float(span)
    return rolling_mean(raw, look)


def volume_level_up_run_level(bars: np.ndarray, look: int = LOOK) -> np.ndarray:
    """Sealed #1121 style: consecutive rises of the volume level."""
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
        level = change_rise_run_level(bars)
        _, live = compute_tvcrr_z_level(bars, LOOK)
        live_fin = np.isfinite(live)
        live_med = float(np.median(live[live_fin])) if np.any(live_fin) else float("nan")
        print(sym, "live_level_median", live_med)
        print(
            sym,
            "live_vs_probe_median_abs",
            abs(live_med - float(np.median(level[np.isfinite(level)]))),
        )
        _, up_run = compute_tvur_z_level(bars, LOOK)
        _, down_run = compute_tvdr_z_level(bars, LOOK)
        _, up_share = compute_tvus_z_level(bars, LOOK)
        _, sign_persist = compute_tvcsp_z_level(bars, LOOK)
        level_up = volume_level_up_run_level(bars)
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
        print(
            sym,
            "uses_change_series",
            True,
        )
        print(
            sym,
            "change_series_vs_volume_level_up_run_median_abs",
            abs(med - float(np.median(level_up[np.isfinite(level_up)]))),
        )
        mono_up = report_pair(sym, "up_run_1121", level, up_run)
        mono_down = report_pair(sym, "down_run_1122", level, down_run)
        mono_share = report_pair(sym, "up_share_1119", level, up_share)
        report_pair(sym, "volume_level_up_run_probe", level, level_up)
        report_pair(sym, "sign_persist", level, sign_persist)
        holds.append(nearly or mono_up or mono_down or mono_share)
    print("do_not_hand", bool(any(holds)))


if __name__ == "__main__":
    main()
