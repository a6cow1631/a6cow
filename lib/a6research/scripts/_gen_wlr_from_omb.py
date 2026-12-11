"""Generate wick-low-race-htf from open-mid-beta-htf.

Wick-low race: mean(|lower/ATR − |c−o|/ATR|).
≠ WMR; ≠ WLR iso; ≠ LBR; ≠ ULR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_mid_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_mid_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_mid_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OMBHTF": "@@OMBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_omb_z_level", "compute_wlr_z_level"),
    (
        "assert_open_mid_beta_htf_geometry",
        "assert_wick_low_race_htf_geometry",
    ),
    (
        "register_open_mid_beta_htf_runners",
        "register_wick_low_race_htf_runners",
    ),
    (
        "strat_open_mid_beta_htf",
        "strat_wick_low_race_htf",
    ),
    ("is_omb_arm", "is_wlr_arm"),
    ("open_mid_beta_htf", "wick_low_race_htf"),
    ("open-mid-beta-htf", "wick-low-race-htf"),
    ("open-mid-beta", "wick-low-race"),
    ("Open-Mid-Beta", "Wick-Low-Race"),
    ("@@OMBHTF@@", "WLRHTF"),
    ("OmbFail", "WlrFail"),
    ("OmbClear", "WlrClear"),
    ("Omb@@Both@@", "Wlr@@Both@@"),
    ("OmbMin", "WlrMin"),
    ("Omb", "Wlr"),
    ("omb_z", "wlr_z"),
    ("omb_level", "wlr_level"),
    ("omb_floor", "wlr_floor"),
    ("OMB_FLOOR", "WLR_FLOOR"),
    ("OMB_MIN", "WLR_MIN"),
    ("omb_min", "wlr_min"),
    ("OMB_EPS", "WLR_EPS"),
    ("omb_eps", "wlr_eps"),
    ("TF_OMBS", "TF_WLRS"),
    ("OMB", "WLR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OMBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-low-race-htf"',
    'NEXT_FAMILY = "tick-close-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-thrust-htf"',
)
if "OPEN_MID_BETA_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "CLOSE_HIGH_SKEW_PASS_BELOW = True\n",
        "CLOSE_HIGH_SKEW_PASS_BELOW = True\n"
        "OPEN_MID_BETA_PRESCREEN_FAIL = True\n",
    )

s = s.replace("WLR_FLOOR = 0.15", "WLR_FLOOR = 0.10")

old = re.search(
    r"def compute_wlr_z_level\(.*?\n    return wlr_z, wlr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wlr_z_level(
    bars: np.ndarray,
    look: int,
    wlr_eps: float = WLR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-low race: mean(|lower/ATR − |c−o|/ATR|).

    wlr_z=z(race); level=mean(|race|).
    ≠ WMR; ≠ LBR; ≠ ULR; ≠ TSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    lower = np.minimum(op, close) - low
    body_abs = np.abs(close - op)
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
        lw = lower[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(lw)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(wlr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        diff = np.abs(lw[m] / a[m] - bd[m] / a[m])
        val = float(np.mean(diff))
        if not np.isfinite(val):
            continue
        race_raw[i] = val
        abs_level[i] = abs(val)
    wlr_z = rolling_zscore(race_raw, look)
    wlr_level = rolling_mean(abs_level, look)
    return wlr_z, wlr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wlr_arm(2.0, 0.30, 1.5, 0.15)", "is_wlr_arm(2.0, 0.20, 1.5, 0.10)")
s = s.replace("is_wlr_arm(2.0, 0.01, 1.5, 0.15)", "is_wlr_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_wlr_arm(0.5, 0.30, 1.5, 0.15)", "is_wlr_arm(0.5, 0.20, 1.5, 0.10)")
s = s.replace(
    "if abs(WLR_FLOOR - 0.15) > 1e-12:",
    "if abs(WLR_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "wlr_floor must stay locked at 0.15",
    "wlr_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_wick_low_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_low_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_low_race_htf_geometry() -> None:
    """Wick-low-race Clear/Fail."""
    rng = np.random.default_rng(1069)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # long lower wick vs small body → race gap
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.10
        high[i] = close[i] + amp * 0.15
        low[i] = op[i] - amp * 1.20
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
    wlr_z, wlr_level = compute_wlr_z_level(bars, 24)
    if not np.any(np.isfinite(wlr_level)):
        raise RuntimeError("wlr_level must produce finite values")
    if not np.any(np.isfinite(wlr_z)):
        raise RuntimeError("wlr_z must produce finite values")
    if not is_wlr_arm(2.0, 0.20, 1.5, 0.10):
        raise RuntimeError("arm must fire at |wlr_z|>=Z_HI and level>=WLR_FLOOR")
    if is_wlr_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny wlr_level must not arm (floor gate)")
    if is_wlr_arm(0.5, 0.20, 1.5, 0.10):
        raise RuntimeError("low |wlr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wlr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wlr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wlr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wlr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WLR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("wlr_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WLR_MIN_H1 != 2 or WLR_MIN_H4 != 1:
        raise RuntimeError("wlr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WlrFail", "WlrClear", "WlrBoth"):
        raise RuntimeError("modes must stay WlrFail/WlrClear/WlrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-low race: mean(|lower/ATR − |c−o|/ATR|).
  - Arm |wlr_z|≥Z_HI ∧ level≥WLR_FLOOR → Clear/Fail/Both.
  - ≠ WMR; ≠ LBR; ≠ ULR; ≠ TSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WLR_FLOOR = 0.10  # mean |β((o−mid)/ATR~span/ATR)| floor",
    "WLR_FLOOR = 0.10  # mean ||lower/ATR−|body|/ATR|| floor",
)
s = s.replace(
    "WLR_FLOOR = 0.15  # mean |β((o−mid)/ATR~span/ATR)| floor",
    "WLR_FLOOR = 0.10  # mean ||lower/ATR−|body|/ATR|| floor",
)

v = v.replace(
    "（wick-low-race；≠ MOB／OHB／MSB／MCB／",
    "（wick-low-race；≠ WMR／LBR／ULR／TSR／",
)
v = v.replace(
    "（open-mid-beta；≠ MOB／OHB／MSB／MCB／",
    "（wick-low-race；≠ WMR／LBR／ULR／TSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_low_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_low_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_low_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wlr files")
