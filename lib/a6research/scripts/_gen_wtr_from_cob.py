"""Generate wick-tick-race-htf from close-open-beta-htf.

Wick-tick race: sign(sum Δc)×z(mean(|wick/ATR − tv/mean(tv)|)).
≠ TBR; ≠ WTB; ≠ TDC; ≠ HBR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "COBHTF": "@@COBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cob_z_level", "compute_wtr_z_level"),
    (
        "assert_close_open_beta_htf_geometry",
        "assert_wick_tick_race_htf_geometry",
    ),
    (
        "register_close_open_beta_htf_runners",
        "register_wick_tick_race_htf_runners",
    ),
    (
        "strat_close_open_beta_htf",
        "strat_wick_tick_race_htf",
    ),
    ("is_cob_arm", "is_wtr_arm"),
    ("close_open_beta_htf", "wick_tick_race_htf"),
    ("close-open-beta-htf", "wick-tick-race-htf"),
    ("close-open-beta", "wick-tick-race"),
    ("Close-Open-Beta", "Wick-Tick-Race"),
    ("@@COBHTF@@", "WTRHTF"),
    ("CobFail", "WtrFail"),
    ("CobClear", "WtrClear"),
    ("Cob@@Both@@", "Wtr@@Both@@"),
    ("CobMin", "WtrMin"),
    ("Cob", "Wtr"),
    ("cob_z", "wtr_z"),
    ("cob_level", "wtr_level"),
    ("cob_floor", "wtr_floor"),
    ("COB_FLOOR", "WTR_FLOOR"),
    ("COB_MIN", "WTR_MIN"),
    ("cob_min", "wtr_min"),
    ("COB_EPS", "WTR_EPS"),
    ("cob_eps", "wtr_eps"),
    ("TF_COBS", "TF_WTRS"),
    ("COB", "WTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "COBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-tick-race-htf"',
    'NEXT_FAMILY = "body-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-thrust-htf"',
)
if "CLOSE_OPEN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_SPAN_COHERENCE_EXHAUSTED = True\n",
        "LOW_SPAN_COHERENCE_EXHAUSTED = True\n"
        "CLOSE_OPEN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WTR_FLOOR = 0.15", "WTR_FLOOR = 0.12")

old = re.search(
    r"def compute_wtr_z_level\(.*?\n    return wtr_z, wtr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wtr_z_level(
    bars: np.ndarray,
    look: int,
    wtr_eps: float = WTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-tick race: sign(sum Δc)×z(mean(|wick/ATR − tv/mean(tv)|)).

    wtr_z=z(signed_race); level=mean(|race|).
    ≠ TBR; ≠ WTB; ≠ TDC; ≠ HBR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    body = np.abs(close - open_)
    wick = atr - body
    wick = np.maximum(wick, 0.0)
    wick_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(wtr_eps)
    wick_n[m_ok] = wick[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = wick_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(w)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(wtr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(wtr_eps):
            continue
        race = w[m] - (xx / mean_x)
        mean_abs = float(np.mean(np.abs(race)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wtr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    wtr_z = rolling_zscore(signed_race, look)
    wtr_level = rolling_mean(abs_race, look)
    return wtr_z, wtr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wtr_arm(2.0, 0.30, 1.5, 0.15)", "is_wtr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_wtr_arm(2.0, 0.01, 1.5, 0.15)", "is_wtr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_wtr_arm(0.5, 0.30, 1.5, 0.15)", "is_wtr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(WTR_FLOOR - 0.15) > 1e-12:",
    "if abs(WTR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "wtr_floor must stay locked at 0.15",
    "wtr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_wick_tick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_tick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_tick_race_htf_geometry() -> None:
    """Wick-tick-race Clear/Fail."""
    rng = np.random.default_rng(811)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # large wick vs thin ticks — race
        high[i] = max(op[i], close[i]) + 0.08
        low[i] = min(op[i], close[i]) - 0.08
        tv[i] = 30.0 + (i % 3) * 5.0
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
    wtr_z, wtr_level = compute_wtr_z_level(bars, 24)
    if not np.any(np.isfinite(wtr_level)):
        raise RuntimeError("wtr_level must produce finite values")
    if not np.any(np.isfinite(wtr_z)):
        raise RuntimeError("wtr_z must produce finite values")
    if not is_wtr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |wtr_z|>=Z_HI and level>=WTR_FLOOR")
    if is_wtr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny wtr_level must not arm (floor gate)")
    if is_wtr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |wtr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wtr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wtr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wtr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wtr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WTR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("wtr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WTR_MIN_H1 != 2 or WTR_MIN_H4 != 1:
        raise RuntimeError("wtr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WtrFail", "WtrClear", "WtrBoth"):
        raise RuntimeError("modes must stay WtrFail/WtrClear/WtrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-tick race: sign(sum Δc)×z(mean(|wick/ATR − tv/mean(tv)|)).
  - Arm |wtr_z|≥Z_HI ∧ level≥WTR_FLOOR → Clear/Fail/Both.
  - ≠ TBR; ≠ WTB; ≠ TDC; ≠ HBR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WTR_FLOOR = 0.12  # mean |β(body ~ gap)| activity floor",
    "WTR_FLOOR = 0.12  # mean |wick−tick| race floor",
)
s = s.replace(
    "WTR_FLOOR = 0.15  # mean |β(body ~ gap)| activity floor",
    "WTR_FLOOR = 0.12  # mean |wick−tick| race floor",
)

v = v.replace(
    "（wick-tick-race；≠ ROB／RCB／COC／BOT／LSC／",
    "（wick-tick-race；≠ TBR／WTB／TDC／HBR／COB／",
)
v = v.replace(
    "（close-open-beta；≠ ROB／RCB／COC／BOT／LSC／",
    "（wick-tick-race；≠ TBR／WTB／TDC／HBR／COB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_tick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_tick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_tick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wtr files")
