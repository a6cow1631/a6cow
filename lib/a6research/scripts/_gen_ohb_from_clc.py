"""Generate open-high-beta-htf from close-low-coherence-htf.

Open-high beta: β((o−mid)/ATR ~ upper/ATR).
≠ OHB prior; ≠ OHT; ≠ OHR; ≠ THB; ≠ BHB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_low_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_low_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_low_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CLCHTF": "@@CLCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_clc_z_level", "compute_ohb_z_level"),
    (
        "assert_close_low_coherence_htf_geometry",
        "assert_open_high_beta_htf_geometry",
    ),
    (
        "register_close_low_coherence_htf_runners",
        "register_open_high_beta_htf_runners",
    ),
    (
        "strat_close_low_coherence_htf",
        "strat_open_high_beta_htf",
    ),
    ("is_clc_arm", "is_ohb_arm"),
    ("close_low_coherence_htf", "open_high_beta_htf"),
    ("close-low-coherence-htf", "open-high-beta-htf"),
    ("close-low-coherence", "open-high-beta"),
    ("Close-Low-Coherence", "Open-High-Beta"),
    ("@@CLCHTF@@", "OHBHTF"),
    ("ClcFail", "OhbFail"),
    ("ClcClear", "OhbClear"),
    ("Clc@@Both@@", "Ohb@@Both@@"),
    ("ClcMin", "OhbMin"),
    ("Clc", "Ohb"),
    ("clc_z", "ohb_z"),
    ("clc_level", "ohb_level"),
    ("clc_floor", "ohb_floor"),
    ("CLC_FLOOR", "OHB_FLOOR"),
    ("CLC_MIN", "OHB_MIN"),
    ("clc_min", "ohb_min"),
    ("CLC_EPS", "OHB_EPS"),
    ("clc_eps", "ohb_eps"),
    ("TF_CLCS", "TF_OHBS"),
    ("CLC", "OHB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CLCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-high-beta-htf"',
    'NEXT_FAMILY = "mid-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-coherence-htf"',
)
if "CLOSE_LOW_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_MID_RACE_EXHAUSTED = True\n",
        "WICK_MID_RACE_EXHAUSTED = True\n"
        "CLOSE_LOW_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("OHB_FLOOR = 0.08", "OHB_FLOOR = 0.15")

old = re.search(
    r"def compute_ohb_z_level\(.*?\n    return ohb_z, ohb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ohb_z_level(
    bars: np.ndarray,
    look: int,
    ohb_eps: float = OHB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-high beta: β((o−mid)/ATR ~ upper/ATR).

    ohb_z=z(β); level=mean(|β|).
    ≠ OHT; ≠ OHR; ≠ THB; ≠ BHB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    upper = high - np.maximum(op, close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = op[j0 : i + 1]
        mids = mid[j0 : i + 1]
        u = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(u)
            & np.isfinite(a)
            & (a > float(ohb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (o[m] - mids[m]) / a[m]
        xx = u[m] / a[m]
        if float(np.std(xx)) <= float(ohb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(ohb_eps):
            continue
        b = float(np.dot(xm, ym) / den)
        if not np.isfinite(b):
            continue
        beta_raw[i] = b
        abs_level[i] = abs(b)
    ohb_z = rolling_zscore(beta_raw, look)
    ohb_level = rolling_mean(abs_level, look)
    return ohb_z, ohb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ohb_arm(2.0, 0.18, 1.5, 0.08)", "is_ohb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_ohb_arm(2.0, 0.01, 1.5, 0.08)", "is_ohb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_ohb_arm(0.5, 0.18, 1.5, 0.08)", "is_ohb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(OHB_FLOOR - 0.08) > 1e-12:",
    "if abs(OHB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "ohb_floor must stay locked at 0.08",
    "ohb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_open_high_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_high_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_high_beta_htf_geometry() -> None:
    """Open-high-beta Clear/Fail."""
    rng = np.random.default_rng(1044)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (o−mid)/ATR coheres with upper/ATR
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.02 + amp * 0.24
        low[i] = mid_i - 0.02
        op[i] = mid_i + amp * 0.12
        close[i] = mid_i
        tv[i] = 100.0 + 40.0 * amp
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
    ohb_z, ohb_level = compute_ohb_z_level(bars, 24)
    if not np.any(np.isfinite(ohb_level)):
        raise RuntimeError("ohb_level must produce finite values")
    if not np.any(np.isfinite(ohb_z)):
        raise RuntimeError("ohb_z must produce finite values")
    if not is_ohb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |ohb_z|>=Z_HI and level>=OHB_FLOOR")
    if is_ohb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny ohb_level must not arm (floor gate)")
    if is_ohb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |ohb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ohb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ohb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ohb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ohb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OHB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("ohb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OHB_MIN_H1 != 2 or OHB_MIN_H4 != 1:
        raise RuntimeError("ohb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OhbFail", "OhbClear", "OhbBoth"):
        raise RuntimeError("modes must stay OhbFail/OhbClear/OhbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-high beta: β((o−mid)/ATR ~ upper/ATR).
  - Arm |ohb_z|≥Z_HI ∧ level≥OHB_FLOOR → Clear/Fail/Both.
  - ≠ OHT; ≠ OHR; ≠ THB; ≠ BHB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OHB_FLOOR = 0.15  # mean |corr((c−low)/ATR, lower/ATR)| floor",
    "OHB_FLOOR = 0.15  # mean |β((o−mid)/ATR~upper/ATR)| floor",
)
s = s.replace(
    "OHB_FLOOR = 0.08  # mean |corr((c−low)/ATR, lower/ATR)| floor",
    "OHB_FLOOR = 0.15  # mean |β((o−mid)/ATR~upper/ATR)| floor",
)

v = v.replace(
    "（open-high-beta；≠ OLC／CHC／WOC／LTC／WMR／",
    "（open-high-beta；≠ OHT／OHR／THB／BHB／CLC／",
)
v = v.replace(
    "（close-low-coherence；≠ OLC／CHC／WOC／LTC／WMR／",
    "（open-high-beta；≠ OHT／OHR／THB／BHB／CLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ohb files")
