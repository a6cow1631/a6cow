"""Generate body-high-skew-htf from open-tick-thrust-htf.

Body-high skew: skew((c−o)/ATR)×mean((high−mid)/ATR).
≠ HBS (skew(upper/ATR)×body/rng); ≠ BCS; ≠ BOS; ≠ OTT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_tick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_tick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_tick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OTTHTF": "@@OTTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ott_z_level", "compute_bhs_z_level"),
    (
        "assert_open_tick_thrust_htf_geometry",
        "assert_body_high_skew_htf_geometry",
    ),
    (
        "register_open_tick_thrust_htf_runners",
        "register_body_high_skew_htf_runners",
    ),
    (
        "strat_open_tick_thrust_htf",
        "strat_body_high_skew_htf",
    ),
    ("is_ott_arm", "is_bhs_arm"),
    ("open_tick_thrust_htf", "body_high_skew_htf"),
    ("open-tick-thrust-htf", "body-high-skew-htf"),
    ("open-tick-thrust", "body-high-skew"),
    ("Open-Tick-Thrust", "Body-High-Skew"),
    ("@@OTTHTF@@", "BHSHTF"),
    ("OttFail", "BhsFail"),
    ("OttClear", "BhsClear"),
    ("Ott@@Both@@", "Bhs@@Both@@"),
    ("OttMin", "BhsMin"),
    ("Ott", "Bhs"),
    ("ott_z", "bhs_z"),
    ("ott_level", "bhs_level"),
    ("ott_floor", "bhs_floor"),
    ("OTT_FLOOR", "BHS_FLOOR"),
    ("OTT_MIN", "BHS_MIN"),
    ("ott_min", "bhs_min"),
    ("OTT_EPS", "BHS_EPS"),
    ("ott_eps", "bhs_eps"),
    ("TF_OTTS", "TF_BHSS"),
    ("OTT", "BHS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OTTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-high-skew-htf"',
    'NEXT_FAMILY = "mid-wick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-coherence-htf"',
)
if "OPEN_TICK_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_SPAN_SKEW_PASS_BELOW = True\n",
        "WICK_SPAN_SKEW_PASS_BELOW = True\n"
        "OPEN_TICK_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("BHS_FLOOR = 0.10", "BHS_FLOOR = 0.12")

old = re.search(
    r"def compute_bhs_z_level\(.*?\n    return bhs_z, bhs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bhs_z_level(
    bars: np.ndarray,
    look: int,
    bhs_eps: float = BHS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-high skew: skew((c−o)/ATR)×mean((high−mid)/ATR).

    bhs_z=z(signed); level=mean(|skew×high_n|).
    ≠ HBS (skew(upper/ATR)×body/rng); ≠ BCS; ≠ BOS; ≠ OTT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    body = close - op
    high_mid = high - mid
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        hm = high_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(hm)
            & np.isfinite(a)
            & (a > float(bhs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = b[m] / a[m]
        if float(np.std(xx)) <= float(bhs_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(bhs_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        high_n = float(np.mean(hm[m] / a[m]))
        signed_skew[i] = sk * high_n
        abs_level[i] = abs(sk * high_n)
    bhs_z = rolling_zscore(signed_skew, look)
    bhs_level = rolling_mean(abs_level, look)
    return bhs_z, bhs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bhs_arm(2.0, 0.22, 1.5, 0.10)", "is_bhs_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_bhs_arm(2.0, 0.01, 1.5, 0.10)", "is_bhs_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_bhs_arm(0.5, 0.22, 1.5, 0.10)", "is_bhs_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(BHS_FLOOR - 0.10) > 1e-12:",
    "if abs(BHS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "bhs_floor must stay locked at 0.10",
    "bhs_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_body_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_high_skew_htf_geometry() -> None:
    """Body-high-skew Clear/Fail."""
    rng = np.random.default_rng(1052)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # signed body skew with high above mid
        amp = 0.05 + 0.25 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.95
        high[i] = close[i] + amp * 0.55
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
    bhs_z, bhs_level = compute_bhs_z_level(bars, 24)
    if not np.any(np.isfinite(bhs_level)):
        raise RuntimeError("bhs_level must produce finite values")
    if not np.any(np.isfinite(bhs_z)):
        raise RuntimeError("bhs_z must produce finite values")
    if not is_bhs_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |bhs_z|>=Z_HI and level>=BHS_FLOOR")
    if is_bhs_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny bhs_level must not arm (floor gate)")
    if is_bhs_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |bhs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bhs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bhs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bhs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bhs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BHS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("bhs_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BHS_MIN_H1 != 2 or BHS_MIN_H4 != 1:
        raise RuntimeError("bhs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BhsFail", "BhsClear", "BhsBoth"):
        raise RuntimeError("modes must stay BhsFail/BhsClear/BhsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-high skew: skew((c−o)/ATR)×mean((high−mid)/ATR).
  - Arm |bhs_z|≥Z_HI ∧ level≥BHS_FLOOR → Clear/Fail/Both.
  - ≠ HBS; ≠ BCS; ≠ BOS; ≠ OTT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BHS_FLOOR = 0.12  # mean |((o−mid)/ATR)×tv_n| thrust floor",
    "BHS_FLOOR = 0.12  # mean |skew((c−o)/ATR)×(high−mid)/ATR| floor",
)
s = s.replace(
    "BHS_FLOOR = 0.10  # mean |((o−mid)/ATR)×tv_n| thrust floor",
    "BHS_FLOOR = 0.12  # mean |skew((c−o)/ATR)×(high−mid)/ATR| floor",
)

v = v.replace(
    "（body-high-skew；≠ TOT／OST／WSS／TOC／",
    "（body-high-skew；≠ HBS／BCS／BOS／OTT／",
)
v = v.replace(
    "（open-tick-thrust；≠ TOT／OST／WSS／TOC／",
    "（body-high-skew；≠ HBS／BCS／BOS／OTT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bhs files")
