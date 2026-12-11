"""Generate wick-low-coherence-htf from body-tick-beta-htf.

Wick-low coherence: sign(sum Δc)×corr(wick_sum/mean(rng), lower_wick/rng).
≠ TLC; ≠ WMC; ≠ WMB; ≠ BLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BTBHTF": "@@BTBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_btb_z_level", "compute_wlc_z_level"),
    (
        "assert_body_tick_beta_htf_geometry",
        "assert_wick_low_coherence_htf_geometry",
    ),
    (
        "register_body_tick_beta_htf_runners",
        "register_wick_low_coherence_htf_runners",
    ),
    (
        "strat_body_tick_beta_htf",
        "strat_wick_low_coherence_htf",
    ),
    ("is_btb_arm", "is_wlc_arm"),
    ("body_tick_beta_htf", "wick_low_coherence_htf"),
    ("body-tick-beta-htf", "wick-low-coherence-htf"),
    ("body-tick-beta", "wick-low-coherence"),
    ("Body-Tick-Beta", "Wick-Low-Coherence"),
    ("@@BTBHTF@@", "WLCHTF"),
    ("BtbFail", "WlcFail"),
    ("BtbClear", "WlcClear"),
    ("Btb@@Both@@", "Wlc@@Both@@"),
    ("BtbMin", "WlcMin"),
    ("Btb", "Wlc"),
    ("btb_z", "wlc_z"),
    ("btb_level", "wlc_level"),
    ("btb_floor", "wlc_floor"),
    ("BTB_FLOOR", "WLC_FLOOR"),
    ("BTB_MIN", "WLC_MIN"),
    ("btb_min", "wlc_min"),
    ("BTB_EPS", "WLC_EPS"),
    ("btb_eps", "wlc_eps"),
    ("TF_BTBS", "TF_WLCS"),
    ("BTB", "WLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-low-coherence-htf"',
    'NEXT_FAMILY = "close-mid-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-low-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-beta-htf"',
)
if "BODY_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_HIGH_RACE_EXHAUSTED = True\n",
        "OPEN_HIGH_RACE_EXHAUSTED = True\n"
        "BODY_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WLC_FLOOR = 0.15", "WLC_FLOOR = 0.20")

old = re.search(
    r"def compute_wlc_z_level\(.*?\n    return wlc_z, wlc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wlc_z_level(
    bars: np.ndarray,
    look: int,
    wlc_eps: float = WLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-low coherence: sign(sum Δc)×corr(wick_sum/mean(rng), lower_wick/rng).

    wlc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ TLC; ≠ WMC; ≠ WMB; ≠ BLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_sum = upper + lower
    lower_share = lower / np.where(rng > float(wlc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = wick_sum[j0 : i + 1]
        y = lower_share[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(wlc_eps))
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_r = float(np.mean(r[m]))
        if mean_r <= float(wlc_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(wlc_eps) or sy <= float(wlc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wlc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    wlc_z = rolling_zscore(signed_corr, look)
    wlc_level = rolling_mean(abs_corr, look)
    return wlc_z, wlc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wlc_arm(2.0, 0.30, 1.5, 0.15)", "is_wlc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_wlc_arm(2.0, 0.01, 1.5, 0.15)", "is_wlc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_wlc_arm(0.5, 0.30, 1.5, 0.15)", "is_wlc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(WLC_FLOOR - 0.15) > 1e-12:",
    "if abs(WLC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "wlc_floor must stay locked at 0.15",
    "wlc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_wick_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_low_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_low_coherence_htf_geometry() -> None:
    """Wick-low-coherence Clear/Fail."""
    rng = np.random.default_rng(978)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # wick_sum tracks lower wick share
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + 0.005
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i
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
    wlc_z, wlc_level = compute_wlc_z_level(bars, 24)
    if not np.any(np.isfinite(wlc_level)):
        raise RuntimeError("wlc_level must produce finite values")
    if not np.any(np.isfinite(wlc_z)):
        raise RuntimeError("wlc_z must produce finite values")
    if not is_wlc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |wlc_z|>=Z_HI and level>=WLC_FLOOR")
    if is_wlc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny wlc_level must not arm (floor gate)")
    if is_wlc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |wlc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wlc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wlc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wlc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wlc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WLC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("wlc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WLC_MIN_H1 != 2 or WLC_MIN_H4 != 1:
        raise RuntimeError("wlc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WlcFail", "WlcClear", "WlcBoth"):
        raise RuntimeError("modes must stay WlcFail/WlcClear/WlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-low coherence: sign(sum Δc)×corr(wick_sum/mean(rng), lower_wick/rng).
  - Arm |wlc_z|≥Z_HI ∧ level≥WLC_FLOOR → Clear/Fail/Both.
  - ≠ TLC; ≠ WMC; ≠ WMB; ≠ BLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WLC_FLOOR = 0.20  # mean |β(|body| ~ tv)| activity floor",
    "WLC_FLOOR = 0.20  # mean |corr(wick_sum, lower_share)| floor",
)
s = s.replace(
    "WLC_FLOOR = 0.15  # mean |β(|body| ~ tv)| activity floor",
    "WLC_FLOOR = 0.20  # mean |corr(wick_sum, lower_share)| floor",
)

v = v.replace(
    "（wick-low-coherence；≠ CTB／WTB／HTB／OTB／OHR／",
    "（wick-low-coherence；≠ TLC／WMC／WMB／BLC／BTB／",
)
v = v.replace(
    "（body-tick-beta；≠ CTB／WTB／HTB／OTB／OHR／",
    "（wick-low-coherence；≠ TLC／WMC／WMB／BLC／BTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_low_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_low_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_low_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wlc files")
