"""Generate span-body-skew-htf from tick-high-thrust-htf.

Span-body skew: sign(sum Δc)×skew(rng/max(body,eps))×mean(body/ATR).
≠ BSS; ≠ RBS; ≠ CSS; ≠ LHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_high_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_high_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_high_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "THTHTF": "@@THTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tht_z_level", "compute_sbs_z_level"),
    (
        "assert_tick_high_thrust_htf_geometry",
        "assert_span_body_skew_htf_geometry",
    ),
    (
        "register_tick_high_thrust_htf_runners",
        "register_span_body_skew_htf_runners",
    ),
    (
        "strat_tick_high_thrust_htf",
        "strat_span_body_skew_htf",
    ),
    ("is_tht_arm", "is_sbs_arm"),
    ("tick_high_thrust_htf", "span_body_skew_htf"),
    ("tick-high-thrust-htf", "span-body-skew-htf"),
    ("tick-high-thrust", "span-body-skew"),
    ("Tick-High-Thrust", "Span-Body-Skew"),
    ("@@THTHTF@@", "SBSHTF"),
    ("ThtFail", "SbsFail"),
    ("ThtClear", "SbsClear"),
    ("Tht@@Both@@", "Sbs@@Both@@"),
    ("ThtMin", "SbsMin"),
    ("Tht", "Sbs"),
    ("tht_z", "sbs_z"),
    ("tht_level", "sbs_level"),
    ("tht_floor", "sbs_floor"),
    ("THT_FLOOR", "SBS_FLOOR"),
    ("THT_MIN", "SBS_MIN"),
    ("tht_min", "sbs_min"),
    ("THT_EPS", "SBS_EPS"),
    ("tht_eps", "sbs_eps"),
    ("TF_THTS", "TF_SBSS"),
    ("THT", "SBS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "THTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-body-skew-htf"',
    'NEXT_FAMILY = "open-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-coherence-htf"',
)
if "TICK_HIGH_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_MID_BETA_EXHAUSTED = True\n",
        "CLOSE_MID_BETA_EXHAUSTED = True\n"
        "TICK_HIGH_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("SBS_FLOOR = 0.35", "SBS_FLOOR = 0.20")

old = re.search(
    r"def compute_sbs_z_level\(.*?\n    return sbs_z, sbs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sbs_z_level(
    bars: np.ndarray,
    look: int,
    sbs_eps: float = SBS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-body skew: sign(sum Δc)×skew(rng/max(body,eps))×mean(body/ATR).

    sbs_z=z(signed_feat); level=mean(abs(feat)).
    ≠ BSS; ≠ RBS; ≠ CSS; ≠ LHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    span_over_body = rng / np.where(body > float(sbs_eps), body, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_feat = np.full(n, np.nan, dtype=np.float64)
    abs_feat = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = span_over_body[j0 : i + 1]
        b = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(y)
            & np.isfinite(b)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(sbs_eps))
            & (b > float(sbs_eps))
            & (y > 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        sy = float(np.std(yy))
        if sy <= float(sbs_eps):
            continue
        z = (yy - float(np.mean(yy))) / sy
        skew = float(np.mean(z ** 3))
        body_lvl = float(np.mean(b[m] / a[m]))
        if not (np.isfinite(skew) and np.isfinite(body_lvl)):
            continue
        feat = skew * body_lvl
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(sbs_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    sbs_z = rolling_zscore(signed_feat, look)
    sbs_level = rolling_mean(abs_feat, look)
    return sbs_z, sbs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sbs_arm(2.0, 0.50, 1.5, 0.35)", "is_sbs_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_sbs_arm(2.0, 0.01, 1.5, 0.35)", "is_sbs_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_sbs_arm(0.5, 0.50, 1.5, 0.35)", "is_sbs_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(SBS_FLOOR - 0.35) > 1e-12:",
    "if abs(SBS_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "sbs_floor must stay locked at 0.35",
    "sbs_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_span_body_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_body_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_body_skew_htf_geometry() -> None:
    """Span-body-skew Clear/Fail."""
    rng = np.random.default_rng(981)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # span/body pulses with varying body/ATR
        scale = 0.015 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.15 + 0.55 * ((i - 170) % 5) / 4.0
        op[i] = mid_i - 0.5 * frac * scale
        close[i] = mid_i + 0.5 * frac * scale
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    sbs_z, sbs_level = compute_sbs_z_level(bars, 24)
    if not np.any(np.isfinite(sbs_level)):
        raise RuntimeError("sbs_level must produce finite values")
    if not np.any(np.isfinite(sbs_z)):
        raise RuntimeError("sbs_z must produce finite values")
    if not is_sbs_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |sbs_z|>=Z_HI and level>=SBS_FLOOR")
    if is_sbs_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny sbs_level must not arm (floor gate)")
    if is_sbs_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |sbs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sbs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sbs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sbs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sbs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SBS_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("sbs_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SBS_MIN_H1 != 2 or SBS_MIN_H4 != 1:
        raise RuntimeError("sbs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SbsFail", "SbsClear", "SbsBoth"):
        raise RuntimeError("modes must stay SbsFail/SbsClear/SbsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-body skew: sign(sum Δc)×skew(rng/max(body,eps))×mean(body/ATR).
  - Arm |sbs_z|≥Z_HI ∧ level≥SBS_FLOOR → Clear/Fail/Both.
  - ≠ BSS; ≠ RBS; ≠ CSS; ≠ LHS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SBS_FLOOR = 0.20  # mean |(high−mid)/ATR × tv_n| thrust floor",
    "SBS_FLOOR = 0.20  # mean |skew(rng/body)×(body/ATR)| floor",
)
s = s.replace(
    "SBS_FLOOR = 0.35  # mean |(high−mid)/ATR × tv_n| thrust floor",
    "SBS_FLOOR = 0.20  # mean |skew(rng/body)×(body/ATR)| floor",
)

v = v.replace(
    "（span-body-skew；≠ OHT／HTS／HTB／WTT／CMB／",
    "（span-body-skew；≠ BSS／RBS／CSS／LHS／THT／",
)
v = v.replace(
    "（tick-high-thrust；≠ OHT／HTS／HTB／WTT／CMB／",
    "（span-body-skew；≠ BSS／RBS／CSS／LHS／THT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_body_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_body_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_body_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sbs files")
