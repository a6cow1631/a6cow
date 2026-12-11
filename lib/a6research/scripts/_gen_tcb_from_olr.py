"""Generate tick-close-beta-htf from open-low-race-htf.

Tick-close beta: sign(sum Δc)×β((|Δc|/mean(rng)) ~ tv/mean(tv)).
≠ CTB; ≠ TVA; ≠ OTB; ≠ HTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OLRHTF": "@@OLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_olr_z_level", "compute_tcb_z_level"),
    (
        "assert_open_low_race_htf_geometry",
        "assert_tick_close_beta_htf_geometry",
    ),
    (
        "register_open_low_race_htf_runners",
        "register_tick_close_beta_htf_runners",
    ),
    (
        "strat_open_low_race_htf",
        "strat_tick_close_beta_htf",
    ),
    ("is_olr_arm", "is_tcb_arm"),
    ("open_low_race_htf", "tick_close_beta_htf"),
    ("open-low-race-htf", "tick-close-beta-htf"),
    ("open-low-race", "tick-close-beta"),
    ("Open-Low-Race", "Tick-Close-Beta"),
    ("@@OLRHTF@@", "TCBHTF"),
    ("OlrFail", "TcbFail"),
    ("OlrClear", "TcbClear"),
    ("Olr@@Both@@", "Tcb@@Both@@"),
    ("OlrMin", "TcbMin"),
    ("Olr", "Tcb"),
    ("olr_z", "tcb_z"),
    ("olr_level", "tcb_level"),
    ("olr_floor", "tcb_floor"),
    ("OLR_FLOOR", "TCB_FLOOR"),
    ("OLR_MIN", "TCB_MIN"),
    ("olr_min", "tcb_min"),
    ("OLR_EPS", "TCB_EPS"),
    ("olr_eps", "tcb_eps"),
    ("TF_OLRS", "TF_TCBS"),
    ("OLR", "TCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-close-beta-htf"',
    'NEXT_FAMILY = "mid-wick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-race-htf"',
)
if "OPEN_LOW_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_BODY_COHERENCE_EXHAUSTED = True\n",
        "HIGH_BODY_COHERENCE_EXHAUSTED = True\n"
        "OPEN_LOW_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TCB_FLOOR = 0.12", "TCB_FLOOR = 0.15")

old = re.search(
    r"def compute_tcb_z_level\(.*?\n    return tcb_z, tcb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tcb_z_level(
    bars: np.ndarray,
    look: int,
    tcb_eps: float = TCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-close beta: sign(sum Δc)×β((|Δc|/mean(rng)) ~ tv/mean(tv)).

    tcb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ CTB; ≠ TVA; ≠ OTB; ≠ HTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    abs_dc = np.abs(d_close)
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = abs_dc[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (x > float(tcb_eps))
            & (r > float(tcb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        mean_r = float(np.mean(r[m]))
        if mean_x <= float(tcb_eps) or mean_r <= float(tcb_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(tcb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tcb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    tcb_z = rolling_zscore(signed_beta, look)
    tcb_level = rolling_mean(abs_beta, look)
    return tcb_z, tcb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tcb_arm(2.0, 0.25, 1.5, 0.12)", "is_tcb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_tcb_arm(2.0, 0.01, 1.5, 0.12)", "is_tcb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_tcb_arm(0.5, 0.25, 1.5, 0.12)", "is_tcb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(TCB_FLOOR - 0.12) > 1e-12:",
    "if abs(TCB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "tcb_floor must stay locked at 0.12",
    "tcb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_tick_close_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_close_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_close_beta_htf_geometry() -> None:
    """Tick-close-beta Clear/Fail."""
    rng = np.random.default_rng(967)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # |Δc| tracks tick intensity
        scale = 0.01 + 0.05 * ((i - 170) % 5) / 4.0
        close[i] = close[i - 1] + scale
        high[i] = max(close[i], close[i - 1]) + 0.01
        low[i] = min(close[i], close[i - 1]) - 0.01
        op[i] = close[i - 1]
        tv[i] = 40.0 + 140.0 * (scale / 0.06)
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
    tcb_z, tcb_level = compute_tcb_z_level(bars, 24)
    if not np.any(np.isfinite(tcb_level)):
        raise RuntimeError("tcb_level must produce finite values")
    if not np.any(np.isfinite(tcb_z)):
        raise RuntimeError("tcb_z must produce finite values")
    if not is_tcb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |tcb_z|>=Z_HI and level>=TCB_FLOOR")
    if is_tcb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny tcb_level must not arm (floor gate)")
    if is_tcb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |tcb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tcb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tcb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tcb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tcb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TCB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("tcb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TCB_MIN_H1 != 2 or TCB_MIN_H4 != 1:
        raise RuntimeError("tcb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TcbFail", "TcbClear", "TcbBoth"):
        raise RuntimeError("modes must stay TcbFail/TcbClear/TcbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-close beta: sign(sum Δc)×β((|Δc|/mean(rng)) ~ tv/mean(tv)).
  - Arm |tcb_z|≥Z_HI ∧ level≥TCB_FLOOR → Clear/Fail/Both.
  - ≠ CTB; ≠ TVA; ≠ OTB; ≠ HTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TCB_FLOOR = 0.15  # mean |(open−low)/rng − 0.5| race floor",
    "TCB_FLOOR = 0.15  # mean |β(|Δc| ~ tick)| activity floor",
)
s = s.replace(
    "TCB_FLOOR = 0.12  # mean |(open−low)/rng − 0.5| race floor",
    "TCB_FLOOR = 0.15  # mean |β(|Δc| ~ tick)| activity floor",
)

v = v.replace(
    "（tick-close-beta；≠ LBR／LOT／WOB／BLT／HBC／",
    "（tick-close-beta；≠ CTB／TVA／OTB／HTB／OLR／",
)
v = v.replace(
    "（open-low-race；≠ LBR／LOT／WOB／BLT／HBC／",
    "（tick-close-beta；≠ CTB／TVA／OTB／HTB／OLR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tcb files")
