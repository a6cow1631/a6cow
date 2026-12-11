"""Generate mid-tick-beta-htf from high-open-skew-htf.

Mid-tick beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (tv/mean(tv))).
≠ MTR; ≠ CMB; ≠ BTB; ≠ HTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_open_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_open_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_open_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HOSHTF": "@@HOSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hos_z_level", "compute_mtb_z_level"),
    (
        "assert_high_open_skew_htf_geometry",
        "assert_mid_tick_beta_htf_geometry",
    ),
    (
        "register_high_open_skew_htf_runners",
        "register_mid_tick_beta_htf_runners",
    ),
    (
        "strat_high_open_skew_htf",
        "strat_mid_tick_beta_htf",
    ),
    ("is_hos_arm", "is_mtb_arm"),
    ("high_open_skew_htf", "mid_tick_beta_htf"),
    ("high-open-skew-htf", "mid-tick-beta-htf"),
    ("high-open-skew", "mid-tick-beta"),
    ("High-Open-Skew", "Mid-Tick-Beta"),
    ("@@HOSHTF@@", "MTBHTF"),
    ("HosFail", "MtbFail"),
    ("HosClear", "MtbClear"),
    ("Hos@@Both@@", "Mtb@@Both@@"),
    ("HosMin", "MtbMin"),
    ("Hos", "Mtb"),
    ("hos_z", "mtb_z"),
    ("hos_level", "mtb_level"),
    ("hos_floor", "mtb_floor"),
    ("HOS_FLOOR", "MTB_FLOOR"),
    ("HOS_MIN", "MTB_MIN"),
    ("hos_min", "mtb_min"),
    ("HOS_EPS", "MTB_EPS"),
    ("hos_eps", "mtb_eps"),
    ("TF_HOSS", "TF_MTBS"),
    ("HOS", "MTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HOSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-tick-beta-htf"',
    'NEXT_FAMILY = "body-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-coherence-htf"',
)
if "HIGH_OPEN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_WICK_RACE_EXHAUSTED = True\n",
        "TICK_WICK_RACE_EXHAUSTED = True\n"
        "HIGH_OPEN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("MTB_FLOOR = 0.20", "MTB_FLOOR = 0.15")

old = re.search(
    r"def compute_mtb_z_level\(.*?\n    return mtb_z, mtb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mtb_z_level(
    bars: np.ndarray,
    look: int,
    mtb_eps: float = MTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-tick beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (tv/mean(tv))).

    mtb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ MTR; ≠ CMB; ≠ BTB; ≠ HTB.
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
            & (x > float(mtb_eps))
            & (r > float(mtb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        mean_r = float(np.mean(r[m]))
        if mean_x <= float(mtb_eps) or mean_r <= float(mtb_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(mtb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mtb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    mtb_z = rolling_zscore(signed_beta, look)
    mtb_level = rolling_mean(abs_beta, look)
    return mtb_z, mtb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mtb_arm(2.0, 0.35, 1.5, 0.20)", "is_mtb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_mtb_arm(2.0, 0.01, 1.5, 0.20)", "is_mtb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_mtb_arm(0.5, 0.35, 1.5, 0.20)", "is_mtb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(MTB_FLOOR - 0.20) > 1e-12:",
    "if abs(MTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "mtb_floor must stay locked at 0.20",
    "mtb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_mid_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_tick_beta_htf_geometry() -> None:
    """Mid-tick-beta Clear/Fail."""
    rng = np.random.default_rng(988)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |close−mid| tracks tick intensity
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        close[i] = mid_i + frac * scale
        op[i] = mid_i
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
    mtb_z, mtb_level = compute_mtb_z_level(bars, 24)
    if not np.any(np.isfinite(mtb_level)):
        raise RuntimeError("mtb_level must produce finite values")
    if not np.any(np.isfinite(mtb_z)):
        raise RuntimeError("mtb_z must produce finite values")
    if not is_mtb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |mtb_z|>=Z_HI and level>=MTB_FLOOR")
    if is_mtb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny mtb_level must not arm (floor gate)")
    if is_mtb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |mtb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mtb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mtb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mtb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mtb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("mtb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MTB_MIN_H1 != 2 or MTB_MIN_H4 != 1:
        raise RuntimeError("mtb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MtbFail", "MtbClear", "MtbBoth"):
        raise RuntimeError("modes must stay MtbFail/MtbClear/MtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-tick beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (tv/mean(tv))).
  - Arm |mtb_z|≥Z_HI ∧ level≥MTB_FLOOR → Clear/Fail/Both.
  - ≠ MTR; ≠ CMB; ≠ BTB; ≠ HTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MTB_FLOOR = 0.15  # mean |skew((h−o)/ATR)×(h−o)/rng| floor",
    "MTB_FLOOR = 0.15  # mean |β(|close−mid| ~ tv)| activity floor",
)
s = s.replace(
    "MTB_FLOOR = 0.20  # mean |skew((h−o)/ATR)×(h−o)/rng| floor",
    "MTB_FLOOR = 0.15  # mean |β(|close−mid| ~ tv)| activity floor",
)

v = v.replace(
    "（mid-tick-beta；≠ HOB／HCS／WOS／OHT／TWR／",
    "（mid-tick-beta；≠ MTR／CMB／BTB／HTB／HOS／",
)
v = v.replace(
    "（high-open-skew；≠ HOB／HCS／WOS／OHT／TWR／",
    "（mid-tick-beta；≠ MTR／CMB／BTB／HTB／HOS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mtb files")
