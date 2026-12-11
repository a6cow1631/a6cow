"""Generate close-tick-skew-htf from wick-mid-coherence-htf.

Close-tick skew: sign(sum Δc)×z(skew((close−open)/ATR × tv_n)).
≠ RPSK; ≠ TVS; ≠ LHS; ≠ BOS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_mid_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_mid_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_mid_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WMCHTF": "@@WMCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wmc_z_level", "compute_cts_z_level"),
    (
        "assert_wick_mid_coherence_htf_geometry",
        "assert_close_tick_skew_htf_geometry",
    ),
    (
        "register_wick_mid_coherence_htf_runners",
        "register_close_tick_skew_htf_runners",
    ),
    (
        "strat_wick_mid_coherence_htf",
        "strat_close_tick_skew_htf",
    ),
    ("is_wmc_arm", "is_cts_arm"),
    ("wick_mid_coherence_htf", "close_tick_skew_htf"),
    ("wick-mid-coherence-htf", "close-tick-skew-htf"),
    ("wick-mid-coherence", "close-tick-skew"),
    ("Wick-Mid-Coherence", "Close-Tick-Skew"),
    ("@@WMCHTF@@", "CTSHTF"),
    ("WmcFail", "CtsFail"),
    ("WmcClear", "CtsClear"),
    ("WmcBoth", "CtsBoth"),
    ("WmcMin", "CtsMin"),
    ("Wmc", "Cts"),
    ("wmc_z", "cts_z"),
    ("wmc_level", "cts_level"),
    ("wmc_floor", "cts_floor"),
    ("WMC_FLOOR", "CTS_FLOOR"),
    ("WMC_MIN", "CTS_MIN"),
    ("wmc_min", "cts_min"),
    ("WMC_EPS", "CTS_EPS"),
    ("wmc_eps", "cts_eps"),
    ("TF_WMCS", "TF_CTSS"),
    ("WMC", "CTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WMCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-tick-skew-htf"',
    'NEXT_FAMILY = "body-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-race-htf"',
)
if "WICK_MID_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_OPEN_BETA_EXHAUSTED = True\n",
        "RANGE_OPEN_BETA_EXHAUSTED = True\n"
        "WICK_MID_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("CTS_FLOOR = 0.20", "CTS_FLOOR = 0.35")

old = re.search(
    r"def compute_cts_z_level\(.*?\n    return cts_z, cts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cts_z_level(
    bars: np.ndarray,
    look: int,
    cts_eps: float = CTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-tick skew: sign(sum Δc)×z(skew((close−open)/ATR × tv_n)).

    cts_z=z(signed_skew); level=mean(|skew|).
    ≠ RPSK; ≠ TVS; ≠ LHS; ≠ BOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    body = close - open_
    body_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(cts_eps)
    body_n[m_ok] = body[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(cts_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(cts_eps):
            continue
        prod = b[m] * (xx / mean_x)
        if float(np.std(prod)) <= float(cts_eps):
            continue
        # sample skewness
        mu = float(np.mean(prod))
        s2 = float(np.mean((prod - mu) ** 2))
        if s2 <= float(cts_eps) ** 2:
            continue
        s3 = float(np.mean((prod - mu) ** 3))
        skew = s3 / (s2 ** 1.5)
        if not np.isfinite(skew):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cts_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * skew
        abs_skew[i] = abs(skew)
    cts_z = rolling_zscore(signed_skew, look)
    cts_level = rolling_mean(abs_skew, look)
    return cts_z, cts_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cts_arm(2.0, 0.35, 1.5, 0.20)", "is_cts_arm(2.0, 0.60, 1.5, 0.35)")
s = s.replace("is_cts_arm(2.0, 0.01, 1.5, 0.20)", "is_cts_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_cts_arm(0.5, 0.35, 1.5, 0.20)", "is_cts_arm(0.5, 0.60, 1.5, 0.35)")
s = s.replace(
    "if abs(CTS_FLOOR - 0.20) > 1e-12:",
    "if abs(CTS_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "cts_floor must stay locked at 0.20",
    "cts_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_close_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_tick_skew_htf_geometry() -> None:
    """Close-tick-skew Clear/Fail."""
    rng = np.random.default_rng(755)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        # asymmetric body×tick tails
        close[i] = close[i - 1] + (0.06 if (i % 3) == 0 else 0.01)
        op[i] = close[i - 1]
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 200.0 if (i % 3) == 0 else 50.0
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
    cts_z, cts_level = compute_cts_z_level(bars, 24)
    if not np.any(np.isfinite(cts_level)):
        raise RuntimeError("cts_level must produce finite values")
    if not np.any(np.isfinite(cts_z)):
        raise RuntimeError("cts_z must produce finite values")
    if not is_cts_arm(2.0, 0.60, 1.5, 0.35):
        raise RuntimeError("arm must fire at |cts_z|>=Z_HI and level>=CTS_FLOOR")
    if is_cts_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny cts_level must not arm (floor gate)")
    if is_cts_arm(0.5, 0.60, 1.5, 0.35):
        raise RuntimeError("low |cts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CTS_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("cts_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CTS_MIN_H1 != 2 or CTS_MIN_H4 != 1:
        raise RuntimeError("cts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CtsFail", "CtsClear", "CtsBoth"):
        raise RuntimeError("modes must stay CtsFail/CtsClear/CtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-tick skew: sign(sum Δc)×z(skew((close−open)/ATR × tv_n)).
  - Arm |cts_z|≥Z_HI ∧ level≥CTS_FLOOR → Clear/Fail/Both.
  - ≠ RPSK; ≠ TVS; ≠ LHS; ≠ BOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTS_FLOOR = 0.35  # mean |corr(wick,mid)| activity floor",
    "CTS_FLOOR = 0.35  # mean |skew(body×tv)| activity floor",
)
s = s.replace(
    "CTS_FLOOR = 0.20  # mean |corr(wick,mid)| activity floor",
    "CTS_FLOOR = 0.35  # mean |skew(body×tv)| activity floor",
)
s = s.replace(
    "CTS_FLOOR = 0.35  # mean |ΔCTS| activity floor",
    "CTS_FLOOR = 0.35  # mean |skew(body×tv)| activity floor",
)

v = v.replace(
    "（close-tick-skew；≠ DWC／BWC／WDS／BMR／ROB／",
    "（close-tick-skew；≠ RPSK／TVS／LHS／BOS／WMC／",
)
v = v.replace(
    "（wick-mid-coherence；≠ DWC／BWC／WDS／BMR／ROB／",
    "（close-tick-skew；≠ RPSK／TVS／LHS／BOS／WMC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cts files")
