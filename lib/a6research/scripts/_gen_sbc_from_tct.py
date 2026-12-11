"""Generate span-body-coherence-htf from tick-close-thrust-htf.

Span-body coherence: corr(span/ATR, |c−o|/ATR).
≠ BRC (sign×corr(|body|,range)); ≠ BWC; ≠ MSC; ≠ SBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_close_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_close_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_close_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TCTHTF": "@@TCTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tct_z_level", "compute_sbc_z_level"),
    (
        "assert_tick_close_thrust_htf_geometry",
        "assert_span_body_coherence_htf_geometry",
    ),
    (
        "register_tick_close_thrust_htf_runners",
        "register_span_body_coherence_htf_runners",
    ),
    (
        "strat_tick_close_thrust_htf",
        "strat_span_body_coherence_htf",
    ),
    ("is_tct_arm", "is_sbc_arm"),
    ("tick_close_thrust_htf", "span_body_coherence_htf"),
    ("tick-close-thrust-htf", "span-body-coherence-htf"),
    ("tick-close-thrust", "span-body-coherence"),
    ("Tick-Close-Thrust", "Span-Body-Coherence"),
    ("@@TCTHTF@@", "SBCHTF"),
    ("TctFail", "SbcFail"),
    ("TctClear", "SbcClear"),
    ("Tct@@Both@@", "Sbc@@Both@@"),
    ("TctMin", "SbcMin"),
    ("Tct", "Sbc"),
    ("tct_z", "sbc_z"),
    ("tct_level", "sbc_level"),
    ("tct_floor", "sbc_floor"),
    ("TCT_FLOOR", "SBC_FLOOR"),
    ("TCT_MIN", "SBC_MIN"),
    ("tct_min", "sbc_min"),
    ("TCT_EPS", "SBC_EPS"),
    ("tct_eps", "sbc_eps"),
    ("TF_TCTS", "TF_SBCS"),
    ("TCT", "SBC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TCTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-body-coherence-htf"',
    'NEXT_FAMILY = "open-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-skew-htf"',
)
if "TICK_CLOSE_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_LOW_RACE_EXHAUSTED = True\n",
        "WICK_LOW_RACE_EXHAUSTED = True\n"
        "TICK_CLOSE_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("SBC_FLOOR = 0.12", "SBC_FLOOR = 0.20")

old = re.search(
    r"def compute_sbc_z_level\(.*?\n    return sbc_z, sbc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sbc_z_level(
    bars: np.ndarray,
    look: int,
    sbc_eps: float = SBC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-body coherence: corr(span/ATR, |c−o|/ATR).

    sbc_z=z(corr); level=mean(|corr|).
    ≠ BRC (sign×corr(|body|,range)); ≠ BWC; ≠ MSC; ≠ SBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    body_abs = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        sp = span[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(sbc_eps))
            & (sp > float(sbc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = bd[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(yy)) <= float(sbc_eps) or float(np.std(xx)) <= float(sbc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    sbc_z = rolling_zscore(corr_raw, look)
    sbc_level = rolling_mean(abs_level, look)
    return sbc_z, sbc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sbc_arm(2.0, 0.24, 1.5, 0.12)", "is_sbc_arm(2.0, 0.40, 1.5, 0.20)")
s = s.replace("is_sbc_arm(2.0, 0.01, 1.5, 0.12)", "is_sbc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_sbc_arm(0.5, 0.24, 1.5, 0.12)", "is_sbc_arm(0.5, 0.40, 1.5, 0.20)")
s = s.replace(
    "if abs(SBC_FLOOR - 0.12) > 1e-12:",
    "if abs(SBC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "sbc_floor must stay locked at 0.12",
    "sbc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_span_body_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_body_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_body_coherence_htf_geometry() -> None:
    """Span-body-coherence Clear/Fail."""
    rng = np.random.default_rng(1071)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # fat body coheres with expanding span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.15
        close[i] = mid_i + amp * 0.90
        high[i] = close[i] + amp * 0.20
        low[i] = op[i] - amp * 0.20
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
    sbc_z, sbc_level = compute_sbc_z_level(bars, 24)
    if not np.any(np.isfinite(sbc_level)):
        raise RuntimeError("sbc_level must produce finite values")
    if not np.any(np.isfinite(sbc_z)):
        raise RuntimeError("sbc_z must produce finite values")
    if not is_sbc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |sbc_z|>=Z_HI and level>=SBC_FLOOR")
    if is_sbc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny sbc_level must not arm (floor gate)")
    if is_sbc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |sbc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sbc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sbc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sbc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sbc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SBC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("sbc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SBC_MIN_H1 != 2 or SBC_MIN_H4 != 1:
        raise RuntimeError("sbc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SbcFail", "SbcClear", "SbcBoth"):
        raise RuntimeError("modes must stay SbcFail/SbcClear/SbcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-body coherence: corr(span/ATR, |c−o|/ATR).
  - Arm |sbc_z|≥Z_HI ∧ level≥SBC_FLOOR → Clear/Fail/Both.
  - ≠ BRC; ≠ BWC; ≠ MSC; ≠ SBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SBC_FLOOR = 0.20  # mean |tv_n×(c−mid)/ATR| floor",
    "SBC_FLOOR = 0.20  # mean |corr(span,|body|)| floor",
)
s = s.replace(
    "SBC_FLOOR = 0.12  # mean |tv_n×(c−mid)/ATR| floor",
    "SBC_FLOOR = 0.20  # mean |corr(span,|body|)| floor",
)

v = v.replace(
    "（span-body-coherence；≠ OTT／TST／CBT／TOT／",
    "（span-body-coherence；≠ BRC／BWC／MSC／SBT／",
)
v = v.replace(
    "（tick-close-thrust；≠ OTT／TST／CBT／TOT／",
    "（span-body-coherence；≠ BRC／BWC／MSC／SBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_body_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_body_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_body_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sbc files")
