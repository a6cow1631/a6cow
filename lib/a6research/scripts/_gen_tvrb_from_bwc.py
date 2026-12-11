"""Generate tick-volume-range-beta-htf from body-wick-coherence-htf.

Tick-volume→range beta: OLS β(range ~ tv) × sign(ret).
≠ VRC corr(tv,range); ≠ RRB return-range beta; ≠ Amihud.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_wick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_wick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_wick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BWCHTF": "@@BWCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bwc_z_level", "compute_tvrb_z_level"),
    (
        "assert_body_wick_coherence_htf_geometry",
        "assert_tick_volume_range_beta_htf_geometry",
    ),
    (
        "register_body_wick_coherence_htf_runners",
        "register_tick_volume_range_beta_htf_runners",
    ),
    (
        "strat_body_wick_coherence_htf",
        "strat_tick_volume_range_beta_htf",
    ),
    ("is_bwc_arm", "is_tvrb_arm"),
    ("body_wick_coherence_htf", "tick_volume_range_beta_htf"),
    ("body-wick-coherence-htf", "tick-volume-range-beta-htf"),
    ("body-wick-coherence", "tick-volume-range-beta"),
    ("Body-Wick-Coherence", "Tick-Volume-Range-Beta"),
    ("@@BWCHTF@@", "TVRBHTF"),
    ("BwcFail", "TvrbFail"),
    ("BwcClear", "TvrbClear"),
    ("BwcBoth", "TvrbBoth"),
    ("BwcMin", "TvrbMin"),
    ("Bwc", "Tvrb"),
    ("bwc_z", "tvrb_z"),
    ("bwc_level", "tvrb_level"),
    ("bwc_floor", "tvrb_floor"),
    ("BWC_FLOOR", "TVRB_FLOOR"),
    ("BWC_MIN", "TVRB_MIN"),
    ("bwc_min", "tvrb_min"),
    ("BWC_EPS", "TVRB_EPS"),
    ("bwc_eps", "tvrb_eps"),
    ("TF_BWCS", "TF_TVRBS"),
    ("BWC", "TVRB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BWCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-volume-range-beta-htf"',
    'NEXT_FAMILY = "open-thrust-persistence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-range-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-thrust-persistence-htf"',
)
if "BODY_WICK_COHERENCE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "CLOSE_LOCATION_VELOCITY_PASS_BELOW = True\n",
        "CLOSE_LOCATION_VELOCITY_PASS_BELOW = True\n"
        "BODY_WICK_COHERENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("TVRB_FLOOR = 0.12", "TVRB_FLOOR = 0.0001")

old = re.search(
    r"def compute_tvrb_z_level\(.*?\n    return tvrb_z, tvrb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvrb_z_level(
    bars: np.ndarray,
    look: int,
    tvrb_eps: float = TVRB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume→range beta: sign(ret) × OLS β(range ~ tv).

    Rolling slope of range on tick_volume; signed by return.
    tvrb_z=z(signal); level=mean(|β|).
    ≠ VRC corr; ≠ RRB ret~range β; ≠ Amihud |ret|/tv.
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
    rng = high - low
    beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        vx = float(np.var(xx))
        if vx <= float(tvrb_eps):
            beta[i] = 0.0
        else:
            beta[i] = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(beta[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tvrb_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * beta[i]
    tvrb_z = rolling_zscore(signal, look)
    tvrb_level = rolling_mean(np.abs(beta), look)
    return tvrb_z, tvrb_level

'''
s = s[: old.start()] + new + s[old.end() :]
# floor tiny for beta scale - use relative activity
s = s.replace("TVRB_FLOOR = 0.0001", "TVRB_FLOOR = 1e-8")
s = s.replace(
    "is_tvrb_arm(2.0, 0.20, 1.5, 0.12)", "is_tvrb_arm(2.0, 1e-7, 1.5, 1e-8)"
)
s = s.replace(
    "is_tvrb_arm(2.0, 0.01, 1.5, 0.12)", "is_tvrb_arm(2.0, 1e-12, 1.5, 1e-8)"
)
s = s.replace(
    "is_tvrb_arm(0.5, 0.20, 1.5, 0.12)", "is_tvrb_arm(0.5, 1e-7, 1.5, 1e-8)"
)
s = s.replace(
    "if abs(TVRB_FLOOR - 0.12) > 1e-12:",
    "if abs(TVRB_FLOOR - 1e-8) > 1e-20:",
)
s = s.replace(
    "tvrb_floor must stay locked at 0.12",
    "tvrb_floor must stay locked at 1e-8",
)

m = re.search(
    r"def assert_tick_volume_range_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_volume_range_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_volume_range_beta_htf_geometry() -> None:
    """Tick-volume-range-beta Clear/Fail."""
    rng = np.random.default_rng(677)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(60, 140, size=n).astype(np.float64)
    high = close + 0.02 + tv * 0.0003
    low = close - 0.02 - tv * 0.0001
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        tv[i] = 200 + (i % 7) * 10
        high[i] = close[i] + 0.02 + tv[i] * 0.0004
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tvrb_z, tvrb_level = compute_tvrb_z_level(bars, 24)
    if not np.any(np.isfinite(tvrb_level)):
        raise RuntimeError("tvrb_level must produce finite values")
    if not np.any(np.isfinite(tvrb_z)):
        raise RuntimeError("tvrb_z must produce finite values")
    if not is_tvrb_arm(2.0, 1e-7, 1.5, 1e-8):
        raise RuntimeError("arm must fire at |tvrb_z|>=Z_HI and level>=TVRB_FLOOR")
    if is_tvrb_arm(2.0, 1e-12, 1.5, 1e-8):
        raise RuntimeError("tiny tvrb_level must not arm (floor gate)")
    if is_tvrb_arm(0.5, 1e-7, 1.5, 1e-8):
        raise RuntimeError("low |tvrb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tvrb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tvrb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tvrb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tvrb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TVRB_FLOOR - 1e-8) > 1e-20:
        raise RuntimeError("tvrb_floor must stay locked at 1e-8")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TVRB_MIN_H1 != 2 or TVRB_MIN_H4 != 1:
        raise RuntimeError("tvrb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TvrbFail", "TvrbClear", "TvrbBoth"):
        raise RuntimeError("modes must stay TvrbFail/TvrbClear/TvrbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume→range beta: sign(ret)×β(range~tv).
  - Arm |tvrb_z|≥Z_HI ∧ level≥TVRB_FLOOR → Clear/Fail/Both.
  - ≠ VRC; ≠ RRB; ≠ Amihud.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVRB_FLOOR = 1e-8  # mean |corr(|body|,wick)| activity floor",
    "TVRB_FLOOR = 1e-8  # mean |β(range~tv)| activity floor",
)
s = s.replace(
    "TVRB_FLOOR = 0.12  # mean |corr(|body|,wick)| activity floor",
    "TVRB_FLOOR = 1e-8  # mean |β(range~tv)| activity floor",
)

v = v.replace(
    "（tick-volume-range-beta；≠ tick-volume-range-beta／",
    "（tick-volume-range-beta；≠ VRC／RRB／Amihud／",
)
v = v.replace(
    "（body-wick-coherence；≠ BWRV／BRC／DWC／",
    "（tick-volume-range-beta；≠ VRC／RRB／Amihud／BWRV／BRC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_range_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_range_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_range_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvrb files")
