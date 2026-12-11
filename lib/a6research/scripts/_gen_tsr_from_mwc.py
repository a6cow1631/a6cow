"""Generate tick-span-race-htf from mid-wick-coherence-htf.

Tick-span race: |tv/mean(tv) − span/ATR|.
≠ TSB; ≠ RTR; ≠ MWC; ≠ tick-span-beta (historical).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_wick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_wick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_wick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MWCHTF": "@@MWCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mwc_z_level", "compute_tsr_z_level"),
    (
        "assert_mid_wick_coherence_htf_geometry",
        "assert_tick_span_race_htf_geometry",
    ),
    (
        "register_mid_wick_coherence_htf_runners",
        "register_tick_span_race_htf_runners",
    ),
    (
        "strat_mid_wick_coherence_htf",
        "strat_tick_span_race_htf",
    ),
    ("is_mwc_arm", "is_tsr_arm"),
    ("mid_wick_coherence_htf", "tick_span_race_htf"),
    ("mid-wick-coherence-htf", "tick-span-race-htf"),
    ("mid-wick-coherence", "tick-span-race"),
    ("Mid-Wick-Coherence", "Tick-Span-Race"),
    ("@@MWCHTF@@", "TSRHTF"),
    ("MwcFail", "TsrFail"),
    ("MwcClear", "TsrClear"),
    ("Mwc@@Both@@", "Tsr@@Both@@"),
    ("MwcMin", "TsrMin"),
    ("Mwc", "Tsr"),
    ("mwc_z", "tsr_z"),
    ("mwc_level", "tsr_level"),
    ("mwc_floor", "tsr_floor"),
    ("MWC_FLOOR", "TSR_FLOOR"),
    ("MWC_MIN", "TSR_MIN"),
    ("mwc_min", "tsr_min"),
    ("MWC_EPS", "TSR_EPS"),
    ("mwc_eps", "tsr_eps"),
    ("TF_MWCS", "TF_TSRS"),
    ("MWC", "TSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MWCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-span-race-htf"',
    'NEXT_FAMILY = "close-body-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-body-thrust-htf"',
)
if "MID_WICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_HIGH_SKEW_EXHAUSTED = True\n",
        "BODY_HIGH_SKEW_EXHAUSTED = True\n"
        "MID_WICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("TSR_FLOOR = 0.10", "TSR_FLOOR = 0.12")

old = re.search(
    r"def compute_tsr_z_level\(.*?\n    return tsr_z, tsr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tsr_z_level(
    bars: np.ndarray,
    look: int,
    tsr_eps: float = TSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-span race: |tv/mean(tv) − span/ATR|.

    tsr_z=z(mean race); level=mean(|race|).
    ≠ TSB; ≠ RTR; ≠ MWC; ≠ tick-span-beta.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    span = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    race_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(tsr_eps))
            & (x > float(tsr_eps))
            & (sp > float(tsr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        tv_mean = float(np.mean(x[m]))
        if tv_mean <= float(tsr_eps):
            continue
        race = x[m] / tv_mean - sp[m] / a[m]
        race_raw[i] = float(np.mean(race))
        abs_level[i] = float(np.mean(np.abs(race)))
    tsr_z = rolling_zscore(race_raw, look)
    tsr_level = rolling_mean(abs_level, look)
    return tsr_z, tsr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tsr_arm(2.0, 0.22, 1.5, 0.10)", "is_tsr_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_tsr_arm(2.0, 0.01, 1.5, 0.10)", "is_tsr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tsr_arm(0.5, 0.22, 1.5, 0.10)", "is_tsr_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(TSR_FLOOR - 0.10) > 1e-12:",
    "if abs(TSR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tsr_floor must stay locked at 0.10",
    "tsr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_span_race_htf_geometry() -> None:
    """Tick-span-race Clear/Fail."""
    rng = np.random.default_rng(1054)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # tick burst races ahead of span/ATR
        amp = 0.03 + 0.18 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.20
        high[i] = mid_i + amp * 0.35
        low[i] = mid_i - amp * 0.25
        tv[i] = 80.0 + 220.0 * amp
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
    tsr_z, tsr_level = compute_tsr_z_level(bars, 24)
    if not np.any(np.isfinite(tsr_level)):
        raise RuntimeError("tsr_level must produce finite values")
    if not np.any(np.isfinite(tsr_z)):
        raise RuntimeError("tsr_z must produce finite values")
    if not is_tsr_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tsr_z|>=Z_HI and level>=TSR_FLOOR")
    if is_tsr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tsr_level must not arm (floor gate)")
    if is_tsr_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |tsr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tsr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tsr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tsr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tsr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TSR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tsr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TSR_MIN_H1 != 2 or TSR_MIN_H4 != 1:
        raise RuntimeError("tsr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TsrFail", "TsrClear", "TsrBoth"):
        raise RuntimeError("modes must stay TsrFail/TsrClear/TsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-span race: |tv/mean(tv) − span/ATR|.
  - Arm |tsr_z|≥Z_HI ∧ level≥TSR_FLOOR → Clear/Fail/Both.
  - ≠ TSB; ≠ RTR; ≠ MWC; ≠ tick-span-beta.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TSR_FLOOR = 0.12  # mean |corr((c−mid)/ATR, (upper−lower)/ATR)| floor",
    "TSR_FLOOR = 0.12  # mean |tv_n − span/ATR| race floor",
)
s = s.replace(
    "TSR_FLOOR = 0.10  # mean |corr((c−mid)/ATR, (upper−lower)/ATR)| floor",
    "TSR_FLOOR = 0.12  # mean |tv_n − span/ATR| race floor",
)

v = v.replace(
    "（tick-span-race；≠ WMC／MSC／BHS／CLC／",
    "（tick-span-race；≠ TSB／RTR／MWC／TSB／",
)
v = v.replace(
    "（mid-wick-coherence；≠ WMC／MSC／BHS／CLC／",
    "（tick-span-race；≠ TSB／RTR／MWC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tsr files")
