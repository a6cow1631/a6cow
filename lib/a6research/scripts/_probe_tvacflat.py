"""Probe abs-change flat-share, then the following family if held.

Abs-change flat-share: fraction of pairs where |Δtv[j]| == |Δtv[j−1]|.
Hold if nearly constant, a monotonic rescale, a near-perfect inverse,
or nearly the complement of a sealed or held series.

Nearly constant: std <= 0.01, or IQR <= 0.02, or >= 95% within 0.01 of
the median.
Near-perfect inverse: Spearman <= -0.995 and pair inversion >= 0.99.
Monotonic rescale: Spearman >= 0.995 and pair inversion <= 0.01.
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
from a6research.tick_volume_abs_change_rise_share_htf_strats_v1 import (
    compute_tvacrs_z_level,
)
from a6research.tick_volume_abs_change_rise_run_htf_strats_v1 import (
    compute_tvacrr_z_level,
)
from a6research.tick_volume_abs_change_fall_run_htf_strats_v1 import (
    compute_tvacfr_z_level,
)
from a6research.tick_volume_change_rise_share_htf_strats_v1 import (
    compute_tvcrus_z_level,
)
from a6research.tick_volume_change_sign_flip_run_htf_strats_v1 import (
    compute_tvcsfr_z_level,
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


def _level_stats(level: np.ndarray) -> dict:
    vals = level[np.isfinite(level)]
    med = float(np.median(vals))
    std = float(np.std(vals))
    p25, p75 = np.percentile(vals, [25, 75])
    iqr = float(p75 - p25)
    near = float(np.mean(np.abs(vals - med) <= 0.01))
    nearly = bool(std <= 0.01 or iqr <= 0.02 or near >= 0.95)
    return {
        "median": med,
        "std": std,
        "iqr": iqr,
        "near": near,
        "p10": float(np.percentile(vals, 10)),
        "p90": float(np.percentile(vals, 90)),
        "nearly": nearly,
    }


def _abs_step(tv: np.ndarray, mode: str, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look), 1)
    run_mode = mode.endswith("run")
    for i in range(look, n):
        j0 = i - look + 1
        hits = 0
        tot = 0
        best = 0
        run = 0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
                run = 0
                continue
            prev = abs(float(b) - float(a))
            cur = abs(float(c) - float(b))
            tot += 1
            hit = False
            if mode.startswith("flat") and abs(cur - prev) <= EPS:
                hit = True
            elif mode.startswith("nonzero") and abs(cur - prev) > EPS:
                hit = True
            if hit:
                hits += 1
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if run_mode:
            raw[i] = float(best) / float(span)
        else:
            raw[i] = float(hits) / float(tot)
    return rolling_mean(raw, look)


def abs_flat_rate(tv: np.ndarray) -> float:
    hits = 0
    tot = 0
    for j in range(2, len(tv)):
        a, b, c = tv[j - 2], tv[j - 1], tv[j]
        if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
            continue
        prev = abs(float(b) - float(a))
        cur = abs(float(c) - float(b))
        tot += 1
        if abs(cur - prev) <= EPS:
            hits += 1
    if tot == 0:
        return float("nan")
    return float(hits) / float(tot)


def held_fall_share(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        hits = 0
        tot = 0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
                continue
            prev = abs(float(b) - float(a))
            cur = abs(float(c) - float(b))
            tot += 1
            if cur + EPS < prev:
                hits += 1
        if tot < 3:
            continue
        raw[i] = float(hits) / float(tot)
    return rolling_mean(raw, look)


FAMILIES = [
    ("abs-change-flat-share", lambda tv: _abs_step(tv, "flat-share"), "fraction of pairs where absolute tick-volume change is unchanged"),
    ("abs-change-flat-run", lambda tv: _abs_step(tv, "flat-run"), "longest consecutive unchanged absolute tick-volume change / look"),
    ("abs-change-nonzero-diff-share", lambda tv: _abs_step(tv, "nonzero-share"), "fraction of pairs where absolute tick-volume change differs from the prior absolute change"),
    ("abs-change-nonzero-diff-run", lambda tv: _abs_step(tv, "nonzero-run"), "longest consecutive differing absolute tick-volume change / look"),
]


def judge(sym: str, name: str, level: np.ndarray, sealed: dict) -> bool:
    st = _level_stats(level)
    print(sym, name, "median", st["median"], "std", st["std"], "iqr", st["iqr"], "near", st["near"])
    print(sym, name, "p10_p90", st["p10"], st["p90"], "nearly_constant", st["nearly"])
    held = st["nearly"]
    reasons = ["nearly_constant"] if st["nearly"] else []
    for sname, other in sealed.items():
        rho = _spearman(level, other)
        inv = _pair_inversion(level, other)
        rescale = bool(np.isfinite(rho) and np.isfinite(inv) and rho >= 0.995 and inv <= 0.01)
        inverse = bool(np.isfinite(rho) and np.isfinite(inv) and rho <= -0.995 and inv >= 0.99)
        print(sym, name, "vs", sname, "spearman", rho, "inversion", inv, "rescale", rescale, "inverse", inverse)
        if rescale or inverse:
            held = True
            reasons.append(("rescale" if rescale else "inverse") + "_vs_" + sname)
        one_minus = 1.0 - other
        rho_c = _spearman(level, one_minus)
        inv_c = _pair_inversion(level, one_minus)
        complement = bool(np.isfinite(rho_c) and np.isfinite(inv_c) and rho_c >= 0.995 and inv_c <= 0.01)
        if complement:
            print(sym, name, "vs_one_minus", sname, "spearman", rho_c, "inversion", inv_c, "complement", True)
            held = True
            reasons.append("complement_of_" + sname)
    print(sym, name, "hold", held, "reason", ",".join(reasons) if reasons else "none")
    return held


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    books = {}
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
        print(sym, "abs_change_flat_rate", abs_flat_rate(tv))
        _, rise_share = compute_tvacrs_z_level(bars, LOOK)
        _, rise_run = compute_tvacrr_z_level(bars, LOOK)
        _, fall_run = compute_tvacfr_z_level(bars, LOOK)
        _, signed_rise = compute_tvcrus_z_level(bars, LOOK)
        _, flip_run = compute_tvcsfr_z_level(bars, LOOK)
        books[sym] = {
            "tv": tv,
            "sealed": {
                "abs_rise_share_1130": rise_share,
                "abs_rise_run_1131": rise_run,
                "abs_fall_run_1132": fall_run,
                "signed_rise_share_1125": signed_rise,
                "flip_run_1127": flip_run,
                "held_fall_share": held_fall_share(tv),
            },
        }
    survivor = None
    for fam, fn, definition in FAMILIES:
        print("FAMILY", fam, definition)
        holds = []
        for sym, book in books.items():
            level = fn(book["tv"])
            holds.append(judge(sym, fam, level, book["sealed"]))
        if any(holds):
            print("SKIP", fam)
            continue
        survivor = fam
        print("SURVIVOR", fam)
        break
    print("CHAIN_SURVIVOR", survivor)


if __name__ == "__main__":
    main()
