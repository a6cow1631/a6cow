"""Probe tick-volume change-sign-run before any screen.

Frozen definition:
  Δtv[j] = tv[j] − tv[j−1].
  A sign-continue step is a pair of consecutive nonzero changes that keep
  the same sign: prev != 0, cur != 0, and sign(cur) == sign(prev).
  A zero change, a missing bar, or a sign flip ends the run.
  The series is sign(window close displacement) × longest consecutive
  sign-continue run, divided by look length.
  The rolling level is the look-window mean of that share.

This is a run length, not sealed change-sign persist, which is the
fraction of comparable triples that keep the same nonzero sign.
It is not #1125 change-rise-share, not #1123 change-rise-run, and not
#1124 change-fall-run. A rise of the change series is Δtv[j] > Δtv[j−1],
which can happen inside one sign or across a sign flip.

Do not screen if the rolling level is nearly constant: standard
deviation <= 0.01, or interquartile range <= 0.02, or at least 95% of
finite bars within 0.01 of the median, on either EURUSD or XAUUSD H1.

Hold only if the level is a monotonic rescale of a sealed series:
#1125 change-rise-share, #1123 change-rise-run, #1124 change-fall-run,
or sealed change-sign persist. Monotonic rescale means abs Spearman
>= 0.995 and sampled pairwise rank inversion <= 0.01. Also hold if
nearly constant.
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
from a6research.tick_volume_change_sign_run_htf_strats_v1 import (
    compute_tvcsnr_z_level,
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


def change_sign_run_level(bars: np.ndarray, look: int = LOOK) -> np.ndarray:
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
            same = (
                abs(prev) > EPS
                and abs(cur) > EPS
                and ((prev > 0.0 and cur > 0.0) or (prev < 0.0 and cur < 0.0))
            )
            if same:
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
        probe_level = change_sign_run_level(bars)
        _, level = compute_tvcsnr_z_level(bars, LOOK)
        same = np.isfinite(probe_level) & np.isfinite(level)
        max_abs = float(np.max(np.abs(probe_level[same] - level[same]))) if same.any() else float("nan")
        print(sym, "live_level_max_abs_vs_probe", max_abs)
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
        print(
            sym,
            "definition",
            "longest consecutive same nonzero sign of delta tick volume / look",
        )
        mono = False
        mono = report_pair(sym, "change_rise_share_1125", level, rise_share) or mono
        mono = report_pair(sym, "change_rise_run_1123", level, rise_run) or mono
        mono = report_pair(sym, "change_fall_run_1124", level, fall_run) or mono
        mono = report_pair(sym, "change_sign_persist", level, sign_persist) or mono
        holds.append(nearly or mono)
    print("do_not_screen", bool(any(holds)))


if __name__ == "__main__":
    main()
