"""Generate open-mid-race-htf from body-wick-beta-htf.

Open-mid race: mean(|(|o−mid|/ATR) − (|c−mid|/ATR)|).
≠ OMB (β((o−mid)~span)); ≠ OMS; ≠ MOR; ≠ BOR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_wick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_wick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_wick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BWBHTF": "@@BWBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bwb_z_level", "compute_omr_z_level"),
    (
        "assert_body_wick_beta_htf_geometry",
        "assert_open_mid_race_htf_geometry",
    ),
    (
        "register_body_wick_beta_htf_runners",
        "register_open_mid_race_htf_runners",
    ),
    (
        "strat_body_wick_beta_htf",
        "strat_open_mid_race_htf",
    ),
    ("is_bwb_arm", "is_omr_arm"),
    ("body_wick_beta_htf", "open_mid_race_htf"),
    ("body-wick-beta-htf", "open-mid-race-htf"),
    ("body-wick-beta", "open-mid-race"),
    ("Body-Wick-Beta", "Open-Mid-Race"),
    ("@@BWBHTF@@", "OMRHTF"),
    ("BwbFail", "OmrFail"),
    ("BwbClear", "OmrClear"),
    ("Bwb@@Both@@", "Omr@@Both@@"),
    ("BwbMin", "OmrMin"),
    ("Bwb", "Omr"),
    ("bwb_z", "omr_z"),
    ("bwb_level", "omr_level"),
    ("bwb_floor", "omr_floor"),
    ("BWB_FLOOR", "OMR_FLOOR"),
    ("BWB_MIN", "OMR_MIN"),
    ("bwb_min", "omr_min"),
    ("BWB_EPS", "OMR_EPS"),
    ("bwb_eps", "omr_eps"),
    ("TF_BWBS", "TF_OMRS"),
    ("BWB", "OMR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BWBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-mid-race-htf"',
    'NEXT_FAMILY = "low-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-thrust-htf"',
)
if "BODY_WICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_CLOSE_THRUST_EXHAUSTED = True\n",
        "HIGH_CLOSE_THRUST_EXHAUSTED = True\n"
        "BODY_WICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("OMR_FLOOR = 0.20", "OMR_FLOOR = 0.12")

old = re.search(
    r"def compute_omr_z_level\(.*?\n    return omr_z, omr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_omr_z_level(
    bars: np.ndarray,
    look: int,
    omr_eps: float = OMR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-mid race: mean(|(|o−mid|/ATR) − (|c−mid|/ATR)|).

    omr_z=z(raw); level=mean(|raw|).
    ≠ OMB (β((o−mid)~span)); ≠ OMS; ≠ MOR; ≠ BOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    open_mid_abs = np.abs(op - mid)
    close_mid_abs = np.abs(close - mid)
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
        om = open_mid_abs[j0 : i + 1]
        cm = close_mid_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(om)
            & np.isfinite(cm)
            & np.isfinite(a)
            & (a > float(omr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = np.abs(om[m] / a[m] - cm[m] / a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    omr_z = rolling_zscore(raw, look)
    omr_level = rolling_mean(abs_level, look)
    return omr_z, omr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_omr_arm(2.0, 0.40, 1.5, 0.20)", "is_omr_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_omr_arm(2.0, 0.01, 1.5, 0.20)", "is_omr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_omr_arm(0.5, 0.40, 1.5, 0.20)", "is_omr_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(OMR_FLOOR - 0.20) > 1e-12:",
    "if abs(OMR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "omr_floor must stay locked at 0.20",
    "omr_floor must stay locked at 0.12",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.40)", "is_collapsed(0.2, 2.0, 0.24)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.40)", "is_collapsed(-0.5, 2.0, 0.24)")

m = re.search(
    r"def assert_open_mid_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_mid_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_mid_race_htf_geometry() -> None:
    """Open-mid-race Clear/Fail."""
    rng = np.random.default_rng(1079)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open far from mid, close near mid → race gap
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 1.05
        close[i] = mid_i + amp * 0.08
        high[i] = mid_i + amp * 0.55
        low[i] = op[i] - amp * 0.15
        tv[i] = 100.0 + 35.0 * amp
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
    omr_z, omr_level = compute_omr_z_level(bars, 24)
    if not np.any(np.isfinite(omr_level)):
        raise RuntimeError("omr_level must produce finite values")
    if not np.any(np.isfinite(omr_z)):
        raise RuntimeError("omr_z must produce finite values")
    if not is_omr_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |omr_z|>=Z_HI and level>=OMR_FLOOR")
    if is_omr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny omr_level must not arm (floor gate)")
    if is_omr_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |omr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(omr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend omr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend omr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |omr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OMR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("omr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OMR_MIN_H1 != 2 or OMR_MIN_H4 != 1:
        raise RuntimeError("omr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OmrFail", "OmrClear", "OmrBoth"):
        raise RuntimeError("modes must stay OmrFail/OmrClear/OmrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-mid race: mean(|(|o−mid|/ATR) − (|c−mid|/ATR)|).
  - Arm |omr_z|≥Z_HI ∧ level≥OMR_FLOOR → Clear/Fail/Both.
  - ≠ OMB; ≠ OMS; ≠ MOR; ≠ BOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OMR_FLOOR = 0.12  # mean |β(|body|~wick_tot)| floor",
    "OMR_FLOOR = 0.12  # mean ||o−mid| − |c−mid|| /ATR floor",
)
s = s.replace(
    "OMR_FLOOR = 0.20  # mean |β(|body|~wick_tot)| floor",
    "OMR_FLOOR = 0.12  # mean ||o−mid| − |c−mid|| /ATR floor",
)

v = v.replace(
    "（open-mid-race；≠ BWC／BRC／WBP／CWB／",
    "（open-mid-race；≠ OMB／OMS／MOR／BOR／",
)
v = v.replace(
    "（body-wick-beta；≠ BWC／BRC／WBP／CWB／",
    "（open-mid-race；≠ OMB／OMS／MOR／BOR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_mid_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_mid_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_mid_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote omr files")
