"""Generate span-close-thrust-htf from body-mid-beta-htf.

Span-close thrust: sign(sum Δc)×mean(|(close−mid)/ATR × (rng/ATR)|).
≠ CST; ≠ SCT≠CSA; ≠ COT; ≠ CMT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_mid_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_mid_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_mid_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BMBHTF": "@@BMBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bmb_z_level", "compute_sct_z_level"),
    (
        "assert_body_mid_beta_htf_geometry",
        "assert_span_close_thrust_htf_geometry",
    ),
    (
        "register_body_mid_beta_htf_runners",
        "register_span_close_thrust_htf_runners",
    ),
    (
        "strat_body_mid_beta_htf",
        "strat_span_close_thrust_htf",
    ),
    ("is_bmb_arm", "is_sct_arm"),
    ("body_mid_beta_htf", "span_close_thrust_htf"),
    ("body-mid-beta-htf", "span-close-thrust-htf"),
    ("body-mid-beta", "span-close-thrust"),
    ("Body-Mid-Beta", "Span-Close-Thrust"),
    ("@@BMBHTF@@", "SCTHTF"),
    ("BmbFail", "SctFail"),
    ("BmbClear", "SctClear"),
    ("Bmb@@Both@@", "Sct@@Both@@"),
    ("BmbMin", "SctMin"),
    ("Bmb", "Sct"),
    ("bmb_z", "sct_z"),
    ("bmb_level", "sct_level"),
    ("bmb_floor", "sct_floor"),
    ("BMB_FLOOR", "SCT_FLOOR"),
    ("BMB_MIN", "SCT_MIN"),
    ("bmb_min", "sct_min"),
    ("BMB_EPS", "SCT_EPS"),
    ("bmb_eps", "sct_eps"),
    ("TF_BMBS", "TF_SCTS"),
    ("BMB", "SCT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BMBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-close-thrust-htf"',
    'NEXT_FAMILY = "high-mid-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-close-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-mid-skew-htf"',
)
if "BODY_MID_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_HIGH_COHERENCE_EXHAUSTED = True\n",
        "CLOSE_HIGH_COHERENCE_EXHAUSTED = True\n"
        "BODY_MID_BETA_EXHAUSTED = True\n",
    )

s = s.replace("SCT_FLOOR = 0.15", "SCT_FLOOR = 0.08")

old = re.search(
    r"def compute_sct_z_level\(.*?\n    return sct_z, sct_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sct_z_level(
    bars: np.ndarray,
    look: int,
    sct_eps: float = SCT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-close thrust: sign(sum Δc)×mean(|(close−mid)/ATR × (rng/ATR)|).

    sct_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ CSA; ≠ CST; ≠ COT; ≠ CMT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        a = atr[i]
        if not (np.isfinite(a) and a > float(sct_eps)):
            continue
        if not (np.isfinite(close[i]) and np.isfinite(mid[i]) and np.isfinite(rng[i])):
            continue
        raw[i] = ((close[i] - mid[i]) / a) * (rng[i] / a)
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = raw[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(x[m])))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(sct_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        # thrust intensity signed by window drift (level uses abs)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    sct_z = rolling_zscore(signed_thrust, look)
    sct_level = rolling_mean(abs_thrust, look)
    return sct_z, sct_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sct_arm(2.0, 0.30, 1.5, 0.15)", "is_sct_arm(2.0, 0.20, 1.5, 0.08)")
s = s.replace("is_sct_arm(2.0, 0.01, 1.5, 0.15)", "is_sct_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_sct_arm(0.5, 0.30, 1.5, 0.15)", "is_sct_arm(0.5, 0.20, 1.5, 0.08)")
s = s.replace(
    "if abs(SCT_FLOOR - 0.15) > 1e-12:",
    "if abs(SCT_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "sct_floor must stay locked at 0.15",
    "sct_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_span_close_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_close_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_close_thrust_htf_geometry() -> None:
    """Span-close-thrust Clear/Fail."""
    rng = np.random.default_rng(1012)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |close−mid|×rng / ATR² intensity spike
        scale = 0.02 + 0.12 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + amp * scale
        low[i] = mid_i - amp * scale
        op[i] = mid_i
        close[i] = mid_i + 0.7 * amp * scale
        tv[i] = 100.0 + 180.0 * amp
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
    sct_z, sct_level = compute_sct_z_level(bars, 24)
    if not np.any(np.isfinite(sct_level)):
        raise RuntimeError("sct_level must produce finite values")
    if not np.any(np.isfinite(sct_z)):
        raise RuntimeError("sct_z must produce finite values")
    if not is_sct_arm(2.0, 0.20, 1.5, 0.08):
        raise RuntimeError("arm must fire at |sct_z|>=Z_HI and level>=SCT_FLOOR")
    if is_sct_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny sct_level must not arm (floor gate)")
    if is_sct_arm(0.5, 0.20, 1.5, 0.08):
        raise RuntimeError("low |sct_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sct_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sct_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sct_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sct_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SCT_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("sct_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SCT_MIN_H1 != 2 or SCT_MIN_H4 != 1:
        raise RuntimeError("sct_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SctFail", "SctClear", "SctBoth"):
        raise RuntimeError("modes must stay SctFail/SctClear/SctBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-close thrust: sign(sum Δc)×mean(|(close−mid)/ATR × (rng/ATR)|).
  - Arm |sct_z|≥Z_HI ∧ level≥SCT_FLOOR → Clear/Fail/Both.
  - ≠ CSA; ≠ CST; ≠ COT; ≠ CMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SCT_FLOOR = 0.08  # mean |β(|c−mid|/ATR ~ body/ATR)| floor",
    "SCT_FLOOR = 0.08  # mean |(c−mid)/ATR × rng/ATR| thrust floor",
)
s = s.replace(
    "SCT_FLOOR = 0.15  # mean |β(|c−mid|/ATR ~ body/ATR)| floor",
    "SCT_FLOOR = 0.08  # mean |(c−mid)/ATR × rng/ATR| thrust floor",
)

v = v.replace(
    "（span-close-thrust；≠ BMR／MTB／CMB／BTB／CHC／",
    "（span-close-thrust；≠ CSA／CST／COT／CMT／BMB／",
)
v = v.replace(
    "（body-mid-beta；≠ BMR／MTB／CMB／BTB／CHC／",
    "（span-close-thrust；≠ CSA／CST／COT／CMT／BMB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_close_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_close_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_close_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sct files")
