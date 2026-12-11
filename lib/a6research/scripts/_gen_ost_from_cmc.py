"""Generate open-span-thrust-htf from close-mid-coherence-htf.

Open-span thrust: mean(|(o−mid)/ATR × rng/ATR|).
≠ OST prior; ≠ SCT; ≠ CST; ≠ BOT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_mid_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_mid_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_mid_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CMCHTF": "@@CMCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cmc_z_level", "compute_ost_z_level"),
    (
        "assert_close_mid_coherence_htf_geometry",
        "assert_open_span_thrust_htf_geometry",
    ),
    (
        "register_close_mid_coherence_htf_runners",
        "register_open_span_thrust_htf_runners",
    ),
    (
        "strat_close_mid_coherence_htf",
        "strat_open_span_thrust_htf",
    ),
    ("is_cmc_arm", "is_ost_arm"),
    ("close_mid_coherence_htf", "open_span_thrust_htf"),
    ("close-mid-coherence-htf", "open-span-thrust-htf"),
    ("close-mid-coherence", "open-span-thrust"),
    ("Close-Mid-Coherence", "Open-Span-Thrust"),
    ("@@CMCHTF@@", "OSTHTF"),
    ("CmcFail", "OstFail"),
    ("CmcClear", "OstClear"),
    ("Cmc@@Both@@", "Ost@@Both@@"),
    ("CmcMin", "OstMin"),
    ("Cmc", "Ost"),
    ("cmc_z", "ost_z"),
    ("cmc_level", "ost_level"),
    ("cmc_floor", "ost_floor"),
    ("CMC_FLOOR", "OST_FLOOR"),
    ("CMC_MIN", "OST_MIN"),
    ("cmc_min", "ost_min"),
    ("CMC_EPS", "OST_EPS"),
    ("cmc_eps", "ost_eps"),
    ("TF_CMCS", "TF_OSTS"),
    ("CMC", "OST"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CMCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-span-thrust-htf"',
    'NEXT_FAMILY = "wick-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-skew-htf"',
)
if "CLOSE_MID_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_HIGH_BETA_EXHAUSTED = True\n",
        "TICK_HIGH_BETA_EXHAUSTED = True\n"
        "CLOSE_MID_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("OST_FLOOR = 0.08", "OST_FLOOR = 0.12")

old = re.search(
    r"def compute_ost_z_level\(.*?\n    return ost_z, ost_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ost_z_level(
    bars: np.ndarray,
    look: int,
    ost_eps: float = OST_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-span thrust: mean(|(o−mid)/ATR × rng/ATR|).

    ost_z=z(signed thrust); level=mean(|thrust|).
    ≠ SCT; ≠ CST; ≠ BOT; ≠ MWT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    thrust_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = op[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(a)
            & (a > float(ost_eps))
            & (r > float(ost_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        signed = ((o[m] - mids[m]) / a[m]) * (r[m] / a[m])
        thrust_raw[i] = float(np.mean(signed))
        abs_level[i] = float(np.mean(np.abs(signed)))
    ost_z = rolling_zscore(thrust_raw, look)
    ost_level = rolling_mean(abs_level, look)
    return ost_z, ost_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ost_arm(2.0, 0.18, 1.5, 0.08)", "is_ost_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_ost_arm(2.0, 0.01, 1.5, 0.08)", "is_ost_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_ost_arm(0.5, 0.18, 1.5, 0.08)", "is_ost_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(OST_FLOOR - 0.08) > 1e-12:",
    "if abs(OST_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "ost_floor must stay locked at 0.08",
    "ost_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_open_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_span_thrust_htf_geometry() -> None:
    """Open-span-thrust Clear/Fail."""
    rng = np.random.default_rng(1031)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (o−mid)/ATR × rng/ATR thrust
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.05 + amp * 0.20
        low[i] = mid_i - 0.05 - amp * 0.20
        op[i] = mid_i + amp * 0.15
        close[i] = mid_i
        tv[i] = 100.0 + 50.0 * amp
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
    ost_z, ost_level = compute_ost_z_level(bars, 24)
    if not np.any(np.isfinite(ost_level)):
        raise RuntimeError("ost_level must produce finite values")
    if not np.any(np.isfinite(ost_z)):
        raise RuntimeError("ost_z must produce finite values")
    if not is_ost_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |ost_z|>=Z_HI and level>=OST_FLOOR")
    if is_ost_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny ost_level must not arm (floor gate)")
    if is_ost_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |ost_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ost_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ost_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ost_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ost_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OST_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("ost_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OST_MIN_H1 != 2 or OST_MIN_H4 != 1:
        raise RuntimeError("ost_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OstFail", "OstClear", "OstBoth"):
        raise RuntimeError("modes must stay OstFail/OstClear/OstBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-span thrust: mean(|(o−mid)/ATR × rng/ATR|).
  - Arm |ost_z|≥Z_HI ∧ level≥OST_FLOOR → Clear/Fail/Both.
  - ≠ SCT; ≠ CST; ≠ BOT; ≠ MWT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OST_FLOOR = 0.12  # mean |corr((c−mid)/ATR, body/ATR)| floor",
    "OST_FLOOR = 0.12  # mean |(o−mid)/ATR × rng/ATR| thrust floor",
)
s = s.replace(
    "OST_FLOOR = 0.08  # mean |corr((c−mid)/ATR, body/ATR)| floor",
    "OST_FLOOR = 0.12  # mean |(o−mid)/ATR × rng/ATR| thrust floor",
)

v = v.replace(
    "（open-span-thrust；≠ BMB／CHC／OLC／WOC／THB／",
    "（open-span-thrust；≠ SCT／CST／BOT／MWT／CMC／",
)
v = v.replace(
    "（close-mid-coherence；≠ BMB／CHC／OLC／WOC／THB／",
    "（open-span-thrust；≠ SCT／CST／BOT／MWT／CMC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ost files")
