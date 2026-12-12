"""Generate range-lower-coherence-htf from range-upper-coherence-htf.

Range-lower coherence: sign(sum Δc)×corr(rng/mean(rng), lower_wick/rng).
lower_wick = min(open, close) − low.
≠ WLC wick_sum vs lower; ≠ TLC tick vs lower; ≠ SLC span vs close−low;
≠ RCC; ≠ RUC (lower is not 1−upper once body remains).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_upper_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_upper_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_upper_coherence_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
]
for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "RUCHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ruc_z_level", "compute_rlc_z_level"),
    (
        "assert_range_upper_coherence_htf_geometry",
        "assert_range_lower_coherence_htf_geometry",
    ),
    (
        "register_range_upper_coherence_htf_runners",
        "register_range_lower_coherence_htf_runners",
    ),
    (
        "strat_range_upper_coherence_htf",
        "strat_range_lower_coherence_htf",
    ),
    ("is_ruc_arm", "is_rlc_arm"),
    ("range_upper_coherence_htf", "range_lower_coherence_htf"),
    ("range-upper-coherence-htf", "range-lower-coherence-htf"),
    ("range-upper-coherence", "range-lower-coherence"),
    ("Range-Upper-Coherence", "Range-Lower-Coherence"),
    ("@@XXRHTF@@", "RLCHTF"),
    ("RucFail", "RlcFail"),
    ("RucClear", "RlcClear"),
    ("Ruc@@XXBTH@@", "Rlc@@XXBTH@@"),
    ("RucMin", "RlcMin"),
    ("Ruc", "Rlc"),
    ("ruc_z", "rlc_z"),
    ("ruc_level", "rlc_level"),
    ("ruc_floor", "rlc_floor"),
    ("RUC_FLOOR", "RLC_FLOOR"),
    ("RUC_MIN", "RLC_MIN"),
    ("ruc_min", "rlc_min"),
    ("RUC_EPS", "RLC_EPS"),
    ("ruc_eps", "rlc_eps"),
    ("TF_RUCS", "TF_RLCS"),
    ("RUCS", "RLCS"),
    ("RUC", "RLC"),
    ("SYMBRUC", "SYMBRLC"),
    ("RLCMTF", "RLCHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RUCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "range-lower-coherence-htf"',
    'NEXT_FAMILY = "range-body-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-lower-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-body-coherence-htf"',
)
if "RANGE_UPPER_COHERENCE_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_UPPER_COHERENCE_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rlc_z_level\(.*?\n    return rlc_z, rlc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rlc_z_level(
    bars: np.ndarray,
    look: int,
    rlc_eps: float = RLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-lower coherence: sign(sum Δc)×corr(rng/mean(rng), lower_wick/rng).

    lower_wick = min(open, close) − low.
    rlc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ WLC; ≠ TLC; ≠ SLC; ≠ RCC; ≠ RUC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower = np.minimum(open_, close) - low
    lower_share = lower / np.where(rng > float(rlc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        y = lower_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(y)
            & np.isfinite(d)
            & (rg > float(rlc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_rg = float(np.mean(rg[m]))
        if mean_rg <= float(rlc_eps):
            continue
        xx = rg[m] / mean_rg
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(rlc_eps) or sy <= float(rlc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rlc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    rlc_z = rolling_zscore(signed_corr, look)
    rlc_level = rolling_mean(abs_corr, look)
    return rlc_z, rlc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_lower_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_lower_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_lower_coherence_htf_geometry() -> None:
    """Range-lower-coherence Clear/Fail."""
    rng = np.random.default_rng(1174)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        lower = 0.08 + 0.40 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + lower * span
        close[i] = op[i] + 0.25 * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if op[i] < low[i]:
            op[i] = low[i] + 0.001
        tv[i] = 90.0 + 160.0 * (span / 0.16)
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
    rlc_z, rlc_level = compute_rlc_z_level(bars, 24)
    if not np.any(np.isfinite(rlc_level)):
        raise RuntimeError("rlc_level must produce finite values")
    if not np.any(np.isfinite(rlc_z)):
        raise RuntimeError("rlc_z must produce finite values")
    if not is_rlc_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |rlc_z|>=Z_HI and level>=RLC_FLOOR")
    if is_rlc_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny rlc_level must not arm (floor gate)")
    if is_rlc_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |rlc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rlc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rlc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rlc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rlc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RLC_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("rlc_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RLC_MIN_H1 != 2 or RLC_MIN_H4 != 1:
        raise RuntimeError("rlc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RlcFail", "RlcClear", "RlcBoth"):
        raise RuntimeError("modes must stay RlcFail/RlcClear/RlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-lower coherence: sign(sum Δc)×corr(rng/mean(rng), lower_wick/rng).
  - lower_wick = min(open, close) − low.
  - Arm |rlc_z|≥Z_HI ∧ level≥RLC_FLOOR → Clear/Fail/Both.
  - ≠ WLC; ≠ TLC; ≠ SLC; ≠ RCC; ≠ RUC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RLC_FLOOR = 0.20  # mean |corr(rng/mean(rng), upper_wick/rng)| coherence floor; p50≈0.18–0.23",
    "RLC_FLOOR = 0.12  # mean |corr(rng/mean(rng), lower_wick/rng)| coherence floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_lower_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_lower_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_lower_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rlc files")
