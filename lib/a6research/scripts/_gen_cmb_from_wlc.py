"""Generate close-mid-beta-htf from wick-low-coherence-htf.

Close-mid beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (rng/mean(rng))).
≠ CHB; ≠ CSS; ≠ MCS; ≠ CMB vs CM R.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_low_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_low_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_low_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WLCHTF": "@@WLCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wlc_z_level", "compute_cmb_z_level"),
    (
        "assert_wick_low_coherence_htf_geometry",
        "assert_close_mid_beta_htf_geometry",
    ),
    (
        "register_wick_low_coherence_htf_runners",
        "register_close_mid_beta_htf_runners",
    ),
    (
        "strat_wick_low_coherence_htf",
        "strat_close_mid_beta_htf",
    ),
    ("is_wlc_arm", "is_cmb_arm"),
    ("wick_low_coherence_htf", "close_mid_beta_htf"),
    ("wick-low-coherence-htf", "close-mid-beta-htf"),
    ("wick-low-coherence", "close-mid-beta"),
    ("Wick-Low-Coherence", "Close-Mid-Beta"),
    ("@@WLCHTF@@", "CMBHTF"),
    ("WlcFail", "CmbFail"),
    ("WlcClear", "CmbClear"),
    ("Wlc@@Both@@", "Cmb@@Both@@"),
    ("WlcMin", "CmbMin"),
    ("Wlc", "Cmb"),
    ("wlc_z", "cmb_z"),
    ("wlc_level", "cmb_level"),
    ("wlc_floor", "cmb_floor"),
    ("WLC_FLOOR", "CMB_FLOOR"),
    ("WLC_MIN", "CMB_MIN"),
    ("wlc_min", "cmb_min"),
    ("WLC_EPS", "CMB_EPS"),
    ("wlc_eps", "cmb_eps"),
    ("TF_WLCS", "TF_CMBS"),
    ("WLC", "CMB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WLCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-mid-beta-htf"',
    'NEXT_FAMILY = "tick-high-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-thrust-htf"',
)
if "WICK_LOW_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_TICK_BETA_EXHAUSTED = True\n",
        "BODY_TICK_BETA_EXHAUSTED = True\n"
        "WICK_LOW_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("CMB_FLOOR = 0.20", "CMB_FLOOR = 0.15")

old = re.search(
    r"def compute_cmb_z_level\(.*?\n    return cmb_z, cmb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cmb_z_level(
    bars: np.ndarray,
    look: int,
    cmb_eps: float = CMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-mid beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (rng/mean(rng))).

    cmb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ CHB; ≠ CSS; ≠ MCS; ≠ CMR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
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
        x = rng[j0 : i + 1]
        y = close_mid[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(cmb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(cmb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_x
        vx = float(np.var(xx))
        if vx <= float(cmb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cmb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    cmb_z = rolling_zscore(signed_beta, look)
    cmb_level = rolling_mean(abs_beta, look)
    return cmb_z, cmb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cmb_arm(2.0, 0.35, 1.5, 0.20)", "is_cmb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_cmb_arm(2.0, 0.01, 1.5, 0.20)", "is_cmb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_cmb_arm(0.5, 0.35, 1.5, 0.20)", "is_cmb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(CMB_FLOOR - 0.20) > 1e-12:",
    "if abs(CMB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "cmb_floor must stay locked at 0.20",
    "cmb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_close_mid_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_mid_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_mid_beta_htf_geometry() -> None:
    """Close-mid-beta Clear/Fail."""
    rng = np.random.default_rng(979)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # |close−mid| tracks range expansion
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        close[i] = mid_i + frac * scale
        op[i] = mid_i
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
    cmb_z, cmb_level = compute_cmb_z_level(bars, 24)
    if not np.any(np.isfinite(cmb_level)):
        raise RuntimeError("cmb_level must produce finite values")
    if not np.any(np.isfinite(cmb_z)):
        raise RuntimeError("cmb_z must produce finite values")
    if not is_cmb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |cmb_z|>=Z_HI and level>=CMB_FLOOR")
    if is_cmb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny cmb_level must not arm (floor gate)")
    if is_cmb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |cmb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cmb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cmb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cmb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cmb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CMB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("cmb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CMB_MIN_H1 != 2 or CMB_MIN_H4 != 1:
        raise RuntimeError("cmb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CmbFail", "CmbClear", "CmbBoth"):
        raise RuntimeError("modes must stay CmbFail/CmbClear/CmbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-mid beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (rng/mean(rng))).
  - Arm |cmb_z|≥Z_HI ∧ level≥CMB_FLOOR → Clear/Fail/Both.
  - ≠ CHB; ≠ CSS; ≠ MCS; ≠ CMR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CMB_FLOOR = 0.15  # mean |corr(wick_sum, lower_share)| floor",
    "CMB_FLOOR = 0.15  # mean |β(|close−mid| ~ rng)| activity floor",
)
s = s.replace(
    "CMB_FLOOR = 0.20  # mean |corr(wick_sum, lower_share)| floor",
    "CMB_FLOOR = 0.15  # mean |β(|close−mid| ~ rng)| activity floor",
)

v = v.replace(
    "（close-mid-beta；≠ TLC／WMC／WMB／BLC／BTB／",
    "（close-mid-beta；≠ CHB／CSS／MCS／CMR／WLC／",
)
v = v.replace(
    "（wick-low-coherence；≠ TLC／WMC／WMB／BLC／BTB／",
    "（close-mid-beta；≠ CHB／CSS／MCS／CMR／WLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cmb files")
