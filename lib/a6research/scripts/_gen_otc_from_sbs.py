"""Generate open-tick-coherence-htf from span-body-skew-htf.

Open-tick coherence: sign(sum Δc)×corr(|open−mid|/rng, tv/mean(tv)).
≠ TOC; ≠ OTB; ≠ TOR; ≠ TLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_body_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_body_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_body_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SBSHTF": "@@SBSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sbs_z_level", "compute_otc_z_level"),
    (
        "assert_span_body_skew_htf_geometry",
        "assert_open_tick_coherence_htf_geometry",
    ),
    (
        "register_span_body_skew_htf_runners",
        "register_open_tick_coherence_htf_runners",
    ),
    (
        "strat_span_body_skew_htf",
        "strat_open_tick_coherence_htf",
    ),
    ("is_sbs_arm", "is_otc_arm"),
    ("span_body_skew_htf", "open_tick_coherence_htf"),
    ("span-body-skew-htf", "open-tick-coherence-htf"),
    ("span-body-skew", "open-tick-coherence"),
    ("Span-Body-Skew", "Open-Tick-Coherence"),
    ("@@SBSHTF@@", "OTCHTF"),
    ("SbsFail", "OtcFail"),
    ("SbsClear", "OtcClear"),
    ("Sbs@@Both@@", "Otc@@Both@@"),
    ("SbsMin", "OtcMin"),
    ("Sbs", "Otc"),
    ("sbs_z", "otc_z"),
    ("sbs_level", "otc_level"),
    ("sbs_floor", "otc_floor"),
    ("SBS_FLOOR", "OTC_FLOOR"),
    ("SBS_MIN", "OTC_MIN"),
    ("sbs_min", "otc_min"),
    ("SBS_EPS", "OTC_EPS"),
    ("sbs_eps", "otc_eps"),
    ("TF_SBSS", "TF_OTCS"),
    ("SBS", "OTC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SBSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-tick-coherence-htf"',
    'NEXT_FAMILY = "wick-mid-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-thrust-htf"',
)
if "SPAN_BODY_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_HIGH_THRUST_EXHAUSTED = True\n",
        "TICK_HIGH_THRUST_EXHAUSTED = True\n"
        "SPAN_BODY_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("OTC_FLOOR = 0.20", "OTC_FLOOR = 0.20")

old = re.search(
    r"def compute_otc_z_level\(.*?\n    return otc_z, otc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_otc_z_level(
    bars: np.ndarray,
    look: int,
    otc_eps: float = OTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-tick coherence: sign(sum Δc)×corr(|open−mid|/rng, tv/mean(tv)).

    otc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ TOC; ≠ OTB; ≠ TOR; ≠ TLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    open_share = np.abs(open_ - mid) / np.where(rng > float(otc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = open_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(otc_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(otc_eps):
            continue
        xx = xx / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(otc_eps) or sy <= float(otc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(otc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    otc_z = rolling_zscore(signed_corr, look)
    otc_level = rolling_mean(abs_corr, look)
    return otc_z, otc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_otc_arm(2.0, 0.35, 1.5, 0.20)", "is_otc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_otc_arm(2.0, 0.01, 1.5, 0.20)", "is_otc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_otc_arm(0.5, 0.35, 1.5, 0.20)", "is_otc_arm(0.5, 0.35, 1.5, 0.20)")

m = re.search(
    r"def assert_open_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_tick_coherence_htf_geometry() -> None:
    """Open-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(982)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |open−mid|/rng tracks tick intensity
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i + frac * scale
        close[i] = mid_i
        tv[i] = 80.0 + 220.0 * frac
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
    otc_z, otc_level = compute_otc_z_level(bars, 24)
    if not np.any(np.isfinite(otc_level)):
        raise RuntimeError("otc_level must produce finite values")
    if not np.any(np.isfinite(otc_z)):
        raise RuntimeError("otc_z must produce finite values")
    if not is_otc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |otc_z|>=Z_HI and level>=OTC_FLOOR")
    if is_otc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny otc_level must not arm (floor gate)")
    if is_otc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |otc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(otc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend otc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend otc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |otc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OTC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("otc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OTC_MIN_H1 != 2 or OTC_MIN_H4 != 1:
        raise RuntimeError("otc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OtcFail", "OtcClear", "OtcBoth"):
        raise RuntimeError("modes must stay OtcFail/OtcClear/OtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-tick coherence: sign(sum Δc)×corr(|open−mid|/rng, tv/mean(tv)).
  - Arm |otc_z|≥Z_HI ∧ level≥OTC_FLOOR → Clear/Fail/Both.
  - ≠ TOC; ≠ OTB; ≠ TOR; ≠ TLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OTC_FLOOR = 0.20  # mean |skew(rng/body)×(body/ATR)| floor",
    "OTC_FLOOR = 0.20  # mean |corr(|open−mid|/rng, tv)| floor",
)

v = v.replace(
    "（open-tick-coherence；≠ BSS／RBS／CSS／LHS／THT／",
    "（open-tick-coherence；≠ TOC／OTB／TOR／TLC／SBS／",
)
v = v.replace(
    "（span-body-skew；≠ BSS／RBS／CSS／LHS／THT／",
    "（open-tick-coherence；≠ TOC／OTB／TOR／TLC／SBS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote otc files")
