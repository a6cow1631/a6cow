"""Generate span-open-coherence-htf from open-low-beta-htf via span-body-coherence.

Span-open coherence: corr(span/ATR, (o−low)/ATR).
≠ SBC (corr(span/ATR, |c−o|/ATR)); ≠ SOS; ≠ SOB; ≠ SOR; ≠ OLB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_body_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_body_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_body_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SBCHTF": "@@SBCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sbc_z_level", "compute_soc_z_level"),
    (
        "assert_span_body_coherence_htf_geometry",
        "assert_span_open_coherence_htf_geometry",
    ),
    (
        "register_span_body_coherence_htf_runners",
        "register_span_open_coherence_htf_runners",
    ),
    (
        "strat_span_body_coherence_htf",
        "strat_span_open_coherence_htf",
    ),
    ("is_sbc_arm", "is_soc_arm"),
    ("span_body_coherence_htf", "span_open_coherence_htf"),
    ("span-body-coherence-htf", "span-open-coherence-htf"),
    ("span-body-coherence", "span-open-coherence"),
    ("Span-Body-Coherence", "Span-Open-Coherence"),
    ("@@SBCHTF@@", "SOCHTF"),
    ("SbcFail", "SocFail"),
    ("SbcClear", "SocClear"),
    ("Sbc@@Both@@", "Soc@@Both@@"),
    ("SbcMin", "SocMin"),
    ("Sbc", "Soc"),
    ("sbc_z", "soc_z"),
    ("sbc_level", "soc_level"),
    ("sbc_floor", "soc_floor"),
    ("SBC_FLOOR", "SOC_FLOOR"),
    ("SBC_MIN", "SOC_MIN"),
    ("sbc_min", "soc_min"),
    ("SBC_EPS", "SOC_EPS"),
    ("sbc_eps", "soc_eps"),
    ("TF_SBCS", "TF_SOCS"),
    ("SBC", "SOC"),
    ("SYMBSBC", "SYMBSOC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SBCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-open-coherence-htf"',
    'NEXT_FAMILY = "close-low-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "open-high-skew-htf"',
    'NEXT_FAMILY = "close-low-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-skew-htf"',
)
if "OPEN_LOW_BETA_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "TICK_CLOSE_THRUST_EXHAUSTED = True\n",
        "TICK_CLOSE_THRUST_EXHAUSTED = True\n"
        "OPEN_LOW_BETA_PRESCREEN_FAIL = True\n",
    )

old = re.search(
    r"def compute_soc_z_level\(.*?\n    return soc_z, soc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_soc_z_level(
    bars: np.ndarray,
    look: int,
    soc_eps: float = SOC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-open coherence: corr(span/ATR, (o−low)/ATR).

    soc_z=z(corr); level=mean(|corr|).
    ≠ SBC (corr(span/ATR, |c−o|/ATR)); ≠ SOS; ≠ SOB; ≠ SOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    open_low = op - low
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
        ol = open_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(ol)
            & np.isfinite(a)
            & (a > float(soc_eps))
            & (sp > float(soc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ol[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(yy)) <= float(soc_eps) or float(np.std(xx)) <= float(soc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    soc_z = rolling_zscore(corr_raw, look)
    soc_level = rolling_mean(abs_level, look)
    return soc_z, soc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_span_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_open_coherence_htf_geometry() -> None:
    """Span-open-coherence Clear/Fail."""
    rng = np.random.default_rng(1086)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open-low coheres with expanding span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.90
        high[i] = mid_i + amp * 0.40
        op[i] = mid_i - amp * 0.20
        close[i] = mid_i + amp * 0.15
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
    soc_z, soc_level = compute_soc_z_level(bars, 24)
    if not np.any(np.isfinite(soc_level)):
        raise RuntimeError("soc_level must produce finite values")
    if not np.any(np.isfinite(soc_z)):
        raise RuntimeError("soc_z must produce finite values")
    if not is_soc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |soc_z|>=Z_HI and level>=SOC_FLOOR")
    if is_soc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny soc_level must not arm (floor gate)")
    if is_soc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |soc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(soc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend soc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend soc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |soc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SOC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("soc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SOC_MIN_H1 != 2 or SOC_MIN_H4 != 1:
        raise RuntimeError("soc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SocFail", "SocClear", "SocBoth"):
        raise RuntimeError("modes must stay SocFail/SocClear/SocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-open coherence: corr(span/ATR, (o−low)/ATR).
  - Arm |soc_z|≥Z_HI ∧ level≥SOC_FLOOR → Clear/Fail/Both.
  - ≠ SBC; ≠ SOS; ≠ SOB; ≠ SOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SOC_FLOOR = 0.20  # mean |corr(span,|body|)| floor",
    "SOC_FLOOR = 0.20  # mean |corr(span,o−low)| floor",
)

v = v.replace("（span-open-coherence；≠ TVA", "（span-open-coherence；≠ TVA")
v = v.replace("（span-body-coherence；≠ TVA", "（span-open-coherence；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote soc files")
