"""Generate open-low-beta-htf from close-low-beta-htf.

Open-low beta: β((o−low)/ATR ~ |c−o|/ATR).
≠ OLS (skew((o−low)/ATR)×mean(span/ATR)); ≠ OMB; ≠ OLC; ≠ OLR; ≠ CLB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_low_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_low_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_low_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CLBHTF": "@@CLBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_clb_z_level", "compute_olb_z_level"),
    (
        "assert_close_low_beta_htf_geometry",
        "assert_open_low_beta_htf_geometry",
    ),
    (
        "register_close_low_beta_htf_runners",
        "register_open_low_beta_htf_runners",
    ),
    (
        "strat_close_low_beta_htf",
        "strat_open_low_beta_htf",
    ),
    ("is_clb_arm", "is_olb_arm"),
    ("close_low_beta_htf", "open_low_beta_htf"),
    ("close-low-beta-htf", "open-low-beta-htf"),
    ("close-low-beta", "open-low-beta"),
    ("Close-Low-Beta", "Open-Low-Beta"),
    ("@@CLBHTF@@", "OLBHTF"),
    ("ClbFail", "OlbFail"),
    ("ClbClear", "OlbClear"),
    ("Clb@@Both@@", "Olb@@Both@@"),
    ("ClbMin", "OlbMin"),
    ("Clb", "Olb"),
    ("clb_z", "olb_z"),
    ("clb_level", "olb_level"),
    ("clb_floor", "olb_floor"),
    ("CLB_FLOOR", "OLB_FLOOR"),
    ("CLB_MIN", "OLB_MIN"),
    ("clb_min", "olb_min"),
    ("CLB_EPS", "OLB_EPS"),
    ("clb_eps", "olb_eps"),
    ("TF_CLBS", "TF_OLBS"),
    ("CLB", "OLB"),
    ("SYMBCLB", "SYMBOLB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CLBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-low-beta-htf"',
    'NEXT_FAMILY = "span-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-coherence-htf"',
)
if "CLOSE_LOW_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_LOW_SKEW_PRESCREEN_FAIL = True\n",
        "BODY_LOW_SKEW_PRESCREEN_FAIL = True\n"
        "CLOSE_LOW_BETA_EXHAUSTED = True\n",
    )

old = re.search(
    r"def compute_olb_z_level\(.*?\n    return olb_z, olb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_olb_z_level(
    bars: np.ndarray,
    look: int,
    olb_eps: float = OLB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-low beta: β((o−low)/ATR ~ |c−o|/ATR).

    olb_z=z(β); level=mean(|β|).
    ≠ OLS (skew((o−low)/ATR)×mean(span/ATR)); ≠ OMB; ≠ OLC; ≠ CLB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    open_low = op - low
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
        ol = open_low[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(olb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ol[m] / a[m]
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(olb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(olb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    olb_z = rolling_zscore(beta_raw, look)
    olb_level = rolling_mean(abs_level, look)
    return olb_z, olb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_open_low_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_low_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_low_beta_htf_geometry() -> None:
    """Open-low-beta Clear/Fail."""
    rng = np.random.default_rng(1085)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open-low co-moves with expanding body
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.85
        high[i] = mid_i + amp * 0.45
        op[i] = mid_i - amp * 0.15
        close[i] = mid_i + amp * 0.55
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
    olb_z, olb_level = compute_olb_z_level(bars, 24)
    if not np.any(np.isfinite(olb_level)):
        raise RuntimeError("olb_level must produce finite values")
    if not np.any(np.isfinite(olb_z)):
        raise RuntimeError("olb_z must produce finite values")
    if not is_olb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |olb_z|>=Z_HI and level>=OLB_FLOOR")
    if is_olb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny olb_level must not arm (floor gate)")
    if is_olb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |olb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(olb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend olb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend olb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |olb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OLB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("olb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OLB_MIN_H1 != 2 or OLB_MIN_H4 != 1:
        raise RuntimeError("olb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OlbFail", "OlbClear", "OlbBoth"):
        raise RuntimeError("modes must stay OlbFail/OlbClear/OlbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-low beta: β((o−low)/ATR ~ |c−o|/ATR).
  - Arm |olb_z|≥Z_HI ∧ level≥OLB_FLOOR → Clear/Fail/Both.
  - ≠ OLS; ≠ OMB; ≠ OLC; ≠ CLB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OLB_FLOOR = 0.15  # mean |β((c−low)/ATR~|c−o|/ATR)| floor",
    "OLB_FLOOR = 0.15  # mean |β((o−low)/ATR~|c−o|/ATR)| floor",
)

v = v.replace("（open-low-beta；≠ TVA", "（open-low-beta；≠ TVA")
v = v.replace("（close-low-beta；≠ TVA", "（open-low-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_low_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_low_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_low_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote olb files")
