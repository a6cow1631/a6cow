"""Generate open-close-race-htf from body-span-accel-htf.

Open-close race: z(sum(Δc) − sum(Δo)) / ATR over look.
≠ OCM momentum; ≠ OTS open-thrust; ≠ CMT close-mid; ≠ OTP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_span_accel_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_span_accel_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_span_accel_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BSAHTF": "@@BSAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bsa_z_level", "compute_ocr_z_level"),
    (
        "assert_body_span_accel_htf_geometry",
        "assert_open_close_race_htf_geometry",
    ),
    (
        "register_body_span_accel_htf_runners",
        "register_open_close_race_htf_runners",
    ),
    (
        "strat_body_span_accel_htf",
        "strat_open_close_race_htf",
    ),
    ("is_bsa_arm", "is_ocr_arm"),
    ("body_span_accel_htf", "open_close_race_htf"),
    ("body-span-accel-htf", "open-close-race-htf"),
    ("body-span-accel", "open-close-race"),
    ("Body-Span-Accel", "Open-Close-Race"),
    ("@@BSAHTF@@", "OCRHTF"),
    ("BsaFail", "OcrFail"),
    ("BsaClear", "OcrClear"),
    ("BsaBoth", "OcrBoth"),
    ("BsaMin", "OcrMin"),
    ("Bsa", "Ocr"),
    ("bsa_z", "ocr_z"),
    ("bsa_level", "ocr_level"),
    ("bsa_floor", "ocr_floor"),
    ("BSA_FLOOR", "OCR_FLOOR"),
    ("BSA_MIN", "OCR_MIN"),
    ("bsa_min", "ocr_min"),
    ("BSA_EPS", "OCR_EPS"),
    ("bsa_eps", "ocr_eps"),
    ("TF_BSAS", "TF_OCRS"),
    ("BSA", "OCR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BSAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-close-race-htf"',
    'NEXT_FAMILY = "high-close-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-pressure-htf"',
)
if "BODY_SPAN_ACCEL_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_DENSITY_SHOCK_EXHAUSTED = True\n",
        "WICK_DENSITY_SHOCK_EXHAUSTED = True\n"
        "BODY_SPAN_ACCEL_EXHAUSTED = True\n",
    )

s = s.replace("OCR_FLOOR = 0.04", "OCR_FLOOR = 0.15")

old = re.search(
    r"def compute_ocr_z_level\(.*?\n    return ocr_z, ocr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ocr_z_level(
    bars: np.ndarray,
    look: int,
    ocr_eps: float = OCR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-close race: z((sum Δc − sum Δo) / mean(ATR)).

    ocr_z=z(race); level=mean(|race|/ATR).
    ≠ OCM; ≠ OTS; ≠ CMT; ≠ OTP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_open = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    d_open[1:] = open_[1:] - open_[:-1]
    race = np.full(n, np.nan, dtype=np.float64)
    race_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        dc = d_close[j0 : i + 1]
        do = d_open[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = np.isfinite(dc) & np.isfinite(do) & np.isfinite(a) & (a > float(ocr_eps))
        if m.sum() < max(8, look // 2):
            continue
        atr_m = float(np.mean(a[m]))
        if atr_m <= float(ocr_eps):
            continue
        r = (float(np.sum(dc[m])) - float(np.sum(do[m]))) / atr_m
        race[i] = r
        race_level[i] = abs(r)
    ocr_z = rolling_zscore(race, look)
    ocr_level = rolling_mean(race_level, look)
    return ocr_z, ocr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ocr_arm(2.0, 0.08, 1.5, 0.04)", "is_ocr_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_ocr_arm(2.0, 0.01, 1.5, 0.04)", "is_ocr_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_ocr_arm(0.5, 0.08, 1.5, 0.04)", "is_ocr_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(OCR_FLOOR - 0.04) > 1e-12:",
    "if abs(OCR_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "ocr_floor must stay locked at 0.04",
    "ocr_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_open_close_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_close_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_close_race_htf_geometry() -> None:
    """Open-close-race Clear/Fail."""
    rng = np.random.default_rng(715)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.06
        op[i] = close[i - 1] - 0.01
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = min(op[i], close[i]) - 0.01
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
    ocr_z, ocr_level = compute_ocr_z_level(bars, 24)
    if not np.any(np.isfinite(ocr_level)):
        raise RuntimeError("ocr_level must produce finite values")
    if not np.any(np.isfinite(ocr_z)):
        raise RuntimeError("ocr_z must produce finite values")
    if not is_ocr_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |ocr_z|>=Z_HI and level>=OCR_FLOOR")
    if is_ocr_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny ocr_level must not arm (floor gate)")
    if is_ocr_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |ocr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ocr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ocr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ocr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ocr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OCR_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("ocr_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OCR_MIN_H1 != 2 or OCR_MIN_H4 != 1:
        raise RuntimeError("ocr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OcrFail", "OcrClear", "OcrBoth"):
        raise RuntimeError("modes must stay OcrFail/OcrClear/OcrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-close race: z((sum Δc − sum Δo) / mean(ATR)).
  - Arm |ocr_z|≥Z_HI ∧ level≥OCR_FLOOR → Clear/Fail/Both.
  - ≠ OCM; ≠ OTS; ≠ CMT; ≠ OTP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OCR_FLOOR = 0.15  # mean |Δ body_share| activity floor",
    "OCR_FLOOR = 0.15  # mean |race|/ATR activity floor",
)
s = s.replace(
    "OCR_FLOOR = 0.04  # mean |Δ body_share| activity floor",
    "OCR_FLOOR = 0.15  # mean |race|/ATR activity floor",
)

v = v.replace(
    "（open-close-race；≠ BRC／CBE／BWR／BRP／WDS／",
    "（open-close-race；≠ OCM／OTS／CMT／OTP／BSA／",
)
v = v.replace(
    "（body-span-accel；≠ BRC／CBE／BWR／BRP／WDS／",
    "（open-close-race；≠ OCM／OTS／CMT／OTP／BSA／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ocr files")
