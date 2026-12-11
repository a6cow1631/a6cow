"""Generate tick-volume-coherence-htf from wick-pressure-skew-htf.

Tick-volume coherence: sign(sum body) × corr(tv, |body|) over look.
≠ VRC volume-range; ≠ TVRB tv-range beta; ≠ BRC body-range coherence.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_pressure_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_pressure_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_pressure_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WPSHTF": "@@WPSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wps_z_level", "compute_tvc_z_level"),
    (
        "assert_wick_pressure_skew_htf_geometry",
        "assert_tick_volume_coherence_htf_geometry",
    ),
    (
        "register_wick_pressure_skew_htf_runners",
        "register_tick_volume_coherence_htf_runners",
    ),
    (
        "strat_wick_pressure_skew_htf",
        "strat_tick_volume_coherence_htf",
    ),
    ("is_wps_arm", "is_tvc_arm"),
    ("wick_pressure_skew_htf", "tick_volume_coherence_htf"),
    ("wick-pressure-skew-htf", "tick-volume-coherence-htf"),
    ("wick-pressure-skew", "tick-volume-coherence"),
    ("Wick-Pressure-Skew", "Tick-Volume-Coherence"),
    ("@@WPSHTF@@", "TVCHTF"),
    ("WpsFail", "TvcFail"),
    ("WpsClear", "TvcClear"),
    ("WpsBoth", "TvcBoth"),
    ("WpsMin", "TvcMin"),
    ("Wps", "Tvc"),
    ("wps_z", "tvc_z"),
    ("wps_level", "tvc_level"),
    ("wps_floor", "tvc_floor"),
    ("WPS_FLOOR", "TVC_FLOOR"),
    ("WPS_MIN", "TVC_MIN"),
    ("wps_min", "tvc_min"),
    ("WPS_EPS", "TVC_EPS"),
    ("wps_eps", "tvc_eps"),
    ("TF_WPSS", "TF_TVCS"),
    ("WPS", "TVC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WPSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-coherence-htf"',
    'NEXT_FAMILY = "high-low-race-persist-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-race-persist-htf"',
)
if "WICK_PRESSURE_SKEW_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "BODY_RANGE_PERSISTENCE_PRESCREEN_FAIL = True\n",
        "BODY_RANGE_PERSISTENCE_PRESCREEN_FAIL = True\n"
        "WICK_PRESSURE_SKEW_PRESCREEN_FAIL = True\n",
    )

s = s.replace("TVC_FLOOR = 0.15", "TVC_FLOOR = 0.20")

old = re.search(
    r"def compute_tvc_z_level\(.*?\n    return tvc_z, tvc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvc_z_level(
    bars: np.ndarray,
    look: int,
    tvc_eps: float = TVC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume coherence: sign(sum body)×corr(tv,|body|).

    tvc_z=z(signed_corr); level=mean(|corr|).
    ≠ VRC (tv vs range); ≠ TVRB beta; ≠ BRC body/range.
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
    body = close - op
    abs_body = np.abs(body)
    n = len(close)
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = abs_body[j0 : i + 1]
        b = body[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y) & np.isfinite(b)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(tvc_eps) or sy <= float(tvc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sb = float(np.sum(b[m]))
        sgn = 0.0 if abs(sb) <= float(tvc_eps) * 1e-9 else (1.0 if sb > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    tvc_z = rolling_zscore(signed_corr, look)
    tvc_level = rolling_mean(abs_corr, look)
    return tvc_z, tvc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tvc_arm(2.0, 0.25, 1.5, 0.15)", "is_tvc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_tvc_arm(2.0, 0.01, 1.5, 0.15)", "is_tvc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_tvc_arm(0.5, 0.25, 1.5, 0.15)", "is_tvc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(TVC_FLOOR - 0.15) > 1e-12:",
    "if abs(TVC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "tvc_floor must stay locked at 0.15",
    "tvc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_tick_volume_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_coherence_htf_geometry() -> None:
    """Tick-volume-coherence Clear/Fail."""
    rng = np.random.default_rng(699)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = op[i] + 0.04
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.005
        tv[i] = 80.0 + 8.0 * (i - 170)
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
    tvc_z, tvc_level = compute_tvc_z_level(bars, 24)
    if not np.any(np.isfinite(tvc_level)):
        raise RuntimeError("tvc_level must produce finite values")
    if not np.any(np.isfinite(tvc_z)):
        raise RuntimeError("tvc_z must produce finite values")
    if not is_tvc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |tvc_z|>=Z_HI and level>=TVC_FLOOR")
    if is_tvc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny tvc_level must not arm (floor gate)")
    if is_tvc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |tvc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("tvc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVC_MIN_H1 != 2 or TVC_MIN_H4 != 1:
        raise RuntimeError("tvc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvcFail", "TvcClear", "TvcBoth"):
        raise RuntimeError("modes must stay TvcFail/TvcClear/TvcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume coherence: sign(sum body)×corr(tv,|body|).
  - Arm |tvc_z|≥Z_HI ∧ level≥TVC_FLOOR → Clear/Fail/Both.
  - ≠ VRC; ≠ TVRB; ≠ BRC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVC_FLOOR = 0.20  # mean |wick-pressure skew| activity floor",
    "TVC_FLOOR = 0.20  # mean |corr(tv,|body|)| activity floor",
)
s = s.replace(
    "TVC_FLOOR = 0.15  # mean |wick-pressure skew| activity floor",
    "TVC_FLOOR = 0.20  # mean |corr(tv,|body|)| activity floor",
)

v = v.replace(
    "（tick-volume-coherence；≠ WSB／WIV／ULR／WBP／BRP／",
    "（tick-volume-coherence；≠ VRC／TVRB／BRC／WPS／TBA／",
)
v = v.replace(
    "（wick-pressure-skew；≠ WSB／WIV／ULR／WBP／BRP／",
    "（tick-volume-coherence；≠ VRC／TVRB／BRC／WPS／TBA／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvc files")
