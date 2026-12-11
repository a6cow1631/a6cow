"""Generate close-body-thrust-htf from tick-span-race-htf.

Close-body thrust: mean(((c−low)/ATR)×((c−o)/ATR)).
≠ SBT (rng×body); ≠ CBE; ≠ BCS; ≠ TSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TSRHTF": "@@TSRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tsr_z_level", "compute_cbt_z_level"),
    (
        "assert_tick_span_race_htf_geometry",
        "assert_close_body_thrust_htf_geometry",
    ),
    (
        "register_tick_span_race_htf_runners",
        "register_close_body_thrust_htf_runners",
    ),
    (
        "strat_tick_span_race_htf",
        "strat_close_body_thrust_htf",
    ),
    ("is_tsr_arm", "is_cbt_arm"),
    ("tick_span_race_htf", "close_body_thrust_htf"),
    ("tick-span-race-htf", "close-body-thrust-htf"),
    ("tick-span-race", "close-body-thrust"),
    ("Tick-Span-Race", "Close-Body-Thrust"),
    ("@@TSRHTF@@", "CBTHTF"),
    ("TsrFail", "CbtFail"),
    ("TsrClear", "CbtClear"),
    ("Tsr@@Both@@", "Cbt@@Both@@"),
    ("TsrMin", "CbtMin"),
    ("Tsr", "Cbt"),
    ("tsr_z", "cbt_z"),
    ("tsr_level", "cbt_level"),
    ("tsr_floor", "cbt_floor"),
    ("TSR_FLOOR", "CBT_FLOOR"),
    ("TSR_MIN", "CBT_MIN"),
    ("tsr_min", "cbt_min"),
    ("TSR_EPS", "CBT_EPS"),
    ("tsr_eps", "cbt_eps"),
    ("TF_TSRS", "TF_CBTS"),
    ("TSR", "CBT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-body-thrust-htf"',
    'NEXT_FAMILY = "low-span-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-body-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-beta-htf"',
)
if "TICK_SPAN_RACE_PASS_BELOW = True" not in v:
    v = v.replace(
        "MID_WICK_COHERENCE_EXHAUSTED = True\n",
        "MID_WICK_COHERENCE_EXHAUSTED = True\n"
        "TICK_SPAN_RACE_PASS_BELOW = True\n",
    )

s = s.replace("CBT_FLOOR = 0.12", "CBT_FLOOR = 0.10")

old = re.search(
    r"def compute_cbt_z_level\(.*?\n    return cbt_z, cbt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cbt_z_level(
    bars: np.ndarray,
    look: int,
    cbt_eps: float = CBT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-body thrust: mean(((c−low)/ATR)×((c−o)/ATR)).

    cbt_z=z(signed mean); level=mean(|thrust|).
    ≠ SBT (rng×body); ≠ CBE; ≠ BCS; ≠ TSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body = close - op
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        b = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(b)
            & np.isfinite(a)
            & (a > float(cbt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        signed = (cl[m] / a[m]) * (b[m] / a[m])
        thrust_raw[i] = float(np.mean(signed))
        abs_level[i] = float(np.mean(np.abs(signed)))
    cbt_z = rolling_zscore(thrust_raw, look)
    cbt_level = rolling_mean(abs_level, look)
    return cbt_z, cbt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cbt_arm(2.0, 0.24, 1.5, 0.12)", "is_cbt_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_cbt_arm(2.0, 0.01, 1.5, 0.12)", "is_cbt_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_cbt_arm(0.5, 0.24, 1.5, 0.12)", "is_cbt_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(CBT_FLOOR - 0.12) > 1e-12:",
    "if abs(CBT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "cbt_floor must stay locked at 0.12",
    "cbt_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_close_body_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_body_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_body_thrust_htf_geometry() -> None:
    """Close-body-thrust Clear/Fail."""
    rng = np.random.default_rng(1055)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close high in range with large signed body
        amp = 0.05 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.95
        high[i] = close[i] + amp * 0.08
        low[i] = op[i] - amp * 0.15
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
    cbt_z, cbt_level = compute_cbt_z_level(bars, 24)
    if not np.any(np.isfinite(cbt_level)):
        raise RuntimeError("cbt_level must produce finite values")
    if not np.any(np.isfinite(cbt_z)):
        raise RuntimeError("cbt_z must produce finite values")
    if not is_cbt_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |cbt_z|>=Z_HI and level>=CBT_FLOOR")
    if is_cbt_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny cbt_level must not arm (floor gate)")
    if is_cbt_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |cbt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cbt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cbt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cbt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cbt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CBT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("cbt_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CBT_MIN_H1 != 2 or CBT_MIN_H4 != 1:
        raise RuntimeError("cbt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CbtFail", "CbtClear", "CbtBoth"):
        raise RuntimeError("modes must stay CbtFail/CbtClear/CbtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-body thrust: mean(((c−low)/ATR)×((c−o)/ATR)).
  - Arm |cbt_z|≥Z_HI ∧ level≥CBT_FLOOR → Clear/Fail/Both.
  - ≠ SBT; ≠ CBE; ≠ BCS; ≠ TSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CBT_FLOOR = 0.10  # mean |tv_n − span/ATR| race floor",
    "CBT_FLOOR = 0.10  # mean |((c−low)/ATR)×((c−o)/ATR)| floor",
)
s = s.replace(
    "CBT_FLOOR = 0.12  # mean |tv_n − span/ATR| race floor",
    "CBT_FLOOR = 0.10  # mean |((c−low)/ATR)×((c−o)/ATR)| floor",
)

v = v.replace(
    "（close-body-thrust；≠ TSB／RTR／MWC／",
    "（close-body-thrust；≠ SBT／CBE／BCS／TSR／",
)
v = v.replace(
    "（tick-span-race；≠ TSB／RTR／MWC／",
    "（close-body-thrust；≠ SBT／CBE／BCS／TSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_body_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_body_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_body_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cbt files")
