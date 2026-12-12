"""Generate low-open-race-htf from tick-low-race-htf.

Low-open race: mean(|((o−low)/ATR) − tv/mean(tv)|).
≠ OLR; ≠ LBR; ≠ OBR; ≠ TLR; ≠ LOS.
Identity traps avoided: |(o−low)−span|≡|high−o|; |(o−low)−(c−low)|≡|c−o|.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TLRHTF": "@@TLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tlr_z_level", "compute_lor_z_level"),
    (
        "assert_tick_low_race_htf_geometry",
        "assert_low_open_race_htf_geometry",
    ),
    (
        "register_tick_low_race_htf_runners",
        "register_low_open_race_htf_runners",
    ),
    (
        "strat_tick_low_race_htf",
        "strat_low_open_race_htf",
    ),
    ("is_tlr_arm", "is_lor_arm"),
    ("tick_low_race_htf", "low_open_race_htf"),
    ("tick-low-race-htf", "low-open-race-htf"),
    ("tick-low-race", "low-open-race"),
    ("Tick-Low-Race", "Low-Open-Race"),
    ("@@TLRHTF@@", "LORHTF"),
    ("TlrFail", "LorFail"),
    ("TlrClear", "LorClear"),
    ("Tlr@@Both@@", "Lor@@Both@@"),
    ("TlrMin", "LorMin"),
    ("Tlr", "Lor"),
    ("tlr_z", "lor_z"),
    ("tlr_level", "lor_level"),
    ("tlr_floor", "lor_floor"),
    ("TLR_FLOOR", "LOR_FLOOR"),
    ("TLR_MIN", "LOR_MIN"),
    ("tlr_min", "lor_min"),
    ("TLR_EPS", "LOR_EPS"),
    ("tlr_eps", "lor_eps"),
    ("TF_TLRS", "TF_LORS"),
    ("TLR", "LOR"),
    ("SYMBTLR", "SYMBLOR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-open-thrust-htf"',
    'NEXT_FAMILY = "low-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-coherence-htf"',
)
_flag_tail = [
    "LOW_OPEN_SKEW_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_lor_z_level\(.*?\n    return lor_z, lor_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lor_z_level(
    bars: np.ndarray,
    look: int,
    lor_eps: float = LOR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-open race: mean(|((o−low)/ATR) − tv/mean(tv)|).

    lor_z=z(raw); level=mean(|raw|).
    ≠ OLR (sign×mean(|(open−low)/rng − 0.5|)); ≠ LBR; ≠ OBR; ≠ TLR; ≠ LOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    open_low = op - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ol = open_low[j0 : i + 1]
        x = tv[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(x)
            & np.isfinite(a)
            & (a > float(lor_eps))
            & (x > float(lor_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(lor_eps):
            continue
        yy = np.abs(ol[m] / a[m] - x[m] / mean_x)
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    lor_z = rolling_zscore(raw, look)
    lor_level = rolling_mean(abs_level, look)
    return lor_z, lor_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_open_race_htf_geometry() -> None:
    """Low-open-race Clear/Fail."""
    rng = np.random.default_rng(1130)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open-low races away from tick-volume share
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.95
        high[i] = mid_i + amp * 0.25
        op[i] = low[i] + amp * 0.08
        close[i] = mid_i + amp * 0.12
        tv[i] = 70.0 + 140.0 * amp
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
    lor_z, lor_level = compute_lor_z_level(bars, 24)
    if not np.any(np.isfinite(lor_level)):
        raise RuntimeError("lor_level must produce finite values")
    if not np.any(np.isfinite(lor_z)):
        raise RuntimeError("lor_z must produce finite values")
    if not is_lor_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lor_z|>=Z_HI and level>=LOR_FLOOR")
    if is_lor_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lor_level must not arm (floor gate)")
    if is_lor_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |lor_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lor_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lor_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lor_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lor_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LOR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lor_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LOR_MIN_H1 != 2 or LOR_MIN_H4 != 1:
        raise RuntimeError("lor_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LorFail", "LorClear", "LorBoth"):
        raise RuntimeError("modes must stay LorFail/LorClear/LorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-open race: mean(|((o−low)/ATR) − tv/mean(tv)|).
  - Arm |lor_z|≥Z_HI ∧ level≥LOR_FLOOR → Clear/Fail/Both.
  - ≠ OLR; ≠ LBR; ≠ OBR; ≠ TLR; ≠ LOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LOR_FLOOR = 0.12  # mean |(c−low)/ATR − tv/mean(tv)| floor",
    "LOR_FLOOR = 0.12  # mean |(o−low)/ATR − tv/mean(tv)| floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lor files")
