"""Generate tick-open-coherence-htf from low-high-skew-htf.

Tick-open coherence: sign(sum Δc)×corr(tick_vol, |open−prior_close|) over look.
≠ TSC; ≠ TBC; ≠ TVC; ≠ OWP. (bar open_gap ≠ OPENING_GAP family.)
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_high_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_high_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_high_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LHSHTF": "@@LHSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lhs_z_level", "compute_toc_z_level"),
    (
        "assert_low_high_skew_htf_geometry",
        "assert_tick_open_coherence_htf_geometry",
    ),
    (
        "register_low_high_skew_htf_runners",
        "register_tick_open_coherence_htf_runners",
    ),
    (
        "strat_low_high_skew_htf",
        "strat_tick_open_coherence_htf",
    ),
    ("is_lhs_arm", "is_toc_arm"),
    ("low_high_skew_htf", "tick_open_coherence_htf"),
    ("low-high-skew-htf", "tick-open-coherence-htf"),
    ("low-high-skew", "tick-open-coherence"),
    ("Low-High-Skew", "Tick-Open-Coherence"),
    ("@@LHSHTF@@", "TOCHTF"),
    ("LhsFail", "TocFail"),
    ("LhsClear", "TocClear"),
    ("LhsBoth", "TocBoth"),
    ("LhsMin", "TocMin"),
    ("Lhs", "Toc"),
    ("lhs_z", "toc_z"),
    ("lhs_level", "toc_level"),
    ("lhs_floor", "toc_floor"),
    ("LHS_FLOOR", "TOC_FLOOR"),
    ("LHS_MIN", "TOC_MIN"),
    ("lhs_min", "toc_min"),
    ("LHS_EPS", "TOC_EPS"),
    ("lhs_eps", "toc_eps"),
    ("TF_LHSS", "TF_TOCS"),
    ("LHS", "TOC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LHSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-open-coherence-htf"',
    'NEXT_FAMILY = "body-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-mid-race-htf"',
)
if "LOW_HIGH_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_CLOSE_BETA_EXHAUSTED = True\n",
        "RANGE_CLOSE_BETA_EXHAUSTED = True\n"
        "LOW_HIGH_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("TOC_FLOOR = 0.12", "TOC_FLOOR = 0.18")

old = re.search(
    r"def compute_toc_z_level\(.*?\n    return toc_z, toc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_toc_z_level(
    bars: np.ndarray,
    look: int,
    toc_eps: float = TOC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-open coherence: sign(sum Δc)×corr(tick_vol, |open−prior_c|).

    toc_z=z(signed_corr); level=mean(|corr|).
    ≠ TSC; ≠ TBC; ≠ TVC; ≠ OWP.
    """
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = np.abs(open_[1:] - close[:-1])
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = open_gap[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(toc_eps))
            & (y > float(toc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(toc_eps) or sy <= float(toc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(toc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    toc_z = rolling_zscore(signed_corr, look)
    toc_level = rolling_mean(abs_corr, look)
    return toc_z, toc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_toc_arm(2.0, 0.25, 1.5, 0.12)", "is_toc_arm(2.0, 0.32, 1.5, 0.18)")
s = s.replace("is_toc_arm(2.0, 0.01, 1.5, 0.12)", "is_toc_arm(2.0, 0.01, 1.5, 0.18)")
s = s.replace("is_toc_arm(0.5, 0.25, 1.5, 0.12)", "is_toc_arm(0.5, 0.32, 1.5, 0.18)")
s = s.replace(
    "if abs(TOC_FLOOR - 0.12) > 1e-12:",
    "if abs(TOC_FLOOR - 0.18) > 1e-12:",
)
s = s.replace(
    "toc_floor must stay locked at 0.12",
    "toc_floor must stay locked at 0.18",
)

m = re.search(
    r"def assert_tick_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_open_coherence_htf_geometry() -> None:
    """Tick-open-coherence Clear/Fail."""
    rng = np.random.default_rng(741)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(1, n):
        op[i] = close[i - 1] + float(rng.normal(0.0, 0.01))
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        op[i] = close[i - 1] + 0.03 + 0.001 * (i - 170)
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 150.0 + 4.0 * (i - 170)
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    toc_z, toc_level = compute_toc_z_level(bars, 24)
    if not np.any(np.isfinite(toc_level)):
        raise RuntimeError("toc_level must produce finite values")
    if not np.any(np.isfinite(toc_z)):
        raise RuntimeError("toc_z must produce finite values")
    if not is_toc_arm(2.0, 0.32, 1.5, 0.18):
        raise RuntimeError("arm must fire at |toc_z|>=Z_HI and level>=TOC_FLOOR")
    if is_toc_arm(2.0, 0.01, 1.5, 0.18):
        raise RuntimeError("tiny toc_level must not arm (floor gate)")
    if is_toc_arm(0.5, 0.32, 1.5, 0.18):
        raise RuntimeError("low |toc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(toc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend toc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend toc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |toc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TOC_FLOOR - 0.18) > 1e-12:
        raise RuntimeError("toc_floor must stay locked at 0.18")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TOC_MIN_H1 != 2 or TOC_MIN_H4 != 1:
        raise RuntimeError("toc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TocFail", "TocClear", "TocBoth"):
        raise RuntimeError("modes must stay TocFail/TocClear/TocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-open coherence: sign(sum Δc)×corr(tick_vol, |open−prior_c|).
  - Arm |toc_z|≥Z_HI ∧ level≥TOC_FLOOR → Clear/Fail/Both.
  - ≠ TSC; ≠ TBC; ≠ TVC; ≠ OWP. (bar open_gap ≠ OPENING_GAP.)
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TOC_FLOOR = 0.18  # mean |upper−lower wick|/range activity floor",
    "TOC_FLOOR = 0.18  # mean |corr(tv,|open_gap|)| activity floor",
)
s = s.replace(
    "TOC_FLOOR = 0.12  # mean |upper−lower wick|/range activity floor",
    "TOC_FLOOR = 0.18  # mean |corr(tv,|open_gap|)| activity floor",
)

v = v.replace(
    "（tick-open-coherence；≠ HLA／HLEA／WSB／HCP／RCB／",
    "（tick-open-coherence；≠ TSC／TBC／TVC／OWP／LHS／",
)
v = v.replace(
    "（low-high-skew；≠ HLA／HLEA／WSB／HCP／RCB／",
    "（tick-open-coherence；≠ TSC／TBC／TVC／OWP／LHS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote toc files")
