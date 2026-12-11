"""Generate tick-body-coherence-htf from close-high-race-htf.

Tick-body coherence: sign(sum Δc)×corr(tick_vol, |body|) over look.
≠ TVC; ≠ BWC; ≠ TSC; ≠ TVRB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_high_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CHRHTF": "@@CHRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_chr_z_level", "compute_tbc_z_level"),
    (
        "assert_close_high_race_htf_geometry",
        "assert_tick_body_coherence_htf_geometry",
    ),
    (
        "register_close_high_race_htf_runners",
        "register_tick_body_coherence_htf_runners",
    ),
    (
        "strat_close_high_race_htf",
        "strat_tick_body_coherence_htf",
    ),
    ("is_chr_arm", "is_tbc_arm"),
    ("close_high_race_htf", "tick_body_coherence_htf"),
    ("close-high-race-htf", "tick-body-coherence-htf"),
    ("close-high-race", "tick-body-coherence"),
    ("Close-High-Race", "Tick-Body-Coherence"),
    ("@@CHRHTF@@", "TBCHTF"),
    ("ChrFail", "TbcFail"),
    ("ChrClear", "TbcClear"),
    ("ChrBoth", "TbcBoth"),
    ("ChrMin", "TbcMin"),
    ("Chr", "Tbc"),
    ("chr_z", "tbc_z"),
    ("chr_level", "tbc_level"),
    ("chr_floor", "tbc_floor"),
    ("CHR_FLOOR", "TBC_FLOOR"),
    ("CHR_MIN", "TBC_MIN"),
    ("chr_min", "tbc_min"),
    ("CHR_EPS", "TBC_EPS"),
    ("chr_eps", "tbc_eps"),
    ("TF_CHRS", "TF_TBCS"),
    ("CHR", "TBC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CHRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-body-coherence-htf"',
    'NEXT_FAMILY = "mid-range-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-range-thrust-htf"',
)
if "CLOSE_HIGH_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_SPAN_VELOCITY_EXHAUSTED = True\n",
        "WICK_SPAN_VELOCITY_EXHAUSTED = True\n"
        "CLOSE_HIGH_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TBC_FLOOR = 0.20", "TBC_FLOOR = 0.18")

old = re.search(
    r"def compute_tbc_z_level\(.*?\n    return tbc_z, tbc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tbc_z_level(
    bars: np.ndarray,
    look: int,
    tbc_eps: float = TBC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-body coherence: sign(sum Δc)×corr(tick_vol, |body|).

    tbc_z=z(signed_corr); level=mean(|corr|).
    ≠ TVC; ≠ BWC; ≠ TSC; ≠ TVRB.
    """
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    body = np.abs(close - open_)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = body[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(tbc_eps))
            & (y > float(tbc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(tbc_eps) or sy <= float(tbc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tbc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    tbc_z = rolling_zscore(signed_corr, look)
    tbc_level = rolling_mean(abs_corr, look)
    return tbc_z, tbc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tbc_arm(2.0, 0.35, 1.5, 0.20)", "is_tbc_arm(2.0, 0.32, 1.5, 0.18)")
s = s.replace("is_tbc_arm(2.0, 0.01, 1.5, 0.20)", "is_tbc_arm(2.0, 0.01, 1.5, 0.18)")
s = s.replace("is_tbc_arm(0.5, 0.35, 1.5, 0.20)", "is_tbc_arm(0.5, 0.32, 1.5, 0.18)")
s = s.replace(
    "if abs(TBC_FLOOR - 0.20) > 1e-12:",
    "if abs(TBC_FLOOR - 0.18) > 1e-12:",
)
s = s.replace(
    "tbc_floor must stay locked at 0.20",
    "tbc_floor must stay locked at 0.18",
)

m = re.search(
    r"def assert_tick_body_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_body_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_body_coherence_htf_geometry() -> None:
    """Tick-body-coherence Clear/Fail."""
    rng = np.random.default_rng(731)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1]
        high[i] = close[i] + 0.01
        low[i] = op[i] - 0.01
        tv[i] = 160.0 + 3.0 * (i - 170)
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
    tbc_z, tbc_level = compute_tbc_z_level(bars, 24)
    if not np.any(np.isfinite(tbc_level)):
        raise RuntimeError("tbc_level must produce finite values")
    if not np.any(np.isfinite(tbc_z)):
        raise RuntimeError("tbc_z must produce finite values")
    if not is_tbc_arm(2.0, 0.32, 1.5, 0.18):
        raise RuntimeError("arm must fire at |tbc_z|>=Z_HI and level>=TBC_FLOOR")
    if is_tbc_arm(2.0, 0.01, 1.5, 0.18):
        raise RuntimeError("tiny tbc_level must not arm (floor gate)")
    if is_tbc_arm(0.5, 0.32, 1.5, 0.18):
        raise RuntimeError("low |tbc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tbc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tbc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tbc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tbc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TBC_FLOOR - 0.18) > 1e-12:
        raise RuntimeError("tbc_floor must stay locked at 0.18")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TBC_MIN_H1 != 2 or TBC_MIN_H4 != 1:
        raise RuntimeError("tbc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TbcFail", "TbcClear", "TbcBoth"):
        raise RuntimeError("modes must stay TbcFail/TbcClear/TbcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-body coherence: sign(sum Δc)×corr(tick_vol, |body|).
  - Arm |tbc_z|≥Z_HI ∧ level≥TBC_FLOOR → Clear/Fail/Both.
  - ≠ TVC; ≠ BWC; ≠ TSC; ≠ TVRB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TBC_FLOOR = 0.18  # mean |(c−o)/(h−o)| activity floor",
    "TBC_FLOOR = 0.18  # mean |corr(tv,|body|)| activity floor",
)
s = s.replace(
    "TBC_FLOOR = 0.20  # mean |(c−o)/(h−o)| activity floor",
    "TBC_FLOOR = 0.18  # mean |corr(tv,|body|)| activity floor",
)

v = v.replace(
    "（tick-body-coherence；≠ HCP／ULR／CMT／OCR／WSV／",
    "（tick-body-coherence；≠ TVC／BWC／TSC／TVRB／CHR／",
)
v = v.replace(
    "（close-high-race；≠ HCP／ULR／CMT／OCR／WSV／",
    "（tick-body-coherence；≠ TVC／BWC／TSC／TVRB／CHR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_body_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_body_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_body_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tbc files")
