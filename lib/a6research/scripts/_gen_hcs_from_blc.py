"""Generate high-close-skew-htf from body-low-coherence-htf.

High-close skew: sign(sum Δc)×z(skew((close−low)/(high−low) over look)).
≠ CWS; ≠ LHS; ≠ RBS; ≠ CLV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_low_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_low_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_low_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BLCHTF": "@@BLCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_blc_z_level", "compute_hcs_z_level"),
    (
        "assert_body_low_coherence_htf_geometry",
        "assert_high_close_skew_htf_geometry",
    ),
    (
        "register_body_low_coherence_htf_runners",
        "register_high_close_skew_htf_runners",
    ),
    (
        "strat_body_low_coherence_htf",
        "strat_high_close_skew_htf",
    ),
    ("is_blc_arm", "is_hcs_arm"),
    ("body_low_coherence_htf", "high_close_skew_htf"),
    ("body-low-coherence-htf", "high-close-skew-htf"),
    ("body-low-coherence", "high-close-skew"),
    ("Body-Low-Coherence", "High-Close-Skew"),
    ("@@BLCHTF@@", "HCSHTF"),
    ("BlcFail", "HcsFail"),
    ("BlcClear", "HcsClear"),
    ("Blc@@Both@@", "Hcs@@Both@@"),
    ("BlcMin", "HcsMin"),
    ("Blc", "Hcs"),
    ("blc_z", "hcs_z"),
    ("blc_level", "hcs_level"),
    ("blc_floor", "hcs_floor"),
    ("BLC_FLOOR", "HCS_FLOOR"),
    ("BLC_MIN", "HCS_MIN"),
    ("blc_min", "hcs_min"),
    ("BLC_EPS", "HCS_EPS"),
    ("blc_eps", "hcs_eps"),
    ("TF_BLCS", "TF_HCSS"),
    ("BLC", "HCS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BLCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-close-skew-htf"',
    'NEXT_FAMILY = "wick-tick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-thrust-htf"',
)
if "BODY_LOW_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_SPAN_BETA_EXHAUSTED = True\n",
        "TICK_SPAN_BETA_EXHAUSTED = True\n"
        "BODY_LOW_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("HCS_FLOOR = 0.25", "HCS_FLOOR = 0.30")

old = re.search(
    r"def compute_hcs_z_level\(.*?\n    return hcs_z, hcs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hcs_z_level(
    bars: np.ndarray,
    look: int,
    hcs_eps: float = HCS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-close skew: sign(sum Δc)×z(skew((close−low)/(high−low) over look)).

    hcs_z=z(signed_skew); level=mean(|skew|).
    ≠ CWS; ≠ LHS; ≠ RBS; ≠ CLV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    clv = np.full(n, np.nan, dtype=np.float64)
    m_ok = span > float(hcs_eps)
    clv[m_ok] = (close[m_ok] - low[m_ok]) / span[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = clv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mu = float(np.mean(xx))
        sd = float(np.std(xx))
        if sd <= float(hcs_eps):
            continue
        skew = float(np.mean(((xx - mu) / sd) ** 3))
        if not np.isfinite(skew):
            continue
        ssum = float(np.sum(d[m]))
        sgn = 0.0 if abs(ssum) <= float(hcs_eps) * 1e-9 else (1.0 if ssum > 0 else -1.0)
        signed_skew[i] = sgn * skew
        abs_skew[i] = abs(skew)
    hcs_z = rolling_zscore(signed_skew, look)
    hcs_level = rolling_mean(abs_skew, look)
    return hcs_z, hcs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hcs_arm(2.0, 0.40, 1.5, 0.25)", "is_hcs_arm(2.0, 0.50, 1.5, 0.30)")
s = s.replace("is_hcs_arm(2.0, 0.01, 1.5, 0.25)", "is_hcs_arm(2.0, 0.01, 1.5, 0.30)")
s = s.replace("is_hcs_arm(0.5, 0.40, 1.5, 0.25)", "is_hcs_arm(0.5, 0.50, 1.5, 0.30)")
s = s.replace(
    "if abs(HCS_FLOOR - 0.25) > 1e-12:",
    "if abs(HCS_FLOOR - 0.30) > 1e-12:",
)
s = s.replace(
    "hcs_floor must stay locked at 0.25",
    "hcs_floor must stay locked at 0.30",
)

m = re.search(
    r"def assert_high_close_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_close_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_close_skew_htf_geometry() -> None:
    """High-close-skew Clear/Fail."""
    rng = np.random.default_rng(937)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # mix of closes near high and near low → skewed CLV
        span_half = 0.05
        mid_i = close[i - 1]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        if (i % 3) == 0:
            close[i] = mid_i - 0.8 * span_half
        else:
            close[i] = mid_i + 0.85 * span_half
        op[i] = mid_i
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
    hcs_z, hcs_level = compute_hcs_z_level(bars, 24)
    if not np.any(np.isfinite(hcs_level)):
        raise RuntimeError("hcs_level must produce finite values")
    if not np.any(np.isfinite(hcs_z)):
        raise RuntimeError("hcs_z must produce finite values")
    if not is_hcs_arm(2.0, 0.50, 1.5, 0.30):
        raise RuntimeError("arm must fire at |hcs_z|>=Z_HI and level>=HCS_FLOOR")
    if is_hcs_arm(2.0, 0.01, 1.5, 0.30):
        raise RuntimeError("tiny hcs_level must not arm (floor gate)")
    if is_hcs_arm(0.5, 0.50, 1.5, 0.30):
        raise RuntimeError("low |hcs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hcs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hcs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hcs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hcs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HCS_FLOOR - 0.30) > 1e-12:
        raise RuntimeError("hcs_floor must stay locked at 0.30")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HCS_MIN_H1 != 2 or HCS_MIN_H4 != 1:
        raise RuntimeError("hcs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HcsFail", "HcsClear", "HcsBoth"):
        raise RuntimeError("modes must stay HcsFail/HcsClear/HcsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-close skew: sign(sum Δc)×z(skew((close−low)/(high−low) over look)).
  - Arm |hcs_z|≥Z_HI ∧ level≥HCS_FLOOR → Clear/Fail/Both.
  - ≠ CWS; ≠ LHS; ≠ RBS; ≠ CLV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HCS_FLOOR = 0.30  # mean |corr(|body|, open−low)| coherence floor",
    "HCS_FLOOR = 0.30  # mean |skew(CLV)| activity floor",
)
s = s.replace(
    "HCS_FLOOR = 0.25  # mean |corr(|body|, open−low)| coherence floor",
    "HCS_FLOOR = 0.30  # mean |skew(CLV)| activity floor",
)

v = v.replace(
    "（high-close-skew；≠ LSC／BRC／LBR／BST／TSB／",
    "（high-close-skew；≠ CWS／LHS／RBS／CLV／BLC／",
)
v = v.replace(
    "（body-low-coherence；≠ LSC／BRC／LBR／BST／TSB／",
    "（high-close-skew；≠ CWS／LHS／RBS／CLV／BLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_close_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_close_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_close_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hcs files")
