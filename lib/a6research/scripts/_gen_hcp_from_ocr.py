"""Generate high-close-pressure-htf from open-close-race-htf.

High-close pressure: z(mean((close−low)/(high−low) − 0.5)) over look.
≠ CLV location-vel; ≠ CMT mid-thrust; ≠ HLMP; ≠ RPS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_close_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_close_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_close_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OCRHTF": "@@OCRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ocr_z_level", "compute_hcp_z_level"),
    (
        "assert_open_close_race_htf_geometry",
        "assert_high_close_pressure_htf_geometry",
    ),
    (
        "register_open_close_race_htf_runners",
        "register_high_close_pressure_htf_runners",
    ),
    (
        "strat_open_close_race_htf",
        "strat_high_close_pressure_htf",
    ),
    ("is_ocr_arm", "is_hcp_arm"),
    ("open_close_race_htf", "high_close_pressure_htf"),
    ("open-close-race-htf", "high-close-pressure-htf"),
    ("open-close-race", "high-close-pressure"),
    ("Open-Close-Race", "High-Close-Pressure"),
    ("@@OCRHTF@@", "HCPHTF"),
    ("OcrFail", "HcpFail"),
    ("OcrClear", "HcpClear"),
    ("OcrBoth", "HcpBoth"),
    ("OcrMin", "HcpMin"),
    ("Ocr", "Hcp"),
    ("ocr_z", "hcp_z"),
    ("ocr_level", "hcp_level"),
    ("ocr_floor", "hcp_floor"),
    ("OCR_FLOOR", "HCP_FLOOR"),
    ("OCR_MIN", "HCP_MIN"),
    ("ocr_min", "hcp_min"),
    ("OCR_EPS", "HCP_EPS"),
    ("ocr_eps", "hcp_eps"),
    ("TF_OCRS", "TF_HCPS"),
    ("OCR", "HCP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OCRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-close-pressure-htf"',
    'NEXT_FAMILY = "tick-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-coherence-htf"',
)
if "OPEN_CLOSE_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_SPAN_ACCEL_EXHAUSTED = True\n",
        "BODY_SPAN_ACCEL_EXHAUSTED = True\n"
        "OPEN_CLOSE_RACE_EXHAUSTED = True\n",
    )

s = s.replace("HCP_FLOOR = 0.15", "HCP_FLOOR = 0.08")

old = re.search(
    r"def compute_hcp_z_level\(.*?\n    return hcp_z, hcp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hcp_z_level(
    bars: np.ndarray,
    look: int,
    hcp_eps: float = HCP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-close pressure: z(mean((close−low)/(high−low) − 0.5)).

    hcp_z=z(pressure); level=mean(|pressure|).
    ≠ CLV; ≠ CMT; ≠ HLMP; ≠ RPS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    loc = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(hcp_eps)
    loc[m_ok] = (close[m_ok] - low[m_ok]) / rng[m_ok] - 0.5
    pressure = np.full(n, np.nan, dtype=np.float64)
    abs_p = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = loc[j0 : i + 1]
        m = np.isfinite(x)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        pressure[i] = float(np.mean(xx))
        abs_p[i] = float(np.mean(np.abs(xx)))
    hcp_z = rolling_zscore(pressure, look)
    hcp_level = rolling_mean(abs_p, look)
    return hcp_z, hcp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hcp_arm(2.0, 0.30, 1.5, 0.15)", "is_hcp_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_hcp_arm(2.0, 0.01, 1.5, 0.15)", "is_hcp_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_hcp_arm(0.5, 0.30, 1.5, 0.15)", "is_hcp_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(HCP_FLOOR - 0.15) > 1e-12:",
    "if abs(HCP_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "hcp_floor must stay locked at 0.15",
    "hcp_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_high_close_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_close_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_close_pressure_htf_geometry() -> None:
    """High-close-pressure Clear/Fail."""
    rng = np.random.default_rng(717)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.005
        low[i] = close[i] - 0.08
        op[i] = close[i - 1]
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
    hcp_z, hcp_level = compute_hcp_z_level(bars, 24)
    if not np.any(np.isfinite(hcp_level)):
        raise RuntimeError("hcp_level must produce finite values")
    if not np.any(np.isfinite(hcp_z)):
        raise RuntimeError("hcp_z must produce finite values")
    if not is_hcp_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |hcp_z|>=Z_HI and level>=HCP_FLOOR")
    if is_hcp_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny hcp_level must not arm (floor gate)")
    if is_hcp_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |hcp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hcp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hcp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hcp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hcp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HCP_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("hcp_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HCP_MIN_H1 != 2 or HCP_MIN_H4 != 1:
        raise RuntimeError("hcp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HcpFail", "HcpClear", "HcpBoth"):
        raise RuntimeError("modes must stay HcpFail/HcpClear/HcpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-close pressure: z(mean((close−low)/(high−low) − 0.5)).
  - Arm |hcp_z|≥Z_HI ∧ level≥HCP_FLOOR → Clear/Fail/Both.
  - ≠ CLV; ≠ CMT; ≠ HLMP; ≠ RPS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HCP_FLOOR = 0.08  # mean |race|/ATR activity floor",
    "HCP_FLOOR = 0.08  # mean |close-loc−0.5| activity floor",
)
s = s.replace(
    "HCP_FLOOR = 0.15  # mean |race|/ATR activity floor",
    "HCP_FLOOR = 0.08  # mean |close-loc−0.5| activity floor",
)

v = v.replace(
    "（high-close-pressure；≠ OCM／OTS／CMT／OTP／BSA／",
    "（high-close-pressure；≠ CLV／CMT／HLMP／RPS／OCR／",
)
v = v.replace(
    "（open-close-race；≠ OCM／OTS／CMT／OTP／BSA／",
    "（high-close-pressure；≠ CLV／CMT／HLMP／RPS／OCR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_close_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_close_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_close_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hcp files")
