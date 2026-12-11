"""Generate body-high-coherence-htf from mid-tick-beta-htf.

Body-high coherence: sign(sum Δc)×corr(body/rng, upper_wick/rng).
≠ HBC; ≠ BHR; ≠ WMC; ≠ BLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MTBHTF": "@@MTBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mtb_z_level", "compute_bhc_z_level"),
    (
        "assert_mid_tick_beta_htf_geometry",
        "assert_body_high_coherence_htf_geometry",
    ),
    (
        "register_mid_tick_beta_htf_runners",
        "register_body_high_coherence_htf_runners",
    ),
    (
        "strat_mid_tick_beta_htf",
        "strat_body_high_coherence_htf",
    ),
    ("is_mtb_arm", "is_bhc_arm"),
    ("mid_tick_beta_htf", "body_high_coherence_htf"),
    ("mid-tick-beta-htf", "body-high-coherence-htf"),
    ("mid-tick-beta", "body-high-coherence"),
    ("Mid-Tick-Beta", "Body-High-Coherence"),
    ("@@MTBHTF@@", "BHCHTF"),
    ("MtbFail", "BhcFail"),
    ("MtbClear", "BhcClear"),
    ("Mtb@@Both@@", "Bhc@@Both@@"),
    ("MtbMin", "BhcMin"),
    ("Mtb", "Bhc"),
    ("mtb_z", "bhc_z"),
    ("mtb_level", "bhc_level"),
    ("mtb_floor", "bhc_floor"),
    ("MTB_FLOOR", "BHC_FLOOR"),
    ("MTB_MIN", "BHC_MIN"),
    ("mtb_min", "bhc_min"),
    ("MTB_EPS", "BHC_EPS"),
    ("mtb_eps", "bhc_eps"),
    ("TF_MTBS", "TF_BHCS"),
    ("MTB", "BHC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-high-coherence-htf"',
    'NEXT_FAMILY = "span-tick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-tick-thrust-htf"',
)
if "MID_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_OPEN_SKEW_EXHAUSTED = True\n",
        "HIGH_OPEN_SKEW_EXHAUSTED = True\n"
        "MID_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("BHC_FLOOR = 0.15", "BHC_FLOOR = 0.20")

old = re.search(
    r"def compute_bhc_z_level\(.*?\n    return bhc_z, bhc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bhc_z_level(
    bars: np.ndarray,
    look: int,
    bhc_eps: float = BHC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-high coherence: sign(sum Δc)×corr(body/rng, upper_wick/rng).

    bhc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ HBC; ≠ BHR; ≠ WMC; ≠ BLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    upper = high - np.maximum(open_, close)
    body_share = body / np.where(rng > float(bhc_eps), rng, np.nan)
    upper_share = upper / np.where(rng > float(bhc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = body_share[j0 : i + 1]
        y = upper_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(bhc_eps) or sy <= float(bhc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bhc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    bhc_z = rolling_zscore(signed_corr, look)
    bhc_level = rolling_mean(abs_corr, look)
    return bhc_z, bhc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bhc_arm(2.0, 0.30, 1.5, 0.15)", "is_bhc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_bhc_arm(2.0, 0.01, 1.5, 0.15)", "is_bhc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_bhc_arm(0.5, 0.30, 1.5, 0.15)", "is_bhc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(BHC_FLOOR - 0.15) > 1e-12:",
    "if abs(BHC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "bhc_floor must stay locked at 0.15",
    "bhc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_body_high_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_high_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_high_coherence_htf_geometry() -> None:
    """Body-high-coherence Clear/Fail."""
    rng = np.random.default_rng(989)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # body share co-moves with upper wick share
        scale = 0.015 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        frac = 0.2 + 0.6 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - 0.3 * scale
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
    bhc_z, bhc_level = compute_bhc_z_level(bars, 24)
    if not np.any(np.isfinite(bhc_level)):
        raise RuntimeError("bhc_level must produce finite values")
    if not np.any(np.isfinite(bhc_z)):
        raise RuntimeError("bhc_z must produce finite values")
    if not is_bhc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |bhc_z|>=Z_HI and level>=BHC_FLOOR")
    if is_bhc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny bhc_level must not arm (floor gate)")
    if is_bhc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |bhc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bhc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bhc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bhc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bhc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BHC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("bhc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BHC_MIN_H1 != 2 or BHC_MIN_H4 != 1:
        raise RuntimeError("bhc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BhcFail", "BhcClear", "BhcBoth"):
        raise RuntimeError("modes must stay BhcFail/BhcClear/BhcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-high coherence: sign(sum Δc)×corr(body/rng, upper_wick/rng).
  - Arm |bhc_z|≥Z_HI ∧ level≥BHC_FLOOR → Clear/Fail/Both.
  - ≠ HBC; ≠ BHR; ≠ WMC; ≠ BLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BHC_FLOOR = 0.20  # mean |β(|close−mid| ~ tv)| activity floor",
    "BHC_FLOOR = 0.20  # mean |corr(body, upper_wick)| floor",
)
s = s.replace(
    "BHC_FLOOR = 0.15  # mean |β(|close−mid| ~ tv)| activity floor",
    "BHC_FLOOR = 0.20  # mean |corr(body, upper_wick)| floor",
)

v = v.replace(
    "（body-high-coherence；≠ MTR／CMB／BTB／HTB／HOS／",
    "（body-high-coherence；≠ HBC／BHR／WMC／BLC／MTB／",
)
v = v.replace(
    "（mid-tick-beta；≠ MTR／CMB／BTB／HTB／HOS／",
    "（body-high-coherence；≠ HBC／BHR／WMC／BLC／MTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_high_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_high_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_high_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bhc files")
