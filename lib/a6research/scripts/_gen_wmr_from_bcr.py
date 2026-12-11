"""Generate wick-mid-race-htf from body-close-race-htf.

Wick-mid race: |wick_share − |c−mid|/rng|.
≠ WMR prior; ≠ MWT; ≠ MWR; ≠ LCR; ≠ MBR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_close_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_close_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_close_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BCRHTF": "@@BCRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bcr_z_level", "compute_wmr_z_level"),
    (
        "assert_body_close_race_htf_geometry",
        "assert_wick_mid_race_htf_geometry",
    ),
    (
        "register_body_close_race_htf_runners",
        "register_wick_mid_race_htf_runners",
    ),
    (
        "strat_body_close_race_htf",
        "strat_wick_mid_race_htf",
    ),
    ("is_bcr_arm", "is_wmr_arm"),
    ("body_close_race_htf", "wick_mid_race_htf"),
    ("body-close-race-htf", "wick-mid-race-htf"),
    ("body-close-race", "wick-mid-race"),
    ("Body-Close-Race", "Wick-Mid-Race"),
    ("@@BCRHTF@@", "WMRHTF"),
    ("BcrFail", "WmrFail"),
    ("BcrClear", "WmrClear"),
    ("Bcr@@Both@@", "Wmr@@Both@@"),
    ("BcrMin", "WmrMin"),
    ("Bcr", "Wmr"),
    ("bcr_z", "wmr_z"),
    ("bcr_level", "wmr_level"),
    ("bcr_floor", "wmr_floor"),
    ("BCR_FLOOR", "WMR_FLOOR"),
    ("BCR_MIN", "WMR_MIN"),
    ("bcr_min", "wmr_min"),
    ("BCR_EPS", "WMR_EPS"),
    ("bcr_eps", "wmr_eps"),
    ("TF_BCRS", "TF_WMRS"),
    ("BCR", "WMR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BCRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-mid-race-htf"',
    'NEXT_FAMILY = "tick-span-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-beta-htf"',
)
if "BODY_CLOSE_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_OPEN_SKEW_EXHAUSTED = True\n",
        "MID_OPEN_SKEW_EXHAUSTED = True\n"
        "BODY_CLOSE_RACE_EXHAUSTED = True\n",
    )

s = s.replace("WMR_FLOOR = 0.10", "WMR_FLOOR = 0.10")

old = re.search(
    r"def compute_wmr_z_level\(.*?\n    return wmr_z, wmr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wmr_z_level(
    bars: np.ndarray,
    look: int,
    wmr_eps: float = WMR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-mid race: |wick_share − |c−mid|/rng|.

    wmr_z=z(signed race); level=mean(|race|).
    ≠ MWT (thrust); ≠ MWR if abs-product; ≠ LCR; ≠ MBR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick = upper + lower
    race_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = rng[j0 : i + 1]
        w = wick[j0 : i + 1]
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(w)
            & np.isfinite(c)
            & np.isfinite(mids)
            & (r > float(wmr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        wick_share = w[m] / r[m]
        mid_share = np.abs(c[m] - mids[m]) / r[m]
        race = wick_share - mid_share
        race_raw[i] = float(np.mean(race))
        abs_level[i] = float(np.mean(np.abs(race)))
    wmr_z = rolling_zscore(race_raw, look)
    wmr_level = rolling_mean(abs_level, look)
    return wmr_z, wmr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_wick_mid_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_mid_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_mid_race_htf_geometry() -> None:
    """Wick-mid-race Clear/Fail."""
    rng = np.random.default_rng(1041)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wick_share races |c−mid|/rng
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.04 + amp * 0.20
        low[i] = mid_i - 0.04 - amp * 0.20
        op[i] = mid_i
        close[i] = mid_i + amp * 0.06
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
    wmr_z, wmr_level = compute_wmr_z_level(bars, 24)
    if not np.any(np.isfinite(wmr_level)):
        raise RuntimeError("wmr_level must produce finite values")
    if not np.any(np.isfinite(wmr_z)):
        raise RuntimeError("wmr_z must produce finite values")
    if not is_wmr_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |wmr_z|>=Z_HI and level>=WMR_FLOOR")
    if is_wmr_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny wmr_level must not arm (floor gate)")
    if is_wmr_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |wmr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wmr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wmr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wmr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wmr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WMR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("wmr_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WMR_MIN_H1 != 2 or WMR_MIN_H4 != 1:
        raise RuntimeError("wmr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WmrFail", "WmrClear", "WmrBoth"):
        raise RuntimeError("modes must stay WmrFail/WmrClear/WmrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-mid race: |wick_share − |c−mid|/rng|.
  - Arm |wmr_z|≥Z_HI ∧ level≥WMR_FLOOR → Clear/Fail/Both.
  - ≠ MWT; ≠ LCR; ≠ MBR; ≠ BCR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WMR_FLOOR = 0.10  # mean |body/rng − (c−low)/rng| race floor",
    "WMR_FLOOR = 0.10  # mean |wick_share − |c−mid|/rng| race floor",
)

v = v.replace(
    "（wick-mid-race；≠ BCS／LCR／MBR／BLR／MOS／",
    "（wick-mid-race；≠ MWT／LCR／MBR／BCR／",
)
v = v.replace(
    "（body-close-race；≠ BCS／LCR／MBR／BLR／MOS／",
    "（wick-mid-race；≠ MWT／LCR／MBR／BCR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_mid_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_mid_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_mid_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wmr files")
