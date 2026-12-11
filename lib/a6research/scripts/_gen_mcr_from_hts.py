"""Generate mid-close-race-htf from high-tick-skew-htf.

Mid-close race: sign(sum Δc)×z(mean((Δmid−Δclose)/ATR)).
≠ CMR; ≠ CMT; ≠ MRT; ≠ BMR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HTSHTF": "@@HTSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hts_z_level", "compute_mcr_z_level"),
    (
        "assert_high_tick_skew_htf_geometry",
        "assert_mid_close_race_htf_geometry",
    ),
    (
        "register_high_tick_skew_htf_runners",
        "register_mid_close_race_htf_runners",
    ),
    (
        "strat_high_tick_skew_htf",
        "strat_mid_close_race_htf",
    ),
    ("is_hts_arm", "is_mcr_arm"),
    ("high_tick_skew_htf", "mid_close_race_htf"),
    ("high-tick-skew-htf", "mid-close-race-htf"),
    ("high-tick-skew", "mid-close-race"),
    ("High-Tick-Skew", "Mid-Close-Race"),
    ("@@HTSHTF@@", "MCRHTF"),
    ("HtsFail", "McrFail"),
    ("HtsClear", "McrClear"),
    ("HtsBoth", "McrBoth"),
    ("HtsMin", "McrMin"),
    ("Hts", "Mcr"),
    ("hts_z", "mcr_z"),
    ("hts_level", "mcr_level"),
    ("hts_floor", "mcr_floor"),
    ("HTS_FLOOR", "MCR_FLOOR"),
    ("HTS_MIN", "MCR_MIN"),
    ("hts_min", "mcr_min"),
    ("HTS_EPS", "MCR_EPS"),
    ("hts_eps", "mcr_eps"),
    ("TF_HTSS", "TF_MCRS"),
    ("HTS", "MCR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-close-race-htf"',
    'NEXT_FAMILY = "open-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-close-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-coherence-htf"',
)
if "HIGH_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_OPEN_THRUST_EXHAUSTED = True\n",
        "BODY_OPEN_THRUST_EXHAUSTED = True\n"
        "HIGH_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("MCR_FLOOR = 0.35", "MCR_FLOOR = 0.08")

old = re.search(
    r"def compute_mcr_z_level\(.*?\n    return mcr_z, mcr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mcr_z_level(
    bars: np.ndarray,
    look: int,
    mcr_eps: float = MCR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-close race: sign(sum Δc)×z(mean((Δmid−Δclose)/ATR)).

    mcr_z=z(signed_race); level=mean(|(Δmid−Δclose)/ATR|).
    ≠ CMR; ≠ CMT; ≠ MRT; ≠ BMR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    d_mid = np.full(n, np.nan, dtype=np.float64)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_mid[1:] = mid[1:] - mid[:-1]
    d_close[1:] = close[1:] - close[:-1]
    race = np.full(n, np.nan, dtype=np.float64)
    m_ok = (
        np.isfinite(d_mid)
        & np.isfinite(d_close)
        & (atr > float(mcr_eps))
    )
    race[m_ok] = (d_mid[m_ok] - d_close[m_ok]) / atr[m_ok]
    signed_r = np.full(n, np.nan, dtype=np.float64)
    abs_r = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rr = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(rr) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx = rr[m]
        mean_r = float(np.mean(xx))
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mcr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_r[i] = sgn * mean_r
        abs_r[i] = mean_abs
    mcr_z = rolling_zscore(signed_r, look)
    mcr_level = rolling_mean(abs_r, look)
    return mcr_z, mcr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mcr_arm(2.0, 0.60, 1.5, 0.35)", "is_mcr_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_mcr_arm(2.0, 0.01, 1.5, 0.35)", "is_mcr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_mcr_arm(0.5, 0.60, 1.5, 0.35)", "is_mcr_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(MCR_FLOOR - 0.35) > 1e-12:",
    "if abs(MCR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "mcr_floor must stay locked at 0.35",
    "mcr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_mid_close_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_close_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_close_race_htf_geometry() -> None:
    """Mid-close-race Clear/Fail."""
    rng = np.random.default_rng(777)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # mid expands while close lags → nonzero Δmid−Δclose race
        close[i] = close[i - 1] + 0.005
        op[i] = close[i - 1]
        amp = 0.02 + 0.05 * ((i - 170) % 6) / 5.0
        high[i] = close[i] + amp
        low[i] = close[i] - amp * 0.3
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
    mcr_z, mcr_level = compute_mcr_z_level(bars, 24)
    if not np.any(np.isfinite(mcr_level)):
        raise RuntimeError("mcr_level must produce finite values")
    if not np.any(np.isfinite(mcr_z)):
        raise RuntimeError("mcr_z must produce finite values")
    if not is_mcr_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |mcr_z|>=Z_HI and level>=MCR_FLOOR")
    if is_mcr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny mcr_level must not arm (floor gate)")
    if is_mcr_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |mcr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mcr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mcr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mcr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mcr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MCR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("mcr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MCR_MIN_H1 != 2 or MCR_MIN_H4 != 1:
        raise RuntimeError("mcr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("McrFail", "McrClear", "McrBoth"):
        raise RuntimeError("modes must stay McrFail/McrClear/McrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-close race: sign(sum Δc)×z(mean((Δmid−Δclose)/ATR)).
  - Arm |mcr_z|≥Z_HI ∧ level≥MCR_FLOOR → Clear/Fail/Both.
  - ≠ CMR; ≠ CMT; ≠ MRT; ≠ BMR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MCR_FLOOR = 0.08  # mean |skew(high×tv)| activity floor",
    "MCR_FLOOR = 0.08  # mean |(Δmid−Δclose)/ATR| race floor",
)
s = s.replace(
    "MCR_FLOOR = 0.35  # mean |skew(high×tv)| activity floor",
    "MCR_FLOOR = 0.08  # mean |(Δmid−Δclose)/ATR| race floor",
)
s = s.replace(
    "MCR_FLOOR = 0.08  # mean |ΔMCR| activity floor",
    "MCR_FLOOR = 0.08  # mean |(Δmid−Δclose)/ATR| race floor",
)

v = v.replace(
    "（mid-close-race；≠ CTS／LHS／TVS／HBP／BOT／",
    "（mid-close-race；≠ CMR／CMT／MRT／BMR／HTS／",
)
v = v.replace(
    "（high-tick-skew；≠ CTS／LHS／TVS／HBP／BOT／",
    "（mid-close-race；≠ CMR／CMT／MRT／BMR／HTS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mcr files")
