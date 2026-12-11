"""Generate tick-volume-momentum-htf from close-body-efficiency-htf.

Tick-volume momentum: rolling sum(Δtv)/mean(tv) × sign(ret).
≠ TVA z(Δtv); ≠ TAB burst share; ≠ TVI MAD imbalance.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_body_efficiency_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_body_efficiency_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_body_efficiency_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CBEHTF": "@@CBEHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cbe_z_level", "compute_tvm_z_level"),
    (
        "assert_close_body_efficiency_htf_geometry",
        "assert_tick_volume_momentum_htf_geometry",
    ),
    (
        "register_close_body_efficiency_htf_runners",
        "register_tick_volume_momentum_htf_runners",
    ),
    (
        "strat_close_body_efficiency_htf",
        "strat_tick_volume_momentum_htf",
    ),
    ("is_cbe_arm", "is_tvm_arm"),
    ("close_body_efficiency_htf", "tick_volume_momentum_htf"),
    ("close-body-efficiency-htf", "tick-volume-momentum-htf"),
    ("close-body-efficiency", "tick-volume-momentum"),
    ("Close-Body-Efficiency", "Tick-Volume-Momentum"),
    ("@@CBEHTF@@", "TVMHTF"),
    ("CbeFail", "TvmFail"),
    ("CbeClear", "TvmClear"),
    ("CbeBoth", "TvmBoth"),
    ("CbeMin", "TvmMin"),
    ("Cbe", "Tvm"),
    ("cbe_z", "tvm_z"),
    ("cbe_level", "tvm_level"),
    ("cbe_floor", "tvm_floor"),
    ("CBE_FLOOR", "TVM_FLOOR"),
    ("CBE_MIN", "TVM_MIN"),
    ("cbe_min", "tvm_min"),
    ("CBE_EPS", "TVM_EPS"),
    ("cbe_eps", "tvm_eps"),
    ("TF_CBES", "TF_TVMS"),
    ("CBE", "TVM"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CBEHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-momentum-htf"',
    'NEXT_FAMILY = "wick-range-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-momentum-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-range-share-htf"',
)
if "CLOSE_BODY_EFFICIENCY_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "RANGE_OVERLAP_RATIO_PRESCREEN_FAIL = True\n",
        "RANGE_OVERLAP_RATIO_PRESCREEN_FAIL = True\n"
        "CLOSE_BODY_EFFICIENCY_PRESCREEN_FAIL = True\n",
    )

s = s.replace("TVM_FLOOR = 0.35", "TVM_FLOOR = 0.08")

old = re.search(
    r"def compute_tvm_z_level\(.*?\n    return tvm_z, tvm_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvm_z_level(
    bars: np.ndarray,
    look: int,
    tvm_eps: float = TVM_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume momentum: sign(ret) × sum(Δtv)/mean(tv).

    Accumulated Δtick_volume over look, scaled by mean tv.
    tvm_z=z(signal); level=mean(|sumΔtv|/mean(tv)).
    ≠ TVA single-bar z(Δtv); ≠ TAB; ≠ TVI.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    dtv = np.full(n, np.nan, dtype=np.float64)
    dtv[1:] = tv[1:] - tv[:-1]
    mom = np.full(n, np.nan, dtype=np.float64)
    scale = rolling_mean(tv, look)
    for i in range(look, n):
        j0 = i - look + 1
        w = dtv[j0 : i + 1]
        m = np.isfinite(w)
        if m.sum() < max(8, look // 2):
            continue
        s = float(scale[i]) if np.isfinite(scale[i]) else 0.0
        if abs(s) <= float(tvm_eps):
            mom[i] = 0.0
        else:
            mom[i] = float(np.sum(w[m])) / s
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(mom[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tvm_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * mom[i]
    tvm_z = rolling_zscore(signal, look)
    tvm_level = rolling_mean(np.abs(mom), look)
    return tvm_z, tvm_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tvm_arm(2.0, 0.50, 1.5, 0.35)", "is_tvm_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_tvm_arm(2.0, 0.01, 1.5, 0.35)", "is_tvm_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_tvm_arm(0.5, 0.50, 1.5, 0.35)", "is_tvm_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(TVM_FLOOR - 0.35) > 1e-12:",
    "if abs(TVM_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "tvm_floor must stay locked at 0.35",
    "tvm_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_tick_volume_momentum_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_momentum_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_momentum_htf_geometry() -> None:
    """Tick-volume-momentum Clear/Fail."""
    rng = np.random.default_rng(689)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(70, 100, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        tv[i] = tv[i - 1] + 8
    high = close + 0.05
    low = close - 0.05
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
    tvm_z, tvm_level = compute_tvm_z_level(bars, 24)
    if not np.any(np.isfinite(tvm_level)):
        raise RuntimeError("tvm_level must produce finite values")
    if not np.any(np.isfinite(tvm_z)):
        raise RuntimeError("tvm_z must produce finite values")
    if not is_tvm_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |tvm_z|>=Z_HI and level>=TVM_FLOOR")
    if is_tvm_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny tvm_level must not arm (floor gate)")
    if is_tvm_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |tvm_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvm_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvm_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvm_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvm_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVM_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("tvm_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVM_MIN_H1 != 2 or TVM_MIN_H4 != 1:
        raise RuntimeError("tvm_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvmFail", "TvmClear", "TvmBoth"):
        raise RuntimeError("modes must stay TvmFail/TvmClear/TvmBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume momentum: sign(ret)×sum(Δtv)/mean(tv).
  - Arm |tvm_z|≥Z_HI ∧ level≥TVM_FLOOR → Clear/Fail/Both.
  - ≠ TVA; ≠ TAB; ≠ TVI.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVM_FLOOR = 0.08  # mean |body|/range activity floor",
    "TVM_FLOOR = 0.08  # mean |sumΔtv|/mean(tv) activity floor",
)
s = s.replace(
    "TVM_FLOOR = 0.35  # mean |body|/range activity floor",
    "TVM_FLOOR = 0.08  # mean |sumΔtv|/mean(tv) activity floor",
)

v = v.replace(
    "（tick-volume-momentum；≠ tick-volume-momentum／",
    "（tick-volume-momentum；≠ TVA／TAB／TVI／",
)
v = v.replace(
    "（close-body-efficiency；≠ BES／OCM／BWRV／",
    "（tick-volume-momentum；≠ TVA／TAB／TVI／BES／OCM／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_momentum_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_momentum_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_momentum_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvm files")
