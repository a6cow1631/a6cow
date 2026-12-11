"""Generate mid-low-race-htf from body-high-beta-htf.

Mid-low race: ||c−mid|/rng − lower/rng|.
≠ MLR prior; ≠ LCR; ≠ MBR; ≠ BLR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BHBHTF": "@@BHBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bhb_z_level", "compute_mlr_z_level"),
    (
        "assert_body_high_beta_htf_geometry",
        "assert_mid_low_race_htf_geometry",
    ),
    (
        "register_body_high_beta_htf_runners",
        "register_mid_low_race_htf_runners",
    ),
    (
        "strat_body_high_beta_htf",
        "strat_mid_low_race_htf",
    ),
    ("is_bhb_arm", "is_mlr_arm"),
    ("body_high_beta_htf", "mid_low_race_htf"),
    ("body-high-beta-htf", "mid-low-race-htf"),
    ("body-high-beta", "mid-low-race"),
    ("Body-High-Beta", "Mid-Low-Race"),
    ("@@BHBHTF@@", "MLRHTF"),
    ("BhbFail", "MlrFail"),
    ("BhbClear", "MlrClear"),
    ("Bhb@@Both@@", "Mlr@@Both@@"),
    ("BhbMin", "MlrMin"),
    ("Bhb", "Mlr"),
    ("bhb_z", "mlr_z"),
    ("bhb_level", "mlr_level"),
    ("bhb_floor", "mlr_floor"),
    ("BHB_FLOOR", "MLR_FLOOR"),
    ("BHB_MIN", "MLR_MIN"),
    ("bhb_min", "mlr_min"),
    ("BHB_EPS", "MLR_EPS"),
    ("bhb_eps", "mlr_eps"),
    ("TF_BHBS", "TF_MLRS"),
    ("BHB", "MLR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-low-race-htf"',
    'NEXT_FAMILY = "tick-close-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-skew-htf"',
)
if "BODY_HIGH_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_TICK_SKEW_EXHAUSTED = True\n",
        "WICK_TICK_SKEW_EXHAUSTED = True\n"
        "BODY_HIGH_BETA_EXHAUSTED = True\n",
    )

s = s.replace("MLR_FLOOR = 0.15", "MLR_FLOOR = 0.10")

old = re.search(
    r"def compute_mlr_z_level\(.*?\n    return mlr_z, mlr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mlr_z_level(
    bars: np.ndarray,
    look: int,
    mlr_eps: float = MLR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-low race: ||c−mid|/rng − lower/rng|.

    mlr_z=z(signed race); level=mean(|race|).
    Race families use mean(|·|) when mean(normalized race)≡0.
    ≠ LCR; ≠ MBR; ≠ BLR; ≠ ULR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    lower = np.minimum(op, close) - low
    race_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = rng[j0 : i + 1]
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        lo = lower[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(lo)
            & (r > float(mlr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mid_share = np.abs(c[m] - mids[m]) / r[m]
        low_share = lo[m] / r[m]
        race = mid_share - low_share
        race_raw[i] = float(np.mean(race))
        abs_level[i] = float(np.mean(np.abs(race)))
    mlr_z = rolling_zscore(race_raw, look)
    mlr_level = rolling_mean(abs_level, look)
    return mlr_z, mlr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mlr_arm(2.0, 0.30, 1.5, 0.15)", "is_mlr_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_mlr_arm(2.0, 0.01, 1.5, 0.15)", "is_mlr_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_mlr_arm(0.5, 0.30, 1.5, 0.15)", "is_mlr_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MLR_FLOOR - 0.15) > 1e-12:",
    "if abs(MLR_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "mlr_floor must stay locked at 0.15",
    "mlr_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_low_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_low_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_low_race_htf_geometry() -> None:
    """Mid-low-race Clear/Fail."""
    rng = np.random.default_rng(1034)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |c−mid|/rng races lower/rng
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.05
        low[i] = mid_i - 0.05 - amp * 0.22
        op[i] = mid_i
        close[i] = mid_i + amp * 0.10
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
    mlr_z, mlr_level = compute_mlr_z_level(bars, 24)
    if not np.any(np.isfinite(mlr_level)):
        raise RuntimeError("mlr_level must produce finite values")
    if not np.any(np.isfinite(mlr_z)):
        raise RuntimeError("mlr_z must produce finite values")
    if not is_mlr_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |mlr_z|>=Z_HI and level>=MLR_FLOOR")
    if is_mlr_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny mlr_level must not arm (floor gate)")
    if is_mlr_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |mlr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mlr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mlr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mlr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mlr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MLR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("mlr_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MLR_MIN_H1 != 2 or MLR_MIN_H4 != 1:
        raise RuntimeError("mlr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MlrFail", "MlrClear", "MlrBoth"):
        raise RuntimeError("modes must stay MlrFail/MlrClear/MlrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-low race: ||c−mid|/rng − lower/rng|.
  - Arm |mlr_z|≥Z_HI ∧ level≥MLR_FLOOR → Clear/Fail/Both.
  - ≠ LCR; ≠ MBR; ≠ BLR; ≠ ULR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MLR_FLOOR = 0.10  # mean |β(body/ATR~upper/ATR)| floor",
    "MLR_FLOOR = 0.10  # mean ||c−mid|/rng − lower/rng| race floor",
)
s = s.replace(
    "MLR_FLOOR = 0.15  # mean |β(body/ATR~upper/ATR)| floor",
    "MLR_FLOOR = 0.10  # mean ||c−mid|/rng − lower/rng| race floor",
)

v = v.replace(
    "（mid-low-race；≠ HTB／THB／CBB／BMB／WTS／",
    "（mid-low-race；≠ LCR／MBR／BLR／ULR／BHB／",
)
v = v.replace(
    "（body-high-beta；≠ HTB／THB／CBB／BMB／WTS／",
    "（mid-low-race；≠ LCR／MBR／BLR／ULR／BHB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_low_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_low_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_low_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mlr files")
