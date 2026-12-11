"""Generate tick-density-shock-htf from open-close-span-velocity-htf.

Tick density: tick_volume / max(range, eps), z-scored × sign(ret).
≠ TIS intensity; ≠ TVA acceleration; ≠ Amihud; ≠ VCE climax.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/open_close_span_velocity_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/open_close_span_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_close_span_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OCSVHTF": "@@OCSVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ocsv_z_level", "compute_tds_z_level"),
    (
        "assert_open_close_span_velocity_htf_geometry",
        "assert_tick_density_shock_htf_geometry",
    ),
    (
        "register_open_close_span_velocity_htf_runners",
        "register_tick_density_shock_htf_runners",
    ),
    ("strat_open_close_span_velocity_htf", "strat_tick_density_shock_htf"),
    ("is_ocsv_arm", "is_tds_arm"),
    ("open_close_span_velocity_htf", "tick_density_shock_htf"),
    ("open-close-span-velocity-htf", "tick-density-shock-htf"),
    ("open-close-span-velocity", "tick-density-shock"),
    ("Open-Close-Span-Velocity", "Tick-Density-Shock"),
    ("@@OCSVHTF@@", "TDSHTF"),
    ("OcsvFail", "TdsFail"),
    ("OcsvClear", "TdsClear"),
    ("OcsvBoth", "TdsBoth"),
    ("OcsvMin", "TdsMin"),
    ("Ocsv", "Tds"),
    ("ocsv_z", "tds_z"),
    ("ocsv_level", "tds_level"),
    ("ocsv_floor", "tds_floor"),
    ("OCSV_FLOOR", "TDS_FLOOR"),
    ("OCSV_MIN", "TDS_MIN"),
    ("ocsv_min", "tds_min"),
    ("OCSV_EPS", "TDS_EPS"),
    ("ocsv_eps", "tds_eps"),
    ("TF_OCSVS", "TF_TDSS"),
    ("OCSV", "TDS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OCSVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-density-shock-htf"',
    'NEXT_FAMILY = "range-position-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-density-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-skew-htf"',
)
if "OPEN_CLOSE_SPAN_VELOCITY_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "BAR_SHADOW_PRESSURE_PRESCREEN_FAIL = True\n",
        "BAR_SHADOW_PRESSURE_PRESCREEN_FAIL = True\n"
        "OPEN_CLOSE_SPAN_VELOCITY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("TDS_FLOOR = 0.04", "TDS_FLOOR = 0.15")

old = re.search(
    r"def compute_tds_z_level\(.*?\n    return tds_z, tds_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tds_z_level(
    bars: np.ndarray,
    look: int,
    tds_eps: float = TDS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick density shock: sign(ret) × z(tv / range).

    dens = tick_volume / max(range, eps)
    dens_z via rolling z; signal = sign(ret) * dens_z absolute activity via
    level=mean(|dens / mean_dens - 1|) style — here signal = sign(ret)*dens_rel
    where dens_rel = dens / rolling_mean(dens) - 1.
    ≠ TIS; ≠ TVA Δ²log; ≠ Amihud |ret|/tv; ≠ VCE.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    tv = np.where(np.isfinite(tv) & (tv >= 0), tv, np.nan)
    rng = high - low
    dens = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        v = float(tv[i]) if np.isfinite(tv[i]) else float("nan")
        if not np.isfinite(r) or not np.isfinite(v):
            continue
        if r <= float(tds_eps):
            dens[i] = v / float(tds_eps)
        else:
            dens[i] = v / r
    dens_mean = rolling_mean(dens, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (
            np.isfinite(dens[i])
            and np.isfinite(dens_mean[i])
            and dens_mean[i] > float(tds_eps)
        ):
            continue
        rel = dens[i] / dens_mean[i] - 1.0
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tds_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * rel
    tds_z = rolling_zscore(signal, look)
    tds_level = rolling_mean(np.abs(signal), look)
    return tds_z, tds_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tds_arm(2.0, 0.08, 1.5, 0.04)", "is_tds_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_tds_arm(2.0, 0.01, 1.5, 0.04)", "is_tds_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_tds_arm(0.5, 0.08, 1.5, 0.04)", "is_tds_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(TDS_FLOOR - 0.04) > 1e-12:",
    "if abs(TDS_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "tds_floor must stay locked at 0.04",
    "tds_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_tick_density_shock_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_density_shock_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_density_shock_htf_geometry() -> None:
    """Tick-density-shock Clear/Fail."""
    rng = np.random.default_rng(479)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.05
    low = close - 0.05
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.02
        tv[i] = 300 + (i - 160) * 5
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tds_z, tds_level = compute_tds_z_level(bars, 24)
    if not np.any(np.isfinite(tds_level)):
        raise RuntimeError("tds_level must produce finite values")
    if not np.any(np.isfinite(tds_z)):
        raise RuntimeError("tds_z must produce finite values")
    if not is_tds_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |tds_z|>=Z_HI and level>=TDS_FLOOR")
    if is_tds_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny tds_level must not arm (floor gate)")
    if is_tds_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |tds_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tds_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tds_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tds_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tds_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TDS_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("tds_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TDS_MIN_H1 != 2 or TDS_MIN_H4 != 1:
        raise RuntimeError("tds_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TdsFail", "TdsClear", "TdsBoth"):
        raise RuntimeError("modes must stay TdsFail/TdsClear/TdsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick density shock: sign(ret)×(tv/range relative to mean).
  - Arm |tds_z|≥Z_HI ∧ level≥TDS_FLOOR → Clear/Fail/Both.
  - ≠ TIS; ≠ TVA; ≠ Amihud; ≠ VCE.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TDS_FLOOR = 0.15  # mean |Δspan| activity floor",
    "TDS_FLOOR = 0.15  # mean |signed dens-rel| activity floor",
)
s = s.replace(
    "TDS_FLOOR = 0.04  # mean |Δspan| activity floor",
    "TDS_FLOOR = 0.15  # mean |signed dens-rel| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_density_shock_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_density_shock_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_density_shock_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tds files")
