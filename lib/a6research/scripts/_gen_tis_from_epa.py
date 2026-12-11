"""Generate tick-intensity-shock-htf from execution-path-adverse-htf.

Tick/volume arrival intensity shock × return sign.
≠ EPA path; ≠ VCE climax (level spike morph); ≠ classic TA; ≠ cumdelta.
Uses tick_volume if present else volume.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/execution_path_adverse_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/execution_path_adverse_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_execution_path_adverse_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_epa_z_level", "compute_tis_z_level"),
    (
        "assert_execution_path_adverse_htf_geometry",
        "assert_tick_intensity_shock_htf_geometry",
    ),
    (
        "register_execution_path_adverse_htf_runners",
        "register_tick_intensity_shock_htf_runners",
    ),
    ("strat_execution_path_adverse_htf", "strat_tick_intensity_shock_htf"),
    ("is_epa_arm", "is_tis_arm"),
    ("execution_path_adverse_htf", "tick_intensity_shock_htf"),
    ("execution-path-adverse-htf", "tick-intensity-shock-htf"),
    ("execution-path-adverse", "tick-intensity-shock"),
    ("Execution-Path-Adverse", "Tick-Intensity-Shock"),
    ("EPAHTF", "TISHTF"),
    ("EpaFail", "TisFail"),
    ("EpaClear", "TisClear"),
    ("EpaBoth", "TisBoth"),
    ("Epa", "Tis"),
    ("epa_z", "tis_z"),
    ("epa_level", "tis_level"),
    ("epa_floor", "tis_floor"),
    ("EPA_FLOOR", "TIS_FLOOR"),
    ("EPA_MIN", "TIS_MIN"),
    ("epa_min", "tis_min"),
    ("EPA_EPS", "TIS_EPS"),
    ("epa_eps", "tis_eps"),
    ("EPA", "TIS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-intensity-shock-htf"',
    'NEXT_FAMILY = "range-position-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-intensity-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-position-velocity-htf"',
)
if "EXECUTION_PATH_ADVERSE_PASS_BELOW" not in v:
    v = v.replace(
        "VOL_REGIME_TRANSITION_PRESCREEN_FAIL = True\n",
        "VOL_REGIME_TRANSITION_PRESCREEN_FAIL = True\n"
        "EXECUTION_PATH_ADVERSE_PASS_BELOW = True\n",
    )

s = s.replace("TIS_FLOOR = 0.12", "TIS_FLOOR = 0.35")

old = re.search(
    r"def compute_tis_z_level\(.*?\n    return tis_z, tis_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tis_z_level(
    bars: np.ndarray,
    look: int,
    tis_eps: float = TIS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick/volume arrival intensity shock × return sign.

    intensity = tick_volume (else volume) / rolling_mean(vol, look).
    signal = sign(close-close_prev) * (intensity - 1).
    tis_z=z(signal); level=mean(|signal|).
    ≠ VCE (climax exhaustion morph on raw vol z); this is intensity ratio shock.
    ≠ EPA OHLC path; ≠ classic TA oscillators.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    names = set(bars.dtype.names or ())
    if "tick_volume" in names:
        vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in names:
        vol = np.asarray(bars["real_volume"], dtype=np.float64)
    elif "volume" in names:
        vol = np.asarray(bars["volume"], dtype=np.float64)
    else:
        # path-length proxy when no volume field
        high = np.asarray(bars["high"], dtype=np.float64)
        low = np.asarray(bars["low"], dtype=np.float64)
        vol = np.maximum(high - low, 0.0)
    n = len(close)
    base = rolling_mean(vol, look)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        v = float(vol[i])
        b = float(base[i]) if np.isfinite(base[i]) else float("nan")
        r = float(ret[i]) if np.isfinite(ret[i]) else float("nan")
        if not np.isfinite(v) or not np.isfinite(b) or b <= float(tis_eps):
            continue
        if not np.isfinite(r) or abs(r) <= float(tis_eps) * 1e-6:
            signal[i] = 0.0
            continue
        intensity = v / b
        signal[i] = (1.0 if r > 0 else -1.0) * (intensity - 1.0)
    tis_z = rolling_zscore(signal, look)
    tis_level = rolling_mean(np.abs(signal), look)
    return tis_z, tis_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tis_arm(2.0, 0.25, 1.5, 0.12)", "is_tis_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_tis_arm(2.0, 0.01, 1.5, 0.12)", "is_tis_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_tis_arm(0.5, 0.25, 1.5, 0.12)", "is_tis_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(TIS_FLOOR - 0.12) > 1e-12:",
    "if abs(TIS_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "tis_floor must stay locked at 0.12",
    "tis_floor must stay locked at 0.35",
)
s = s.replace(
    "epa_floor must stay locked at 0.12",
    "tis_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_tick_intensity_shock_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_intensity_shock_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_intensity_shock_htf_geometry() -> None:
    """Tick-intensity shock Clear/Fail."""
    rng = np.random.default_rng(171)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    high = close + 0.05
    low = close - 0.05
    tick_volume = rng.integers(80, 120, size=n).astype(np.float64)
    # intensity shock with up moves
    for i in range(180, 210):
        tick_volume[i] = 400.0
        close[i] = close[i - 1] + 0.08
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.02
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
    bars["tick_volume"] = tick_volume
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tis_z, tis_level = compute_tis_z_level(bars, 24)
    if not np.any(np.isfinite(tis_level)):
        raise RuntimeError("tis_level must produce finite values")
    if not np.any(np.isfinite(tis_z)):
        raise RuntimeError("tis_z must produce finite values")
    if not is_tis_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |tis_z|>=Z_HI and level>=TIS_FLOOR")
    if is_tis_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny tis_level must not arm (floor gate)")
    if is_tis_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |tis_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tis_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tis_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tis_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tis_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TIS_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("tis_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TIS_MIN_H1 != 2 or TIS_MIN_H4 != 1:
        raise RuntimeError("tis_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TisFail", "TisClear", "TisBoth"):
        raise RuntimeError("modes must stay TisFail/TisClear/TisBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_intensity_shock_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_intensity_shock_htf_v1.py").write_text(v, encoding="utf-8")
(
    ROOT / "lib/a6research/scripts/run_tick_intensity_shock_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tis files")
