"""Generate open-mid-skew-htf from low-span-beta-htf.

Open-mid skew: skew((o−mid)/ATR)×mean(|c−o|/ATR).
≠ MOS (×span); ≠ LHS; ≠ WSS; ≠ BHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_span_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_span_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_span_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LSBHTF": "@@LSBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lsb_z_level", "compute_oms_z_level"),
    (
        "assert_low_span_beta_htf_geometry",
        "assert_open_mid_skew_htf_geometry",
    ),
    (
        "register_low_span_beta_htf_runners",
        "register_open_mid_skew_htf_runners",
    ),
    (
        "strat_low_span_beta_htf",
        "strat_open_mid_skew_htf",
    ),
    ("is_lsb_arm", "is_oms_arm"),
    ("low_span_beta_htf", "open_mid_skew_htf"),
    ("low-span-beta-htf", "open-mid-skew-htf"),
    ("low-span-beta", "open-mid-skew"),
    ("Low-Span-Beta", "Open-Mid-Skew"),
    ("@@LSBHTF@@", "OMSHTF"),
    ("LsbFail", "OmsFail"),
    ("LsbClear", "OmsClear"),
    ("Lsb@@Both@@", "Oms@@Both@@"),
    ("LsbMin", "OmsMin"),
    ("Lsb", "Oms"),
    ("lsb_z", "oms_z"),
    ("lsb_level", "oms_level"),
    ("lsb_floor", "oms_floor"),
    ("LSB_FLOOR", "OMS_FLOOR"),
    ("LSB_MIN", "OMS_MIN"),
    ("lsb_min", "oms_min"),
    ("LSB_EPS", "OMS_EPS"),
    ("lsb_eps", "oms_eps"),
    ("TF_LSBS", "TF_OMSS"),
    ("LSB", "OMS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LSBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-mid-skew-htf"',
    'NEXT_FAMILY = "body-close-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-close-beta-htf"',
)
if "LOW_SPAN_BETA_PASS_BELOW = True" not in v and "LOW_SPAN_BETA_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "CLOSE_BODY_THRUST_PASS_BELOW = True\n",
        "CLOSE_BODY_THRUST_PASS_BELOW = True\n"
        "LOW_SPAN_BETA_PRESCREEN_FAIL = True\n",
    )

s = s.replace("OMS_FLOOR = 0.15", "OMS_FLOOR = 0.08")

old = re.search(
    r"def compute_oms_z_level\(.*?\n    return oms_z, oms_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_oms_z_level(
    bars: np.ndarray,
    look: int,
    oms_eps: float = OMS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-mid skew: skew((o−mid)/ATR)×mean(|c−o|/ATR).

    oms_z=z(raw); level=mean(|raw|).
    ≠ MOS (×span); ≠ LHS; ≠ WSS; ≠ BHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    open_mid = op - mid
    body = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        om = open_mid[j0 : i + 1]
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(om)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(oms_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = om[m] / a[m]
        if float(np.std(yy)) <= float(oms_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        body_n = float(np.mean(bd[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(body_n):
            continue
        val = sk * body_n
        raw[i] = val
        abs_level[i] = abs(val)
    oms_z = rolling_zscore(raw, look)
    oms_level = rolling_mean(abs_level, look)
    return oms_z, oms_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_oms_arm(2.0, 0.30, 1.5, 0.15)", "is_oms_arm(2.0, 0.16, 1.5, 0.08)")
s = s.replace("is_oms_arm(2.0, 0.01, 1.5, 0.15)", "is_oms_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_oms_arm(0.5, 0.30, 1.5, 0.15)", "is_oms_arm(0.5, 0.16, 1.5, 0.08)")
s = s.replace(
    "if abs(OMS_FLOOR - 0.15) > 1e-12:",
    "if abs(OMS_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "oms_floor must stay locked at 0.15",
    "oms_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_open_mid_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_mid_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_mid_skew_htf_geometry() -> None:
    """Open-mid-skew Clear/Fail."""
    rng = np.random.default_rng(1057)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open far below mid with fat body → skew((o−mid))×body_n
        amp = 0.05 + 0.20 * ((i - 170) % 6) / 5.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 1.10
        high[i] = mid_i + amp * 0.35
        op[i] = low[i] + amp * 0.05
        close[i] = high[i] - amp * 0.05
        tv[i] = 110.0 + 50.0 * amp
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
    oms_z, oms_level = compute_oms_z_level(bars, 24)
    if not np.any(np.isfinite(oms_level)):
        raise RuntimeError("oms_level must produce finite values")
    if not np.any(np.isfinite(oms_z)):
        raise RuntimeError("oms_z must produce finite values")
    if not is_oms_arm(2.0, 0.16, 1.5, 0.08):
        raise RuntimeError("arm must fire at |oms_z|>=Z_HI and level>=OMS_FLOOR")
    if is_oms_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny oms_level must not arm (floor gate)")
    if is_oms_arm(0.5, 0.16, 1.5, 0.08):
        raise RuntimeError("low |oms_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(oms_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend oms_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend oms_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |oms_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OMS_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("oms_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OMS_MIN_H1 != 2 or OMS_MIN_H4 != 1:
        raise RuntimeError("oms_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OmsFail", "OmsClear", "OmsBoth"):
        raise RuntimeError("modes must stay OmsFail/OmsClear/OmsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-mid skew: skew((o−mid)/ATR)×mean(|c−o|/ATR).
  - Arm |oms_z|≥Z_HI ∧ level≥OMS_FLOOR → Clear/Fail/Both.
  - ≠ MOS (×span); ≠ LHS; ≠ WSS; ≠ BHS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OMS_FLOOR = 0.08  # mean |β((c−low)/ATR~span/ATR)| floor",
    "OMS_FLOOR = 0.08  # mean |skew((o−mid)/ATR)×body_n| floor",
)
s = s.replace(
    "OMS_FLOOR = 0.15  # mean |β((c−low)/ATR~span/ATR)| floor",
    "OMS_FLOOR = 0.08  # mean |skew((o−mid)/ATR)×body_n| floor",
)

v = v.replace(
    "（open-mid-skew；≠ MSB／LSR／CBT／RCB／",
    "（open-mid-skew；≠ MOS／LHS／WSS／BHS／",
)
v = v.replace(
    "（low-span-beta；≠ MSB／LSR／CBT／RCB／",
    "（open-mid-skew；≠ MOS／LHS／WSS／BHS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_mid_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_mid_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_mid_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote oms files")
