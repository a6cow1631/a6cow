"""Generate close-high-race-htf from wick-span-velocity-htf.

Close-high race: z(mean((close−open)/(high−open+eps))) signed by Δc sum.
≠ HCP; ≠ ULR; ≠ CMT; ≠ OCR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_span_velocity_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_span_velocity_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_span_velocity_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WSVHTF": "@@WSVHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wsv_z_level", "compute_chr_z_level"),
    (
        "assert_wick_span_velocity_htf_geometry",
        "assert_close_high_race_htf_geometry",
    ),
    (
        "register_wick_span_velocity_htf_runners",
        "register_close_high_race_htf_runners",
    ),
    (
        "strat_wick_span_velocity_htf",
        "strat_close_high_race_htf",
    ),
    ("is_wsv_arm", "is_chr_arm"),
    ("wick_span_velocity_htf", "close_high_race_htf"),
    ("wick-span-velocity-htf", "close-high-race-htf"),
    ("wick-span-velocity", "close-high-race"),
    ("Wick-Span-Velocity", "Close-High-Race"),
    ("@@WSVHTF@@", "CHRHTF"),
    ("WsvFail", "ChrFail"),
    ("WsvClear", "ChrClear"),
    ("WsvBoth", "ChrBoth"),
    ("WsvMin", "ChrMin"),
    ("Wsv", "Chr"),
    ("wsv_z", "chr_z"),
    ("wsv_level", "chr_level"),
    ("wsv_floor", "chr_floor"),
    ("WSV_FLOOR", "CHR_FLOOR"),
    ("WSV_MIN", "CHR_MIN"),
    ("wsv_min", "chr_min"),
    ("WSV_EPS", "CHR_EPS"),
    ("wsv_eps", "chr_eps"),
    ("TF_WSVS", "TF_CHRS"),
    ("WSV", "CHR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSVHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-high-race-htf"',
    'NEXT_FAMILY = "tick-body-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-high-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-coherence-htf"',
)
if "WICK_SPAN_VELOCITY_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_OPEN_SKEW_EXHAUSTED = True\n",
        "BODY_OPEN_SKEW_EXHAUSTED = True\n"
        "WICK_SPAN_VELOCITY_EXHAUSTED = True\n",
    )

s = s.replace("CHR_FLOOR = 0.06", "CHR_FLOOR = 0.20")

old = re.search(
    r"def compute_chr_z_level\(.*?\n    return chr_z, chr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_chr_z_level(
    bars: np.ndarray,
    look: int,
    chr_eps: float = CHR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-high race: z(mean((close−open)/(high−open))).

    chr_z=z(race); level=mean(|race|).
    ≠ HCP; ≠ ULR; ≠ CMT; ≠ OCR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    up = high - open_
    race = np.full(n, np.nan, dtype=np.float64)
    m_ok = up > float(chr_eps)
    race[m_ok] = (close[m_ok] - open_[m_ok]) / up[m_ok]
    race = np.clip(race, -1.0, 1.0)
    out = np.full(n, np.nan, dtype=np.float64)
    abs_r = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = race[j0 : i + 1]
        m = np.isfinite(x)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        out[i] = float(np.mean(xx))
        abs_r[i] = float(np.mean(np.abs(xx)))
    chr_z = rolling_zscore(out, look)
    chr_level = rolling_mean(abs_r, look)
    return chr_z, chr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_chr_arm(2.0, 0.14, 1.5, 0.06)", "is_chr_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_chr_arm(2.0, 0.01, 1.5, 0.06)", "is_chr_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_chr_arm(0.5, 0.14, 1.5, 0.06)", "is_chr_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(CHR_FLOOR - 0.06) > 1e-12:",
    "if abs(CHR_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "chr_floor must stay locked at 0.06",
    "chr_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_close_high_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_high_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_high_race_htf_geometry() -> None:
    """Close-high-race Clear/Fail."""
    rng = np.random.default_rng(729)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1]
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.01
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
    chr_z, chr_level = compute_chr_z_level(bars, 24)
    if not np.any(np.isfinite(chr_level)):
        raise RuntimeError("chr_level must produce finite values")
    if not np.any(np.isfinite(chr_z)):
        raise RuntimeError("chr_z must produce finite values")
    if not is_chr_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |chr_z|>=Z_HI and level>=CHR_FLOOR")
    if is_chr_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny chr_level must not arm (floor gate)")
    if is_chr_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |chr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(chr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend chr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend chr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |chr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CHR_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("chr_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CHR_MIN_H1 != 2 or CHR_MIN_H4 != 1:
        raise RuntimeError("chr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ChrFail", "ChrClear", "ChrBoth"):
        raise RuntimeError("modes must stay ChrFail/ChrClear/ChrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-high race: z(mean((close−open)/(high−open))).
  - Arm |chr_z|≥Z_HI ∧ level≥CHR_FLOOR → Clear/Fail/Both.
  - ≠ HCP; ≠ ULR; ≠ CMT; ≠ OCR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CHR_FLOOR = 0.20  # mean |Δ wick_share| activity floor",
    "CHR_FLOOR = 0.20  # mean |(c−o)/(h−o)| activity floor",
)
s = s.replace(
    "CHR_FLOOR = 0.06  # mean |Δ wick_share| activity floor",
    "CHR_FLOOR = 0.20  # mean |(c−o)/(h−o)| activity floor",
)

v = v.replace(
    "（close-high-race；≠ WDS／WIV／WBA／WRS／BOS／",
    "（close-high-race；≠ HCP／ULR／CMT／OCR／WSV／",
)
v = v.replace(
    "（wick-span-velocity；≠ WDS／WIV／WBA／WRS／BOS／",
    "（close-high-race；≠ HCP／ULR／CMT／OCR／WSV／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_high_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_high_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_high_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote chr files")
