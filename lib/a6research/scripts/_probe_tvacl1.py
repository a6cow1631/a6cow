"""Probe abs-change lag-1 memory and the next non-isomorphic candidates.

Named family: tick-volume-abs-change-lag1-memory.
Series: lag-1 Pearson of look-window absolute tick-volume changes,
mapped to (corr+1)/2.

Absolute tick-volume change is |Δtv[j]| = |tv[j] − tv[j−1]|, the same
size series used by the sealed change-size families.

If lag-1 is held, continue in order:
1. abs-change last-rank
2. abs-change size dispersion
3. abs-change size gini
4. abs-change above-median share
5. abs-change relative size
6. abs-change expand share
7. abs-change lag-3 memory
8. abs-change size skew
9. abs-change max share
10. abs-change median gap
11. abs-change turn density

Hold if nearly constant, a monotonic rescale, a near-perfect inverse,
or nearly the complement of a sealed or held series.
Uses the sealed wave32 H1 books.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.tick_volume_abs_change_stay_run_htf_v1 import load_m5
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
from a6research.tick_volume_abs_change_turn_share_htf_strats_v1 import (
    compute_tvacts_z_level,
)
from a6research.tick_volume_abs_change_turn_run_htf_strats_v1 import (
    compute_tvactr_z_level,
)
from a6research.tick_volume_abs_change_stay_run_htf_strats_v1 import (
    compute_tvacsr_z_level,
)
from a6research.tick_volume_abs_change_lag2_memory_htf_strats_v1 import (
    compute_tvacl2_z_level,
)
from a6research.tick_volume_change_rise_share_htf_strats_v1 import (
    compute_tvcrus_z_level,
)
from a6research.tick_volume_change_sign_flip_run_htf_strats_v1 import (
    compute_tvcsfr_z_level,
)
from a6research.tick_volume_change_size_memory_htf_strats_v1 import (
    compute_tvcsm_z_level,
)
from a6research.tick_volume_change_size_rank_htf_strats_v1 import (
    compute_tvcsr_z_level,
)
from a6research.tick_volume_change_size_dispersion_htf_strats_v1 import (
    compute_tvcsd_z_level,
)
from a6research.tick_volume_change_size_gini_htf_strats_v1 import (
    compute_tvcsg_z_level,
    _change_gini,
)
from a6research.tick_volume_change_above_median_share_htf_strats_v1 import (
    compute_tvcams_z_level,
)
from a6research.tick_volume_change_relative_size_htf_strats_v1 import (
    compute_tvcrs_z_level,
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
        dx = xs[i + 1 :] - xs[i]
        dy = ys[i + 1 :] - ys[i]
        ok = (dx != 0.0) & (dy != 0.0)
        tot += int(np.sum(ok))
        inv += int(np.sum(dx[ok] * dy[ok] < 0.0))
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


def _abs_changes(tv: np.ndarray, j0: int, i: int) -> list[float]:
    vals = []
    for j in range(j0 + 1, i + 1):
        a = tv[j - 1]
        b = tv[j]
        if np.isfinite(a) and np.isfinite(b):
            vals.append(abs(float(b) - float(a)))
    return vals


def _abs_dir(prev: float, cur: float) -> int:
    if cur > prev + EPS:
        return 1
    if cur + EPS < prev:
        return -1
    return 0


def lag_memory_level(tv: np.ndarray, lag: int, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        changes = _abs_changes(tv, i - look + 1, i)
        arr = np.asarray(changes, dtype=np.float64)
        if arr.size <= lag + 1:
            continue
        left = arr[:-lag]
        right = arr[lag:]
        if float(np.std(left)) <= EPS or float(np.std(right)) <= EPS:
            continue
        corr = float(np.corrcoef(left, right)[0, 1])
        if not np.isfinite(corr):
            continue
        corr = min(1.0, max(-1.0, corr))
        raw[i] = (corr + 1.0) / 2.0
    return rolling_mean(raw, look)


def last_abs_rank_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 4:
            continue
        last = vals[-1]
        raw[i] = float(sum(1 for v in vals if v <= last)) / float(len(vals))
    return rolling_mean(raw, look)


def abs_disp_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 4:
            continue
        arr = np.asarray(vals, dtype=np.float64)
        mean = float(np.mean(arr))
        if mean <= EPS:
            continue
        raw[i] = float(np.std(arr)) / mean
    return rolling_mean(raw, look)


def abs_gini_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 3:
            continue
        arr = np.asarray(vals, dtype=np.float64)
        if float(np.sum(arr)) <= EPS:
            continue
        gini = _change_gini(arr)
        if np.isfinite(gini):
            raw[i] = gini
    return rolling_mean(raw, look)


def above_median_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 3:
            continue
        arr = np.asarray(vals, dtype=np.float64)
        med = float(np.median(arr))
        raw[i] = float(np.mean(arr > med))
    return rolling_mean(raw, look)


def relative_size_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        vals = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            denom = float(b) if float(b) > 1.0 else 1.0
            vals.append(abs(float(b) - float(a)) / denom)
        if len(vals) < 3:
            continue
        raw[i] = float(np.mean(vals))
    return rolling_mean(raw, look)


def expand_share_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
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
            if cur > prev + EPS:
                hits += 1
        if tot < 3:
            continue
        raw[i] = float(hits) / float(tot)
    return rolling_mean(raw, look)


def size_skew_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 5:
            continue
        arr = np.asarray(vals, dtype=np.float64)
        sd = float(np.std(arr))
        if sd <= EPS:
            continue
        z = (arr - float(np.mean(arr))) / sd
        raw[i] = float(np.mean(z ** 3))
    return rolling_mean(raw, look)


def max_share_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 3:
            continue
        arr = np.asarray(vals, dtype=np.float64)
        total = float(np.sum(arr))
        if total <= EPS:
            continue
        raw[i] = float(np.max(arr)) / total
    return rolling_mean(raw, look)


def median_gap_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        vals = _abs_changes(tv, i - look + 1, i)
        if len(vals) < 3:
            continue
        arr = np.asarray(vals, dtype=np.float64)
        med = float(np.median(arr))
        raw[i] = (float(arr[-1]) - med) / (abs(med) + 1.0)
    return rolling_mean(raw, look)


def turn_density_level(tv: np.ndarray, look: int = LOOK) -> np.ndarray:
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        turns = 0
        pairs = 0
        prev_dir = 0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
                prev_dir = 0
                continue
            direction = _abs_dir(abs(float(b) - float(a)), abs(float(c) - float(b)))
            if direction == 0:
                prev_dir = 0
                continue
            if prev_dir != 0:
                pairs += 1
                if direction != prev_dir:
                    turns += 1
            prev_dir = direction
        if pairs < 3:
            continue
        raw[i] = float(turns) / float(look)
    return rolling_mean(raw, look)


FAMILIES = [
    ("abs-change-lag1-memory", lambda tv: lag_memory_level(tv, 1), "lag-1 Pearson of absolute tick-volume changes, mapped to (corr+1)/2"),
    ("abs-change-last-rank", last_abs_rank_level, "rank of the last absolute tick-volume change inside the look window"),
    ("abs-change-size-dispersion", abs_disp_level, "std of absolute tick-volume changes divided by their mean"),
    ("abs-change-size-gini", abs_gini_level, "Gini concentration of look-window absolute tick-volume changes"),
    ("abs-change-above-median-share", above_median_level, "fraction of absolute tick-volume changes strictly above the window median"),
    ("abs-change-relative-size", relative_size_level, "mean of absolute tick-volume change divided by max(tick volume, 1)"),
    ("abs-change-expand-share", expand_share_level, "fraction of pairs where the absolute tick-volume change expands"),
    ("abs-change-lag3-memory", lambda tv: lag_memory_level(tv, 3), "lag-3 Pearson of absolute tick-volume changes, mapped to (corr+1)/2"),
    ("abs-change-size-skew", size_skew_level, "skew of look-window absolute tick-volume changes"),
    ("abs-change-max-share", max_share_level, "largest absolute tick-volume change divided by the window sum"),
    ("abs-change-median-gap", median_gap_level, "last absolute tick-volume change minus the window median, scaled by median plus one"),
    ("abs-change-turn-density", turn_density_level, "absolute-change direction reversals divided by look length"),
]


def judge(sym: str, name: str, level: np.ndarray, sealed: dict) -> bool:
    st = _level_stats(level)
    print(sym, name, "median", st["median"], "std", st["std"], "iqr", st["iqr"], "near", st["near"])
    print(sym, name, "p10_p90", st["p10"], st["p90"], "nearly_constant", st["nearly"])
    held = st["nearly"]
    reasons = ["nearly_constant"] if st["nearly"] else []
    for sname, other in sealed.items():
        rho = _spearman(level, other)
        need_inv = bool(np.isfinite(rho) and abs(rho) >= 0.98)
        inv = _pair_inversion(level, other) if need_inv else float("nan")
        rescale = bool(np.isfinite(rho) and rho >= 0.995 and np.isfinite(inv) and inv <= 0.01)
        inverse = bool(np.isfinite(rho) and rho <= -0.995 and np.isfinite(inv) and inv >= 0.99)
        print(sym, name, "vs", sname, "spearman", rho, "inversion", inv, "rescale", rescale, "inverse", inverse)
        if rescale or inverse:
            held = True
            reasons.append(("rescale" if rescale else "inverse") + "_vs_" + sname)
        if np.isfinite(rho) and rho <= -0.98:
            one_minus = 1.0 - other
            rho_c = _spearman(level, one_minus)
            inv_c = _pair_inversion(level, one_minus) if np.isfinite(rho_c) and rho_c >= 0.98 else float("nan")
            complement = bool(np.isfinite(rho_c) and rho_c >= 0.995 and np.isfinite(inv_c) and inv_c <= 0.01)
            print(sym, name, "vs_one_minus", sname, "spearman", rho_c, "inversion", inv_c, "complement", complement)
            if complement:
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
        _, stay_run = compute_tvacsr_z_level(bars, LOOK)
        _, lag2 = compute_tvacl2_z_level(bars, LOOK)
        _, turn_share = compute_tvacts_z_level(bars, LOOK)
        _, turn_run = compute_tvactr_z_level(bars, LOOK)
        _, rise_share = compute_tvacrs_z_level(bars, LOOK)
        _, rise_run = compute_tvacrr_z_level(bars, LOOK)
        _, fall_run = compute_tvacfr_z_level(bars, LOOK)
        _, signed_rise = compute_tvcrus_z_level(bars, LOOK)
        _, flip_run = compute_tvcsfr_z_level(bars, LOOK)
        _, size_memory = compute_tvcsm_z_level(bars, LOOK)
        _, size_rank = compute_tvcsr_z_level(bars, LOOK)
        _, size_disp = compute_tvcsd_z_level(bars, LOOK)
        _, size_gini = compute_tvcsg_z_level(bars, LOOK)
        _, above_median = compute_tvcams_z_level(bars, LOOK)
        _, relative_size = compute_tvcrs_z_level(bars, LOOK)
        books[sym] = {
            "tv": tv,
            "sealed": {
                "abs_stay_run_1135": stay_run,
                "abs_lag2_1136": lag2,
                "abs_turn_share_1133": turn_share,
                "abs_turn_run_1134": turn_run,
                "abs_rise_share_1130": rise_share,
                "abs_rise_run_1131": rise_run,
                "abs_fall_run_1132": fall_run,
                "signed_rise_share_1125": signed_rise,
                "flip_run_1127": flip_run,
                "size_memory": size_memory,
                "size_rank": size_rank,
                "size_dispersion": size_disp,
                "size_gini": size_gini,
                "above_median_share": above_median,
                "relative_size": relative_size,
            },
        }
    survivor = None
    held_levels = []
    for fam, fn, definition in FAMILIES:
        print("FAMILY", fam, definition)
        holds = []
        levels = {}
        for sym, book in books.items():
            level = fn(book["tv"])
            levels[sym] = level
            sealed = dict(book["sealed"])
            for hname, hlevel in held_levels:
                sealed["held_" + hname] = hlevel[sym]
            holds.append(judge(sym, fam, level, sealed))
        if any(holds):
            print("SKIP", fam)
            held_levels.append((fam, levels))
            continue
        survivor = fam
        print("SURVIVOR", fam)
        break
    print("CHAIN_SURVIVOR", survivor)


if __name__ == "__main__":
    main()
