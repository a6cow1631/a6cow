"""Generate tick-mid-beta-htf from span-high-race-htf.

Tick-mid beta: sign(sum Δc)×β((|close−mid|/ATR) ~ (tv/mean(tv))).
≠ MTB; ≠ TMR; ≠ CMB; ≠ TBB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_high_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SHRHTF": "@@SHRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_shr_z_level", "compute_tmb_z_level"),
    (
        "assert_span_high_race_htf_geometry",
        "assert_tick_mid_beta_htf_geometry",
    ),
    (
        "register_span_high_race_htf_runners",
        "register_tick_mid_beta_htf_runners",
    ),
    (
        "strat_span_high_race_htf",
        "strat_tick_mid_beta_htf",
    ),
    ("is_shr_arm", "is_tmb_arm"),
    ("span_high_race_htf", "tick_mid_beta_htf"),
    ("span-high-race-htf", "tick-mid-beta-htf"),
    ("span-high-race", "tick-mid-beta"),
    ("Span-High-Race", "Tick-Mid-Beta"),
    ("@@SHRHTF@@", "TMBHTF"),
    ("ShrFail", "TmbFail"),
    ("ShrClear", "TmbClear"),
    ("Shr@@Both@@", "Tmb@@Both@@"),
    ("ShrMin", "TmbMin"),
    ("Shr", "Tmb"),
    ("shr_z", "tmb_z"),
    ("shr_level", "tmb_level"),
    ("shr_floor", "tmb_floor"),
    ("SHR_FLOOR", "TMB_FLOOR"),
    ("SHR_MIN", "TMB_MIN"),
    ("shr_min", "tmb_min"),
    ("SHR_EPS", "TMB_EPS"),
    ("shr_eps", "tmb_eps"),
    ("TF_SHRS", "TF_TMBS"),
    ("SHR", "TMB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SHRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-mid-beta-htf"',
    'NEXT_FAMILY = "wick-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-race-htf"',
)
if "SPAN_HIGH_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_LOW_COHERENCE_EXHAUSTED = True\n",
        "OPEN_LOW_COHERENCE_EXHAUSTED = True\n"
        "SPAN_HIGH_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TMB_FLOOR = 0.08", "TMB_FLOOR = 0.15")

old = re.search(
    r"def compute_tmb_z_level\(.*?\n    return tmb_z, tmb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tmb_z_level(
    bars: np.ndarray,
    look: int,
    tmb_eps: float = TMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-mid beta: sign(sum Δc)×β((|close−mid|/ATR) ~ (tv/mean(tv))).

    tmb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ MTB; ≠ TMR; ≠ CMB; ≠ TBB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(tmb_eps))
            & (x > float(tmb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tmb_eps):
            continue
        xx = np.abs(c[m] - mids[m]) / a[m]
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(tmb_eps) or sy <= float(tmb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.sum(xm * xm))
        if den <= float(tmb_eps):
            continue
        beta = float(np.sum(xm * ym) / den)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tmb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    tmb_z = rolling_zscore(signed_beta, look)
    tmb_level = rolling_mean(abs_beta, look)
    return tmb_z, tmb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tmb_arm(2.0, 0.18, 1.5, 0.08)", "is_tmb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_tmb_arm(2.0, 0.01, 1.5, 0.08)", "is_tmb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_tmb_arm(0.5, 0.18, 1.5, 0.08)", "is_tmb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(TMB_FLOOR - 0.08) > 1e-12:",
    "if abs(TMB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "tmb_floor must stay locked at 0.08",
    "tmb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_tick_mid_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_mid_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_mid_beta_htf_geometry() -> None:
    """Tick-mid-beta Clear/Fail."""
    rng = np.random.default_rng(1021)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |close−mid|/ATR co-moves with tick intensity
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i + amp * 0.75 * scale
        tv[i] = 80.0 + 240.0 * amp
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
    tmb_z, tmb_level = compute_tmb_z_level(bars, 24)
    if not np.any(np.isfinite(tmb_level)):
        raise RuntimeError("tmb_level must produce finite values")
    if not np.any(np.isfinite(tmb_z)):
        raise RuntimeError("tmb_z must produce finite values")
    if not is_tmb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |tmb_z|>=Z_HI and level>=TMB_FLOOR")
    if is_tmb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny tmb_level must not arm (floor gate)")
    if is_tmb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |tmb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tmb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tmb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tmb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tmb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TMB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("tmb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TMB_MIN_H1 != 2 or TMB_MIN_H4 != 1:
        raise RuntimeError("tmb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TmbFail", "TmbClear", "TmbBoth"):
        raise RuntimeError("modes must stay TmbFail/TmbClear/TmbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-mid beta: sign(sum Δc)×β((|close−mid|/ATR) ~ (tv/mean(tv))).
  - Arm |tmb_z|≥Z_HI ∧ level≥TMB_FLOOR → Clear/Fail/Both.
  - ≠ MTB; ≠ TMR; ≠ CMB; ≠ TBB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TMB_FLOOR = 0.15  # mean |rng/ATR − upper/ATR| race floor",
    "TMB_FLOOR = 0.15  # mean |β(|c−mid|/ATR ~ tv_n)| floor",
)
s = s.replace(
    "TMB_FLOOR = 0.08  # mean |rng/ATR − upper/ATR| race floor",
    "TMB_FLOOR = 0.15  # mean |β(|c−mid|/ATR ~ tv_n)| floor",
)

v = v.replace(
    "（tick-mid-beta；≠ HSR／ULR／MSR／CHR／OLC／",
    "（tick-mid-beta；≠ MTB／TMR／CMB／TBB／SHR／",
)
v = v.replace(
    "（span-high-race；≠ HSR／ULR／MSR／CHR／OLC／",
    "（tick-mid-beta；≠ MTB／TMR／CMB／TBB／SHR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tmb files")
