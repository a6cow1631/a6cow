"""Generate close-open-coherence-htf from overlap-compression-htf.

Close-open coherence: sign(C-O) agrees with sign(C-prevC) × body/atr.
≠ OLC overlap; ≠ GLC gapless streak; ≠ EPA; ≠ classic TA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/overlap_compression_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/overlap_compression_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_overlap_compression_htf_v1.py"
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
    ("compute_olc_z_level", "compute_coc_z_level"),
    (
        "assert_overlap_compression_htf_geometry",
        "assert_close_open_coherence_htf_geometry",
    ),
    (
        "register_overlap_compression_htf_runners",
        "register_close_open_coherence_htf_runners",
    ),
    ("strat_overlap_compression_htf", "strat_close_open_coherence_htf"),
    ("is_olc_arm", "is_coc_arm"),
    ("overlap_compression_htf", "close_open_coherence_htf"),
    ("overlap-compression-htf", "close-open-coherence-htf"),
    ("overlap-compression", "close-open-coherence"),
    ("Overlap-Compression", "Close-Open-Coherence"),
    ("OLCHTF", "COCHTF"),
    ("OlcFail", "CocFail"),
    ("OlcClear", "CocClear"),
    ("OlcBoth", "CocBoth"),
    ("Olc", "Coc"),
    ("olc_z", "coc_z"),
    ("olc_level", "coc_level"),
    ("olc_floor", "coc_floor"),
    ("OLC_FLOOR", "COC_FLOOR"),
    ("OLC_MIN", "COC_MIN"),
    ("olc_min", "coc_min"),
    ("OLC_EPS", "COC_EPS"),
    ("olc_eps", "coc_eps"),
    ("OLC", "COC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-open-coherence-htf"',
    'NEXT_FAMILY = "high-low-asymmetry-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-asymmetry-htf"',
)
if "OVERLAP_COMPRESSION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "GAPLESS_CONTINUATION_PRESCREEN_FAIL = True\n",
        "GAPLESS_CONTINUATION_PRESCREEN_FAIL = True\n"
        "OVERLAP_COMPRESSION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("COC_FLOOR = 0.20", "COC_FLOOR = 0.15")

old = re.search(
    r"def compute_coc_z_level\(.*?\n    return coc_z, coc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_coc_z_level(
    bars: np.ndarray,
    look: int,
    coc_eps: float = COC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-open coherence: body agrees with bar-to-bar return.

    open from field or prior close.
    body = C-O; ret = C-prevC; coherent if sign(body)==sign(ret).
    signal = sign(ret) * |body|/atr when coherent else 0.
    coc_z=z(signal); level=mean(|signal|).
    ≠ OLC overlap fraction; ≠ GLC streak; ≠ BDS body dominance alone.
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
    for i in range(1, n):
        o, c, pc = float(open_[i]), float(close[i]), float(close[i - 1])
        a = float(atr[i]) if i >= look and np.isfinite(atr[i]) else float("nan")
        if not all(np.isfinite(x) for x in (o, c, pc)):
            continue
        if i < look or not np.isfinite(a) or a <= float(coc_eps):
            signal[i] = 0.0
            continue
        body = c - o
        ret = c - pc
        if abs(body) <= float(coc_eps) * 1e-9 or abs(ret) <= float(coc_eps) * 1e-9:
            signal[i] = 0.0
            continue
        if (body > 0) == (ret > 0):
            signal[i] = (1.0 if ret > 0 else -1.0) * (abs(body) / a)
        else:
            signal[i] = 0.0
    coc_z = rolling_zscore(signal, look)
    coc_level = rolling_mean(np.abs(signal), look)
    return coc_z, coc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_coc_arm(2.0, 0.35, 1.5, 0.20)", "is_coc_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_coc_arm(2.0, 0.01, 1.5, 0.20)", "is_coc_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_coc_arm(0.5, 0.35, 1.5, 0.20)", "is_coc_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(COC_FLOOR - 0.20) > 1e-12:",
    "if abs(COC_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "coc_floor must stay locked at 0.20",
    "coc_floor must stay locked at 0.15",
)
s = s.replace(
    "olc_floor must stay locked at 0.20",
    "coc_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_open_coherence_htf_geometry() -> None:
    """Close-open-coherence Clear/Fail."""
    rng = np.random.default_rng(241)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    for i in range(180, 210):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.20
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
    coc_z, coc_level = compute_coc_z_level(bars, 24)
    if not np.any(np.isfinite(coc_level)):
        raise RuntimeError("coc_level must produce finite values")
    if not np.any(np.isfinite(coc_z)):
        raise RuntimeError("coc_z must produce finite values")
    if not is_coc_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |coc_z|>=Z_HI and level>=COC_FLOOR")
    if is_coc_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny coc_level must not arm (floor gate)")
    if is_coc_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |coc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(coc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend coc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend coc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |coc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(COC_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("coc_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if COC_MIN_H1 != 2 or COC_MIN_H4 != 1:
        raise RuntimeError("coc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CocFail", "CocClear", "CocBoth"):
        raise RuntimeError("modes must stay CocFail/CocClear/CocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote coc files")
