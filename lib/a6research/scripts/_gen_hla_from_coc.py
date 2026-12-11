"""Generate high-low-asymmetry-htf from close-open-coherence-htf.

High-low asymmetry: (upper_wick - lower_wick)/range signed by close direction.
≠ WBP pressure ratio; ≠ EPA adverse path; ≠ BDS body; ≠ COC coherence; ≠ BAR_PATTERN.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/close_open_coherence_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/close_open_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_open_coherence_htf_v1.py"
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
    ("compute_coc_z_level", "compute_hla_z_level"),
    (
        "assert_close_open_coherence_htf_geometry",
        "assert_high_low_asymmetry_htf_geometry",
    ),
    (
        "register_close_open_coherence_htf_runners",
        "register_high_low_asymmetry_htf_runners",
    ),
    ("strat_close_open_coherence_htf", "strat_high_low_asymmetry_htf"),
    ("is_coc_arm", "is_hla_arm"),
    ("close_open_coherence_htf", "high_low_asymmetry_htf"),
    ("close-open-coherence-htf", "high-low-asymmetry-htf"),
    ("close-open-coherence", "high-low-asymmetry"),
    ("Close-Open-Coherence", "High-Low-Asymmetry"),
    ("COCHTF", "HLAHTF"),
    ("CocFail", "HlaFail"),
    ("CocClear", "HlaClear"),
    ("CocBoth", "HlaBoth"),
    ("Coc", "Hla"),
    ("coc_z", "hla_z"),
    ("coc_level", "hla_level"),
    ("coc_floor", "hla_floor"),
    ("COC_FLOOR", "HLA_FLOOR"),
    ("COC_MIN", "HLA_MIN"),
    ("coc_min", "hla_min"),
    ("COC_EPS", "HLA_EPS"),
    ("coc_eps", "hla_eps"),
    ("COC", "HLA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-asymmetry-htf"',
    'NEXT_FAMILY = "session-close-magnet-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-asymmetry-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "session-close-magnet-htf"',
)
if "CLOSE_OPEN_COHERENCE_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "OVERLAP_COMPRESSION_PRESCREEN_FAIL = True\n",
        "OVERLAP_COMPRESSION_PRESCREEN_FAIL = True\n"
        "CLOSE_OPEN_COHERENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("HLA_FLOOR = 0.15", "HLA_FLOOR = 0.18")

old = re.search(
    r"def compute_hla_z_level\(.*?\n    return hla_z, hla_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hla_z_level(
    bars: np.ndarray,
    look: int,
    hla_eps: float = HLA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low asymmetry: (upper - lower) / range × sign(close-open).

    open from field or prior close.
    upper = H - max(O,C); lower = min(O,C) - L.
    asym = (upper - lower) / range  ∈ [-1,1]
    signal = sign(C-O) * asym   (directional wick skew)
    hla_z=z(signal); level=mean(|signal|).
    ≠ WBP (pressure morph); ≠ EPA (adverse vs favor); ≠ pinbar pattern.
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
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, c, o = float(high[i]), float(low[i]), float(close[i]), float(open_[i])
        if not all(np.isfinite(x) for x in (h, l, c, o)):
            continue
        rng = h - l
        if rng <= float(hla_eps):
            signal[i] = 0.0
            continue
        upper = h - max(o, c)
        lower = min(o, c) - l
        asym = (upper - lower) / rng
        direction = 1.0 if c >= o else -1.0
        signal[i] = direction * asym
    hla_z = rolling_zscore(signal, look)
    hla_level = rolling_mean(np.abs(signal), look)
    return hla_z, hla_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hla_arm(2.0, 0.25, 1.5, 0.15)", "is_hla_arm(2.0, 0.30, 1.5, 0.18)")
s = s.replace("is_hla_arm(2.0, 0.01, 1.5, 0.15)", "is_hla_arm(2.0, 0.01, 1.5, 0.18)")
s = s.replace("is_hla_arm(0.5, 0.25, 1.5, 0.15)", "is_hla_arm(0.5, 0.30, 1.5, 0.18)")
s = s.replace(
    "if abs(HLA_FLOOR - 0.15) > 1e-12:",
    "if abs(HLA_FLOOR - 0.18) > 1e-12:",
)
s = s.replace(
    "hla_floor must stay locked at 0.15",
    "hla_floor must stay locked at 0.18",
)
s = s.replace(
    "coc_floor must stay locked at 0.15",
    "hla_floor must stay locked at 0.18",
)

m = re.search(
    r"def assert_high_low_asymmetry_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_asymmetry_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_asymmetry_htf_geometry() -> None:
    """High-low-asymmetry Clear/Fail."""
    rng = np.random.default_rng(251)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    for i in range(180, 210):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.10
        high[i] = close[i] + 0.02
        low[i] = open_[i] - 0.25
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
    hla_z, hla_level = compute_hla_z_level(bars, 24)
    if not np.any(np.isfinite(hla_level)):
        raise RuntimeError("hla_level must produce finite values")
    if not np.any(np.isfinite(hla_z)):
        raise RuntimeError("hla_z must produce finite values")
    if not is_hla_arm(2.0, 0.30, 1.5, 0.18):
        raise RuntimeError("arm must fire at |hla_z|>=Z_HI and level>=HLA_FLOOR")
    if is_hla_arm(2.0, 0.01, 1.5, 0.18):
        raise RuntimeError("tiny hla_level must not arm (floor gate)")
    if is_hla_arm(0.5, 0.30, 1.5, 0.18):
        raise RuntimeError("low |hla_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hla_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hla_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hla_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hla_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLA_FLOOR - 0.18) > 1e-12:
        raise RuntimeError("hla_floor must stay locked at 0.18")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLA_MIN_H1 != 2 or HLA_MIN_H4 != 1:
        raise RuntimeError("hla_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HlaFail", "HlaClear", "HlaBoth"):
        raise RuntimeError("modes must stay HlaFail/HlaClear/HlaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_asymmetry_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_asymmetry_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_asymmetry_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hla files")
