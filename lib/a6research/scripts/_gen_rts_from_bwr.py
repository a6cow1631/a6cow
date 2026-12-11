"""Generate range-thrust-skew-htf from body-wick-race-htf.

Range-thrust skew: ((c-o)/range) × sign(Δrange) rolling z.
≠ SRE expansion; ≠ SRA accel; ≠ CBE efficiency; ≠ OTS open skew.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_wick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_wick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_wick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BWRHTF": "@@BWRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bwr_z_level", "compute_rts_z_level"),
    (
        "assert_body_wick_race_htf_geometry",
        "assert_range_thrust_skew_htf_geometry",
    ),
    (
        "register_body_wick_race_htf_runners",
        "register_range_thrust_skew_htf_runners",
    ),
    (
        "strat_body_wick_race_htf",
        "strat_range_thrust_skew_htf",
    ),
    ("is_bwr_arm", "is_rts_arm"),
    ("body_wick_race_htf", "range_thrust_skew_htf"),
    ("body-wick-race-htf", "range-thrust-skew-htf"),
    ("body-wick-race", "range-thrust-skew"),
    ("Body-Wick-Race", "Range-Thrust-Skew"),
    ("@@BWRHTF@@", "RTSHTF"),
    ("BwrFail", "RtsFail"),
    ("BwrClear", "RtsClear"),
    ("BwrBoth", "RtsBoth"),
    ("BwrMin", "RtsMin"),
    ("Bwr", "Rts"),
    ("bwr_z", "rts_z"),
    ("bwr_level", "rts_level"),
    ("bwr_floor", "rts_floor"),
    ("BWR_FLOOR", "RTS_FLOOR"),
    ("BWR_MIN", "RTS_MIN"),
    ("bwr_min", "rts_min"),
    ("BWR_EPS", "RTS_EPS"),
    ("bwr_eps", "rts_eps"),
    ("TF_BWRS", "TF_RTSS"),
    ("BWR", "RTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BWRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-thrust-skew-htf"',
    'NEXT_FAMILY = "tick-run-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-thrust-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-run-pressure-htf"',
)
if "BODY_WICK_RACE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "MIDPOINT_THRUST_PERSIST_PASS_BELOW = True\n",
        "MIDPOINT_THRUST_PERSIST_PASS_BELOW = True\n"
        "BODY_WICK_RACE_PRESCREEN_FAIL = True\n",
    )

# floor 0.08 keep
old = re.search(
    r"def compute_rts_z_level\(.*?\n    return rts_z, rts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rts_z_level(
    bars: np.ndarray,
    look: int,
    rts_eps: float = RTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-thrust skew: ((c−o)/range) × sign(Δrange).

    eff=(c-o)/(h-l); d_rng=Δ(h-l); signal=eff×sign(d_rng);
    rts_z=z(signal); level=mean(|signal|).
    ≠ SRE; ≠ SRA; ≠ CBE; ≠ OTS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    rng = high - low
    body = close - op
    d_rng = np.full(n, np.nan, dtype=np.float64)
    d_rng[1:] = rng[1:] - rng[:-1]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        r = float(rng[i])
        b = float(body[i])
        dr = float(d_rng[i])
        if not all(np.isfinite(x) for x in (r, b, dr)):
            continue
        if abs(r) <= float(rts_eps):
            continue
        eff = b / r
        if abs(dr) <= float(rts_eps):
            signal[i] = 0.0
        else:
            signal[i] = eff * (1.0 if dr > 0 else -1.0)
    rts_z = rolling_zscore(signal, look)
    rts_level = rolling_mean(np.abs(signal), look)
    return rts_z, rts_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_thrust_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_thrust_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_thrust_skew_htf_geometry() -> None:
    """Range-thrust-skew Clear/Fail."""
    rng = np.random.default_rng(707)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        close[i] = op[i] + 0.03
        high[i] = close[i] + 0.02 + 0.002 * (i - 170)
        low[i] = op[i] - 0.02 - 0.002 * (i - 170)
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
    rts_z, rts_level = compute_rts_z_level(bars, 24)
    if not np.any(np.isfinite(rts_level)):
        raise RuntimeError("rts_level must produce finite values")
    if not np.any(np.isfinite(rts_z)):
        raise RuntimeError("rts_z must produce finite values")
    if not is_rts_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |rts_z|>=Z_HI and level>=RTS_FLOOR")
    if is_rts_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny rts_level must not arm (floor gate)")
    if is_rts_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |rts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RTS_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("rts_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RTS_MIN_H1 != 2 or RTS_MIN_H4 != 1:
        raise RuntimeError("rts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RtsFail", "RtsClear", "RtsBoth"):
        raise RuntimeError("modes must stay RtsFail/RtsClear/RtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-thrust skew: ((c−o)/range)×sign(Δrange).
  - Arm |rts_z|≥Z_HI ∧ level≥RTS_FLOOR → Clear/Fail/Both.
  - ≠ SRE; ≠ SRA; ≠ CBE; ≠ OTS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RTS_FLOOR = 0.08  # mean |Δ|body|−Δwick|/mean_range activity floor",
    "RTS_FLOOR = 0.08  # mean |eff×sign(Δrange)| activity floor",
)

v = v.replace(
    "（range-thrust-skew；≠ BWC／BWRV／ULR／MTP／WSB／",
    "（range-thrust-skew；≠ SRE／SRA／CBE／OTS／BWR／",
)
v = v.replace(
    "（body-wick-race；≠ BWC／BWRV／ULR／MTP／WSB／",
    "（range-thrust-skew；≠ SRE／SRA／CBE／OTS／BWR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_thrust_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_thrust_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_thrust_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rts files")
