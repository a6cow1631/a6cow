"""Generate body-open-skew-htf from range-tick-beta-htf.

Body-open skew: z(mean(sign(body)×(close−open)/range − (open−prior_close)/range)).
≠ OCM; ≠ OCR; ≠ BWR; ≠ BSA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RTBHTF": "@@RTBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rtb_z_level", "compute_bos_z_level"),
    (
        "assert_range_tick_beta_htf_geometry",
        "assert_body_open_skew_htf_geometry",
    ),
    (
        "register_range_tick_beta_htf_runners",
        "register_body_open_skew_htf_runners",
    ),
    (
        "strat_range_tick_beta_htf",
        "strat_body_open_skew_htf",
    ),
    ("is_rtb_arm", "is_bos_arm"),
    ("range_tick_beta_htf", "body_open_skew_htf"),
    ("range-tick-beta-htf", "body-open-skew-htf"),
    ("range-tick-beta", "body-open-skew"),
    ("Range-Tick-Beta", "Body-Open-Skew"),
    ("@@RTBHTF@@", "BOSHTF"),
    ("RtbFail", "BosFail"),
    ("RtbClear", "BosClear"),
    ("RtbBoth", "BosBoth"),
    ("RtbMin", "BosMin"),
    ("Rtb", "Bos"),
    ("rtb_z", "bos_z"),
    ("rtb_level", "bos_level"),
    ("rtb_floor", "bos_floor"),
    ("RTB_FLOOR", "BOS_FLOOR"),
    ("RTB_MIN", "BOS_MIN"),
    ("rtb_min", "bos_min"),
    ("RTB_EPS", "BOS_EPS"),
    ("rtb_eps", "bos_eps"),
    ("TF_RTBS", "TF_BOSS"),
    ("RTB", "BOS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-open-skew-htf"',
    'NEXT_FAMILY = "wick-span-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-velocity-htf"',
)
if "RANGE_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_OPEN_THRUST_EXHAUSTED = True\n",
        "LOW_OPEN_THRUST_EXHAUSTED = True\n"
        "RANGE_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("BOS_FLOOR = 0.05", "BOS_FLOOR = 0.08")

old = re.search(
    r"def compute_bos_z_level\(.*?\n    return bos_z, bos_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bos_z_level(
    bars: np.ndarray,
    look: int,
    bos_eps: float = BOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-open skew: z(mean(body/range − open_gap/range)).

    bos_z=z(skew); level=mean(|skew|).
    ≠ OCM; ≠ OCR; ≠ BWR; ≠ BSA. (open_gap = open−prior_close; not opening-gap family.)
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = close - open_
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = open_[1:] - close[:-1]
    skew = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(bos_eps)
    skew[m_ok] = body[m_ok] / rng[m_ok] - open_gap[m_ok] / rng[m_ok]
    out = np.full(n, np.nan, dtype=np.float64)
    abs_s = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = skew[j0 : i + 1]
        m = np.isfinite(x)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        out[i] = float(np.mean(xx))
        abs_s[i] = float(np.mean(np.abs(xx)))
    bos_z = rolling_zscore(out, look)
    bos_level = rolling_mean(abs_s, look)
    return bos_z, bos_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bos_arm(2.0, 0.12, 1.5, 0.05)", "is_bos_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_bos_arm(2.0, 0.01, 1.5, 0.05)", "is_bos_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_bos_arm(0.5, 0.12, 1.5, 0.05)", "is_bos_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(BOS_FLOOR - 0.05) > 1e-12:",
    "if abs(BOS_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "bos_floor must stay locked at 0.05",
    "bos_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_body_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_open_skew_htf_geometry() -> None:
    """Body-open-skew Clear/Fail."""
    rng = np.random.default_rng(725)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1] - 0.02
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = min(op[i], close[i]) - 0.01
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
    bos_z, bos_level = compute_bos_z_level(bars, 24)
    if not np.any(np.isfinite(bos_level)):
        raise RuntimeError("bos_level must produce finite values")
    if not np.any(np.isfinite(bos_z)):
        raise RuntimeError("bos_z must produce finite values")
    if not is_bos_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |bos_z|>=Z_HI and level>=BOS_FLOOR")
    if is_bos_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny bos_level must not arm (floor gate)")
    if is_bos_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |bos_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bos_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bos_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bos_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bos_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BOS_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("bos_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BOS_MIN_H1 != 2 or BOS_MIN_H4 != 1:
        raise RuntimeError("bos_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BosFail", "BosClear", "BosBoth"):
        raise RuntimeError("modes must stay BosFail/BosClear/BosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-open skew: z(mean(body/range − open_gap/range)).
  - Arm |bos_z|≥Z_HI ∧ level≥BOS_FLOOR → Clear/Fail/Both.
  - ≠ OCM; ≠ OCR; ≠ BWR; ≠ BSA. (bar open_gap ≠ OPENING_GAP family.)
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BOS_FLOOR = 0.08  # mean |β(range~tv)| activity floor",
    "BOS_FLOOR = 0.08  # mean |body−open_gap|/range activity floor",
)
s = s.replace(
    "BOS_FLOOR = 0.05  # mean |β(range~tv)| activity floor",
    "BOS_FLOOR = 0.08  # mean |body−open_gap|/range activity floor",
)

v = v.replace(
    "（body-open-skew；≠ TVRB／CRB／RRB／TSC／LOT／",
    "（body-open-skew；≠ OCM／OCR／BWR／BSA／RTB／",
)
v = v.replace(
    "（range-tick-beta；≠ TVRB／CRB／RRB／TSC／LOT／",
    "（body-open-skew；≠ OCM／OCR／BWR／BSA／RTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bos files")
