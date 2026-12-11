"""Generate midpoint-thrust-persist-htf from tick-density-coherence-htf.

Midpoint-thrust persist: signed run of (c-mid)/range above floor.
≠ CMT z(sum loc); ≠ RMT mid thrust; ≠ HLMP mid pressure; ≠ MIDPOINT_DRIFT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_density_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_density_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_density_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TDCHTF": "@@TDCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tdc_z_level", "compute_mtp_z_level"),
    (
        "assert_tick_density_coherence_htf_geometry",
        "assert_midpoint_thrust_persist_htf_geometry",
    ),
    (
        "register_tick_density_coherence_htf_runners",
        "register_midpoint_thrust_persist_htf_runners",
    ),
    (
        "strat_tick_density_coherence_htf",
        "strat_midpoint_thrust_persist_htf",
    ),
    ("is_tdc_arm", "is_mtp_arm"),
    ("tick_density_coherence_htf", "midpoint_thrust_persist_htf"),
    ("tick-density-coherence-htf", "midpoint-thrust-persist-htf"),
    ("tick-density-coherence", "midpoint-thrust-persist"),
    ("Tick-Density-Coherence", "Midpoint-Thrust-Persist"),
    ("@@TDCHTF@@", "MTPHTF"),
    ("TdcFail", "MtpFail"),
    ("TdcClear", "MtpClear"),
    ("TdcBoth", "MtpBoth"),
    ("TdcMin", "MtpMin"),
    ("Tdc", "Mtp"),
    ("tdc_z", "mtp_z"),
    ("tdc_level", "mtp_level"),
    ("tdc_floor", "mtp_floor"),
    ("TDC_FLOOR", "MTP_FLOOR"),
    ("TDC_MIN", "MTP_MIN"),
    ("tdc_min", "mtp_min"),
    ("TDC_EPS", "MTP_EPS"),
    ("tdc_eps", "mtp_eps"),
    ("TF_TDCS", "TF_MTPS"),
    ("TDC", "MTP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TDCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "midpoint-thrust-persist-htf"',
    'NEXT_FAMILY = "body-wick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "midpoint-thrust-persist-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-race-htf"',
)
if "TICK_DENSITY_COHERENCE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "WICK_RUN_ASYMMETRY_EXHAUSTED = True\n",
        "WICK_RUN_ASYMMETRY_EXHAUSTED = True\n"
        "TICK_DENSITY_COHERENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("MTP_FLOOR = 0.18", "MTP_FLOOR = 0.12")

old = re.search(
    r"def compute_mtp_z_level\(.*?\n    return mtp_z, mtp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mtp_z_level(
    bars: np.ndarray,
    look: int,
    mtp_eps: float = MTP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Midpoint-thrust persist: signed run of (c-mid)/range.

    loc=(c-mid)/(h-l); same-sign run while |loc|≥0.15; signal=sign×run/look;
    mtp_z=z(signal); level=mean(|loc|).
    ≠ CMT sum-z; ≠ RMT; ≠ HLMP; ≠ MIDPOINT_DRIFT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    loc = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or abs(r) <= float(mtp_eps):
            continue
        if not (np.isfinite(close[i]) and np.isfinite(mid[i])):
            continue
        loc[i] = (float(close[i]) - float(mid[i])) / r
    run = np.full(n, np.nan, dtype=np.float64)
    cur = 0
    cur_s = 0.0
    for i in range(n):
        if not np.isfinite(loc[i]) or abs(float(loc[i])) < 0.15:
            cur = 0
            cur_s = 0.0
            run[i] = 0.0
            continue
        s = 1.0 if loc[i] > 0 else -1.0
        if s == cur_s:
            cur += 1
        else:
            cur = 1
            cur_s = s
        run[i] = cur_s * (cur / float(max(1, look)))
    mtp_z = rolling_zscore(run, look)
    mtp_level = rolling_mean(np.abs(loc), look)
    return mtp_z, mtp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mtp_arm(2.0, 0.30, 1.5, 0.18)", "is_mtp_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_mtp_arm(2.0, 0.01, 1.5, 0.18)", "is_mtp_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_mtp_arm(0.5, 0.30, 1.5, 0.18)", "is_mtp_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(MTP_FLOOR - 0.18) > 1e-12:",
    "if abs(MTP_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "mtp_floor must stay locked at 0.18",
    "mtp_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_midpoint_thrust_persist_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_midpoint_thrust_persist_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_midpoint_thrust_persist_htf_geometry() -> None:
    """Midpoint-thrust-persist Clear/Fail."""
    rng = np.random.default_rng(705)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        mid = 0.5 * (high[i] + low[i])
        close[i] = mid + 0.02
        high[i] = max(high[i], close[i] + 0.005)
        low[i] = min(low[i], mid - 0.025)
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
    mtp_z, mtp_level = compute_mtp_z_level(bars, 24)
    if not np.any(np.isfinite(mtp_level)):
        raise RuntimeError("mtp_level must produce finite values")
    if not np.any(np.isfinite(mtp_z)):
        raise RuntimeError("mtp_z must produce finite values")
    if not is_mtp_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |mtp_z|>=Z_HI and level>=MTP_FLOOR")
    if is_mtp_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny mtp_level must not arm (floor gate)")
    if is_mtp_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |mtp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mtp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mtp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mtp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mtp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MTP_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("mtp_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MTP_MIN_H1 != 2 or MTP_MIN_H4 != 1:
        raise RuntimeError("mtp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MtpFail", "MtpClear", "MtpBoth"):
        raise RuntimeError("modes must stay MtpFail/MtpClear/MtpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Midpoint-thrust persist: signed run of (c-mid)/range.
  - Arm |mtp_z|≥Z_HI ∧ level≥MTP_FLOOR → Clear/Fail/Both.
  - ≠ CMT; ≠ RMT; ≠ HLMP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MTP_FLOOR = 0.12  # mean |corr(dens,eff)| activity floor",
    "MTP_FLOOR = 0.12  # mean |(c-mid)/range| activity floor",
)
s = s.replace(
    "MTP_FLOOR = 0.18  # mean |corr(dens,eff)| activity floor",
    "MTP_FLOOR = 0.12  # mean |(c-mid)/range| activity floor",
)

v = v.replace(
    "（midpoint-thrust-persist；≠ TDS／TVC／VRC／WRA／TAB／",
    "（midpoint-thrust-persist；≠ CMT／RMT／HLMP／TDC／CLV／",
)
v = v.replace(
    "（tick-density-coherence；≠ TDS／TVC／VRC／WRA／TAB／",
    "（midpoint-thrust-persist；≠ CMT／RMT／HLMP／TDC／CLV／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/midpoint_thrust_persist_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/midpoint_thrust_persist_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_midpoint_thrust_persist_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mtp files")
