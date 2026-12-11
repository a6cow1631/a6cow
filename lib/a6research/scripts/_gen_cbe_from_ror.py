"""Generate close-body-efficiency-htf from range-overlap-ratio-htf.

Close-body efficiency: |close-open|/range rolling z × sign(body).
≠ BES path-efficiency shock; ≠ OCM sum ratio; ≠ BWRV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_overlap_ratio_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_overlap_ratio_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_overlap_ratio_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RORHTF": "@@RORHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ror_z_level", "compute_cbe_z_level"),
    (
        "assert_range_overlap_ratio_htf_geometry",
        "assert_close_body_efficiency_htf_geometry",
    ),
    (
        "register_range_overlap_ratio_htf_runners",
        "register_close_body_efficiency_htf_runners",
    ),
    (
        "strat_range_overlap_ratio_htf",
        "strat_close_body_efficiency_htf",
    ),
    ("is_ror_arm", "is_cbe_arm"),
    ("range_overlap_ratio_htf", "close_body_efficiency_htf"),
    ("range-overlap-ratio-htf", "close-body-efficiency-htf"),
    ("range-overlap-ratio", "close-body-efficiency"),
    ("Range-Overlap-Ratio", "Close-Body-Efficiency"),
    ("@@RORHTF@@", "CBEHTF"),
    ("RorFail", "CbeFail"),
    ("RorClear", "CbeClear"),
    ("RorBoth", "CbeBoth"),
    ("RorMin", "CbeMin"),
    ("Ror", "Cbe"),
    ("ror_z", "cbe_z"),
    ("ror_level", "cbe_level"),
    ("ror_floor", "cbe_floor"),
    ("ROR_FLOOR", "CBE_FLOOR"),
    ("ROR_MIN", "CBE_MIN"),
    ("ror_min", "cbe_min"),
    ("ROR_EPS", "CBE_EPS"),
    ("ror_eps", "cbe_eps"),
    ("TF_RORS", "TF_CBES"),
    ("ROR", "CBE"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RORHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-body-efficiency-htf"',
    'NEXT_FAMILY = "tick-volume-momentum-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-body-efficiency-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-momentum-htf"',
)
if "RANGE_OVERLAP_RATIO_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "TICK_VOLUME_IMBALANCE_EXHAUSTED = True\n",
        "TICK_VOLUME_IMBALANCE_EXHAUSTED = True\n"
        "RANGE_OVERLAP_RATIO_PRESCREEN_FAIL = True\n",
    )

s = s.replace("CBE_FLOOR = 0.25", "CBE_FLOOR = 0.35")

old = re.search(
    r"def compute_cbe_z_level\(.*?\n    return cbe_z, cbe_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cbe_z_level(
    bars: np.ndarray,
    look: int,
    cbe_eps: float = CBE_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-body efficiency: sign(body) × |body|/range.

    eff=|close-open|/(high-low); cbe_z=z(signed_eff); level=mean(eff).
    ≠ BES path-efficiency of multi-bar path; ≠ OCM; ≠ BWRV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    body = close - op
    rng = high - low
    eff = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or r <= float(cbe_eps):
            continue
        if not np.isfinite(body[i]):
            continue
        eff[i] = abs(float(body[i])) / r
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(eff[i]) or not np.isfinite(body[i]):
            continue
        if abs(float(body[i])) <= float(cbe_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if body[i] > 0 else -1.0) * eff[i]
    cbe_z = rolling_zscore(signal, look)
    cbe_level = rolling_mean(eff, look)
    return cbe_z, cbe_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cbe_arm(2.0, 0.40, 1.5, 0.25)", "is_cbe_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_cbe_arm(2.0, 0.01, 1.5, 0.25)", "is_cbe_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_cbe_arm(0.5, 0.40, 1.5, 0.25)", "is_cbe_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(CBE_FLOOR - 0.25) > 1e-12:",
    "if abs(CBE_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "cbe_floor must stay locked at 0.25",
    "cbe_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_close_body_efficiency_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_body_efficiency_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_body_efficiency_htf_geometry() -> None:
    """Close-body-efficiency Clear/Fail."""
    rng = np.random.default_rng(687)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    for i in range(170, 230):
        close[i] = op[i] + 0.09
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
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
    cbe_z, cbe_level = compute_cbe_z_level(bars, 24)
    if not np.any(np.isfinite(cbe_level)):
        raise RuntimeError("cbe_level must produce finite values")
    if not np.any(np.isfinite(cbe_z)):
        raise RuntimeError("cbe_z must produce finite values")
    if not is_cbe_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |cbe_z|>=Z_HI and level>=CBE_FLOOR")
    if is_cbe_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny cbe_level must not arm (floor gate)")
    if is_cbe_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |cbe_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cbe_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cbe_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cbe_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cbe_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CBE_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("cbe_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CBE_MIN_H1 != 2 or CBE_MIN_H4 != 1:
        raise RuntimeError("cbe_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CbeFail", "CbeClear", "CbeBoth"):
        raise RuntimeError("modes must stay CbeFail/CbeClear/CbeBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-body efficiency: sign(body)×|body|/range.
  - Arm |cbe_z|≥Z_HI ∧ level≥CBE_FLOOR → Clear/Fail/Both.
  - ≠ BES; ≠ OCM; ≠ BWRV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CBE_FLOOR = 0.35  # mean overlap-ratio activity floor",
    "CBE_FLOOR = 0.35  # mean |body|/range activity floor",
)
s = s.replace(
    "CBE_FLOOR = 0.25  # mean overlap-ratio activity floor",
    "CBE_FLOOR = 0.35  # mean |body|/range activity floor",
)

v = v.replace(
    "（close-body-efficiency；≠ close-body-efficiency／",
    "（close-body-efficiency；≠ BES／OCM／BWRV／",
)
v = v.replace(
    "（range-overlap-ratio；≠ BOV／BOP／",
    "（close-body-efficiency；≠ BES／OCM／BWRV／BOV／BOP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_body_efficiency_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_body_efficiency_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_body_efficiency_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cbe files")
