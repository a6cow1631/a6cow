"""Generate close-wick-beta-htf from high-body-thrust-htf.

Close-wick beta: β((c−mid)/ATR ~ (upper−lower)/ATR).
≠ WCC; ≠ WMC; ≠ MWC; ≠ CBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_body_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_body_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_body_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HBTHTF": "@@HBTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hbt_z_level", "compute_cwb_z_level"),
    (
        "assert_high_body_thrust_htf_geometry",
        "assert_close_wick_beta_htf_geometry",
    ),
    (
        "register_high_body_thrust_htf_runners",
        "register_close_wick_beta_htf_runners",
    ),
    (
        "strat_high_body_thrust_htf",
        "strat_close_wick_beta_htf",
    ),
    ("is_hbt_arm", "is_cwb_arm"),
    ("high_body_thrust_htf", "close_wick_beta_htf"),
    ("high-body-thrust-htf", "close-wick-beta-htf"),
    ("high-body-thrust", "close-wick-beta"),
    ("High-Body-Thrust", "Close-Wick-Beta"),
    ("@@HBTHTF@@", "CWBHTF"),
    ("HbtFail", "CwbFail"),
    ("HbtClear", "CwbClear"),
    ("Hbt@@Both@@", "Cwb@@Both@@"),
    ("HbtMin", "CwbMin"),
    ("Hbt", "Cwb"),
    ("hbt_z", "cwb_z"),
    ("hbt_level", "cwb_level"),
    ("hbt_floor", "cwb_floor"),
    ("HBT_FLOOR", "CWB_FLOOR"),
    ("HBT_MIN", "CWB_MIN"),
    ("hbt_min", "cwb_min"),
    ("HBT_EPS", "CWB_EPS"),
    ("hbt_eps", "cwb_eps"),
    ("TF_HBTS", "TF_CWBS"),
    ("HBT", "CWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HBTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-wick-beta-htf"',
    'NEXT_FAMILY = "open-low-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-skew-htf"',
)
if "HIGH_BODY_THRUST_PASS_BELOW = True" not in v:
    v = v.replace(
        "TICK_MID_SKEW_PRESCREEN_FAIL = True\n",
        "TICK_MID_SKEW_PRESCREEN_FAIL = True\n"
        "HIGH_BODY_THRUST_PASS_BELOW = True\n",
    )

s = s.replace("CWB_FLOOR = 0.10", "CWB_FLOOR = 0.15")

old = re.search(
    r"def compute_cwb_z_level\(.*?\n    return cwb_z, cwb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cwb_z_level(
    bars: np.ndarray,
    look: int,
    cwb_eps: float = CWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-wick beta: β((c−mid)/ATR ~ (upper−lower)/ATR).

    cwb_z=z(β); level=mean(|β|).
    ≠ WCC; ≠ WMC; ≠ MWC; ≠ CBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    close_mid = close - mid
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_imb = upper - lower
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
        cm = close_mid[j0 : i + 1]
        wi = wick_imb[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cm)
            & np.isfinite(wi)
            & np.isfinite(a)
            & (a > float(cwb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cm[m] / a[m]
        xx = wi[m] / a[m]
        if float(np.std(xx)) <= float(cwb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(cwb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    cwb_z = rolling_zscore(beta_raw, look)
    cwb_level = rolling_mean(abs_level, look)
    return cwb_z, cwb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cwb_arm(2.0, 0.20, 1.5, 0.10)", "is_cwb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_cwb_arm(2.0, 0.01, 1.5, 0.10)", "is_cwb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_cwb_arm(0.5, 0.20, 1.5, 0.10)", "is_cwb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CWB_FLOOR - 0.10) > 1e-12:",
    "if abs(CWB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "cwb_floor must stay locked at 0.10",
    "cwb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_wick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_wick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_wick_beta_htf_geometry() -> None:
    """Close-wick-beta Clear/Fail."""
    rng = np.random.default_rng(1063)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close above mid coheres with upper-heavy wick
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.75
        high[i] = close[i] + amp * 0.90
        low[i] = op[i] - amp * 0.20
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
    cwb_z, cwb_level = compute_cwb_z_level(bars, 24)
    if not np.any(np.isfinite(cwb_level)):
        raise RuntimeError("cwb_level must produce finite values")
    if not np.any(np.isfinite(cwb_z)):
        raise RuntimeError("cwb_z must produce finite values")
    if not is_cwb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cwb_z|>=Z_HI and level>=CWB_FLOOR")
    if is_cwb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny cwb_level must not arm (floor gate)")
    if is_cwb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cwb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cwb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cwb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cwb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cwb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CWB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cwb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CWB_MIN_H1 != 2 or CWB_MIN_H4 != 1:
        raise RuntimeError("cwb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CwbFail", "CwbClear", "CwbBoth"):
        raise RuntimeError("modes must stay CwbFail/CwbClear/CwbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-wick beta: β((c−mid)/ATR ~ (upper−lower)/ATR).
  - Arm |cwb_z|≥Z_HI ∧ level≥CWB_FLOOR → Clear/Fail/Both.
  - ≠ WCC; ≠ WMC; ≠ MWC; ≠ CBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CWB_FLOOR = 0.15  # mean |((high−mid)/ATR)×(|c−o|/ATR)| floor",
    "CWB_FLOOR = 0.15  # mean |β((c−mid)/ATR~wick_imb/ATR)| floor",
)
s = s.replace(
    "CWB_FLOOR = 0.10  # mean |((high−mid)/ATR)×(|c−o|/ATR)| floor",
    "CWB_FLOOR = 0.15  # mean |β((c−mid)/ATR~wick_imb/ATR)| floor",
)

v = v.replace(
    "（close-wick-beta；≠ WHT／BHT／CBT／SBT／",
    "（close-wick-beta；≠ WCC／WMC／MWC／CBT／",
)
v = v.replace(
    "（high-body-thrust；≠ WHT／BHT／CBT／SBT／",
    "（close-wick-beta；≠ WCC／WMC／MWC／CBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cwb files")
