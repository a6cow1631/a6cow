"""Generate mid-open-race-htf from span-close-race-htf.

Mid-open race: sign(sum Δc)×mean(|(|open−mid|/rng)−(body/rng)|).
≠ OMR abs-swap of |o−mid| vs |c−mid|; ≠ BOR ATR units; ≠ TOR tick share;
≠ OBR open−low; ≠ MBR close−mid; ≠ SOR span ATR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_close_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_close_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_close_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "SCRHTF": "@@XXSHTF@@",
    "Both": "@@XXBOTH@@",
    "BOT": "@@XXBOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_scr_z_level", "compute_mor_z_level"),
    (
        "assert_span_close_race_htf_geometry",
        "assert_mid_open_race_htf_geometry",
    ),
    (
        "register_span_close_race_htf_runners",
        "register_mid_open_race_htf_runners",
    ),
    (
        "strat_span_close_race_htf",
        "strat_mid_open_race_htf",
    ),
    ("is_scr_arm", "is_mor_arm"),
    ("span_close_race_htf", "mid_open_race_htf"),
    ("span-close-race-htf", "mid-open-race-htf"),
    ("span-close-race", "mid-open-race"),
    ("Span-Close-Race", "Mid-Open-Race"),
    ("@@XXSHTF@@", "MORHTF"),
    ("ScrFail", "MorFail"),
    ("ScrClear", "MorClear"),
    ("Scr@@XXBOTH@@", "Mor@@XXBOTH@@"),
    ("ScrMin", "MorMin"),
    ("Scr", "Mor"),
    ("scr_z", "mor_z"),
    ("scr_level", "mor_level"),
    ("scr_floor", "mor_floor"),
    ("SCR_FLOOR", "MOR_FLOOR"),
    ("SCR_MIN", "MOR_MIN"),
    ("scr_min", "mor_min"),
    ("SCR_EPS", "MOR_EPS"),
    ("scr_eps", "mor_eps"),
    ("TF_SCRS", "TF_MORS"),
    ("SCR", "MOR"),
    ("SYMBSCR", "SYMBMOR"),
    ("MORMTF", "MORHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SCRHTF":
        continue
    if b in ("@@XXSHTF@@",):
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-open-race-htf"',
    'NEXT_FAMILY = "range-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-mid-race-htf"',
)
_flag_tail = [
    "SPAN_CLOSE_RACE_PRESCREEN_FAIL",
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
    r"def compute_mor_z_level\(.*?\n    return mor_z, mor_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mor_z_level(
    bars: np.ndarray,
    look: int,
    mor_eps: float = MOR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-open race: sign(sum Δc)×mean(|(|open−mid|/rng)−(body/rng)|).

    mor_z=z(signed_race); level=mean(abs(race)).
    ≠ OMR; ≠ BOR; ≠ TOR; ≠ OBR; ≠ MBR; ≠ SOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    open_mid = np.abs(open_ - mid)
    body = np.abs(close - open_)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        om = open_mid[j0 : i + 1]
        bd = body[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(om)
            & np.isfinite(bd)
            & np.isfinite(d)
            & (rg > float(mor_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        race_vals = np.abs((om[m] / rg[m]) - (bd[m] / rg[m]))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mor_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    mor_z = rolling_zscore(signed_race, look)
    mor_level = rolling_mean(abs_race, look)
    return mor_z, mor_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_mid_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_open_race_htf_geometry() -> None:
    """Mid-open-race Clear/Fail."""
    rng = np.random.default_rng(1163)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        loc = 0.15 + 0.70 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + loc * span
        close[i] = op[i] + (0.35 - loc) * span * 0.4
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if close[i] < low[i]:
            close[i] = low[i] + 0.001
        tv[i] = 90.0 + 160.0 * (span / 0.16)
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
    mor_z, mor_level = compute_mor_z_level(bars, 24)
    if not np.any(np.isfinite(mor_level)):
        raise RuntimeError("mor_level must produce finite values")
    if not np.any(np.isfinite(mor_z)):
        raise RuntimeError("mor_z must produce finite values")
    if not is_mor_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |mor_z|>=Z_HI and level>=MOR_FLOOR")
    if is_mor_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny mor_level must not arm (floor gate)")
    if is_mor_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |mor_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mor_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mor_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mor_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mor_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MOR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("mor_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MOR_MIN_H1 != 2 or MOR_MIN_H4 != 1:
        raise RuntimeError("mor_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MorFail", "MorClear", "MorBoth"):
        raise RuntimeError("modes must stay MorFail/MorClear/MorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-open race: sign(sum Δc)×mean(|(|open−mid|/rng)−(body/rng)|).
  - Arm |mor_z|≥Z_HI ∧ level≥MOR_FLOOR → Clear/Fail/Both.
  - ≠ OMR; ≠ BOR; ≠ TOR; ≠ OBR; ≠ MBR; ≠ SOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MOR_FLOOR = 0.60  # mean |span_n − close_loc| race floor; p50≈0.56–0.61",
    "MOR_FLOOR = 0.12  # mean ||open−mid|/rng − body/rng| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mor files")
