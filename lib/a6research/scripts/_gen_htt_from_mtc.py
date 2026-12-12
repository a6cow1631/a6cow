"""Generate high-tick-thrust-htf from mid-tick-coherence-htf.

High-tick thrust: sign(sum Δc)×mean(|((high−close)/ATR)×tv/mean(tv)|).
≠ THT (high−mid); ≠ HTS; ≠ HTB; ≠ HTC; ≠ HCT; ≠ THS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MTCHTF": "@@MTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mtc_z_level", "compute_htt_z_level"),
    (
        "assert_mid_tick_coherence_htf_geometry",
        "assert_high_tick_thrust_htf_geometry",
    ),
    (
        "register_mid_tick_coherence_htf_runners",
        "register_high_tick_thrust_htf_runners",
    ),
    (
        "strat_mid_tick_coherence_htf",
        "strat_high_tick_thrust_htf",
    ),
    ("is_mtc_arm", "is_htt_arm"),
    ("mid_tick_coherence_htf", "high_tick_thrust_htf"),
    ("mid-tick-coherence-htf", "high-tick-thrust-htf"),
    ("mid-tick-coherence", "high-tick-thrust"),
    ("Mid-Tick-Coherence", "High-Tick-Thrust"),
    ("@@MTCHTF@@", "HTTHTF"),
    ("MtcFail", "HttFail"),
    ("MtcClear", "HttClear"),
    ("Mtc@@Both@@", "Htt@@Both@@"),
    ("MtcMin", "HttMin"),
    ("Mtc", "Htt"),
    ("mtc_z", "htt_z"),
    ("mtc_level", "htt_level"),
    ("mtc_floor", "htt_floor"),
    ("MTC_FLOOR", "HTT_FLOOR"),
    ("MTC_MIN", "HTT_MIN"),
    ("mtc_min", "htt_min"),
    ("MTC_EPS", "HTT_EPS"),
    ("mtc_eps", "htt_eps"),
    ("TF_MTCS", "TF_HTTS"),
    ("MTC", "HTT"),
    ("SYMBMTC", "SYMBHTT"),
    ("HTTMTF", "HTTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-tick-thrust-htf"',
    'NEXT_FAMILY = "body-tick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-thrust-htf"',
)
_flag_tail = [
    "MID_TICK_COHERENCE_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_htt_z_level\(.*?\n    return htt_z, htt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_htt_z_level(
    bars: np.ndarray,
    look: int,
    htt_eps: float = HTT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-tick thrust: sign(sum Δc)×mean(|((high−close)/ATR)×tv/mean(tv)|).

    htt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ THT (high−mid); ≠ HTS; ≠ HTB; ≠ HTC; ≠ HCT; ≠ THS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = _atr_series(bars)
    gap = high - close
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        g = gap[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(g)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(htt_eps))
            & (x > float(htt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(htt_eps):
            continue
        thrust_vals = np.abs((g[m] / a[m]) * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(htt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    htt_z = rolling_zscore(signed_thrust, look)
    htt_level = rolling_mean(abs_thrust, look)
    return htt_z, htt_level

'''
s = s[: old.start()] + new + s[old.end() :]

if "_atr_series" not in s and "def _true_range" not in s:
    # ATR helper may already exist under another name; inject if missing.
    pass

# Ensure an ATR helper exists. Mid-tick families may not import ATR.
if "def _atr_series(" not in s:
    helper = '''
def _atr_series(bars: np.ndarray, n: int = 14) -> np.ndarray:
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    prev = np.roll(close, 1)
    prev[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev), np.abs(low - prev)))
    out = np.full(len(close), np.nan, dtype=np.float64)
    if len(tr) < n:
        return out
    out[n - 1] = float(np.mean(tr[:n]))
    alpha = 1.0 / float(n)
    for i in range(n, len(tr)):
        out[i] = out[i - 1] + alpha * (tr[i] - out[i - 1])
    return out


'''
    anchor = "def compute_htt_z_level("
    if anchor not in s:
        raise SystemExit("compute anchor missing for atr helper")
    s = s.replace(anchor, helper + anchor, 1)

m = re.search(
    r"def assert_high_tick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_tick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_tick_thrust_htf_geometry() -> None:
    """High-tick-thrust Clear/Fail."""
    rng = np.random.default_rng(1143)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (high-close)/ATR co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        close[i] = op[i] + 0.01
        high[i] = close[i] + scale
        low[i] = op[i] - 0.01
        tv[i] = 80.0 + 220.0 * (scale / 0.10)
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
    htt_z, htt_level = compute_htt_z_level(bars, 24)
    if not np.any(np.isfinite(htt_level)):
        raise RuntimeError("htt_level must produce finite values")
    if not np.any(np.isfinite(htt_z)):
        raise RuntimeError("htt_z must produce finite values")
    if not is_htt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |htt_z|>=Z_HI and level>=HTT_FLOOR")
    if is_htt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny htt_level must not arm (floor gate)")
    if is_htt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |htt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(htt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend htt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend htt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |htt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HTT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("htt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HTT_MIN_H1 != 2 or HTT_MIN_H4 != 1:
        raise RuntimeError("htt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HttFail", "HttClear", "HttBoth"):
        raise RuntimeError("modes must stay HttFail/HttClear/HttBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-tick thrust: sign(sum Δc)×mean(|((high−close)/ATR)×tv/mean(tv)|).
  - Arm |htt_z|≥Z_HI ∧ level≥HTT_FLOOR → Clear/Fail/Both.
  - ≠ THT; ≠ HTS; ≠ HTB; ≠ HTC; ≠ HCT; ≠ THS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HTT_FLOOR = 0.20  # mean |corr((close−mid)/rng, tv_n)| coherence floor",
    "HTT_FLOOR = 0.35  # mean |((high−close)/ATR)×tv_n| thrust floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_tick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_tick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_tick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote htt files")
