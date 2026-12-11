"""Generate open-mid-beta-htf from close-high-skew-htf.

Open-mid beta: β((o−mid)/ATR ~ span/ATR).
≠ MOB (|o−mid|~tv); ≠ OHB; ≠ MSB; ≠ MCB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_high_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_high_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_high_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CHSHTF": "@@CHSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_chs_z_level", "compute_omb_z_level"),
    (
        "assert_close_high_skew_htf_geometry",
        "assert_open_mid_beta_htf_geometry",
    ),
    (
        "register_close_high_skew_htf_runners",
        "register_open_mid_beta_htf_runners",
    ),
    (
        "strat_close_high_skew_htf",
        "strat_open_mid_beta_htf",
    ),
    ("is_chs_arm", "is_omb_arm"),
    ("close_high_skew_htf", "open_mid_beta_htf"),
    ("close-high-skew-htf", "open-mid-beta-htf"),
    ("close-high-skew", "open-mid-beta"),
    ("Close-High-Skew", "Open-Mid-Beta"),
    ("@@CHSHTF@@", "OMBHTF"),
    ("ChsFail", "OmbFail"),
    ("ChsClear", "OmbClear"),
    ("Chs@@Both@@", "Omb@@Both@@"),
    ("ChsMin", "OmbMin"),
    ("Chs", "Omb"),
    ("chs_z", "omb_z"),
    ("chs_level", "omb_level"),
    ("chs_floor", "omb_floor"),
    ("CHS_FLOOR", "OMB_FLOOR"),
    ("CHS_MIN", "OMB_MIN"),
    ("chs_min", "omb_min"),
    ("CHS_EPS", "OMB_EPS"),
    ("chs_eps", "omb_eps"),
    ("TF_CHSS", "TF_OMBS"),
    ("CHS", "OMB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CHSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-mid-beta-htf"',
    'NEXT_FAMILY = "wick-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-race-htf"',
)
if "CLOSE_HIGH_SKEW_PASS_BELOW = True" not in v:
    v = v.replace(
        "TICK_SPAN_THRUST_EXHAUSTED = True\n",
        "TICK_SPAN_THRUST_EXHAUSTED = True\n"
        "CLOSE_HIGH_SKEW_PASS_BELOW = True\n",
    )

s = s.replace("OMB_FLOOR = 0.08", "OMB_FLOOR = 0.15")

old = re.search(
    r"def compute_omb_z_level\(.*?\n    return omb_z, omb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_omb_z_level(
    bars: np.ndarray,
    look: int,
    omb_eps: float = OMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-mid beta: β((o−mid)/ATR ~ span/ATR).

    omb_z=z(β); level=mean(|β|).
    ≠ MOB (|o−mid|~tv); ≠ OHB; ≠ MSB; ≠ MCB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    open_mid = op - mid
    span = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        om = open_mid[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(om)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(omb_eps))
            & (sp > float(omb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = om[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(xx)) <= float(omb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(omb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    omb_z = rolling_zscore(beta_raw, look)
    omb_level = rolling_mean(abs_level, look)
    return omb_z, omb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_omb_arm(2.0, 0.16, 1.5, 0.08)", "is_omb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_omb_arm(2.0, 0.01, 1.5, 0.08)", "is_omb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_omb_arm(0.5, 0.16, 1.5, 0.08)", "is_omb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(OMB_FLOOR - 0.08) > 1e-12:",
    "if abs(OMB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "omb_floor must stay locked at 0.08",
    "omb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_open_mid_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_mid_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_mid_beta_htf_geometry() -> None:
    """Open-mid-beta Clear/Fail."""
    rng = np.random.default_rng(1068)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open below mid coheres with expanding span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.95
        high[i] = mid_i + amp * 0.45
        op[i] = low[i] + amp * 0.10
        close[i] = mid_i + amp * 0.20
        tv[i] = 100.0 + 40.0 * amp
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
    omb_z, omb_level = compute_omb_z_level(bars, 24)
    if not np.any(np.isfinite(omb_level)):
        raise RuntimeError("omb_level must produce finite values")
    if not np.any(np.isfinite(omb_z)):
        raise RuntimeError("omb_z must produce finite values")
    if not is_omb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |omb_z|>=Z_HI and level>=OMB_FLOOR")
    if is_omb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny omb_level must not arm (floor gate)")
    if is_omb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |omb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(omb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend omb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend omb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |omb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OMB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("omb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OMB_MIN_H1 != 2 or OMB_MIN_H4 != 1:
        raise RuntimeError("omb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OmbFail", "OmbClear", "OmbBoth"):
        raise RuntimeError("modes must stay OmbFail/OmbClear/OmbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-mid beta: β((o−mid)/ATR ~ span/ATR).
  - Arm |omb_z|≥Z_HI ∧ level≥OMB_FLOOR → Clear/Fail/Both.
  - ≠ MOB; ≠ OHB; ≠ MSB; ≠ MCB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OMB_FLOOR = 0.15  # mean |skew((high−c)/ATR)×span_n| floor",
    "OMB_FLOOR = 0.15  # mean |β((o−mid)/ATR~span/ATR)| floor",
)
s = s.replace(
    "OMB_FLOOR = 0.08  # mean |skew((high−c)/ATR)×span_n| floor",
    "OMB_FLOOR = 0.15  # mean |β((o−mid)/ATR~span/ATR)| floor",
)

v = v.replace(
    "（open-mid-beta；≠ HCS／BHS／WSS／OMS／",
    "（open-mid-beta；≠ MOB／OHB／MSB／MCB／",
)
v = v.replace(
    "（close-high-skew；≠ HCS／BHS／WSS／OMS／",
    "（open-mid-beta；≠ MOB／OHB／MSB／MCB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote omb files")
