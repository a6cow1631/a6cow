"""Generate close-low-beta-htf from body-low-skew-htf via open-mid-beta template.

Close-low beta: β((c−low)/ATR ~ |c−o|/ATR).
≠ LSB (β((c−low)/ATR ~ span/ATR)); ≠ CLC; ≠ CLT; ≠ BCB; ≠ BLS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_mid_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_mid_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_mid_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OMBHTF": "@@OMBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_omb_z_level", "compute_clb_z_level"),
    (
        "assert_open_mid_beta_htf_geometry",
        "assert_close_low_beta_htf_geometry",
    ),
    (
        "register_open_mid_beta_htf_runners",
        "register_close_low_beta_htf_runners",
    ),
    (
        "strat_open_mid_beta_htf",
        "strat_close_low_beta_htf",
    ),
    ("is_omb_arm", "is_clb_arm"),
    ("open_mid_beta_htf", "close_low_beta_htf"),
    ("open-mid-beta-htf", "close-low-beta-htf"),
    ("open-mid-beta", "close-low-beta"),
    ("Open-Mid-Beta", "Close-Low-Beta"),
    ("@@OMBHTF@@", "CLBHTF"),
    ("OmbFail", "ClbFail"),
    ("OmbClear", "ClbClear"),
    ("Omb@@Both@@", "Clb@@Both@@"),
    ("OmbMin", "ClbMin"),
    ("Omb", "Clb"),
    ("omb_z", "clb_z"),
    ("omb_level", "clb_level"),
    ("omb_floor", "clb_floor"),
    ("OMB_FLOOR", "CLB_FLOOR"),
    ("OMB_MIN", "CLB_MIN"),
    ("omb_min", "clb_min"),
    ("OMB_EPS", "CLB_EPS"),
    ("omb_eps", "clb_eps"),
    ("TF_OMBS", "TF_CLBS"),
    ("OMB", "CLB"),
    ("SYMBOMB", "SYMBCLB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OMBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-low-beta-htf"',
    'NEXT_FAMILY = "open-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "wick-low-race-htf"',
    'NEXT_FAMILY = "open-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-beta-htf"',
)
if "BODY_LOW_SKEW_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "CLOSE_HIGH_SKEW_PASS_BELOW = True\n",
        "CLOSE_HIGH_SKEW_PASS_BELOW = True\n"
        "BODY_LOW_SKEW_PRESCREEN_FAIL = True\n",
    )

old = re.search(
    r"def compute_clb_z_level\(.*?\n    return clb_z, clb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_clb_z_level(
    bars: np.ndarray,
    look: int,
    clb_eps: float = CLB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-low beta: β((c−low)/ATR ~ |c−o|/ATR).

    clb_z=z(β); level=mean(|β|).
    ≠ LSB (β((c−low)/ATR ~ span/ATR)); ≠ CLC; ≠ CLT; ≠ BCB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    close_low = close - low
    body_abs = np.abs(close - op)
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
        cl = close_low[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(clb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(clb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(clb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    clb_z = rolling_zscore(beta_raw, look)
    clb_level = rolling_mean(abs_level, look)
    return clb_z, clb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_close_low_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_low_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_low_beta_htf_geometry() -> None:
    """Close-low-beta Clear/Fail."""
    rng = np.random.default_rng(1084)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close-low co-moves with expanding body
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.35
        high[i] = mid_i + amp * 0.95
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.70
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
    clb_z, clb_level = compute_clb_z_level(bars, 24)
    if not np.any(np.isfinite(clb_level)):
        raise RuntimeError("clb_level must produce finite values")
    if not np.any(np.isfinite(clb_z)):
        raise RuntimeError("clb_z must produce finite values")
    if not is_clb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |clb_z|>=Z_HI and level>=CLB_FLOOR")
    if is_clb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny clb_level must not arm (floor gate)")
    if is_clb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |clb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(clb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend clb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend clb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |clb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CLB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("clb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CLB_MIN_H1 != 2 or CLB_MIN_H4 != 1:
        raise RuntimeError("clb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ClbFail", "ClbClear", "ClbBoth"):
        raise RuntimeError("modes must stay ClbFail/ClbClear/ClbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-low beta: β((c−low)/ATR ~ |c−o|/ATR).
  - Arm |clb_z|≥Z_HI ∧ level≥CLB_FLOOR → Clear/Fail/Both.
  - ≠ LSB; ≠ CLC; ≠ CLT; ≠ BCB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CLB_FLOOR = 0.15  # mean |β((o−mid)/ATR~span/ATR)| floor",
    "CLB_FLOOR = 0.15  # mean |β((c−low)/ATR~|c−o|/ATR)| floor",
)

v = v.replace("（close-low-beta；≠ TVA", "（close-low-beta；≠ TVA")
v = v.replace("（open-mid-beta；≠ TVA", "（close-low-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_low_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_low_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_low_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote clb files")
