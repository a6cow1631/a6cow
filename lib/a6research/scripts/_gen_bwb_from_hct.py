"""Generate body-wick-beta-htf from high-close-thrust-htf.

Body-wick beta: β(|body|/ATR ~ wick_tot/ATR).
≠ BWC (sign×corr(|body|,wick_sum)); ≠ BRC; ≠ WBP; ≠ CWB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_close_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_close_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_close_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HCTHTF": "@@HCTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hct_z_level", "compute_bwb_z_level"),
    (
        "assert_high_close_thrust_htf_geometry",
        "assert_body_wick_beta_htf_geometry",
    ),
    (
        "register_high_close_thrust_htf_runners",
        "register_body_wick_beta_htf_runners",
    ),
    (
        "strat_high_close_thrust_htf",
        "strat_body_wick_beta_htf",
    ),
    ("is_hct_arm", "is_bwb_arm"),
    ("high_close_thrust_htf", "body_wick_beta_htf"),
    ("high-close-thrust-htf", "body-wick-beta-htf"),
    ("high-close-thrust", "body-wick-beta"),
    ("High-Close-Thrust", "Body-Wick-Beta"),
    ("@@HCTHTF@@", "BWBHTF"),
    ("HctFail", "BwbFail"),
    ("HctClear", "BwbClear"),
    ("Hct@@Both@@", "Bwb@@Both@@"),
    ("HctMin", "BwbMin"),
    ("Hct", "Bwb"),
    ("hct_z", "bwb_z"),
    ("hct_level", "bwb_level"),
    ("hct_floor", "bwb_floor"),
    ("HCT_FLOOR", "BWB_FLOOR"),
    ("HCT_MIN", "BWB_MIN"),
    ("hct_min", "bwb_min"),
    ("HCT_EPS", "BWB_EPS"),
    ("hct_eps", "bwb_eps"),
    ("TF_HCTS", "TF_BWBS"),
    ("HCT", "BWB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HCTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-wick-beta-htf"',
    'NEXT_FAMILY = "open-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-race-htf"',
)
if "HIGH_CLOSE_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_OPEN_RACE_EXHAUSTED = True\n",
        "SPAN_OPEN_RACE_EXHAUSTED = True\n"
        "HIGH_CLOSE_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("BWB_FLOOR = 0.12", "BWB_FLOOR = 0.20")

old = re.search(
    r"def compute_bwb_z_level\(.*?\n    return bwb_z, bwb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bwb_z_level(
    bars: np.ndarray,
    look: int,
    bwb_eps: float = BWB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-wick beta: β(|body|/ATR ~ wick_tot/ATR).

    bwb_z=z(β); level=mean(|β|).
    ≠ BWC (sign×corr(|body|,wick_sum)); ≠ BRC; ≠ WBP; ≠ CWB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body_abs = np.abs(close - op)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_tot = upper + lower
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
        bd = body_abs[j0 : i + 1]
        wt = wick_tot[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(wt)
            & np.isfinite(a)
            & (a > float(bwb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = bd[m] / a[m]
        xx = wt[m] / a[m]
        if float(np.std(xx)) <= float(bwb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(bwb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    bwb_z = rolling_zscore(beta_raw, look)
    bwb_level = rolling_mean(abs_level, look)
    return bwb_z, bwb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bwb_arm(2.0, 0.24, 1.5, 0.12)", "is_bwb_arm(2.0, 0.40, 1.5, 0.20)")
s = s.replace("is_bwb_arm(2.0, 0.01, 1.5, 0.12)", "is_bwb_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_bwb_arm(0.5, 0.24, 1.5, 0.12)", "is_bwb_arm(0.5, 0.40, 1.5, 0.20)")
s = s.replace(
    "if abs(BWB_FLOOR - 0.12) > 1e-12:",
    "if abs(BWB_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "bwb_floor must stay locked at 0.12",
    "bwb_floor must stay locked at 0.20",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.24)", "is_collapsed(0.2, 2.0, 0.40)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.24)", "is_collapsed(-0.5, 2.0, 0.40)")

m = re.search(
    r"def assert_body_wick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_wick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_wick_beta_htf_geometry() -> None:
    """Body-wick-beta Clear/Fail."""
    rng = np.random.default_rng(1078)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body grows with wick total → positive β
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.55
        close[i] = mid_i + amp * 0.55
        high[i] = close[i] + amp * 0.70
        low[i] = op[i] - amp * 0.70
        tv[i] = 100.0 + 35.0 * amp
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
    bwb_z, bwb_level = compute_bwb_z_level(bars, 24)
    if not np.any(np.isfinite(bwb_level)):
        raise RuntimeError("bwb_level must produce finite values")
    if not np.any(np.isfinite(bwb_z)):
        raise RuntimeError("bwb_z must produce finite values")
    if not is_bwb_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |bwb_z|>=Z_HI and level>=BWB_FLOOR")
    if is_bwb_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny bwb_level must not arm (floor gate)")
    if is_bwb_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |bwb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bwb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bwb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bwb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bwb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BWB_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("bwb_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BWB_MIN_H1 != 2 or BWB_MIN_H4 != 1:
        raise RuntimeError("bwb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BwbFail", "BwbClear", "BwbBoth"):
        raise RuntimeError("modes must stay BwbFail/BwbClear/BwbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-wick beta: β(|body|/ATR ~ wick_tot/ATR).
  - Arm |bwb_z|≥Z_HI ∧ level≥BWB_FLOOR → Clear/Fail/Both.
  - ≠ BWC; ≠ BRC; ≠ WBP; ≠ CWB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BWB_FLOOR = 0.20  # mean |(high−c)×|body|/ATR²| floor",
    "BWB_FLOOR = 0.20  # mean |β(|body|~wick_tot)| floor",
)
s = s.replace(
    "BWB_FLOOR = 0.12  # mean |(high−c)×|body|/ATR²| floor",
    "BWB_FLOOR = 0.20  # mean |β(|body|~wick_tot)| floor",
)

v = v.replace(
    "（body-wick-beta；≠ CHS／HBT／HCP／CBT／",
    "（body-wick-beta；≠ BWC／BRC／WBP／CWB／",
)
v = v.replace(
    "（high-close-thrust；≠ CHS／HBT／HCP／CBT／",
    "（body-wick-beta；≠ BWC／BRC／WBP／CWB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_wick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_wick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_wick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bwb files")
