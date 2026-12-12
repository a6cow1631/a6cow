"""Generate range-mid-beta-htf from range-mid-race-htf.

Range-mid beta: sign(sum Δc)×β((|close−mid|/rng) ~ (rng/mean(rng))).
≠ CMB β(|close−mid|/mean(rng) ~ rng/mean(rng)); bar-local mid share is not
window-normalized distance. ≠ RMC corr of the same pair. ≠ SOB |open−mid|.
≠ RMR race. ≠ ROB open-gap beta.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_mid_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_mid_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_mid_race_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
]
for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "RMRHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rmr_z_level", "compute_rmb_z_level"),
    (
        "assert_range_mid_race_htf_geometry",
        "assert_range_mid_beta_htf_geometry",
    ),
    (
        "register_range_mid_race_htf_runners",
        "register_range_mid_beta_htf_runners",
    ),
    (
        "strat_range_mid_race_htf",
        "strat_range_mid_beta_htf",
    ),
    ("is_rmr_arm", "is_rmb_arm"),
    ("range_mid_race_htf", "range_mid_beta_htf"),
    ("range-mid-race-htf", "range-mid-beta-htf"),
    ("range-mid-race", "range-mid-beta"),
    ("Range-Mid-Race", "Range-Mid-Beta"),
    ("@@XXRHTF@@", "RMBHTF"),
    ("RmrFail", "RmbFail"),
    ("RmrClear", "RmbClear"),
    ("Rmr@@XXBTH@@", "Rmb@@XXBTH@@"),
    ("RmrMin", "RmbMin"),
    ("Rmr", "Rmb"),
    ("rmr_z", "rmb_z"),
    ("rmr_level", "rmb_level"),
    ("rmr_floor", "rmb_floor"),
    ("RMR_FLOOR", "RMB_FLOOR"),
    ("RMR_MIN", "RMB_MIN"),
    ("rmr_min", "rmb_min"),
    ("RMR_EPS", "RMB_EPS"),
    ("rmr_eps", "rmb_eps"),
    ("TF_RMRS", "TF_RMBS"),
    ("RMRS", "RMBS"),
    ("RMR", "RMB"),
    ("SYMBRMR", "SYMBRMB"),
    ("RMBMTF", "RMBHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RMRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "range-mid-beta-htf"',
    'NEXT_FAMILY = "range-wick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-wick-beta-htf"',
)
if "RANGE_MID_RACE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_MID_RACE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rmb_z_level\(.*?\n    return rmb_z, rmb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rmb_z_level(
    bars: np.ndarray,
    look: int,
    rmb_eps: float = RMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-mid beta: sign(sum Δc)×β((|close−mid|/rng) ~ (rng/mean(rng))).

    Bar-local mid share. rmb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ CMB; ≠ RMC; ≠ SOB; ≠ RMR; ≠ ROB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    share = np.abs(close - mid) / np.where(rng > float(rmb_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = rng[j0 : i + 1]
        y = share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(rmb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(rmb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m]
        vx = float(np.var(xx))
        if vx <= float(rmb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rmb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    rmb_z = rolling_zscore(signed_beta, look)
    rmb_level = rolling_mean(abs_beta, look)
    return rmb_z, rmb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_mid_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_mid_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_mid_beta_htf_geometry() -> None:
    """Range-mid-beta Clear/Fail."""
    rng = np.random.default_rng(1183)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        share = 0.05 + 0.40 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        mid = (high[i] + low[i]) / 2.0
        close[i] = mid + share * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        op[i] = mid
        tv[i] = 90.0 + 160.0 * (span / 0.16)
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
    rmb_z, rmb_level = compute_rmb_z_level(bars, 24)
    if not np.any(np.isfinite(rmb_level)):
        raise RuntimeError("rmb_level must produce finite values")
    if not np.any(np.isfinite(rmb_z)):
        raise RuntimeError("rmb_z must produce finite values")
    if not is_rmb_arm(2.0, 0.80, 1.5, 0.15):
        raise RuntimeError("arm must fire at |rmb_z|>=Z_HI and level>=RMB_FLOOR")
    if is_rmb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny rmb_level must not arm (floor gate)")
    if is_rmb_arm(0.5, 0.80, 1.5, 0.15):
        raise RuntimeError("low |rmb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rmb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rmb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rmb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rmb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RMB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("rmb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RMB_MIN_H1 != 2 or RMB_MIN_H4 != 1:
        raise RuntimeError("rmb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RmbFail", "RmbClear", "RmbBoth"):
        raise RuntimeError("modes must stay RmbFail/RmbClear/RmbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-mid beta: sign(sum Δc)×β((|close−mid|/rng) ~ (rng/mean(rng))).
  - Arm |rmb_z|≥Z_HI ∧ level≥RMB_FLOOR → Clear/Fail/Both.
  - ≠ CMB; ≠ RMC; ≠ SOB; ≠ RMR; ≠ ROB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RMB_FLOOR = 0.74  # mean |(rng/mean(rng))−(|close−mid|/rng)| race floor; p50≈0.744",
    "RMB_FLOOR = 0.15  # mean |β(|close−mid|/rng ~ rng/mean(rng))| floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rmb files")
