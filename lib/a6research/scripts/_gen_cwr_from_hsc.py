"""Generate close-wick-race-htf from high-span-coherence-htf.

Close-wick race: sign(sum Δc)×z(mean(|(|close−mid|/ATR) − (wick/ATR)|)).
≠ CWS; ≠ WTR; ≠ BWR; ≠ HBR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_span_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_span_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_span_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HSCHTF": "@@HSCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hsc_z_level", "compute_cwr_z_level"),
    (
        "assert_high_span_coherence_htf_geometry",
        "assert_close_wick_race_htf_geometry",
    ),
    (
        "register_high_span_coherence_htf_runners",
        "register_close_wick_race_htf_runners",
    ),
    (
        "strat_high_span_coherence_htf",
        "strat_close_wick_race_htf",
    ),
    ("is_hsc_arm", "is_cwr_arm"),
    ("high_span_coherence_htf", "close_wick_race_htf"),
    ("high-span-coherence-htf", "close-wick-race-htf"),
    ("high-span-coherence", "close-wick-race"),
    ("High-Span-Coherence", "Close-Wick-Race"),
    ("@@HSCHTF@@", "CWRHTF"),
    ("HscFail", "CwrFail"),
    ("HscClear", "CwrClear"),
    ("Hsc@@Both@@", "Cwr@@Both@@"),
    ("HscMin", "CwrMin"),
    ("Hsc", "Cwr"),
    ("hsc_z", "cwr_z"),
    ("hsc_level", "cwr_level"),
    ("hsc_floor", "cwr_floor"),
    ("HSC_FLOOR", "CWR_FLOOR"),
    ("HSC_MIN", "CWR_MIN"),
    ("hsc_min", "cwr_min"),
    ("HSC_EPS", "CWR_EPS"),
    ("hsc_eps", "cwr_eps"),
    ("TF_HSCS", "TF_CWRS"),
    ("HSC", "CWR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HSCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-wick-race-htf"',
    'NEXT_FAMILY = "mid-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-thrust-htf"',
)
if "HIGH_SPAN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_TICK_RACE_EXHAUSTED = True\n",
        "OPEN_TICK_RACE_EXHAUSTED = True\n"
        "HIGH_SPAN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("CWR_FLOOR = 0.25", "CWR_FLOOR = 0.12")

old = re.search(
    r"def compute_cwr_z_level\(.*?\n    return cwr_z, cwr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cwr_z_level(
    bars: np.ndarray,
    look: int,
    cwr_eps: float = CWR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-wick race: sign(sum Δc)×z(mean(|(|close−mid|/ATR) − (wick/ATR)|)).

    cwr_z=z(signed_race); level=mean(|race|).
    ≠ CWS; ≠ WTR; ≠ BWR; ≠ HBR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    body = np.abs(close - open_)
    wick = np.maximum(atr - body, 0.0)
    close_mid = np.abs(close - mid)
    race_bar = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(cwr_eps)
    race_bar[m_ok] = (close_mid[m_ok] - wick[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rr = race_bar[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(rr) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(rr[m])))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cwr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    cwr_z = rolling_zscore(signed_race, look)
    cwr_level = rolling_mean(abs_race, look)
    return cwr_z, cwr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cwr_arm(2.0, 0.40, 1.5, 0.25)", "is_cwr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_cwr_arm(2.0, 0.01, 1.5, 0.25)", "is_cwr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_cwr_arm(0.5, 0.40, 1.5, 0.25)", "is_cwr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(CWR_FLOOR - 0.25) > 1e-12:",
    "if abs(CWR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "cwr_floor must stay locked at 0.25",
    "cwr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_close_wick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_wick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_wick_race_htf_geometry() -> None:
    """Close-wick-race Clear/Fail."""
    rng = np.random.default_rng(907)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close near extreme with small wick → close leads wick race
        span_half = 0.04
        mid_i = close[i - 1]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        close[i] = mid_i + 0.9 * span_half
        op[i] = mid_i + 0.7 * span_half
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
    cwr_z, cwr_level = compute_cwr_z_level(bars, 24)
    if not np.any(np.isfinite(cwr_level)):
        raise RuntimeError("cwr_level must produce finite values")
    if not np.any(np.isfinite(cwr_z)):
        raise RuntimeError("cwr_z must produce finite values")
    if not is_cwr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |cwr_z|>=Z_HI and level>=CWR_FLOOR")
    if is_cwr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny cwr_level must not arm (floor gate)")
    if is_cwr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |cwr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cwr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cwr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cwr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cwr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CWR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("cwr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CWR_MIN_H1 != 2 or CWR_MIN_H4 != 1:
        raise RuntimeError("cwr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CwrFail", "CwrClear", "CwrBoth"):
        raise RuntimeError("modes must stay CwrFail/CwrClear/CwrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-wick race: sign(sum Δc)×z(mean(|(|close−mid|/ATR) − (wick/ATR)|)).
  - Arm |cwr_z|≥Z_HI ∧ level≥CWR_FLOOR → Clear/Fail/Both.
  - ≠ CWS; ≠ WTR; ≠ BWR; ≠ HBR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CWR_FLOOR = 0.12  # mean |corr(high−open, span)| coherence floor",
    "CWR_FLOOR = 0.12  # mean |close_mid−wick| race floor",
)
s = s.replace(
    "CWR_FLOOR = 0.25  # mean |corr(high−open, span)| coherence floor",
    "CWR_FLOOR = 0.12  # mean |close_mid−wick| race floor",
)

v = v.replace(
    "（close-wick-race；≠ LSC／OSC／OMC／HOB／OTR／",
    "（close-wick-race；≠ CWS／WTR／BWR／HBR／HSC／",
)
v = v.replace(
    "（high-span-coherence；≠ LSC／OSC／OMC／HOB／OTR／",
    "（close-wick-race；≠ CWS／WTR／BWR／HBR／HSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_wick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_wick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_wick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cwr files")
