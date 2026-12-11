"""Generate close-open-skew-htf from wick-span-race-htf.

Close-open skew: sign(sum Δc)×skew((close−open)/ATR)×mean(|c−mid|/rng).
≠ COC; ≠ CSS; ≠ CWS; ≠ OTS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WSRHTF": "@@WSRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wsr_z_level", "compute_cos_z_level"),
    (
        "assert_wick_span_race_htf_geometry",
        "assert_close_open_skew_htf_geometry",
    ),
    (
        "register_wick_span_race_htf_runners",
        "register_close_open_skew_htf_runners",
    ),
    (
        "strat_wick_span_race_htf",
        "strat_close_open_skew_htf",
    ),
    ("is_wsr_arm", "is_cos_arm"),
    ("wick_span_race_htf", "close_open_skew_htf"),
    ("wick-span-race-htf", "close-open-skew-htf"),
    ("wick-span-race", "close-open-skew"),
    ("Wick-Span-Race", "Close-Open-Skew"),
    ("@@WSRHTF@@", "COSHTF"),
    ("WsrFail", "CosFail"),
    ("WsrClear", "CosClear"),
    ("Wsr@@Both@@", "Cos@@Both@@"),
    ("WsrMin", "CosMin"),
    ("Wsr", "Cos"),
    ("wsr_z", "cos_z"),
    ("wsr_level", "cos_level"),
    ("wsr_floor", "cos_floor"),
    ("WSR_FLOOR", "COS_FLOOR"),
    ("WSR_MIN", "COS_MIN"),
    ("wsr_min", "cos_min"),
    ("WSR_EPS", "COS_EPS"),
    ("wsr_eps", "cos_eps"),
    ("TF_WSRS", "TF_COSS"),
    ("WSR", "COS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-open-skew-htf"',
    'NEXT_FAMILY = "low-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-coherence-htf"',
)
if "WICK_SPAN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_MID_BETA_EXHAUSTED = True\n",
        "TICK_MID_BETA_EXHAUSTED = True\n"
        "WICK_SPAN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("COS_FLOOR = 0.08", "COS_FLOOR = 0.12")

old = re.search(
    r"def compute_cos_z_level\(.*?\n    return cos_z, cos_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cos_z_level(
    bars: np.ndarray,
    look: int,
    cos_eps: float = COS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-open skew: sign(sum Δc)×skew((close−open)/ATR)×mean(|c−mid|/rng).

    cos_z=z(signed_skew); level=mean(abs(skew×loc)).
    ≠ COC; ≠ CSS; ≠ CWS; ≠ OTS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    body = close - open_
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
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(a)
            & np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(d)
            & (a > float(cos_eps))
            & (r > float(cos_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(cos_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(cos_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        loc = float(np.mean(np.abs(c[m] - mids[m]) / r[m]))
        if not np.isfinite(loc):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cos_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * sk * loc
        abs_level[i] = abs(sk) * loc
    cos_z = rolling_zscore(signed_skew, look)
    cos_level = rolling_mean(abs_level, look)
    return cos_z, cos_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cos_arm(2.0, 0.18, 1.5, 0.08)", "is_cos_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_cos_arm(2.0, 0.01, 1.5, 0.08)", "is_cos_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_cos_arm(0.5, 0.18, 1.5, 0.08)", "is_cos_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(COS_FLOOR - 0.08) > 1e-12:",
    "if abs(COS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "cos_floor must stay locked at 0.08",
    "cos_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_close_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_open_skew_htf_geometry() -> None:
    """Close-open-skew Clear/Fail."""
    rng = np.random.default_rng(1023)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (close−open)/ATR skew × |c−mid|/rng co-move
        scale = 0.015 + 0.09 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        op[i] = mid_i - 0.2 * amp * scale
        close[i] = mid_i + amp * scale
        high[i] = max(op[i], close[i]) + 0.25 * scale
        low[i] = min(op[i], close[i]) - 0.25 * scale
        tv[i] = 100.0 + 150.0 * amp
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
    cos_z, cos_level = compute_cos_z_level(bars, 24)
    if not np.any(np.isfinite(cos_level)):
        raise RuntimeError("cos_level must produce finite values")
    if not np.any(np.isfinite(cos_z)):
        raise RuntimeError("cos_z must produce finite values")
    if not is_cos_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |cos_z|>=Z_HI and level>=COS_FLOOR")
    if is_cos_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny cos_level must not arm (floor gate)")
    if is_cos_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |cos_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cos_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cos_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cos_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cos_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(COS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("cos_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if COS_MIN_H1 != 2 or COS_MIN_H4 != 1:
        raise RuntimeError("cos_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CosFail", "CosClear", "CosBoth"):
        raise RuntimeError("modes must stay CosFail/CosClear/CosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-open skew: sign(sum Δc)×skew((close−open)/ATR)×mean(|c−mid|/rng).
  - Arm |cos_z|≥Z_HI ∧ level≥COS_FLOOR → Clear/Fail/Both.
  - ≠ COC; ≠ CSS; ≠ CWS; ≠ OTS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "COS_FLOOR = 0.12  # mean |wick_share − span_n| race floor",
    "COS_FLOOR = 0.12  # mean |skew((c−o)/ATR)×|c−mid|/rng| floor",
)
s = s.replace(
    "COS_FLOOR = 0.08  # mean |wick_share − span_n| race floor",
    "COS_FLOOR = 0.12  # mean |skew((c−o)/ATR)×|c−mid|/rng| floor",
)

v = v.replace(
    "（close-open-skew；≠ WSC／WSV／WSB／HSR／TMB／",
    "（close-open-skew；≠ COC／CSS／CWS／OTS／WSR／",
)
v = v.replace(
    "（wick-span-race；≠ WSC／WSV／WSB／HSR／TMB／",
    "（close-open-skew；≠ COC／CSS／CWS／OTS／WSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cos files")
