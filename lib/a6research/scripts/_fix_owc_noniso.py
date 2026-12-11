"""Fix open-wick-coherence to non-iso formula (≠ WOC corr swap)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
p = ROOT / "lib/a6research/open_wick_coherence_htf_strats_v1.py"
s = p.read_text(encoding="utf-8")
old = re.search(
    r"def compute_owc_z_level\(.*?\n    return owc_z, owc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_owc_z_level(
    bars: np.ndarray,
    look: int,
    owc_eps: float = OWC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-wick coherence: corr((o−close)/ATR, (upper−lower)/rng).

    owc_z=z(corr); level=mean(|corr|).
    ≠ WOC (wick_share×(o−mid)); ≠ OLC; ≠ CHC; ≠ OWP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = op[j0 : i + 1]
        c = close[j0 : i + 1]
        u = upper[j0 : i + 1]
        lo = lower[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(c)
            & np.isfinite(u)
            & np.isfinite(lo)
            & np.isfinite(r)
            & np.isfinite(a)
            & (a > float(owc_eps))
            & (r > float(owc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (o[m] - c[m]) / a[m]
        yy = (u[m] - lo[m]) / r[m]
        if float(np.std(xx)) <= float(owc_eps) or float(np.std(yy)) <= float(owc_eps):
            continue
        rho = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(rho):
            continue
        corr_raw[i] = rho
        abs_level[i] = abs(rho)
    owc_z = rolling_zscore(corr_raw, look)
    owc_level = rolling_mean(abs_level, look)
    return owc_z, owc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace(
    "# (o−mid)/ATR coheres with wick_share",
    "# (o−close)/ATR coheres with wick asymmetry",
)
s = s.replace(
    "op[i] = mid_i + amp * 0.12\n        close[i] = mid_i",
    "op[i] = mid_i + amp * 0.14\n        close[i] = mid_i - amp * 0.04",
)
s = s.replace(
    "Open-wick coherence: corr((o−mid)/ATR, wick_share).",
    "Open-wick coherence: corr((o−close)/ATR, (upper−lower)/rng).",
)
s = s.replace(
    "≠ WOC; ≠ OLC; ≠ CHC; ≠ OWP.",
    "≠ WOC (wick×(o−mid)); ≠ OLC; ≠ CHC; ≠ OWP.",
)
s = s.replace(
    "OWC_FLOOR = 0.08  # mean |corr((o−mid)/ATR, wick_share)| floor",
    "OWC_FLOOR = 0.08  # mean |corr((o−close)/ATR, wick_asym)| floor",
)
p.write_text(s, encoding="utf-8")

# also fix gen script for future
g = ROOT / "lib/a6research/scripts/_gen_owc_from_tcs.py"
gs = g.read_text(encoding="utf-8")
gs = gs.replace(
    "Open-wick coherence: corr((o−mid)/ATR, wick_share).",
    "Open-wick coherence: corr((o−close)/ATR, (upper−lower)/rng).",
)
g.write_text(gs, encoding="utf-8")

from a6research.open_wick_coherence_htf_strats_v1 import (
    assert_open_wick_coherence_htf_geometry,
)

assert_open_wick_coherence_htf_geometry()
print("geometry ok non-iso")
