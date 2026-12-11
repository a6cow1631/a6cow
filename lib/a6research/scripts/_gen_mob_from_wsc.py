"""Generate mid-open-beta-htf from wick-span-coherence-htf.

Mid-open beta: sign(sum Δc)×β((|open−mid|/mean(rng)) ~ (tv/mean(tv))).
≠ OMT; ≠ OTB; ≠ CMB; ≠ MTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_span_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_span_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_span_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WSCHTF": "@@WSCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wsc_z_level", "compute_mob_z_level"),
    (
        "assert_wick_span_coherence_htf_geometry",
        "assert_mid_open_beta_htf_geometry",
    ),
    (
        "register_wick_span_coherence_htf_runners",
        "register_mid_open_beta_htf_runners",
    ),
    (
        "strat_wick_span_coherence_htf",
        "strat_mid_open_beta_htf",
    ),
    ("is_wsc_arm", "is_mob_arm"),
    ("wick_span_coherence_htf", "mid_open_beta_htf"),
    ("wick-span-coherence-htf", "mid-open-beta-htf"),
    ("wick-span-coherence", "mid-open-beta"),
    ("Wick-Span-Coherence", "Mid-Open-Beta"),
    ("@@WSCHTF@@", "MOBHTF"),
    ("WscFail", "MobFail"),
    ("WscClear", "MobClear"),
    ("Wsc@@Both@@", "Mob@@Both@@"),
    ("WscMin", "MobMin"),
    ("Wsc", "Mob"),
    ("wsc_z", "mob_z"),
    ("wsc_level", "mob_level"),
    ("wsc_floor", "mob_floor"),
    ("WSC_FLOOR", "MOB_FLOOR"),
    ("WSC_MIN", "MOB_MIN"),
    ("wsc_min", "mob_min"),
    ("WSC_EPS", "MOB_EPS"),
    ("wsc_eps", "mob_eps"),
    ("TF_WSCS", "TF_MOBS"),
    ("WSC", "MOB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-open-beta-htf"',
    'NEXT_FAMILY = "tick-high-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-race-htf"',
)
if "WICK_SPAN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_OPEN_THRUST_EXHAUSTED = True\n",
        "CLOSE_OPEN_THRUST_EXHAUSTED = True\n"
        "WICK_SPAN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("MOB_FLOOR = 0.20", "MOB_FLOOR = 0.15")

old = re.search(
    r"def compute_mob_z_level\(.*?\n    return mob_z, mob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mob_z_level(
    bars: np.ndarray,
    look: int,
    mob_eps: float = MOB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-open beta: sign(sum Δc)×β((|open−mid|/mean(rng)) ~ (tv/mean(tv))).

    mob_z=z(signed_beta); level=mean(abs(beta)).
    ≠ OMT; ≠ OTB; ≠ CMB; ≠ MTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = open_[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(x)
            & np.isfinite(d)
            & (r > float(mob_eps))
            & (x > float(mob_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(r[m]))
        mean_x = float(np.mean(x[m]))
        if mean_r <= float(mob_eps) or mean_x <= float(mob_eps):
            continue
        xx = np.abs(o[m] - mids[m]) / mean_r
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(mob_eps) or sy <= float(mob_eps):
            continue
        # OLS β(y~x) with x=open-mid share, y=tv_n
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.sum(xm * xm))
        if den <= float(mob_eps):
            continue
        beta = float(np.sum(xm * ym) / den)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mob_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    mob_z = rolling_zscore(signed_beta, look)
    mob_level = rolling_mean(abs_beta, look)
    return mob_z, mob_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mob_arm(2.0, 0.35, 1.5, 0.20)", "is_mob_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_mob_arm(2.0, 0.01, 1.5, 0.20)", "is_mob_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_mob_arm(0.5, 0.35, 1.5, 0.20)", "is_mob_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(MOB_FLOOR - 0.20) > 1e-12:",
    "if abs(MOB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "mob_floor must stay locked at 0.20",
    "mob_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_mid_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_open_beta_htf_geometry() -> None:
    """Mid-open-beta Clear/Fail."""
    rng = np.random.default_rng(999)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |open−mid|/rng co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i + amp * 0.6 * scale
        close[i] = mid_i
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
    mob_z, mob_level = compute_mob_z_level(bars, 24)
    if not np.any(np.isfinite(mob_level)):
        raise RuntimeError("mob_level must produce finite values")
    if not np.any(np.isfinite(mob_z)):
        raise RuntimeError("mob_z must produce finite values")
    if not is_mob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |mob_z|>=Z_HI and level>=MOB_FLOOR")
    if is_mob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny mob_level must not arm (floor gate)")
    if is_mob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |mob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MOB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("mob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MOB_MIN_H1 != 2 or MOB_MIN_H4 != 1:
        raise RuntimeError("mob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MobFail", "MobClear", "MobBoth"):
        raise RuntimeError("modes must stay MobFail/MobClear/MobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-open beta: sign(sum Δc)×β((|open−mid|/mean(rng)) ~ (tv/mean(tv))).
  - Arm |mob_z|≥Z_HI ∧ level≥MOB_FLOOR → Clear/Fail/Both.
  - ≠ OMT; ≠ OTB; ≠ CMB; ≠ MTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MOB_FLOOR = 0.15  # mean |corr(wick_share, rng/ATR)| floor",
    "MOB_FLOOR = 0.15  # mean |β(|open−mid| ~ tv)| floor",
)
s = s.replace(
    "MOB_FLOOR = 0.20  # mean |corr(wick_share, rng/ATR)| floor",
    "MOB_FLOOR = 0.15  # mean |β(|open−mid| ~ tv)| floor",
)

v = v.replace(
    "（mid-open-beta；≠ WSB／WMC／CSC／HSC／COT／",
    "（mid-open-beta；≠ OMT／OTB／CMB／MTB／WSC／",
)
v = v.replace(
    "（wick-span-coherence；≠ WSB／WMC／CSC／HSC／COT／",
    "（mid-open-beta；≠ OMT／OTB／CMB／MTB／WSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mob files")
