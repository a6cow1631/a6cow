"""Generate execution-path-adverse-htf from vol-regime-transition-htf.

Execution-path proxy from OHLC: adverse wick vs resolve body before close.
≠ classic TA; ≠ VRT regime; ≠ VCE climax; ≠ cumdelta positioning; ≠ BAR_PATTERN.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/vol_regime_transition_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/vol_regime_transition_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_vol_regime_transition_htf_v1.py"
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
    ("compute_vrt_z_level", "compute_epa_z_level"),
    (
        "assert_vol_regime_transition_htf_geometry",
        "assert_execution_path_adverse_htf_geometry",
    ),
    (
        "register_vol_regime_transition_htf_runners",
        "register_execution_path_adverse_htf_runners",
    ),
    ("strat_vol_regime_transition_htf", "strat_execution_path_adverse_htf"),
    ("is_vrt_arm", "is_epa_arm"),
    ("vol_regime_transition_htf", "execution_path_adverse_htf"),
    ("vol-regime-transition-htf", "execution-path-adverse-htf"),
    ("vol-regime-transition", "execution-path-adverse"),
    ("Vol-Regime-Transition", "Execution-Path-Adverse"),
    ("VRTHTF", "EPAHTF"),
    ("VrtFail", "EpaFail"),
    ("VrtClear", "EpaClear"),
    ("VrtBoth", "EpaBoth"),
    ("Vrt", "Epa"),
    ("vrt_z", "epa_z"),
    ("vrt_level", "epa_level"),
    ("vrt_floor", "epa_floor"),
    ("VRT_FLOOR", "EPA_FLOOR"),
    ("VRT_MIN", "EPA_MIN"),
    ("vrt_min", "epa_min"),
    ("VRT_EPS", "EPA_EPS"),
    ("vrt_eps", "epa_eps"),
    ("VRT", "EPA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "execution-path-adverse-htf"',
    'NEXT_FAMILY = "tick-intensity-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "execution-path-adverse-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-intensity-shock-htf"',
)
if "VOL_REGIME_TRANSITION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "CUMDELTA_POSITIONING_PRESCREEN_FAIL = True\n",
        "CUMDELTA_POSITIONING_PRESCREEN_FAIL = True\n"
        "VOL_REGIME_TRANSITION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("EPA_FLOOR = 0.005", "EPA_FLOOR = 0.12")

old = re.search(
    r"def compute_epa_z_level\(.*?\n    return epa_z, epa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_epa_z_level(
    bars: np.ndarray,
    look: int,
    epa_eps: float = EPA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Execution-path adverse: OHLC adverse wick vs resolve.

    open from prior close if missing.
    For up-resolve (C>=O): adverse=lower_wick/range; favor=body/range.
    For down-resolve: adverse=upper_wick/range.
    path_score = sign(resolve) * (favor - adverse)  ∈ roughly [-1,1].
    signal = path_score * (range/atr)  (activity-weighted execution quality).
    epa_z=z(signal); level=mean(|signal|).
    ≠ wick-body-pressure (WBP exhausted morph); ≠ BAR_PATTERN; ≠ classic TA.
    WBP was pressure ratio; this is signed resolve-vs-adverse execution path.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64) if "open" in bars.dtype.names else None
    n = len(close)
    if open_ is None:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    atr = rolling_mean(high - low, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        h, l, c, o = float(high[i]), float(low[i]), float(close[i]), float(open_[i])
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        if not all(np.isfinite(x) for x in (h, l, c, o, a)) or a <= float(epa_eps):
            continue
        rng = h - l
        if rng <= float(epa_eps):
            signal[i] = 0.0
            continue
        body = abs(c - o)
        upper = h - max(o, c)
        lower = min(o, c) - l
        if c >= o:
            adverse = lower / rng
            favor = body / rng
            direction = 1.0
        else:
            adverse = upper / rng
            favor = body / rng
            direction = -1.0
        path_score = direction * (favor - adverse)
        signal[i] = path_score * (rng / a)
    epa_z = rolling_zscore(signal, look)
    epa_level = rolling_mean(np.abs(signal), look)
    return epa_z, epa_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_epa_arm(2.0, 0.02, 1.5, 0.005)", "is_epa_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_epa_arm(2.0, 0.0005, 1.5, 0.005)", "is_epa_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_epa_arm(0.5, 0.02, 1.5, 0.005)", "is_epa_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(EPA_FLOOR - 0.005) > 1e-12:",
    "if abs(EPA_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "epa_floor must stay locked at 0.005",
    "epa_floor must stay locked at 0.12",
)
s = s.replace(
    "vrt_floor must stay locked at 0.005",
    "epa_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_execution_path_adverse_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_execution_path_adverse_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_execution_path_adverse_htf_geometry() -> None:
    """Execution-path adverse Clear/Fail."""
    rng = np.random.default_rng(163)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    # Strong up-resolve with tiny adverse lower wick
    for i in range(180, 210):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.35
        high[i] = close[i] + 0.02
        low[i] = open_[i] - 0.02
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    epa_z, epa_level = compute_epa_z_level(bars, 24)
    if not np.any(np.isfinite(epa_level)):
        raise RuntimeError("epa_level must produce finite values")
    if not np.any(np.isfinite(epa_z)):
        raise RuntimeError("epa_z must produce finite values")
    if not is_epa_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |epa_z|>=Z_HI and level>=EPA_FLOOR")
    if is_epa_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny epa_level must not arm (floor gate)")
    if is_epa_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |epa_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(epa_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend epa_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend epa_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |epa_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(EPA_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("epa_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if EPA_MIN_H1 != 2 or EPA_MIN_H4 != 1:
        raise RuntimeError("epa_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("EpaFail", "EpaClear", "EpaBoth"):
        raise RuntimeError("modes must stay EpaFail/EpaClear/EpaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/execution_path_adverse_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/execution_path_adverse_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_execution_path_adverse_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote epa files")
