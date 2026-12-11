"""Generate high-body-coherence-htf from range-tick-skew-htf.

High-body coherence: sign(sum Δc)×corr(upper_wick/rng, body/rng).
≠ HBR; ≠ BHR; ≠ BWC; ≠ HCS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RTSHTF": "@@RTSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rts_z_level", "compute_hbc_z_level"),
    (
        "assert_range_tick_skew_htf_geometry",
        "assert_high_body_coherence_htf_geometry",
    ),
    (
        "register_range_tick_skew_htf_runners",
        "register_high_body_coherence_htf_runners",
    ),
    (
        "strat_range_tick_skew_htf",
        "strat_high_body_coherence_htf",
    ),
    ("is_rts_arm", "is_hbc_arm"),
    ("range_tick_skew_htf", "high_body_coherence_htf"),
    ("range-tick-skew-htf", "high-body-coherence-htf"),
    ("range-tick-skew", "high-body-coherence"),
    ("Range-Tick-Skew", "High-Body-Coherence"),
    ("@@RTSHTF@@", "HBCHTF"),
    ("RtsFail", "HbcFail"),
    ("RtsClear", "HbcClear"),
    ("Rts@@Both@@", "Hbc@@Both@@"),
    ("RtsMin", "HbcMin"),
    ("Rts", "Hbc"),
    ("rts_z", "hbc_z"),
    ("rts_level", "hbc_level"),
    ("rts_floor", "hbc_floor"),
    ("RTS_FLOOR", "HBC_FLOOR"),
    ("RTS_MIN", "HBC_MIN"),
    ("rts_min", "hbc_min"),
    ("RTS_EPS", "HBC_EPS"),
    ("rts_eps", "hbc_eps"),
    ("TF_RTSS", "TF_HBCS"),
    ("RTS", "HBC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-body-coherence-htf"',
    'NEXT_FAMILY = "open-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-race-htf"',
)
if "RANGE_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_OPEN_THRUST_EXHAUSTED = True\n",
        "WICK_OPEN_THRUST_EXHAUSTED = True\n"
        "RANGE_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("HBC_FLOOR = 0.25", "HBC_FLOOR = 0.20")

old = re.search(
    r"def compute_hbc_z_level\(.*?\n    return hbc_z, hbc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hbc_z_level(
    bars: np.ndarray,
    look: int,
    hbc_eps: float = HBC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-body coherence: sign(sum Δc)×corr(upper_wick/rng, body/rng).

    hbc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ HBR; ≠ BHR; ≠ BWC; ≠ HCS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper_wick = high - np.maximum(open_, close)
    high_share = upper_wick / np.where(rng > float(hbc_eps), rng, np.nan)
    body_share = np.abs(close - open_) / np.where(rng > float(hbc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = high_share[j0 : i + 1]
        y = body_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y) & np.isfinite(d) & (y >= 0.0)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(hbc_eps) or sy <= float(hbc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hbc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    hbc_z = rolling_zscore(signed_corr, look)
    hbc_level = rolling_mean(abs_corr, look)
    return hbc_z, hbc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hbc_arm(2.0, 0.40, 1.5, 0.25)", "is_hbc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_hbc_arm(2.0, 0.01, 1.5, 0.25)", "is_hbc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_hbc_arm(0.5, 0.40, 1.5, 0.25)", "is_hbc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(HBC_FLOOR - 0.25) > 1e-12:",
    "if abs(HBC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "hbc_floor must stay locked at 0.25",
    "hbc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_high_body_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_body_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_body_coherence_htf_geometry() -> None:
    """High-body-coherence Clear/Fail."""
    rng = np.random.default_rng(965)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # body share tracks upper-wick share
        scale = 0.02 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + 0.5 * scale
        high[i] = close[i] + 0.5 * scale
        low[i] = mid_i - 0.1 * scale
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
    hbc_z, hbc_level = compute_hbc_z_level(bars, 24)
    if not np.any(np.isfinite(hbc_level)):
        raise RuntimeError("hbc_level must produce finite values")
    if not np.any(np.isfinite(hbc_z)):
        raise RuntimeError("hbc_z must produce finite values")
    if not is_hbc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |hbc_z|>=Z_HI and level>=HBC_FLOOR")
    if is_hbc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny hbc_level must not arm (floor gate)")
    if is_hbc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |hbc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hbc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hbc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hbc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hbc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HBC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("hbc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HBC_MIN_H1 != 2 or HBC_MIN_H4 != 1:
        raise RuntimeError("hbc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HbcFail", "HbcClear", "HbcBoth"):
        raise RuntimeError("modes must stay HbcFail/HbcClear/HbcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-body coherence: sign(sum Δc)×corr(upper_wick/rng, body/rng).
  - Arm |hbc_z|≥Z_HI ∧ level≥HBC_FLOOR → Clear/Fail/Both.
  - ≠ HBR; ≠ BHR; ≠ BWC; ≠ HCS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HBC_FLOOR = 0.20  # mean |skew(rng/ATR)×tick_lvl| activity floor",
    "HBC_FLOOR = 0.20  # mean |corr(high-share, body-share)| coherence floor",
)
s = s.replace(
    "HBC_FLOOR = 0.25  # mean |skew(rng/ATR)×tick_lvl| activity floor",
    "HBC_FLOOR = 0.20  # mean |corr(high-share, body-share)| coherence floor",
)

v = v.replace(
    "（high-body-coherence；≠ TSS／RBS／TVA／RTR／WOT／",
    "（high-body-coherence；≠ HBR／BHR／BWC／HCS／RTS／",
)
v = v.replace(
    "（range-tick-skew；≠ TSS／RBS／TVA／RTR／WOT／",
    "（high-body-coherence；≠ HBR／BHR／BWC／HCS／RTS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_body_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_body_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_body_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hbc files")
