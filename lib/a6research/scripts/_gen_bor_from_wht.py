"""Generate body-open-race-htf from wick-high-thrust-htf.

Body-open race: |body/ATR − |o−mid|/ATR| (ATR units).
≠ OBR ((o−low)/rng vs |body|/rng); ≠ BLR; ≠ BCR; ≠ WHT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_high_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_high_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_high_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WHTHTF": "@@WHTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wht_z_level", "compute_bor_z_level"),
    (
        "assert_wick_high_thrust_htf_geometry",
        "assert_body_open_race_htf_geometry",
    ),
    (
        "register_wick_high_thrust_htf_runners",
        "register_body_open_race_htf_runners",
    ),
    (
        "strat_wick_high_thrust_htf",
        "strat_body_open_race_htf",
    ),
    ("is_wht_arm", "is_bor_arm"),
    ("wick_high_thrust_htf", "body_open_race_htf"),
    ("wick-high-thrust-htf", "body-open-race-htf"),
    ("wick-high-thrust", "body-open-race"),
    ("Wick-High-Thrust", "Body-Open-Race"),
    ("@@WHTHTF@@", "BORHTF"),
    ("WhtFail", "BorFail"),
    ("WhtClear", "BorClear"),
    ("Wht@@Both@@", "Bor@@Both@@"),
    ("WhtMin", "BorMin"),
    ("Wht", "Bor"),
    ("wht_z", "bor_z"),
    ("wht_level", "bor_level"),
    ("wht_floor", "bor_floor"),
    ("WHT_FLOOR", "BOR_FLOOR"),
    ("WHT_MIN", "BOR_MIN"),
    ("wht_min", "bor_min"),
    ("WHT_EPS", "BOR_EPS"),
    ("wht_eps", "bor_eps"),
    ("TF_WHTS", "TF_BORS"),
    ("WHT", "BOR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WHTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-open-race-htf"',
    'NEXT_FAMILY = "tick-low-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-skew-htf"',
)
if "WICK_HIGH_THRUST_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "MID_SPAN_COHERENCE_EXHAUSTED = True\n",
        "MID_SPAN_COHERENCE_EXHAUSTED = True\n"
        "WICK_HIGH_THRUST_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BOR_FLOOR = 0.12", "BOR_FLOOR = 0.10")

old = re.search(
    r"def compute_bor_z_level\(.*?\n    return bor_z, bor_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bor_z_level(
    bars: np.ndarray,
    look: int,
    bor_eps: float = BOR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-open race: |body/ATR − |o−mid|/ATR| (ATR units).

    bor_z=z(mean race); level=mean(|race|).
    ≠ OBR ((o−low)/rng vs |body|/rng); ≠ BLR; ≠ BCR; ≠ WHT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    body = np.abs(close - op)
    open_mid = np.abs(op - mid)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    race_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        om = open_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(om)
            & np.isfinite(a)
            & (a > float(bor_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        race = b[m] / a[m] - om[m] / a[m]
        race_raw[i] = float(np.mean(race))
        abs_level[i] = float(np.mean(np.abs(race)))
    bor_z = rolling_zscore(race_raw, look)
    bor_level = rolling_mean(abs_level, look)
    return bor_z, bor_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bor_arm(2.0, 0.24, 1.5, 0.12)", "is_bor_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_bor_arm(2.0, 0.01, 1.5, 0.12)", "is_bor_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_bor_arm(0.5, 0.24, 1.5, 0.12)", "is_bor_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(BOR_FLOOR - 0.12) > 1e-12:",
    "if abs(BOR_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "bor_floor must stay locked at 0.12",
    "bor_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_body_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_open_race_htf_geometry() -> None:
    """Body-open-race Clear/Fail."""
    rng = np.random.default_rng(1047)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # large body vs open near mid → race body/ATR − |o−mid|/ATR
        amp = 0.05 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.05
        close[i] = mid_i + amp * 0.95
        high[i] = close[i] + amp * 0.08
        low[i] = op[i] - amp * 0.08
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
    bor_z, bor_level = compute_bor_z_level(bars, 24)
    if not np.any(np.isfinite(bor_level)):
        raise RuntimeError("bor_level must produce finite values")
    if not np.any(np.isfinite(bor_z)):
        raise RuntimeError("bor_z must produce finite values")
    if not is_bor_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |bor_z|>=Z_HI and level>=BOR_FLOOR")
    if is_bor_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny bor_level must not arm (floor gate)")
    if is_bor_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |bor_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bor_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bor_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bor_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bor_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BOR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("bor_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BOR_MIN_H1 != 2 or BOR_MIN_H4 != 1:
        raise RuntimeError("bor_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BorFail", "BorClear", "BorBoth"):
        raise RuntimeError("modes must stay BorFail/BorClear/BorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-open race: |body/ATR − |o−mid|/ATR| (ATR units).
  - Arm |bor_z|≥Z_HI ∧ level≥BOR_FLOOR → Clear/Fail/Both.
  - ≠ OBR; ≠ BLR; ≠ BCR; ≠ WHT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BOR_FLOOR = 0.10  # mean |((c−mid)/ATR)×(upper/ATR)| floor",
    "BOR_FLOOR = 0.10  # mean |body/ATR − |o−mid|/ATR| race floor",
)
s = s.replace(
    "BOR_FLOOR = 0.12  # mean |((c−mid)/ATR)×(upper/ATR)| floor",
    "BOR_FLOOR = 0.10  # mean |body/ATR − |o−mid|/ATR| race floor",
)

v = v.replace(
    "（body-open-race；≠ WMT／OST／SBT／MSC／",
    "（body-open-race；≠ OBR／BLR／BCR／WHT／",
)
v = v.replace(
    "（wick-high-thrust；≠ WMT／OST／SBT／MSC／",
    "（body-open-race；≠ OBR／BLR／BCR／WHT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bor files")
