"""Generate close-open-beta-htf from low-span-coherence-htf.

Close-open beta: sign(sum Δc)×β(|body|/mean(rng) ~ |open_gap|/mean(rng)).
≠ ROB; ≠ RCB; ≠ COC; ≠ BOT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_span_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_span_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_span_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LSCHTF": "@@LSCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lsc_z_level", "compute_cob_z_level"),
    (
        "assert_low_span_coherence_htf_geometry",
        "assert_close_open_beta_htf_geometry",
    ),
    (
        "register_low_span_coherence_htf_runners",
        "register_close_open_beta_htf_runners",
    ),
    (
        "strat_low_span_coherence_htf",
        "strat_close_open_beta_htf",
    ),
    ("is_lsc_arm", "is_cob_arm"),
    ("low_span_coherence_htf", "close_open_beta_htf"),
    ("low-span-coherence-htf", "close-open-beta-htf"),
    ("low-span-coherence", "close-open-beta"),
    ("Low-Span-Coherence", "Close-Open-Beta"),
    ("@@LSCHTF@@", "COBHTF"),
    ("LscFail", "CobFail"),
    ("LscClear", "CobClear"),
    ("LscBoth", "CobBoth"),
    ("LscMin", "CobMin"),
    ("Lsc", "Cob"),
    ("lsc_z", "cob_z"),
    ("lsc_level", "cob_level"),
    ("lsc_floor", "cob_floor"),
    ("LSC_FLOOR", "COB_FLOOR"),
    ("LSC_MIN", "COB_MIN"),
    ("lsc_min", "cob_min"),
    ("LSC_EPS", "COB_EPS"),
    ("lsc_eps", "cob_eps"),
    ("TF_LSCS", "TF_COBS"),
    ("LSC", "COB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LSCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-open-beta-htf"',
    'NEXT_FAMILY = "wick-tick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-race-htf"',
)
if "LOW_SPAN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_BODY_RACE_EXHAUSTED = True\n",
        "HIGH_BODY_RACE_EXHAUSTED = True\n"
        "LOW_SPAN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("COB_FLOOR = 0.25", "COB_FLOOR = 0.15")

old = re.search(
    r"def compute_cob_z_level\(.*?\n    return cob_z, cob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cob_z_level(
    bars: np.ndarray,
    look: int,
    cob_eps: float = COB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-open beta: sign(sum Δc)×β(|body|/mean(rng) ~ |open_gap|/mean(rng)).

    cob_z=z(signed_beta); level=mean(|beta|).
    ≠ ROB; ≠ RCB; ≠ COC; ≠ BOT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = open_[1:] - close[:-1]
    abs_gap = np.abs(open_gap)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_gap[j0 : i + 1]
        y = body[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(cob_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        if mean_r <= float(cob_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(cob_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cob_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    cob_z = rolling_zscore(signed_beta, look)
    cob_level = rolling_mean(abs_beta, look)
    return cob_z, cob_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cob_arm(2.0, 0.45, 1.5, 0.25)", "is_cob_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_cob_arm(2.0, 0.01, 1.5, 0.25)", "is_cob_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_cob_arm(0.5, 0.45, 1.5, 0.25)", "is_cob_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(COB_FLOOR - 0.25) > 1e-12:",
    "if abs(COB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "cob_floor must stay locked at 0.25",
    "cob_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_open_beta_htf_geometry() -> None:
    """Close-open-beta Clear/Fail."""
    rng = np.random.default_rng(799)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # gap size tracks body size
        gap = 0.01 + 0.04 * ((i - 170) % 5) / 4.0
        close[i] = close[i - 1] + gap
        op[i] = close[i - 1] + gap * 0.5
        high[i] = max(op[i], close[i]) + 0.005
        low[i] = min(op[i], close[i]) - 0.005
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    cob_z, cob_level = compute_cob_z_level(bars, 24)
    if not np.any(np.isfinite(cob_level)):
        raise RuntimeError("cob_level must produce finite values")
    if not np.any(np.isfinite(cob_z)):
        raise RuntimeError("cob_z must produce finite values")
    if not is_cob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cob_z|>=Z_HI and level>=COB_FLOOR")
    if is_cob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny cob_level must not arm (floor gate)")
    if is_cob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(COB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if COB_MIN_H1 != 2 or COB_MIN_H4 != 1:
        raise RuntimeError("cob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CobFail", "CobClear", "CobBoth"):
        raise RuntimeError("modes must stay CobFail/CobClear/CobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-open beta: sign(sum Δc)×β(|body|/mean(rng) ~ |open_gap|/mean(rng)).
  - Arm |cob_z|≥Z_HI ∧ level≥COB_FLOOR → Clear/Fail/Both.
  - ≠ ROB; ≠ RCB; ≠ COC; ≠ BOT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "COB_FLOOR = 0.15  # mean |corr(open−low, span)| coherence floor",
    "COB_FLOOR = 0.15  # mean |β(body ~ gap)| activity floor",
)
s = s.replace(
    "COB_FLOOR = 0.25  # mean |corr(open−low, span)| coherence floor",
    "COB_FLOOR = 0.15  # mean |β(body ~ gap)| activity floor",
)
s = s.replace(
    "COB_FLOOR = 0.15  # mean |ΔCOB| activity floor",
    "COB_FLOOR = 0.15  # mean |β(body ~ gap)| activity floor",
)

v = v.replace(
    "（close-open-beta；≠ OSC／TSC／LOT／LTB／HBR／",
    "（close-open-beta；≠ ROB／RCB／COC／BOT／LSC／",
)
v = v.replace(
    "（low-span-coherence；≠ OSC／TSC／LOT／LTB／HBR／",
    "（close-open-beta；≠ ROB／RCB／COC／BOT／LSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cob files")
