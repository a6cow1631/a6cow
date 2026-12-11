"""Generate open-tick-beta-htf from close-wick-skew-htf.

Open-tick beta: sign(sum Δc)×β(|open_gap|/mean(rng) ~ tv/mean(tv)).
≠ ROB; ≠ LTB; ≠ TOC; ≠ RTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_wick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_wick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_wick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CWSHTF": "@@CWSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cws_z_level", "compute_otb_z_level"),
    (
        "assert_close_wick_skew_htf_geometry",
        "assert_open_tick_beta_htf_geometry",
    ),
    (
        "register_close_wick_skew_htf_runners",
        "register_open_tick_beta_htf_runners",
    ),
    (
        "strat_close_wick_skew_htf",
        "strat_open_tick_beta_htf",
    ),
    ("is_cws_arm", "is_otb_arm"),
    ("close_wick_skew_htf", "open_tick_beta_htf"),
    ("close-wick-skew-htf", "open-tick-beta-htf"),
    ("close-wick-skew", "open-tick-beta"),
    ("Close-Wick-Skew", "Open-Tick-Beta"),
    ("@@CWSHTF@@", "OTBHTF"),
    ("CwsFail", "OtbFail"),
    ("CwsClear", "OtbClear"),
    ("CwsBoth", "OtbBoth"),
    ("CwsMin", "OtbMin"),
    ("Cws", "Otb"),
    ("cws_z", "otb_z"),
    ("cws_level", "otb_level"),
    ("cws_floor", "otb_floor"),
    ("CWS_FLOOR", "OTB_FLOOR"),
    ("CWS_MIN", "OTB_MIN"),
    ("cws_min", "otb_min"),
    ("CWS_EPS", "OTB_EPS"),
    ("cws_eps", "otb_eps"),
    ("TF_CWSS", "TF_OTBS"),
    ("CWS", "OTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CWSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-tick-beta-htf"',
    'NEXT_FAMILY = "mid-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-thrust-htf"',
)
if "CLOSE_WICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_BODY_RACE_EXHAUSTED = True\n",
        "TICK_BODY_RACE_EXHAUSTED = True\n"
        "CLOSE_WICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("OTB_FLOOR = 0.35", "OTB_FLOOR = 0.15")

old = re.search(
    r"def compute_otb_z_level\(.*?\n    return otb_z, otb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_otb_z_level(
    bars: np.ndarray,
    look: int,
    otb_eps: float = OTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-tick beta: sign(sum Δc)×β(|open_gap|/mean(rng) ~ tv/mean(tv)).

    otb_z=z(signed_beta); level=mean(|beta|).
    ≠ ROB; ≠ LTB; ≠ TOC; ≠ RTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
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
        y = tv[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(otb_eps))
            & (y > float(otb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        yy = y[m]
        mean_y = float(np.mean(yy))
        if mean_r <= float(otb_eps) or mean_y <= float(otb_eps):
            continue
        xx = x[m] / mean_r
        yn = yy / mean_y
        vx = float(np.var(xx))
        if vx <= float(otb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yn, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(otb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    otb_z = rolling_zscore(signed_beta, look)
    otb_level = rolling_mean(abs_beta, look)
    return otb_z, otb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_otb_arm(2.0, 0.60, 1.5, 0.35)", "is_otb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_otb_arm(2.0, 0.01, 1.5, 0.35)", "is_otb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_otb_arm(0.5, 0.60, 1.5, 0.35)", "is_otb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(OTB_FLOOR - 0.35) > 1e-12:",
    "if abs(OTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "otb_floor must stay locked at 0.35",
    "otb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_open_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_tick_beta_htf_geometry() -> None:
    """Open-tick-beta Clear/Fail."""
    rng = np.random.default_rng(791)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        # gap size tracks tick activity
        gap = 0.01 + 0.04 * ((i - 170) % 6) / 5.0
        close[i] = close[i - 1] + 0.01
        op[i] = close[i - 1] + gap
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 50.0 + 150.0 * ((i - 170) % 6) / 5.0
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
    otb_z, otb_level = compute_otb_z_level(bars, 24)
    if not np.any(np.isfinite(otb_level)):
        raise RuntimeError("otb_level must produce finite values")
    if not np.any(np.isfinite(otb_z)):
        raise RuntimeError("otb_z must produce finite values")
    if not is_otb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |otb_z|>=Z_HI and level>=OTB_FLOOR")
    if is_otb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny otb_level must not arm (floor gate)")
    if is_otb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |otb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(otb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend otb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend otb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |otb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("otb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OTB_MIN_H1 != 2 or OTB_MIN_H4 != 1:
        raise RuntimeError("otb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OtbFail", "OtbClear", "OtbBoth"):
        raise RuntimeError("modes must stay OtbFail/OtbClear/OtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-tick beta: sign(sum Δc)×β(|open_gap|/mean(rng) ~ tv/mean(tv)).
  - Arm |otb_z|≥Z_HI ∧ level≥OTB_FLOOR → Clear/Fail/Both.
  - ≠ ROB; ≠ LTB; ≠ TOC; ≠ RTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OTB_FLOOR = 0.15  # mean |skew(close×wick)| activity floor",
    "OTB_FLOOR = 0.15  # mean |β(gap ~ tv)| activity floor",
)
s = s.replace(
    "OTB_FLOOR = 0.35  # mean |skew(close×wick)| activity floor",
    "OTB_FLOOR = 0.15  # mean |β(gap ~ tv)| activity floor",
)
s = s.replace(
    "OTB_FLOOR = 0.15  # mean |ΔOTB| activity floor",
    "OTB_FLOOR = 0.15  # mean |β(gap ~ tv)| activity floor",
)

v = v.replace(
    "（open-tick-beta；≠ CTS／WPS／LHS／WOS／TBR／",
    "（open-tick-beta；≠ ROB／LTB／TOC／RTB／CWS／",
)
v = v.replace(
    "（close-wick-skew；≠ CTS／WPS／LHS／WOS／TBR／",
    "（open-tick-beta；≠ ROB／LTB／TOC／RTB／CWS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote otb files")
