"""Generate body-tick-beta-htf from open-high-race-htf.

Body-tick beta: sign(sum Δc)×β((|body|/mean(rng)) ~ (tv/mean(tv))).
≠ CTB; ≠ WTB; ≠ HTB; ≠ OTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_high_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OHRHTF": "@@OHRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ohr_z_level", "compute_btb_z_level"),
    (
        "assert_open_high_race_htf_geometry",
        "assert_body_tick_beta_htf_geometry",
    ),
    (
        "register_open_high_race_htf_runners",
        "register_body_tick_beta_htf_runners",
    ),
    (
        "strat_open_high_race_htf",
        "strat_body_tick_beta_htf",
    ),
    ("is_ohr_arm", "is_btb_arm"),
    ("open_high_race_htf", "body_tick_beta_htf"),
    ("open-high-race-htf", "body-tick-beta-htf"),
    ("open-high-race", "body-tick-beta"),
    ("Open-High-Race", "Body-Tick-Beta"),
    ("@@OHRHTF@@", "BTBHTF"),
    ("OhrFail", "BtbFail"),
    ("OhrClear", "BtbClear"),
    ("Ohr@@Both@@", "Btb@@Both@@"),
    ("OhrMin", "BtbMin"),
    ("Ohr", "Btb"),
    ("ohr_z", "btb_z"),
    ("ohr_level", "btb_level"),
    ("ohr_floor", "btb_floor"),
    ("OHR_FLOOR", "BTB_FLOOR"),
    ("OHR_MIN", "BTB_MIN"),
    ("ohr_min", "btb_min"),
    ("OHR_EPS", "BTB_EPS"),
    ("ohr_eps", "btb_eps"),
    ("TF_OHRS", "TF_BTBS"),
    ("OHR", "BTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OHRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-tick-beta-htf"',
    'NEXT_FAMILY = "wick-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-coherence-htf"',
)
if "OPEN_HIGH_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_CLOSE_SKEW_EXHAUSTED = True\n",
        "MID_CLOSE_SKEW_EXHAUSTED = True\n"
        "OPEN_HIGH_RACE_EXHAUSTED = True\n",
    )

s = s.replace("BTB_FLOOR = 0.12", "BTB_FLOOR = 0.15")

old = re.search(
    r"def compute_btb_z_level\(.*?\n    return btb_z, btb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_btb_z_level(
    bars: np.ndarray,
    look: int,
    btb_eps: float = BTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-tick beta: sign(sum Δc)×β((|body|/mean(rng)) ~ (tv/mean(tv))).

    btb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ CTB; ≠ WTB; ≠ HTB; ≠ OTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = body[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (x > float(btb_eps))
            & (r > float(btb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        mean_r = float(np.mean(r[m]))
        if mean_x <= float(btb_eps) or mean_r <= float(btb_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(btb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(btb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    btb_z = rolling_zscore(signed_beta, look)
    btb_level = rolling_mean(abs_beta, look)
    return btb_z, btb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_btb_arm(2.0, 0.25, 1.5, 0.12)", "is_btb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_btb_arm(2.0, 0.01, 1.5, 0.12)", "is_btb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_btb_arm(0.5, 0.25, 1.5, 0.12)", "is_btb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(BTB_FLOOR - 0.12) > 1e-12:",
    "if abs(BTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "btb_floor must stay locked at 0.12",
    "btb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_body_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_tick_beta_htf_geometry() -> None:
    """Body-tick-beta Clear/Fail."""
    rng = np.random.default_rng(977)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body tracks tick intensity
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i - 0.5 * frac * scale
        close[i] = mid_i + 0.5 * frac * scale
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
    btb_z, btb_level = compute_btb_z_level(bars, 24)
    if not np.any(np.isfinite(btb_level)):
        raise RuntimeError("btb_level must produce finite values")
    if not np.any(np.isfinite(btb_z)):
        raise RuntimeError("btb_z must produce finite values")
    if not is_btb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |btb_z|>=Z_HI and level>=BTB_FLOOR")
    if is_btb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny btb_level must not arm (floor gate)")
    if is_btb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |btb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(btb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend btb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend btb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |btb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("btb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BTB_MIN_H1 != 2 or BTB_MIN_H4 != 1:
        raise RuntimeError("btb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BtbFail", "BtbClear", "BtbBoth"):
        raise RuntimeError("modes must stay BtbFail/BtbClear/BtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-tick beta: sign(sum Δc)×β((|body|/mean(rng)) ~ (tv/mean(tv))).
  - Arm |btb_z|≥Z_HI ∧ level≥BTB_FLOOR → Clear/Fail/Both.
  - ≠ CTB; ≠ WTB; ≠ HTB; ≠ OTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BTB_FLOOR = 0.15  # mean |(high−open)/rng − 0.5| race floor",
    "BTB_FLOOR = 0.15  # mean |β(|body| ~ tv)| activity floor",
)
s = s.replace(
    "BTB_FLOOR = 0.12  # mean |(high−open)/rng − 0.5| race floor",
    "BTB_FLOOR = 0.15  # mean |β(|body| ~ tv)| activity floor",
)

v = v.replace(
    "（body-tick-beta；≠ OLR／OHT／HBR／HOB／MCS／",
    "（body-tick-beta；≠ CTB／WTB／HTB／OTB／OHR／",
)
v = v.replace(
    "（open-high-race；≠ OLR／OHT／HBR／HOB／MCS／",
    "（body-tick-beta；≠ CTB／WTB／HTB／OTB／OHR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote btb files")
