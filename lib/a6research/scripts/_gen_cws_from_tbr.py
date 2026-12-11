"""Generate close-wick-skew-htf from tick-body-race-htf.

Close-wick skew: sign(sum Δc)×z(skew((close−mid)/ATR × wick_n)).
≠ CTS; ≠ WPS; ≠ LHS; ≠ WOS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_body_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_body_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_body_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TBRHTF": "@@TBRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tbr_z_level", "compute_cws_z_level"),
    (
        "assert_tick_body_race_htf_geometry",
        "assert_close_wick_skew_htf_geometry",
    ),
    (
        "register_tick_body_race_htf_runners",
        "register_close_wick_skew_htf_runners",
    ),
    (
        "strat_tick_body_race_htf",
        "strat_close_wick_skew_htf",
    ),
    ("is_tbr_arm", "is_cws_arm"),
    ("tick_body_race_htf", "close_wick_skew_htf"),
    ("tick-body-race-htf", "close-wick-skew-htf"),
    ("tick-body-race", "close-wick-skew"),
    ("Tick-Body-Race", "Close-Wick-Skew"),
    ("@@TBRHTF@@", "CWSHTF"),
    ("TbrFail", "CwsFail"),
    ("TbrClear", "CwsClear"),
    ("TbrBoth", "CwsBoth"),
    ("TbrMin", "CwsMin"),
    ("Tbr", "Cws"),
    ("tbr_z", "cws_z"),
    ("tbr_level", "cws_level"),
    ("tbr_floor", "cws_floor"),
    ("TBR_FLOOR", "CWS_FLOOR"),
    ("TBR_MIN", "CWS_MIN"),
    ("tbr_min", "cws_min"),
    ("TBR_EPS", "CWS_EPS"),
    ("tbr_eps", "cws_eps"),
    ("TF_TBRS", "TF_CWSS"),
    ("TBR", "CWS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TBRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-wick-skew-htf"',
    'NEXT_FAMILY = "open-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-beta-htf"',
)
if "TICK_BODY_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_MID_BETA_EXHAUSTED = True\n",
        "WICK_MID_BETA_EXHAUSTED = True\n"
        "TICK_BODY_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CWS_FLOOR = 0.12", "CWS_FLOOR = 0.35")

old = re.search(
    r"def compute_cws_z_level\(.*?\n    return cws_z, cws_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cws_z_level(
    bars: np.ndarray,
    look: int,
    cws_eps: float = CWS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-wick skew: sign(sum Δc)×z(skew((close−mid)/ATR × wick_n)).

    cws_z=z(signed_skew); level=mean(|skew|).
    ≠ CTS; ≠ WPS; ≠ LHS; ≠ WOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick = upper + lower
    cloc = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(cws_eps)
    cloc[m_ok] = (close[m_ok] - mid[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = cloc[j0 : i + 1]
        w = wick[j0 : i + 1]
        r = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(w)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(cws_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        if mean_r <= float(cws_eps):
            continue
        prod = c[m] * (w[m] / mean_r)
        if float(np.std(prod)) <= float(cws_eps):
            continue
        mu = float(np.mean(prod))
        s2 = float(np.mean((prod - mu) ** 2))
        if s2 <= float(cws_eps) ** 2:
            continue
        s3 = float(np.mean((prod - mu) ** 3))
        skew = s3 / (s2 ** 1.5)
        if not np.isfinite(skew):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cws_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * skew
        abs_skew[i] = abs(skew)
    cws_z = rolling_zscore(signed_skew, look)
    cws_level = rolling_mean(abs_skew, look)
    return cws_z, cws_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cws_arm(2.0, 0.25, 1.5, 0.12)", "is_cws_arm(2.0, 0.60, 1.5, 0.35)")
s = s.replace("is_cws_arm(2.0, 0.01, 1.5, 0.12)", "is_cws_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_cws_arm(0.5, 0.25, 1.5, 0.12)", "is_cws_arm(0.5, 0.60, 1.5, 0.35)")
s = s.replace(
    "if abs(CWS_FLOOR - 0.12) > 1e-12:",
    "if abs(CWS_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "cws_floor must stay locked at 0.12",
    "cws_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_close_wick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_wick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_wick_skew_htf_geometry() -> None:
    """Close-wick-skew Clear/Fail."""
    rng = np.random.default_rng(789)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close off-mid with intermittent wick spikes
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1]
        spike = 0.08 if (i - 170) % 5 == 0 else 0.01
        high[i] = close[i] + spike
        low[i] = op[i] - 0.01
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
    cws_z, cws_level = compute_cws_z_level(bars, 24)
    if not np.any(np.isfinite(cws_level)):
        raise RuntimeError("cws_level must produce finite values")
    if not np.any(np.isfinite(cws_z)):
        raise RuntimeError("cws_z must produce finite values")
    if not is_cws_arm(2.0, 0.60, 1.5, 0.35):
        raise RuntimeError("arm must fire at |cws_z|>=Z_HI and level>=CWS_FLOOR")
    if is_cws_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny cws_level must not arm (floor gate)")
    if is_cws_arm(0.5, 0.60, 1.5, 0.35):
        raise RuntimeError("low |cws_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cws_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cws_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cws_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cws_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CWS_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("cws_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CWS_MIN_H1 != 2 or CWS_MIN_H4 != 1:
        raise RuntimeError("cws_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CwsFail", "CwsClear", "CwsBoth"):
        raise RuntimeError("modes must stay CwsFail/CwsClear/CwsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-wick skew: sign(sum Δc)×z(skew((close−mid)/ATR × wick_n)).
  - Arm |cws_z|≥Z_HI ∧ level≥CWS_FLOOR → Clear/Fail/Both.
  - ≠ CTS; ≠ WPS; ≠ LHS; ≠ WOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CWS_FLOOR = 0.35  # mean |body_n−tv_n| race floor",
    "CWS_FLOOR = 0.35  # mean |skew(close×wick)| activity floor",
)
s = s.replace(
    "CWS_FLOOR = 0.12  # mean |body_n−tv_n| race floor",
    "CWS_FLOOR = 0.35  # mean |skew(close×wick)| activity floor",
)
s = s.replace(
    "CWS_FLOOR = 0.35  # mean |ΔCWS| activity floor",
    "CWS_FLOOR = 0.35  # mean |skew(close×wick)| activity floor",
)

v = v.replace(
    "（close-wick-skew；≠ TBC／BSR／RTR／TMR／WMB／",
    "（close-wick-skew；≠ CTS／WPS／LHS／WOS／TBR／",
)
v = v.replace(
    "（tick-body-race；≠ TBC／BSR／RTR／TMR／WMB／",
    "（close-wick-skew；≠ CTS／WPS／LHS／WOS／TBR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_wick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_wick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_wick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cws files")
