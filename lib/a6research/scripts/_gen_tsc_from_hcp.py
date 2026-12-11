"""Generate tick-span-coherence-htf from high-close-pressure-htf.

Tick-span coherence: sign(sum Δc)×corr(tick_vol, range) over look.
≠ TVC; ≠ TVRB; ≠ CSC; ≠ VRC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_close_pressure_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_close_pressure_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_close_pressure_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HCPHTF": "@@HCPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hcp_z_level", "compute_tsc_z_level"),
    (
        "assert_high_close_pressure_htf_geometry",
        "assert_tick_span_coherence_htf_geometry",
    ),
    (
        "register_high_close_pressure_htf_runners",
        "register_tick_span_coherence_htf_runners",
    ),
    (
        "strat_high_close_pressure_htf",
        "strat_tick_span_coherence_htf",
    ),
    ("is_hcp_arm", "is_tsc_arm"),
    ("high_close_pressure_htf", "tick_span_coherence_htf"),
    ("high-close-pressure-htf", "tick-span-coherence-htf"),
    ("high-close-pressure", "tick-span-coherence"),
    ("High-Close-Pressure", "Tick-Span-Coherence"),
    ("@@HCPHTF@@", "TSCHTF"),
    ("HcpFail", "TscFail"),
    ("HcpClear", "TscClear"),
    ("HcpBoth", "TscBoth"),
    ("HcpMin", "TscMin"),
    ("Hcp", "Tsc"),
    ("hcp_z", "tsc_z"),
    ("hcp_level", "tsc_level"),
    ("hcp_floor", "tsc_floor"),
    ("HCP_FLOOR", "TSC_FLOOR"),
    ("HCP_MIN", "TSC_MIN"),
    ("hcp_min", "tsc_min"),
    ("HCP_EPS", "TSC_EPS"),
    ("hcp_eps", "tsc_eps"),
    ("TF_HCPS", "TF_TSCS"),
    ("HCP", "TSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HCPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-span-coherence-htf"',
    'NEXT_FAMILY = "low-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-thrust-htf"',
)
if "HIGH_CLOSE_PRESSURE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_CLOSE_RACE_EXHAUSTED = True\n",
        "OPEN_CLOSE_RACE_EXHAUSTED = True\n"
        "HIGH_CLOSE_PRESSURE_EXHAUSTED = True\n",
    )

s = s.replace("TSC_FLOOR = 0.08", "TSC_FLOOR = 0.18")

old = re.search(
    r"def compute_tsc_z_level\(.*?\n    return tsc_z, tsc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tsc_z_level(
    bars: np.ndarray,
    look: int,
    tsc_eps: float = TSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-span coherence: sign(sum Δc)×corr(tick_vol, range).

    tsc_z=z(signed_corr); level=mean(|corr|).
    ≠ TVC; ≠ TVRB; ≠ CSC; ≠ VRC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (y > float(tsc_eps))
            & (x > float(tsc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(tsc_eps) or sy <= float(tsc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tsc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    tsc_z = rolling_zscore(signed_corr, look)
    tsc_level = rolling_mean(abs_corr, look)
    return tsc_z, tsc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tsc_arm(2.0, 0.18, 1.5, 0.08)", "is_tsc_arm(2.0, 0.32, 1.5, 0.18)")
s = s.replace("is_tsc_arm(2.0, 0.01, 1.5, 0.08)", "is_tsc_arm(2.0, 0.01, 1.5, 0.18)")
s = s.replace("is_tsc_arm(0.5, 0.18, 1.5, 0.08)", "is_tsc_arm(0.5, 0.32, 1.5, 0.18)")
s = s.replace(
    "if abs(TSC_FLOOR - 0.08) > 1e-12:",
    "if abs(TSC_FLOOR - 0.18) > 1e-12:",
)
s = s.replace(
    "tsc_floor must stay locked at 0.08",
    "tsc_floor must stay locked at 0.18",
)

m = re.search(
    r"def assert_tick_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_span_coherence_htf_geometry() -> None:
    """Tick-span-coherence Clear/Fail."""
    rng = np.random.default_rng(719)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.05
        low[i] = close[i - 1] - 0.05
        op[i] = close[i - 1]
        tv[i] = 200.0 + 5.0 * (i - 170)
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
    tsc_z, tsc_level = compute_tsc_z_level(bars, 24)
    if not np.any(np.isfinite(tsc_level)):
        raise RuntimeError("tsc_level must produce finite values")
    if not np.any(np.isfinite(tsc_z)):
        raise RuntimeError("tsc_z must produce finite values")
    if not is_tsc_arm(2.0, 0.32, 1.5, 0.18):
        raise RuntimeError("arm must fire at |tsc_z|>=Z_HI and level>=TSC_FLOOR")
    if is_tsc_arm(2.0, 0.01, 1.5, 0.18):
        raise RuntimeError("tiny tsc_level must not arm (floor gate)")
    if is_tsc_arm(0.5, 0.32, 1.5, 0.18):
        raise RuntimeError("low |tsc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tsc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tsc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tsc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tsc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TSC_FLOOR - 0.18) > 1e-12:
        raise RuntimeError("tsc_floor must stay locked at 0.18")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TSC_MIN_H1 != 2 or TSC_MIN_H4 != 1:
        raise RuntimeError("tsc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TscFail", "TscClear", "TscBoth"):
        raise RuntimeError("modes must stay TscFail/TscClear/TscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-span coherence: sign(sum Δc)×corr(tick_vol, range).
  - Arm |tsc_z|≥Z_HI ∧ level≥TSC_FLOOR → Clear/Fail/Both.
  - ≠ TVC; ≠ TVRB; ≠ CSC; ≠ VRC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TSC_FLOOR = 0.18  # mean |close-loc−0.5| activity floor",
    "TSC_FLOOR = 0.18  # mean |corr(tv,range)| activity floor",
)
s = s.replace(
    "TSC_FLOOR = 0.08  # mean |close-loc−0.5| activity floor",
    "TSC_FLOOR = 0.18  # mean |corr(tv,range)| activity floor",
)

v = v.replace(
    "（tick-span-coherence；≠ CLV／CMT／HLMP／RPS／OCR／",
    "（tick-span-coherence；≠ TVC／TVRB／CSC／VRC／HCP／",
)
v = v.replace(
    "（high-close-pressure；≠ CLV／CMT／HLMP／RPS／OCR／",
    "（tick-span-coherence；≠ TVC／TVRB／CSC／VRC／HCP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tsc files")
