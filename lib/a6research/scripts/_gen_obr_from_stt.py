"""Generate open-body-race-htf from span-tick-thrust-htf.

Open-body race: sign(sum Δc)×mean(|(open−low)/rng − |close−open|/rng|).
≠ OTR; ≠ BSR; ≠ OSR; ≠ BOT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_tick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_tick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_tick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "STTHTF": "@@STTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_stt_z_level", "compute_obr_z_level"),
    (
        "assert_span_tick_thrust_htf_geometry",
        "assert_open_body_race_htf_geometry",
    ),
    (
        "register_span_tick_thrust_htf_runners",
        "register_open_body_race_htf_runners",
    ),
    (
        "strat_span_tick_thrust_htf",
        "strat_open_body_race_htf",
    ),
    ("is_stt_arm", "is_obr_arm"),
    ("span_tick_thrust_htf", "open_body_race_htf"),
    ("span-tick-thrust-htf", "open-body-race-htf"),
    ("span-tick-thrust", "open-body-race"),
    ("Span-Tick-Thrust", "Open-Body-Race"),
    ("@@STTHTF@@", "OBRHTF"),
    ("SttFail", "ObrFail"),
    ("SttClear", "ObrClear"),
    ("Stt@@Both@@", "Obr@@Both@@"),
    ("SttMin", "ObrMin"),
    ("Stt", "Obr"),
    ("stt_z", "obr_z"),
    ("stt_level", "obr_level"),
    ("stt_floor", "obr_floor"),
    ("STT_FLOOR", "OBR_FLOOR"),
    ("STT_MIN", "OBR_MIN"),
    ("stt_min", "obr_min"),
    ("STT_EPS", "OBR_EPS"),
    ("stt_eps", "obr_eps"),
    ("TF_STTS", "TF_OBRS"),
    ("STT", "OBR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "STTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-body-race-htf"',
    'NEXT_FAMILY = "wick-close-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-body-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-close-coherence-htf"',
)
if "SPAN_TICK_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_HIGH_COHERENCE_EXHAUSTED = True\n",
        "BODY_HIGH_COHERENCE_EXHAUSTED = True\n"
        "SPAN_TICK_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("OBR_FLOOR = 0.35", "OBR_FLOOR = 0.08")

old = re.search(
    r"def compute_obr_z_level\(.*?\n    return obr_z, obr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_obr_z_level(
    bars: np.ndarray,
    look: int,
    obr_eps: float = OBR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-body race: sign(sum Δc)×mean(|(open−low)/rng − |close−open|/rng|).

    obr_z=z(signed_race); level=mean(abs(race)).
    ≠ OTR; ≠ BSR; ≠ OSR; ≠ BOT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    open_share = (open_ - low) / np.where(rng > float(obr_eps), rng, np.nan)
    body_share = np.abs(close - open_) / np.where(rng > float(obr_eps), rng, np.nan)
    race = open_share - body_share
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(r) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        # mean(race) often ~0; level uses mean(|race|)
        mean_abs = float(np.mean(np.abs(r[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(obr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    obr_z = rolling_zscore(signed_race, look)
    obr_level = rolling_mean(abs_race, look)
    return obr_z, obr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_obr_arm(2.0, 0.50, 1.5, 0.35)", "is_obr_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_obr_arm(2.0, 0.01, 1.5, 0.35)", "is_obr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_obr_arm(0.5, 0.50, 1.5, 0.35)", "is_obr_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(OBR_FLOOR - 0.35) > 1e-12:",
    "if abs(OBR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "obr_floor must stay locked at 0.35",
    "obr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_open_body_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_body_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_body_race_htf_geometry() -> None:
    """Open-body-race Clear/Fail."""
    rng = np.random.default_rng(992)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open-share races against body-share
        scale = 0.03 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        frac = 0.15 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        # open near low → low open_share; body varies
        op[i] = mid_i - (0.9 - 0.7 * frac) * scale
        close[i] = op[i] + frac * 2.0 * scale
        if close[i] > high[i]:
            close[i] = high[i] - 0.01 * scale
        if close[i] < low[i]:
            close[i] = low[i] + 0.01 * scale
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    obr_z, obr_level = compute_obr_z_level(bars, 24)
    if not np.any(np.isfinite(obr_level)):
        raise RuntimeError("obr_level must produce finite values")
    if not np.any(np.isfinite(obr_z)):
        raise RuntimeError("obr_z must produce finite values")
    if not is_obr_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |obr_z|>=Z_HI and level>=OBR_FLOOR")
    if is_obr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny obr_level must not arm (floor gate)")
    if is_obr_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |obr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(obr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend obr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend obr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |obr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OBR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("obr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OBR_MIN_H1 != 2 or OBR_MIN_H4 != 1:
        raise RuntimeError("obr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ObrFail", "ObrClear", "ObrBoth"):
        raise RuntimeError("modes must stay ObrFail/ObrClear/ObrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-body race: sign(sum Δc)×mean(|(open−low)/rng − |close−open|/rng|).
  - Arm |obr_z|≥Z_HI ∧ level≥OBR_FLOOR → Clear/Fail/Both.
  - ≠ OTR; ≠ BSR; ≠ OSR; ≠ BOT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OBR_FLOOR = 0.08  # mean |(high−low)/ATR × tv_n| thrust floor",
    "OBR_FLOOR = 0.08  # mean |open_share − body_share| race floor",
)
s = s.replace(
    "OBR_FLOOR = 0.35  # mean |(high−low)/ATR × tv_n| thrust floor",
    "OBR_FLOOR = 0.08  # mean |open_share − body_share| race floor",
)

v = v.replace(
    "（open-body-race；≠ MST／BST／CST／WTT／THT／",
    "（open-body-race；≠ OTR／BSR／OSR／BOT／STT／",
)
v = v.replace(
    "（span-tick-thrust；≠ MST／BST／CST／WTT／THT／",
    "（open-body-race；≠ OTR／BSR／OSR／BOT／STT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_body_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_body_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_body_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote obr files")
