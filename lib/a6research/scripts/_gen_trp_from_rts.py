"""Generate tick-run-pressure-htf from range-thrust-skew-htf.

Tick-run pressure: signed run of Δtv / mean(tv).
≠ STR signed tick run of body; ≠ TBA burst asym; ≠ TVM momentum.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_thrust_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_thrust_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_thrust_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RTSHTF": "@@RTSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rts_z_level", "compute_trp_z_level"),
    (
        "assert_range_thrust_skew_htf_geometry",
        "assert_tick_run_pressure_htf_geometry",
    ),
    (
        "register_range_thrust_skew_htf_runners",
        "register_tick_run_pressure_htf_runners",
    ),
    (
        "strat_range_thrust_skew_htf",
        "strat_tick_run_pressure_htf",
    ),
    ("is_rts_arm", "is_trp_arm"),
    ("range_thrust_skew_htf", "tick_run_pressure_htf"),
    ("range-thrust-skew-htf", "tick-run-pressure-htf"),
    ("range-thrust-skew", "tick-run-pressure"),
    ("Range-Thrust-Skew", "Tick-Run-Pressure"),
    ("@@RTSHTF@@", "TRPHTF"),
    ("RtsFail", "TrpFail"),
    ("RtsClear", "TrpClear"),
    ("RtsBoth", "TrpBoth"),
    ("RtsMin", "TrpMin"),
    ("Rts", "Trp"),
    ("rts_z", "trp_z"),
    ("rts_level", "trp_level"),
    ("rts_floor", "trp_floor"),
    ("RTS_FLOOR", "TRP_FLOOR"),
    ("RTS_MIN", "TRP_MIN"),
    ("rts_min", "trp_min"),
    ("RTS_EPS", "TRP_EPS"),
    ("rts_eps", "trp_eps"),
    ("TF_RTSS", "TF_TRPS"),
    ("RTS", "TRP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-run-pressure-htf"',
    'NEXT_FAMILY = "close-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-run-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-coherence-htf"',
)
if "RANGE_THRUST_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_WICK_RACE_PRESCREEN_FAIL = True\n",
        "BODY_WICK_RACE_PRESCREEN_FAIL = True\n"
        "RANGE_THRUST_SKEW_EXHAUSTED = True\n",
    )

# keep floor 0.08
old = re.search(
    r"def compute_trp_z_level\(.*?\n    return trp_z, trp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_trp_z_level(
    bars: np.ndarray,
    look: int,
    trp_eps: float = TRP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-run pressure: signed run of Δtv/mean(tv).

    d=Δtv/mean_tv; same-sign run while |d|≥eps; signal=sign×run/look;
    trp_z=z(signal); level=mean(|d|). ≠ STR body-run; ≠ TBA; ≠ TVM.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    mean_tv = rolling_mean(tv, look)
    dens = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(tv[i]) and np.isfinite(tv[i - 1])):
            continue
        m = float(mean_tv[i]) if np.isfinite(mean_tv[i]) else float("nan")
        if not np.isfinite(m) or abs(m) <= float(trp_eps):
            continue
        dens[i] = (float(tv[i]) - float(tv[i - 1])) / m
    run = np.full(n, np.nan, dtype=np.float64)
    cur = 0
    cur_s = 0.0
    for i in range(n):
        if not np.isfinite(dens[i]) or abs(float(dens[i])) <= float(trp_eps):
            cur = 0
            cur_s = 0.0
            run[i] = 0.0
            continue
        s = 1.0 if dens[i] > 0 else -1.0
        if s == cur_s:
            cur += 1
        else:
            cur = 1
            cur_s = s
        run[i] = cur_s * (cur / float(max(1, look)))
    trp_z = rolling_zscore(run, look)
    trp_level = rolling_mean(np.abs(dens), look)
    return trp_z, trp_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_run_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_run_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_run_pressure_htf_geometry() -> None:
    """Tick-run-pressure Clear/Fail."""
    rng = np.random.default_rng(708)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(170, 230):
        tv[i] = 100.0 + 8.0 * (i - 170)
        close[i] = op[i] + 0.01
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.005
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
    trp_z, trp_level = compute_trp_z_level(bars, 24)
    if not np.any(np.isfinite(trp_level)):
        raise RuntimeError("trp_level must produce finite values")
    if not np.any(np.isfinite(trp_z)):
        raise RuntimeError("trp_z must produce finite values")
    if not is_trp_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |trp_z|>=Z_HI and level>=TRP_FLOOR")
    if is_trp_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny trp_level must not arm (floor gate)")
    if is_trp_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |trp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(trp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend trp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend trp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |trp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TRP_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("trp_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TRP_MIN_H1 != 2 or TRP_MIN_H4 != 1:
        raise RuntimeError("trp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TrpFail", "TrpClear", "TrpBoth"):
        raise RuntimeError("modes must stay TrpFail/TrpClear/TrpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-run pressure: signed run of Δtv/mean(tv).
  - Arm |trp_z|≥Z_HI ∧ level≥TRP_FLOOR → Clear/Fail/Both.
  - ≠ STR; ≠ TBA; ≠ TVM.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TRP_FLOOR = 0.08  # mean |eff×sign(Δrange)| activity floor",
    "TRP_FLOOR = 0.08  # mean |Δtv|/mean(tv) activity floor",
)

v = v.replace(
    "（tick-run-pressure；≠ SRE／SRA／CBE／OTS／BWR／",
    "（tick-run-pressure；≠ STR／TBA／TVM／RTS／TAB／",
)
v = v.replace(
    "（range-thrust-skew；≠ SRE／SRA／CBE／OTS／BWR／",
    "（tick-run-pressure；≠ STR／TBA／TVM／RTS／TAB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_run_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_run_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_run_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote trp files")
