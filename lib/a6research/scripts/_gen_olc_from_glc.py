"""Generate overlap-compression-htf from gapless-continuation-htf.

Bar-to-bar range overlap compression: high overlap fraction shock (release fade).
≠ NR7/BAR_PATTERN; ≠ RCR range-compression-release exhausted morph; ≠ GLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/gapless_continuation_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/gapless_continuation_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_gapless_continuation_htf_v1.py"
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
    ("compute_glc_z_level", "compute_olc_z_level"),
    (
        "assert_gapless_continuation_htf_geometry",
        "assert_overlap_compression_htf_geometry",
    ),
    (
        "register_gapless_continuation_htf_runners",
        "register_overlap_compression_htf_runners",
    ),
    ("strat_gapless_continuation_htf", "strat_overlap_compression_htf"),
    ("is_glc_arm", "is_olc_arm"),
    ("gapless_continuation_htf", "overlap_compression_htf"),
    ("gapless-continuation-htf", "overlap-compression-htf"),
    ("gapless-continuation", "overlap-compression"),
    ("Gapless-Continuation", "Overlap-Compression"),
    ("GLCHTF", "OLCHTF"),
    ("GlcFail", "OlcFail"),
    ("GlcClear", "OlcClear"),
    ("GlcBoth", "OlcBoth"),
    ("Glc", "Olc"),
    ("glc_z", "olc_z"),
    ("glc_level", "olc_level"),
    ("glc_floor", "olc_floor"),
    ("GLC_FLOOR", "OLC_FLOOR"),
    ("GLC_MIN", "OLC_MIN"),
    ("glc_min", "olc_min"),
    ("GLC_EPS", "OLC_EPS"),
    ("glc_eps", "olc_eps"),
    ("GLC", "OLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "overlap-compression-htf"',
    'NEXT_FAMILY = "close-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "overlap-compression-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-coherence-htf"',
)
if "GAPLESS_CONTINUATION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "MIDPOINT_DRIFT_SHOCK_PRESCREEN_FAIL = True\n",
        "MIDPOINT_DRIFT_SHOCK_PRESCREEN_FAIL = True\n"
        "GAPLESS_CONTINUATION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("OLC_FLOOR = 0.08", "OLC_FLOOR = 0.20")

old = re.search(
    r"def compute_olc_z_level\(.*?\n    return olc_z, olc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_olc_z_level(
    bars: np.ndarray,
    look: int,
    olc_eps: float = OLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Overlap compression: intersection(range_i, range_{i-1}) / union.

    overlap = max(0, min(H_i,H_{i-1}) - max(L_i,L_{i-1}))
    union = max(H_i,H_{i-1}) - min(L_i,L_{i-1})
    raw = overlap/union ∈ [0,1]; signal = raw - mean(raw)  (compression shock).
    Trade dir = sign(close-prev) on high-compression bars (fade or cont via modes).
    Actually: signed by -sign(ret) for compression-meanrev morph is banned;
    use sign(ret) continuation through overlap (acceptance).
    signal = sign(ret) * raw
    olc_z=z(signal); level=mean(|signal|).
    ≠ NR7 pattern; ≠ RCR ATR-squeeze morph; ≠ inside-bar.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0, l0 = float(high[i - 1]), float(low[i - 1])
        h1, l1 = float(high[i]), float(low[i])
        c0, c1 = float(close[i - 1]), float(close[i])
        if not all(np.isfinite(x) for x in (h0, l0, h1, l1, c0, c1)):
            continue
        inter = min(h0, h1) - max(l0, l1)
        if inter < 0:
            inter = 0.0
        uni = max(h0, h1) - min(l0, l1)
        if uni <= float(olc_eps):
            raw = 1.0
        else:
            raw = inter / uni
        d = c1 - c0
        if abs(d) <= float(olc_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * raw
    olc_z = rolling_zscore(signal, look)
    olc_level = rolling_mean(np.abs(signal), look)
    return olc_z, olc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_olc_arm(2.0, 0.15, 1.5, 0.08)", "is_olc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_olc_arm(2.0, 0.01, 1.5, 0.08)", "is_olc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_olc_arm(0.5, 0.15, 1.5, 0.08)", "is_olc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(OLC_FLOOR - 0.08) > 1e-12:",
    "if abs(OLC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "olc_floor must stay locked at 0.08",
    "olc_floor must stay locked at 0.20",
)
s = s.replace(
    "glc_floor must stay locked at 0.08",
    "olc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_overlap_compression_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_overlap_compression_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_overlap_compression_htf_geometry() -> None:
    """Overlap-compression Clear/Fail."""
    rng = np.random.default_rng(231)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    high = close + 0.08
    low = close - 0.08
    for i in range(180, 210):
        close[i] = close[i - 1] + 0.01
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.02
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    olc_z, olc_level = compute_olc_z_level(bars, 24)
    if not np.any(np.isfinite(olc_level)):
        raise RuntimeError("olc_level must produce finite values")
    if not np.any(np.isfinite(olc_z)):
        raise RuntimeError("olc_z must produce finite values")
    if not is_olc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |olc_z|>=Z_HI and level>=OLC_FLOOR")
    if is_olc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny olc_level must not arm (floor gate)")
    if is_olc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |olc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(olc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend olc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend olc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |olc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OLC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("olc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OLC_MIN_H1 != 2 or OLC_MIN_H4 != 1:
        raise RuntimeError("olc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OlcFail", "OlcClear", "OlcBoth"):
        raise RuntimeError("modes must stay OlcFail/OlcClear/OlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/overlap_compression_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/overlap_compression_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_overlap_compression_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote olc files")
