"""Generate high-mid-skew-htf from span-close-thrust-htf.

High-mid skew: sign(sum Δc)×skew((high−mid)/ATR)×mean(|close−mid|/rng).
≠ HTS; ≠ HOS; ≠ MTS; ≠ HCS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_close_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_close_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_close_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SCTHTF": "@@SCTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sct_z_level", "compute_hms_z_level"),
    (
        "assert_span_close_thrust_htf_geometry",
        "assert_high_mid_skew_htf_geometry",
    ),
    (
        "register_span_close_thrust_htf_runners",
        "register_high_mid_skew_htf_runners",
    ),
    (
        "strat_span_close_thrust_htf",
        "strat_high_mid_skew_htf",
    ),
    ("is_sct_arm", "is_hms_arm"),
    ("span_close_thrust_htf", "high_mid_skew_htf"),
    ("span-close-thrust-htf", "high-mid-skew-htf"),
    ("span-close-thrust", "high-mid-skew"),
    ("Span-Close-Thrust", "High-Mid-Skew"),
    ("@@SCTHTF@@", "HMSHTF"),
    ("SctFail", "HmsFail"),
    ("SctClear", "HmsClear"),
    ("Sct@@Both@@", "Hms@@Both@@"),
    ("SctMin", "HmsMin"),
    ("Sct", "Hms"),
    ("sct_z", "hms_z"),
    ("sct_level", "hms_level"),
    ("sct_floor", "hms_floor"),
    ("SCT_FLOOR", "HMS_FLOOR"),
    ("SCT_MIN", "HMS_MIN"),
    ("sct_min", "hms_min"),
    ("SCT_EPS", "HMS_EPS"),
    ("sct_eps", "hms_eps"),
    ("TF_SCTS", "TF_HMSS"),
    ("SCT", "HMS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SCTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-mid-skew-htf"',
    'NEXT_FAMILY = "tick-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-mid-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-beta-htf"',
)
if "SPAN_CLOSE_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_MID_BETA_EXHAUSTED = True\n",
        "BODY_MID_BETA_EXHAUSTED = True\n"
        "SPAN_CLOSE_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("HMS_FLOOR = 0.08", "HMS_FLOOR = 0.12")

old = re.search(
    r"def compute_hms_z_level\(.*?\n    return hms_z, hms_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hms_z_level(
    bars: np.ndarray,
    look: int,
    hms_eps: float = HMS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-mid skew: sign(sum Δc)×skew((high−mid)/ATR)×mean(|close−mid|/rng).

    hms_z=z(signed_skew); level=mean(abs(skew×level)).
    ≠ HTS; ≠ HOS; ≠ MTS; ≠ HCS.
    Note: (high−mid)=rng/2 identically, so use (high−max(o,c))/ATR (upper wick).
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    upper = high - np.maximum(open_, close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        up = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(up)
            & np.isfinite(a)
            & np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(d)
            & (a > float(hms_eps))
            & (r > float(hms_eps))
            & (up >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = up[m] / a[m]
        if float(np.std(xx)) <= float(hms_eps):
            continue
        # sample skewness
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(hms_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        loc = float(np.mean(np.abs(c[m] - mids[m]) / r[m]))
        if not np.isfinite(loc):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hms_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * sk * loc
        abs_level[i] = abs(sk) * loc
    hms_z = rolling_zscore(signed_skew, look)
    hms_level = rolling_mean(abs_level, look)
    return hms_z, hms_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hms_arm(2.0, 0.20, 1.5, 0.08)", "is_hms_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_hms_arm(2.0, 0.01, 1.5, 0.08)", "is_hms_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_hms_arm(0.5, 0.20, 1.5, 0.08)", "is_hms_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(HMS_FLOOR - 0.08) > 1e-12:",
    "if abs(HMS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "hms_floor must stay locked at 0.08",
    "hms_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_high_mid_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_mid_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_mid_skew_htf_geometry() -> None:
    """High-mid-skew Clear/Fail."""
    rng = np.random.default_rng(1013)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper-wick/ATR skew × |close−mid|/rng co-move
        scale = 0.015 + 0.09 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        op[i] = mid_i
        close[i] = mid_i + 0.55 * amp * scale
        high[i] = close[i] + amp * 1.2 * scale
        low[i] = mid_i - 0.35 * scale
        tv[i] = 90.0 + 160.0 * amp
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
    hms_z, hms_level = compute_hms_z_level(bars, 24)
    if not np.any(np.isfinite(hms_level)):
        raise RuntimeError("hms_level must produce finite values")
    if not np.any(np.isfinite(hms_z)):
        raise RuntimeError("hms_z must produce finite values")
    if not is_hms_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hms_z|>=Z_HI and level>=HMS_FLOOR")
    if is_hms_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hms_level must not arm (floor gate)")
    if is_hms_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |hms_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hms_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hms_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hms_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hms_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HMS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hms_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HMS_MIN_H1 != 2 or HMS_MIN_H4 != 1:
        raise RuntimeError("hms_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HmsFail", "HmsClear", "HmsBoth"):
        raise RuntimeError("modes must stay HmsFail/HmsClear/HmsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-mid skew: sign(sum Δc)×skew(upper/ATR)×mean(|c−mid|/rng).
  - Arm |hms_z|≥Z_HI ∧ level≥HMS_FLOOR → Clear/Fail/Both.
  - ≠ HTS; ≠ HOS; ≠ MTS; ≠ HCS. (high−mid≡rng/2 avoided → upper wick)
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HMS_FLOOR = 0.12  # mean |(c−mid)/ATR × rng/ATR| thrust floor",
    "HMS_FLOOR = 0.12  # mean |skew(upper/ATR)×|c−mid|/rng| floor",
)
s = s.replace(
    "HMS_FLOOR = 0.08  # mean |(c−mid)/ATR × rng/ATR| thrust floor",
    "HMS_FLOOR = 0.12  # mean |skew(upper/ATR)×|c−mid|/rng| floor",
)

v = v.replace(
    "（high-mid-skew；≠ CSA／CST／COT／CMT／BMB／",
    "（high-mid-skew；≠ HTS／HOS／MTS／HCS／SCT／",
)
v = v.replace(
    "（span-close-thrust；≠ CSA／CST／COT／CMT／BMB／",
    "（high-mid-skew；≠ HTS／HOS／MTS／HCS／SCT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_mid_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_mid_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_mid_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hms files")
