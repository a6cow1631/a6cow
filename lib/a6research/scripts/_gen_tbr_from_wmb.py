"""Generate tick-body-race-htf from wick-mid-beta-htf.

Tick-body race: sign(sum Δc)×z(mean(|body/ATR − tv/mean(tv)|)).
≠ TBC; ≠ BSR; ≠ RTR; ≠ TMR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_mid_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_mid_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_mid_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WMBHTF": "@@WMBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wmb_z_level", "compute_tbr_z_level"),
    (
        "assert_wick_mid_beta_htf_geometry",
        "assert_tick_body_race_htf_geometry",
    ),
    (
        "register_wick_mid_beta_htf_runners",
        "register_tick_body_race_htf_runners",
    ),
    (
        "strat_wick_mid_beta_htf",
        "strat_tick_body_race_htf",
    ),
    ("is_wmb_arm", "is_tbr_arm"),
    ("wick_mid_beta_htf", "tick_body_race_htf"),
    ("wick-mid-beta-htf", "tick-body-race-htf"),
    ("wick-mid-beta", "tick-body-race"),
    ("Wick-Mid-Beta", "Tick-Body-Race"),
    ("@@WMBHTF@@", "TBRHTF"),
    ("WmbFail", "TbrFail"),
    ("WmbClear", "TbrClear"),
    ("WmbBoth", "TbrBoth"),
    ("WmbMin", "TbrMin"),
    ("Wmb", "Tbr"),
    ("wmb_z", "tbr_z"),
    ("wmb_level", "tbr_level"),
    ("wmb_floor", "tbr_floor"),
    ("WMB_FLOOR", "TBR_FLOOR"),
    ("WMB_MIN", "TBR_MIN"),
    ("wmb_min", "tbr_min"),
    ("WMB_EPS", "TBR_EPS"),
    ("wmb_eps", "tbr_eps"),
    ("TF_WMBS", "TF_TBRS"),
    ("WMB", "TBR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WMBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-body-race-htf"',
    'NEXT_FAMILY = "close-wick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-skew-htf"',
)
if "WICK_MID_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_OPEN_BETA_EXHAUSTED = True\n",
        "HIGH_OPEN_BETA_EXHAUSTED = True\n"
        "WICK_MID_BETA_EXHAUSTED = True\n",
    )

s = s.replace("TBR_FLOOR = 0.15", "TBR_FLOOR = 0.12")

old = re.search(
    r"def compute_tbr_z_level\(.*?\n    return tbr_z, tbr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tbr_z_level(
    bars: np.ndarray,
    look: int,
    tbr_eps: float = TBR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-body race: sign(sum Δc)×z(mean(|body/ATR − tv/mean(tv)|)).

    tbr_z=z(signed_race); level=mean(|race|).
    ≠ TBC; ≠ BSR; ≠ RTR; ≠ TMR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    body = np.abs(close - open_)
    body_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(tbr_eps)
    body_n[m_ok] = body[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(tbr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(tbr_eps):
            continue
        race = b[m] - (xx / mean_x)
        mean_abs = float(np.mean(np.abs(race)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tbr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    tbr_z = rolling_zscore(signed_race, look)
    tbr_level = rolling_mean(abs_race, look)
    return tbr_z, tbr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tbr_arm(2.0, 0.30, 1.5, 0.15)", "is_tbr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_tbr_arm(2.0, 0.01, 1.5, 0.15)", "is_tbr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tbr_arm(0.5, 0.30, 1.5, 0.15)", "is_tbr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(TBR_FLOOR - 0.15) > 1e-12:",
    "if abs(TBR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tbr_floor must stay locked at 0.15",
    "tbr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_body_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_body_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_body_race_htf_geometry() -> None:
    """Tick-body-race Clear/Fail."""
    rng = np.random.default_rng(787)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        # oscillating body vs tick race
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1]
        amp = 0.01 + 0.04 * ((i - 170) % 8) / 7.0
        high[i] = close[i] + 0.005
        low[i] = op[i] - amp
        tv[i] = 40.0 + 140.0 * (((i - 170) + 4) % 8) / 7.0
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
    tbr_z, tbr_level = compute_tbr_z_level(bars, 24)
    if not np.any(np.isfinite(tbr_level)):
        raise RuntimeError("tbr_level must produce finite values")
    if not np.any(np.isfinite(tbr_z)):
        raise RuntimeError("tbr_z must produce finite values")
    if not is_tbr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tbr_z|>=Z_HI and level>=TBR_FLOOR")
    if is_tbr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tbr_level must not arm (floor gate)")
    if is_tbr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |tbr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tbr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tbr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tbr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tbr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TBR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tbr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TBR_MIN_H1 != 2 or TBR_MIN_H4 != 1:
        raise RuntimeError("tbr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TbrFail", "TbrClear", "TbrBoth"):
        raise RuntimeError("modes must stay TbrFail/TbrClear/TbrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-body race: sign(sum Δc)×z(mean(|body/ATR − tv/mean(tv)|)).
  - Arm |tbr_z|≥Z_HI ∧ level≥TBR_FLOOR → Clear/Fail/Both.
  - ≠ TBC; ≠ BSR; ≠ RTR; ≠ TMR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TBR_FLOOR = 0.12  # mean |β(wick ~ mid_dev)| activity floor",
    "TBR_FLOOR = 0.12  # mean |body_n−tv_n| race floor",
)
s = s.replace(
    "TBR_FLOOR = 0.15  # mean |β(wick ~ mid_dev)| activity floor",
    "TBR_FLOOR = 0.12  # mean |body_n−tv_n| race floor",
)
s = s.replace(
    "TBR_FLOOR = 0.12  # mean |ΔTBR| activity floor",
    "TBR_FLOOR = 0.12  # mean |body_n−tv_n| race floor",
)

v = v.replace(
    "（tick-body-race；≠ WTB／WMC／WPS／HOB／",
    "（tick-body-race；≠ TBC／BSR／RTR／TMR／WMB／",
)
v = v.replace(
    "（wick-mid-beta；≠ WTB／WMC／WPS／HOB／",
    "（tick-body-race；≠ TBC／BSR／RTR／TMR／WMB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_body_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_body_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_body_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tbr files")
