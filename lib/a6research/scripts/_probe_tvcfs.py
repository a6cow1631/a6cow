"""Probe tick-volume-change flat share before any handoff.

Frozen before the numbers: a look-window flat share is the fraction of
absolute tick-volume changes |tv[j]-tv[j-1]| that equal zero. The rolling
level is the look-window mean of that share. Do not hand the series when
that rolling level is constant or nearly constant.

Nearly constant, frozen before the probe: on either EURUSD or XAUUSD H1,
the finite rolling level has standard deviation <= 0.01, or the
interquartile range is <= 0.02, or at least 95% of finite bars sit within
0.01 of the median.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))
sys.path.insert(0, str(REPO / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap
from a6research.volume_change_wick_coupling_htf_v1 import load_m5
from a6research.volume_change_wick_coupling_htf_strats_v1 import rolling_mean
from a6research.wave34_family_strats_v1 import resample_ohlc


LOOK = 24


def flat_share_level(bars: np.ndarray, look: int = LOOK) -> tuple[np.ndarray, float, int, int]:
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(tv)
    raw = np.full(n, np.nan, dtype=np.float64)
    zero = 0
    total = 0
    for i in range(1, n):
        a = tv[i - 1]
        b = tv[i]
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        total += 1
        if abs(float(b) - float(a)) == 0.0:
            zero += 1
    for i in range(look, n):
        j0 = i - look + 1
        flats = 0
        count = 0
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            count += 1
            if abs(float(b) - float(a)) == 0.0:
                flats += 1
        if count < 3:
            continue
        raw[i] = float(flats) / float(count)
    level = rolling_mean(raw, look)
    zero_frac = float(zero) / float(total) if total else float("nan")
    return level, zero_frac, zero, total


def nearly_constant(vals: np.ndarray) -> dict:
    med = float(np.median(vals))
    std = float(np.std(vals))
    p25, p75 = np.percentile(vals, [25, 75])
    iqr = float(p75 - p25)
    near = float(np.mean(np.abs(vals - med) <= 0.01))
    unique = int(np.unique(np.round(vals, 6)).size)
    hold = bool(std <= 0.01 or iqr <= 0.02 or near >= 0.95)
    return {
        "n": int(vals.size),
        "median": med,
        "std": std,
        "iqr": iqr,
        "frac_within_0p01_of_median": near,
        "unique_rounded": unique,
        "p10_p50_p90": np.percentile(vals, [10, 50, 90]).tolist(),
        "nearly_constant": hold,
    }


def main() -> None:
    mb = bootstrap()["mt5_bars_v1"]
    holds = []
    for sym in ("EURUSD", "XAUUSD"):
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, 60, 8)
        level, zero_frac, zero, total = flat_share_level(bars)
        fin = np.isfinite(level)
        stats = nearly_constant(level[fin])
        print(sym, "bar_to_bar_zero_changes", zero, "of", total, "frac", round(zero_frac, 6))
        for key, value in stats.items():
            print(" ", key, value)
        holds.append(stats["nearly_constant"])
    print("do_not_hand", bool(any(holds)))


if __name__ == "__main__":
    main()
