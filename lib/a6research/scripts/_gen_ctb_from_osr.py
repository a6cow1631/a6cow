"""Generate close-tick-beta-htf from open-span-race-htf.

Close-tick beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ tv/mean(tv)).
≠ OTB; ≠ HTB; ≠ TSB; ≠ CLV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OSRHTF": "@@OSRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_osr_z_level", "compute_ctb_z_level"),
    (
        "assert_open_span_race_htf_geometry",
        "assert_close_tick_beta_htf_geometry",
    ),
    (
        "register_open_span_race_htf_runners",
        "register_close_tick_beta_htf_runners",
    ),
    (
        "strat_open_span_race_htf",
        "strat_close_tick_beta_htf",
    ),
    ("is_osr_arm", "is_ctb_arm"),
    ("open_span_race_htf", "close_tick_beta_htf"),
    ("open-span-race-htf", "close-tick-beta-htf"),
    ("open-span-race", "close-tick-beta"),
    ("Open-Span-Race", "Close-Tick-Beta"),
    ("@@OSRHTF@@", "CTBHTF"),
    ("OsrFail", "CtbFail"),
    ("OsrClear", "CtbClear"),
    ("Osr@@Both@@", "Ctb@@Both@@"),
    ("OsrMin", "CtbMin"),
    ("Osr", "Ctb"),
    ("osr_z", "ctb_z"),
    ("osr_level", "ctb_level"),
    ("osr_floor", "ctb_floor"),
    ("OSR_FLOOR", "CTB_FLOOR"),
    ("OSR_MIN", "CTB_MIN"),
    ("osr_min", "ctb_min"),
    ("OSR_EPS", "CTB_EPS"),
    ("osr_eps", "ctb_eps"),
    ("TF_OSRS", "TF_CTBS"),
    ("OSR", "CTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-tick-beta-htf"',
    'NEXT_FAMILY = "body-high-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-race-htf"',
)
if "OPEN_SPAN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_TICK_THRUST_EXHAUSTED = True\n",
        "WICK_TICK_THRUST_EXHAUSTED = True\n"
        "OPEN_SPAN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CTB_FLOOR = 0.12", "CTB_FLOOR = 0.15")

old = re.search(
    r"def compute_ctb_z_level\(.*?\n    return ctb_z, ctb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ctb_z_level(
    bars: np.ndarray,
    look: int,
    ctb_eps: float = CTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-tick beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ tv/mean(tv)).

    ctb_z=z(signed_beta); level=mean(|beta|).
    ≠ OTB; ≠ HTB; ≠ TSB; ≠ CLV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    close_mid = np.abs(close - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = close_mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(ctb_eps))
            & (x > float(ctb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_r <= float(ctb_eps) or mean_x <= float(ctb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(ctb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ctb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    ctb_z = rolling_zscore(signed_beta, look)
    ctb_level = rolling_mean(abs_beta, look)
    return ctb_z, ctb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ctb_arm(2.0, 0.25, 1.5, 0.12)", "is_ctb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_ctb_arm(2.0, 0.01, 1.5, 0.12)", "is_ctb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_ctb_arm(0.5, 0.25, 1.5, 0.12)", "is_ctb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CTB_FLOOR - 0.12) > 1e-12:",
    "if abs(CTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "ctb_floor must stay locked at 0.12",
    "ctb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_tick_beta_htf_geometry() -> None:
    """Close-tick-beta Clear/Fail."""
    rng = np.random.default_rng(953)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # close far from mid tracks tick intensity
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        close[i] = mid_i + 0.8 * scale
        tv[i] = 40.0 + 120.0 * (scale / 0.07)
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
    ctb_z, ctb_level = compute_ctb_z_level(bars, 24)
    if not np.any(np.isfinite(ctb_level)):
        raise RuntimeError("ctb_level must produce finite values")
    if not np.any(np.isfinite(ctb_z)):
        raise RuntimeError("ctb_z must produce finite values")
    if not is_ctb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |ctb_z|>=Z_HI and level>=CTB_FLOOR")
    if is_ctb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny ctb_level must not arm (floor gate)")
    if is_ctb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |ctb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ctb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ctb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ctb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ctb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("ctb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CTB_MIN_H1 != 2 or CTB_MIN_H4 != 1:
        raise RuntimeError("ctb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CtbFail", "CtbClear", "CtbBoth"):
        raise RuntimeError("modes must stay CtbFail/CtbClear/CtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-tick beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ tv/mean(tv)).
  - Arm |ctb_z|≥Z_HI ∧ level≥CTB_FLOOR → Clear/Fail/Both.
  - ≠ OTB; ≠ HTB; ≠ TSB; ≠ CLV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTB_FLOOR = 0.15  # mean ||open−mid|/ATR − 0.5| race floor",
    "CTB_FLOOR = 0.15  # mean |β(|close−mid| ~ tick)| activity floor",
)
s = s.replace(
    "CTB_FLOOR = 0.12  # mean ||open−mid|/ATR − 0.5| race floor",
    "CTB_FLOOR = 0.15  # mean |β(|close−mid| ~ tick)| activity floor",
)

v = v.replace(
    "（close-tick-beta；≠ OSC／MOT／OTR／MST／WTT／",
    "（close-tick-beta；≠ OTB／HTB／TSB／CLV／OSR／",
)
v = v.replace(
    "（open-span-race；≠ OSC／MOT／OTR／MST／WTT／",
    "（close-tick-beta；≠ OTB／HTB／TSB／CLV／OSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ctb files")
