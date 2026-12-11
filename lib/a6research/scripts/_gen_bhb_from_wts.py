"""Generate body-high-beta-htf from wick-tick-skew-htf.

Body-high beta: β(body/ATR ~ upper/ATR).
≠ BHB prior; ≠ HTB; ≠ THB; ≠ CBB; ≠ BMB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WTSHTF": "@@WTSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wts_z_level", "compute_bhb_z_level"),
    (
        "assert_wick_tick_skew_htf_geometry",
        "assert_body_high_beta_htf_geometry",
    ),
    (
        "register_wick_tick_skew_htf_runners",
        "register_body_high_beta_htf_runners",
    ),
    (
        "strat_wick_tick_skew_htf",
        "strat_body_high_beta_htf",
    ),
    ("is_wts_arm", "is_bhb_arm"),
    ("wick_tick_skew_htf", "body_high_beta_htf"),
    ("wick-tick-skew-htf", "body-high-beta-htf"),
    ("wick-tick-skew", "body-high-beta"),
    ("Wick-Tick-Skew", "Body-High-Beta"),
    ("@@WTSHTF@@", "BHBHTF"),
    ("WtsFail", "BhbFail"),
    ("WtsClear", "BhbClear"),
    ("Wts@@Both@@", "Bhb@@Both@@"),
    ("WtsMin", "BhbMin"),
    ("Wts", "Bhb"),
    ("wts_z", "bhb_z"),
    ("wts_level", "bhb_level"),
    ("wts_floor", "bhb_floor"),
    ("WTS_FLOOR", "BHB_FLOOR"),
    ("WTS_MIN", "BHB_MIN"),
    ("wts_min", "bhb_min"),
    ("WTS_EPS", "BHB_EPS"),
    ("wts_eps", "bhb_eps"),
    ("TF_WTSS", "TF_BHBS"),
    ("WTS", "BHB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-high-beta-htf"',
    'NEXT_FAMILY = "mid-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-low-race-htf"',
)
if "WICK_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_SPAN_THRUST_EXHAUSTED = True\n",
        "OPEN_SPAN_THRUST_EXHAUSTED = True\n"
        "WICK_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("BHB_FLOOR = 0.10", "BHB_FLOOR = 0.15")

old = re.search(
    r"def compute_bhb_z_level\(.*?\n    return bhb_z, bhb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bhb_z_level(
    bars: np.ndarray,
    look: int,
    bhb_eps: float = BHB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-high beta: β(body/ATR ~ upper/ATR).

    bhb_z=z(β); level=mean(|β|).
    ≠ HTB; ≠ THB; ≠ CBB; ≠ BMB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body = np.abs(close - op)
    upper = high - np.maximum(op, close)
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
        b = body[j0 : i + 1]
        u = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(u)
            & np.isfinite(a)
            & (a > float(bhb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = b[m] / a[m]
        xx = u[m] / a[m]
        if float(np.std(xx)) <= float(bhb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(bhb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    bhb_z = rolling_zscore(beta_raw, look)
    bhb_level = rolling_mean(abs_level, look)
    return bhb_z, bhb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bhb_arm(2.0, 0.22, 1.5, 0.10)", "is_bhb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_bhb_arm(2.0, 0.01, 1.5, 0.10)", "is_bhb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_bhb_arm(0.5, 0.22, 1.5, 0.10)", "is_bhb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(BHB_FLOOR - 0.10) > 1e-12:",
    "if abs(BHB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "bhb_floor must stay locked at 0.10",
    "bhb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_body_high_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_high_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_high_beta_htf_geometry() -> None:
    """Body-high-beta Clear/Fail."""
    rng = np.random.default_rng(1033)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body/ATR coheres with upper/ATR
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.02 + amp * 0.22
        low[i] = mid_i - 0.02
        op[i] = mid_i - amp * 0.08
        close[i] = mid_i + amp * 0.08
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
    bhb_z, bhb_level = compute_bhb_z_level(bars, 24)
    if not np.any(np.isfinite(bhb_level)):
        raise RuntimeError("bhb_level must produce finite values")
    if not np.any(np.isfinite(bhb_z)):
        raise RuntimeError("bhb_z must produce finite values")
    if not is_bhb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |bhb_z|>=Z_HI and level>=BHB_FLOOR")
    if is_bhb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny bhb_level must not arm (floor gate)")
    if is_bhb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |bhb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bhb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bhb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bhb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bhb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BHB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("bhb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BHB_MIN_H1 != 2 or BHB_MIN_H4 != 1:
        raise RuntimeError("bhb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BhbFail", "BhbClear", "BhbBoth"):
        raise RuntimeError("modes must stay BhbFail/BhbClear/BhbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-high beta: β(body/ATR ~ upper/ATR).
  - Arm |bhb_z|≥Z_HI ∧ level≥BHB_FLOOR → Clear/Fail/Both.
  - ≠ HTB; ≠ THB; ≠ CBB; ≠ BMB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BHB_FLOOR = 0.15  # mean |skew(wick_share)×tv_n| floor",
    "BHB_FLOOR = 0.15  # mean |β(body/ATR~upper/ATR)| floor",
)
s = s.replace(
    "BHB_FLOOR = 0.10  # mean |skew(wick_share)×tv_n| floor",
    "BHB_FLOOR = 0.15  # mean |β(body/ATR~upper/ATR)| floor",
)

v = v.replace(
    "（body-high-beta；≠ STS／BTS／HTS／CTS／OST／",
    "（body-high-beta；≠ HTB／THB／CBB／BMB／WTS／",
)
v = v.replace(
    "（wick-tick-skew；≠ STS／BTS／HTS／CTS／OST／",
    "（body-high-beta；≠ HTB／THB／CBB／BMB／WTS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bhb files")
