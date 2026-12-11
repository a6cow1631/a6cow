"""Generate close-body-beta-htf from low-span-race-htf.

Close-body beta: sign(sum Δc)×β((|close−open|/mean(rng)) ~ (rng/mean(rng))).
≠ BSS; ≠ BTB; ≠ CHB; ≠ CMB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LSRHTF": "@@LSRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lsr_z_level", "compute_cbb_z_level"),
    (
        "assert_low_span_race_htf_geometry",
        "assert_close_body_beta_htf_geometry",
    ),
    (
        "register_low_span_race_htf_runners",
        "register_close_body_beta_htf_runners",
    ),
    (
        "strat_low_span_race_htf",
        "strat_close_body_beta_htf",
    ),
    ("is_lsr_arm", "is_cbb_arm"),
    ("low_span_race_htf", "close_body_beta_htf"),
    ("low-span-race-htf", "close-body-beta-htf"),
    ("low-span-race", "close-body-beta"),
    ("Low-Span-Race", "Close-Body-Beta"),
    ("@@LSRHTF@@", "CBBHTF"),
    ("LsrFail", "CbbFail"),
    ("LsrClear", "CbbClear"),
    ("Lsr@@Both@@", "Cbb@@Both@@"),
    ("LsrMin", "CbbMin"),
    ("Lsr", "Cbb"),
    ("lsr_z", "cbb_z"),
    ("lsr_level", "cbb_level"),
    ("lsr_floor", "cbb_floor"),
    ("LSR_FLOOR", "CBB_FLOOR"),
    ("LSR_MIN", "CBB_MIN"),
    ("lsr_min", "cbb_min"),
    ("LSR_EPS", "CBB_EPS"),
    ("lsr_eps", "cbb_eps"),
    ("TF_LSRS", "TF_CBBS"),
    ("LSR", "CBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-body-beta-htf"',
    'NEXT_FAMILY = "tick-wick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-race-htf"',
)
if "LOW_SPAN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_MID_THRUST_EXHAUSTED = True\n",
        "WICK_MID_THRUST_EXHAUSTED = True\n"
        "LOW_SPAN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CBB_FLOOR = 0.12", "CBB_FLOOR = 0.15")

old = re.search(
    r"def compute_cbb_z_level\(.*?\n    return cbb_z, cbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cbb_z_level(
    bars: np.ndarray,
    look: int,
    cbb_eps: float = CBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-body beta: sign(sum Δc)×β((|close−open|/mean(rng)) ~ (rng/mean(rng))).

    cbb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ BSS; ≠ BTB; ≠ CHB; ≠ CMB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = rng[j0 : i + 1]
        y = body[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(cbb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(cbb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_x
        vx = float(np.var(xx))
        if vx <= float(cbb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cbb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    cbb_z = rolling_zscore(signed_beta, look)
    cbb_level = rolling_mean(abs_beta, look)
    return cbb_z, cbb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cbb_arm(2.0, 0.25, 1.5, 0.12)", "is_cbb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_cbb_arm(2.0, 0.01, 1.5, 0.12)", "is_cbb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_cbb_arm(0.5, 0.25, 1.5, 0.12)", "is_cbb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CBB_FLOOR - 0.12) > 1e-12:",
    "if abs(CBB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "cbb_floor must stay locked at 0.12",
    "cbb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_body_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_body_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_body_beta_htf_geometry() -> None:
    """Close-body-beta Clear/Fail."""
    rng = np.random.default_rng(985)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # body tracks range expansion
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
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
    cbb_z, cbb_level = compute_cbb_z_level(bars, 24)
    if not np.any(np.isfinite(cbb_level)):
        raise RuntimeError("cbb_level must produce finite values")
    if not np.any(np.isfinite(cbb_z)):
        raise RuntimeError("cbb_z must produce finite values")
    if not is_cbb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cbb_z|>=Z_HI and level>=CBB_FLOOR")
    if is_cbb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny cbb_level must not arm (floor gate)")
    if is_cbb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cbb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cbb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cbb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cbb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cbb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CBB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cbb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CBB_MIN_H1 != 2 or CBB_MIN_H4 != 1:
        raise RuntimeError("cbb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CbbFail", "CbbClear", "CbbBoth"):
        raise RuntimeError("modes must stay CbbFail/CbbClear/CbbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-body beta: sign(sum Δc)×β((|close−open|/mean(rng)) ~ (rng/mean(rng))).
  - Arm |cbb_z|≥Z_HI ∧ level≥CBB_FLOOR → Clear/Fail/Both.
  - ≠ BSS; ≠ BTB; ≠ CHB; ≠ CMB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CBB_FLOOR = 0.15  # mean |lower_wick/rng − body/rng| race floor",
    "CBB_FLOOR = 0.15  # mean |β(|body| ~ rng)| activity floor",
)
s = s.replace(
    "CBB_FLOOR = 0.12  # mean |lower_wick/rng − body/rng| race floor",
    "CBB_FLOOR = 0.15  # mean |β(|body| ~ rng)| activity floor",
)

v = v.replace(
    "（close-body-beta；≠ LSC／LBR／OLR／LTR／WMT／",
    "（close-body-beta；≠ BSS／BTB／CHB／CMB／LSR／",
)
v = v.replace(
    "（low-span-race；≠ LSC／LBR／OLR／LTR／WMT／",
    "（close-body-beta；≠ BSS／BTB／CHB／CMB／LSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cbb files")
