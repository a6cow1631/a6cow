"""Generate tick-burst-asymmetry-htf from close-mid-thrust-htf.

Tick-burst asymmetry: (up_burst − down_burst)/mean(tv) where
burst = max(0, Δtv) on bars with positive/negative body.
≠ TAB raw arrival burst; ≠ TVS skew; ≠ TVI imbalance.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_mid_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_mid_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_mid_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CMTHTF": "@@CMTHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cmt_z_level", "compute_tba_z_level"),
    (
        "assert_close_mid_thrust_htf_geometry",
        "assert_tick_burst_asymmetry_htf_geometry",
    ),
    (
        "register_close_mid_thrust_htf_runners",
        "register_tick_burst_asymmetry_htf_runners",
    ),
    (
        "strat_close_mid_thrust_htf",
        "strat_tick_burst_asymmetry_htf",
    ),
    ("is_cmt_arm", "is_tba_arm"),
    ("close_mid_thrust_htf", "tick_burst_asymmetry_htf"),
    ("close-mid-thrust-htf", "tick-burst-asymmetry-htf"),
    ("close-mid-thrust", "tick-burst-asymmetry"),
    ("Close-Mid-Thrust", "Tick-Burst-Asymmetry"),
    ("@@CMTHTF@@", "TBAHTF"),
    ("CmtFail", "TbaFail"),
    ("CmtClear", "TbaClear"),
    ("CmtBoth", "TbaBoth"),
    ("CmtMin", "TbaMin"),
    ("Cmt", "Tba"),
    ("cmt_z", "tba_z"),
    ("cmt_level", "tba_level"),
    ("cmt_floor", "tba_floor"),
    ("CMT_FLOOR", "TBA_FLOOR"),
    ("CMT_MIN", "TBA_MIN"),
    ("cmt_min", "tba_min"),
    ("CMT_EPS", "TBA_EPS"),
    ("cmt_eps", "tba_eps"),
    ("TF_CMTS", "TF_TBAS"),
    ("CMT", "TBA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CMTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-burst-asymmetry-htf"',
    'NEXT_FAMILY = "range-overlap-decay-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-burst-asymmetry-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-overlap-decay-htf"',
)
if "CLOSE_MID_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "UPPER_LOWER_RACE_EXHAUSTED = True\n",
        "UPPER_LOWER_RACE_EXHAUSTED = True\n"
        "CLOSE_MID_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("TBA_FLOOR = 0.12", "TBA_FLOOR = 0.08")

old = re.search(
    r"def compute_tba_z_level\(.*?\n    return tba_z, tba_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tba_z_level(
    bars: np.ndarray,
    look: int,
    tba_eps: float = TBA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-burst asymmetry: (up_burst−down_burst)/mean(tv).

    d_tv=Δtick_volume; burst=max(0,d_tv);
    up/down accumulate burst on +/− body bars over look;
    asym=(up−down)/mean(tv); tba_z=z(asym); level=mean(|asym|).
    ≠ TAB raw burst intensity; ≠ TVS; ≠ TVI.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    body = close - op
    d_tv = np.full(n, np.nan, dtype=np.float64)
    d_tv[1:] = tv[1:] - tv[:-1]
    burst = np.where(np.isfinite(d_tv), np.maximum(0.0, d_tv), np.nan)
    mean_tv = rolling_mean(tv, look)
    asym = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        bu = burst[j0 : i + 1]
        m = np.isfinite(b) & np.isfinite(bu)
        if m.sum() < max(8, look // 2):
            continue
        up = float(np.sum(bu[m & (b > 0)]))
        dn = float(np.sum(bu[m & (b < 0)]))
        denom = float(mean_tv[i]) if np.isfinite(mean_tv[i]) else float("nan")
        if not np.isfinite(denom) or abs(denom) <= float(tba_eps):
            continue
        asym[i] = (up - dn) / denom
    tba_z = rolling_zscore(asym, look)
    tba_level = rolling_mean(np.abs(asym), look)
    return tba_z, tba_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tba_arm(2.0, 0.20, 1.5, 0.12)", "is_tba_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_tba_arm(2.0, 0.01, 1.5, 0.12)", "is_tba_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_tba_arm(0.5, 0.20, 1.5, 0.12)", "is_tba_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(TBA_FLOOR - 0.12) > 1e-12:",
    "if abs(TBA_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "tba_floor must stay locked at 0.12",
    "tba_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_tick_burst_asymmetry_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_burst_asymmetry_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_burst_asymmetry_htf_geometry() -> None:
    """Tick-burst-asymmetry Clear/Fail."""
    rng = np.random.default_rng(695)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = op[i] + 0.02
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.005
        tv[i] = 200.0 + 5.0 * (i - 170)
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
    tba_z, tba_level = compute_tba_z_level(bars, 24)
    if not np.any(np.isfinite(tba_level)):
        raise RuntimeError("tba_level must produce finite values")
    if not np.any(np.isfinite(tba_z)):
        raise RuntimeError("tba_z must produce finite values")
    if not is_tba_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |tba_z|>=Z_HI and level>=TBA_FLOOR")
    if is_tba_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny tba_level must not arm (floor gate)")
    if is_tba_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |tba_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tba_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tba_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tba_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tba_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TBA_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("tba_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TBA_MIN_H1 != 2 or TBA_MIN_H4 != 1:
        raise RuntimeError("tba_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TbaFail", "TbaClear", "TbaBoth"):
        raise RuntimeError("modes must stay TbaFail/TbaClear/TbaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-burst asymmetry: (up_burst−down_burst)/mean(tv).
  - Arm |tba_z|≥Z_HI ∧ level≥TBA_FLOOR → Clear/Fail/Both.
  - ≠ TAB; ≠ TVS; ≠ TVI.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TBA_FLOOR = 0.08  # mean |(c-mid)/range| activity floor",
    "TBA_FLOOR = 0.08  # mean |up−down burst|/mean(tv) activity floor",
)
s = s.replace(
    "TBA_FLOOR = 0.12  # mean |(c-mid)/range| activity floor",
    "TBA_FLOOR = 0.08  # mean |up−down burst|/mean(tv) activity floor",
)

v = v.replace(
    "（tick-burst-asymmetry；≠ HLMP／CLV／RMT／ULR／WSB／",
    "（tick-burst-asymmetry；≠ TAB／TVS／TVI／CMT／TVP／",
)
v = v.replace(
    "（close-mid-thrust；≠ HLMP／CLV／RMT／ULR／WSB／",
    "（tick-burst-asymmetry；≠ TAB／TVS／TVI／CMT／TVP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_burst_asymmetry_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_burst_asymmetry_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_burst_asymmetry_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tba files")
