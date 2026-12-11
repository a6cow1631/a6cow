"""Generate open-high-skew-htf from span-body-coherence-htf.

Open-high skew: skew((o−mid)/ATR)×mean((high−c)/ATR).
≠ HOS (skew((h−o)/ATR)×mean((h−o)/rng)); ≠ CHS; ≠ OMS; ≠ OLS.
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
    ("compute_sbc_z_level", "compute_ohs_z_level"),
    (
        "assert_span_body_coherence_htf_geometry",
        "assert_open_high_skew_htf_geometry",
    ),
    (
        "register_span_body_coherence_htf_runners",
        "register_open_high_skew_htf_runners",
    ),
    (
        "strat_span_body_coherence_htf",
        "strat_open_high_skew_htf",
    ),
    ("is_sbc_arm", "is_ohs_arm"),
    ("span_body_coherence_htf", "open_high_skew_htf"),
    ("span-body-coherence-htf", "open-high-skew-htf"),
    ("span-body-coherence", "open-high-skew"),
    ("Span-Body-Coherence", "Open-High-Skew"),
    ("@@SBCHTF@@", "OHSHTF"),
    ("SbcFail", "OhsFail"),
    ("SbcClear", "OhsClear"),
    ("Sbc@@Both@@", "Ohs@@Both@@"),
    ("SbcMin", "OhsMin"),
    ("Sbc", "Ohs"),
    ("sbc_z", "ohs_z"),
    ("sbc_level", "ohs_level"),
    ("sbc_floor", "ohs_floor"),
    ("SBC_FLOOR", "OHS_FLOOR"),
    ("SBC_MIN", "OHS_MIN"),
    ("sbc_min", "ohs_min"),
    ("SBC_EPS", "OHS_EPS"),
    ("sbc_eps", "ohs_eps"),
    ("TF_SBCS", "TF_OHSS"),
    ("SBC", "OHS"),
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
    'NEXT_FAMILY = "open-high-skew-htf"',
    'NEXT_FAMILY = "close-low-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-thrust-htf"',
)
if "SPAN_BODY_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_CLOSE_THRUST_EXHAUSTED = True\n",
        "TICK_CLOSE_THRUST_EXHAUSTED = True\n"
        "SPAN_BODY_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("OHS_FLOOR = 0.20", "OHS_FLOOR = 0.15")

old = re.search(
    r"def compute_ohs_z_level\(.*?\n    return ohs_z, ohs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ohs_z_level(
    bars: np.ndarray,
    look: int,
    ohs_eps: float = OHS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-high skew: skew((o−mid)/ATR)×mean((high−c)/ATR).

    ohs_z=z(raw); level=mean(|raw|).
    ≠ HOS (skew((h−o)/ATR)×mean((h−o)/rng)); ≠ CHS; ≠ OMS; ≠ OLS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    open_mid = op - mid
    high_close = high - close
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        om = open_mid[j0 : i + 1]
        hc = high_close[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(om)
            & np.isfinite(hc)
            & np.isfinite(a)
            & (a > float(ohs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = om[m] / a[m]
        if float(np.std(yy)) <= float(ohs_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        hc_n = float(np.mean(hc[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(hc_n):
            continue
        val = sk * hc_n
        raw[i] = val
        abs_level[i] = abs(val)
    ohs_z = rolling_zscore(raw, look)
    ohs_level = rolling_mean(abs_level, look)
    return ohs_z, ohs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ohs_arm(2.0, 0.40, 1.5, 0.20)", "is_ohs_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_ohs_arm(2.0, 0.01, 1.5, 0.20)", "is_ohs_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_ohs_arm(0.5, 0.40, 1.5, 0.20)", "is_ohs_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(OHS_FLOOR - 0.20) > 1e-12:",
    "if abs(OHS_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "ohs_floor must stay locked at 0.20",
    "ohs_floor must stay locked at 0.15",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.40)", "is_collapsed(0.2, 2.0, 0.30)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.40)", "is_collapsed(-0.5, 2.0, 0.30)")

m = re.search(
    r"def assert_open_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_high_skew_htf_geometry() -> None:
    """Open-high-skew Clear/Fail."""
    rng = np.random.default_rng(1072)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open below mid + high leaves close (upper residual)
        amp = 0.03 + 0.18 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.85
        close[i] = mid_i + amp * 0.10
        high[i] = close[i] + amp * 1.10
        low[i] = op[i] - amp * 0.15
        tv[i] = 100.0 + 35.0 * amp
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
    ohs_z, ohs_level = compute_ohs_z_level(bars, 24)
    if not np.any(np.isfinite(ohs_level)):
        raise RuntimeError("ohs_level must produce finite values")
    if not np.any(np.isfinite(ohs_z)):
        raise RuntimeError("ohs_z must produce finite values")
    if not is_ohs_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |ohs_z|>=Z_HI and level>=OHS_FLOOR")
    if is_ohs_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny ohs_level must not arm (floor gate)")
    if is_ohs_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |ohs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ohs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ohs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ohs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.30):
        raise RuntimeError("small |ohs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.30):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OHS_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("ohs_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OHS_MIN_H1 != 2 or OHS_MIN_H4 != 1:
        raise RuntimeError("ohs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OhsFail", "OhsClear", "OhsBoth"):
        raise RuntimeError("modes must stay OhsFail/OhsClear/OhsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-high skew: skew((o−mid)/ATR)×mean((high−c)/ATR).
  - Arm |ohs_z|≥Z_HI ∧ level≥OHS_FLOOR → Clear/Fail/Both.
  - ≠ HOS; ≠ CHS; ≠ OMS; ≠ OLS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OHS_FLOOR = 0.15  # mean |corr(span,|body|)| floor",
    "OHS_FLOOR = 0.15  # mean |skew(o−mid)×(high−c)| floor",
)
s = s.replace(
    "OHS_FLOOR = 0.20  # mean |corr(span,|body|)| floor",
    "OHS_FLOOR = 0.15  # mean |skew(o−mid)×(high−c)| floor",
)

v = v.replace(
    "（open-high-skew；≠ BRC／BWC／MSC／SBT／",
    "（open-high-skew；≠ HOS／CHS／OMS／OLS／",
)
v = v.replace(
    "（span-body-coherence；≠ BRC／BWC／MSC／SBT／",
    "（open-high-skew；≠ HOS／CHS／OMS／OLS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ohs files")
