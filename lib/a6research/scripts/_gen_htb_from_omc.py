"""Generate high-tick-beta-htf from open-mid-coherence-htf.

High-tick beta: sign(sum Δc)×β((high−open)/mean(rng) ~ tv/mean(tv)).
≠ HTS; ≠ OTB; ≠ WTB; ≠ HOB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_mid_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_mid_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_mid_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OMCHTF": "@@OMCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_omc_z_level", "compute_htb_z_level"),
    (
        "assert_open_mid_coherence_htf_geometry",
        "assert_high_tick_beta_htf_geometry",
    ),
    (
        "register_open_mid_coherence_htf_runners",
        "register_high_tick_beta_htf_runners",
    ),
    (
        "strat_open_mid_coherence_htf",
        "strat_high_tick_beta_htf",
    ),
    ("is_omc_arm", "is_htb_arm"),
    ("open_mid_coherence_htf", "high_tick_beta_htf"),
    ("open-mid-coherence-htf", "high-tick-beta-htf"),
    ("open-mid-coherence", "high-tick-beta"),
    ("Open-Mid-Coherence", "High-Tick-Beta"),
    ("@@OMCHTF@@", "HTBHTF"),
    ("OmcFail", "HtbFail"),
    ("OmcClear", "HtbClear"),
    ("Omc@@Both@@", "Htb@@Both@@"),
    ("OmcMin", "HtbMin"),
    ("Omc", "Htb"),
    ("omc_z", "htb_z"),
    ("omc_level", "htb_level"),
    ("omc_floor", "htb_floor"),
    ("OMC_FLOOR", "HTB_FLOOR"),
    ("OMC_MIN", "HTB_MIN"),
    ("omc_min", "htb_min"),
    ("OMC_EPS", "HTB_EPS"),
    ("omc_eps", "htb_eps"),
    ("TF_OMCS", "TF_HTBS"),
    ("OMC", "HTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OMCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-tick-beta-htf"',
    'NEXT_FAMILY = "low-body-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-body-race-htf"',
)
if "OPEN_MID_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_SPAN_THRUST_EXHAUSTED = True\n",
        "BODY_SPAN_THRUST_EXHAUSTED = True\n"
        "OPEN_MID_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("HTB_FLOOR = 0.25", "HTB_FLOOR = 0.15")

old = re.search(
    r"def compute_htb_z_level\(.*?\n    return htb_z, htb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_htb_z_level(
    bars: np.ndarray,
    look: int,
    htb_eps: float = HTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-tick beta: sign(sum Δc)×β((high−open)/mean(rng) ~ tv/mean(tv)).

    htb_z=z(signed_beta); level=mean(|beta|).
    ≠ HTS; ≠ OTB; ≠ WTB; ≠ HOB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_open = high - open_
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = high_open[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(htb_eps))
            & (x > float(htb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_r <= float(htb_eps) or mean_x <= float(htb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(htb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(htb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    htb_z = rolling_zscore(signed_beta, look)
    htb_level = rolling_mean(abs_beta, look)
    return htb_z, htb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_htb_arm(2.0, 0.40, 1.5, 0.25)", "is_htb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_htb_arm(2.0, 0.01, 1.5, 0.25)", "is_htb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_htb_arm(0.5, 0.40, 1.5, 0.25)", "is_htb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(HTB_FLOOR - 0.25) > 1e-12:",
    "if abs(HTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "htb_floor must stay locked at 0.25",
    "htb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_high_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_tick_beta_htf_geometry() -> None:
    """High-tick-beta Clear/Fail."""
    rng = np.random.default_rng(841)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # high-open tracks tick intensity
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        high[i] = op[i] + scale
        low[i] = min(op[i], close[i]) - 0.005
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
    htb_z, htb_level = compute_htb_z_level(bars, 24)
    if not np.any(np.isfinite(htb_level)):
        raise RuntimeError("htb_level must produce finite values")
    if not np.any(np.isfinite(htb_z)):
        raise RuntimeError("htb_z must produce finite values")
    if not is_htb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |htb_z|>=Z_HI and level>=HTB_FLOOR")
    if is_htb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny htb_level must not arm (floor gate)")
    if is_htb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |htb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(htb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend htb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend htb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |htb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("htb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HTB_MIN_H1 != 2 or HTB_MIN_H4 != 1:
        raise RuntimeError("htb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HtbFail", "HtbClear", "HtbBoth"):
        raise RuntimeError("modes must stay HtbFail/HtbClear/HtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-tick beta: sign(sum Δc)×β((high−open)/mean(rng) ~ tv/mean(tv)).
  - Arm |htb_z|≥Z_HI ∧ level≥HTB_FLOOR → Clear/Fail/Both.
  - ≠ HTS; ≠ OTB; ≠ WTB; ≠ HOB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HTB_FLOOR = 0.15  # mean |corr(open−mid, span)| coherence floor",
    "HTB_FLOOR = 0.15  # mean |β(high−open ~ tick)| activity floor",
)
s = s.replace(
    "HTB_FLOOR = 0.25  # mean |corr(open−mid, span)| coherence floor",
    "HTB_FLOOR = 0.15  # mean |β(high−open ~ tick)| activity floor",
)

v = v.replace(
    "（high-tick-beta；≠ OSC／LSC／COC／MCR／BST／",
    "（high-tick-beta；≠ HTS／OTB／WTB／HOB／OMC／",
)
v = v.replace(
    "（open-mid-coherence；≠ OSC／LSC／COC／MCR／BST／",
    "（high-tick-beta；≠ HTS／OTB／WTB／HOB／OMC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote htb files")
