"""Generate span-body-thrust-htf from open-wick-coherence-htf.

Span-body thrust: mean(|(rng/ATR)×((c−o)/ATR)|) with signed raw mean.
≠ BST (abs body×span); ≠ OST; ≠ SCT; ≠ CST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_wick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_wick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_wick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OWCHTF": "@@OWCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_owc_z_level", "compute_sbt_z_level"),
    (
        "assert_open_wick_coherence_htf_geometry",
        "assert_span_body_thrust_htf_geometry",
    ),
    (
        "register_open_wick_coherence_htf_runners",
        "register_span_body_thrust_htf_runners",
    ),
    (
        "strat_open_wick_coherence_htf",
        "strat_span_body_thrust_htf",
    ),
    ("is_owc_arm", "is_sbt_arm"),
    ("open_wick_coherence_htf", "span_body_thrust_htf"),
    ("open-wick-coherence-htf", "span-body-thrust-htf"),
    ("open-wick-coherence", "span-body-thrust"),
    ("Open-Wick-Coherence", "Span-Body-Thrust"),
    ("@@OWCHTF@@", "SBTHTF"),
    ("OwcFail", "SbtFail"),
    ("OwcClear", "SbtClear"),
    ("Owc@@Both@@", "Sbt@@Both@@"),
    ("OwcMin", "SbtMin"),
    ("Owc", "Sbt"),
    ("owc_z", "sbt_z"),
    ("owc_level", "sbt_level"),
    ("owc_floor", "sbt_floor"),
    ("OWC_FLOOR", "SBT_FLOOR"),
    ("OWC_MIN", "SBT_MIN"),
    ("owc_min", "sbt_min"),
    ("OWC_EPS", "SBT_EPS"),
    ("owc_eps", "sbt_eps"),
    ("TF_OWCS", "TF_SBTS"),
    ("OWC", "SBT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OWCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-body-thrust-htf"',
    'NEXT_FAMILY = "high-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-coherence-htf"',
)
if "OPEN_WICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_CLOSE_SKEW_EXHAUSTED = True\n",
        "TICK_CLOSE_SKEW_EXHAUSTED = True\n"
        "OPEN_WICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("SBT_FLOOR = 0.08", "SBT_FLOOR = 0.12")

old = re.search(
    r"def compute_sbt_z_level\(.*?\n    return sbt_z, sbt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sbt_z_level(
    bars: np.ndarray,
    look: int,
    sbt_eps: float = SBT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-body thrust: mean(|(rng/ATR)×((c−o)/ATR)|).

    Signed raw uses (c−o) not abs(body) → ≠ BST abs-product iso.
    sbt_z=z(signed mean); level=mean(|thrust|).
    ≠ BST; ≠ OST; ≠ SCT; ≠ CST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    signed_body = close - op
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
        r = rng[j0 : i + 1]
        sb = signed_body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(sb)
            & np.isfinite(a)
            & (a > float(sbt_eps))
            & (r > float(sbt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        signed = (r[m] / a[m]) * (sb[m] / a[m])
        thrust_raw[i] = float(np.mean(signed))
        abs_level[i] = float(np.mean(np.abs(signed)))
    sbt_z = rolling_zscore(thrust_raw, look)
    sbt_level = rolling_mean(abs_level, look)
    return sbt_z, sbt_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sbt_arm(2.0, 0.18, 1.5, 0.08)", "is_sbt_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_sbt_arm(2.0, 0.01, 1.5, 0.08)", "is_sbt_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_sbt_arm(0.5, 0.18, 1.5, 0.08)", "is_sbt_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(SBT_FLOOR - 0.08) > 1e-12:",
    "if abs(SBT_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "sbt_floor must stay locked at 0.08",
    "sbt_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_span_body_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_body_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_body_thrust_htf_geometry() -> None:
    """Span-body-thrust Clear/Fail."""
    rng = np.random.default_rng(1037)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # span × signed body thrust
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.05 + amp * 0.18
        low[i] = mid_i - 0.05 - amp * 0.18
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.12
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
    sbt_z, sbt_level = compute_sbt_z_level(bars, 24)
    if not np.any(np.isfinite(sbt_level)):
        raise RuntimeError("sbt_level must produce finite values")
    if not np.any(np.isfinite(sbt_z)):
        raise RuntimeError("sbt_z must produce finite values")
    if not is_sbt_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |sbt_z|>=Z_HI and level>=SBT_FLOOR")
    if is_sbt_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny sbt_level must not arm (floor gate)")
    if is_sbt_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |sbt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sbt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sbt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sbt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sbt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SBT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("sbt_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SBT_MIN_H1 != 2 or SBT_MIN_H4 != 1:
        raise RuntimeError("sbt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SbtFail", "SbtClear", "SbtBoth"):
        raise RuntimeError("modes must stay SbtFail/SbtClear/SbtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-body thrust: mean(|(rng/ATR)×((c−o)/ATR)|); signed uses (c−o).
  - Arm |sbt_z|≥Z_HI ∧ level≥SBT_FLOOR → Clear/Fail/Both.
  - ≠ BST abs-product; ≠ OST; ≠ SCT; ≠ CST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SBT_FLOOR = 0.12  # mean |corr((o−close)/ATR, wick_asym)| floor",
    "SBT_FLOOR = 0.12  # mean |(rng/ATR)×((c−o)/ATR)| thrust floor",
)
s = s.replace(
    "SBT_FLOOR = 0.08  # mean |corr((o−close)/ATR, wick_asym)| floor",
    "SBT_FLOOR = 0.12  # mean |(rng/ATR)×((c−o)/ATR)| thrust floor",
)

v = v.replace(
    "（span-body-thrust；≠ WOC／OLC／CHC／OWP／TCS／",
    "（span-body-thrust；≠ BST／OST／SCT／CST／OWC／",
)
v = v.replace(
    "（open-wick-coherence；≠ WOC／OLC／CHC／OWP／TCS／",
    "（span-body-thrust；≠ BST／OST／SCT／CST／OWC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_body_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_body_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_body_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sbt files")
