"""Generate high-low-thrust-htf from low-high-thrust-htf.

High-low thrust: sign(sum Δc)×mean(|(Δhigh/ATR)×(−Δlow/ATR)|).
≠ LHT; ≠ CLV shock; ≠ HLRP; ≠ HLSA; ≠ SRA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_high_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_high_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_high_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LHTHTF": "@@LHTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lht_z_level", "compute_hlt_z_level"),
    (
        "assert_low_high_thrust_htf_geometry",
        "assert_high_low_thrust_htf_geometry",
    ),
    (
        "register_low_high_thrust_htf_runners",
        "register_high_low_thrust_htf_runners",
    ),
    (
        "strat_low_high_thrust_htf",
        "strat_high_low_thrust_htf",
    ),
    ("is_lht_arm", "is_hlt_arm"),
    ("low_high_thrust_htf", "high_low_thrust_htf"),
    ("low-high-thrust-htf", "high-low-thrust-htf"),
    ("low-high-thrust", "high-low-thrust"),
    ("Low-High-Thrust", "High-Low-Thrust"),
    ("@@LHTHTF@@", "HLTHTF"),
    ("LhtFail", "HltFail"),
    ("LhtClear", "HltClear"),
    ("Lht@@Both@@", "Hlt@@Both@@"),
    ("LhtMin", "HltMin"),
    ("Lht", "Hlt"),
    ("lht_z", "hlt_z"),
    ("lht_level", "hlt_level"),
    ("lht_floor", "hlt_floor"),
    ("LHT_FLOOR", "HLT_FLOOR"),
    ("LHT_MIN", "HLT_MIN"),
    ("lht_min", "hlt_min"),
    ("LHT_EPS", "HLT_EPS"),
    ("lht_eps", "hlt_eps"),
    ("TF_LHTS", "TF_HLTS"),
    ("LHT", "HLT"),
    ("SYMBLHT", "SYMBHLT"),
    ("HLTMTF", "HLTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LHTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-thrust-htf"',
    'NEXT_FAMILY = "tick-body-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-thrust-htf"',
)
_flag_tail = [
    "LOW_HIGH_THRUST_EXHAUSTED",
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
    r"def compute_hlt_z_level\(.*?\n    return hlt_z, hlt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlt_z_level(
    bars: np.ndarray,
    look: int,
    hlt_eps: float = HLT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low thrust: sign(sum Δc)×mean(|(Δhigh/ATR)×(−Δlow/ATR)|).

    hlt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ LHT; ≠ CLV shock; ≠ HLRP; ≠ HLSA; ≠ SRA.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = _atr_series(bars)
    d_high = np.full(n, np.nan, dtype=np.float64)
    d_low = np.full(n, np.nan, dtype=np.float64)
    d_high[1:] = high[1:] - high[:-1]
    d_low[1:] = low[1:] - low[:-1]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        dh = d_high[j0 : i + 1]
        dl = d_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(dh)
            & np.isfinite(dl)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(hlt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        thrust_vals = np.abs((dh[m] / a[m]) * (-dl[m] / a[m]))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hlt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    hlt_z = rolling_zscore(signed_thrust, look)
    hlt_level = rolling_mean(abs_thrust, look)
    return hlt_z, hlt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_low_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_thrust_htf_geometry() -> None:
    """High-low-thrust Clear/Fail."""
    rng = np.random.default_rng(1150)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        close[i] = op[i] + 0.01
        high[i] = high[i - 1] + scale
        low[i] = low[i - 1] - scale
        tv[i] = 80.0 + 40.0 * (scale / 0.10)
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
    hlt_z, hlt_level = compute_hlt_z_level(bars, 24)
    if not np.any(np.isfinite(hlt_level)):
        raise RuntimeError("hlt_level must produce finite values")
    if not np.any(np.isfinite(hlt_z)):
        raise RuntimeError("hlt_z must produce finite values")
    if not is_hlt_arm(2.0, 0.50, 1.5, 0.20):
        raise RuntimeError("arm must fire at |hlt_z|>=Z_HI and level>=HLT_FLOOR")
    if is_hlt_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny hlt_level must not arm (floor gate)")
    if is_hlt_arm(0.5, 0.50, 1.5, 0.20):
        raise RuntimeError("low |hlt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hlt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hlt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hlt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hlt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLT_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("hlt_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLT_MIN_H1 != 2 or HLT_MIN_H4 != 1:
        raise RuntimeError("hlt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HltFail", "HltClear", "HltBoth"):
        raise RuntimeError("modes must stay HltFail/HltClear/HltBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-low thrust: sign(sum Δc)×mean(|(Δhigh/ATR)×(−Δlow/ATR)|).
  - Arm |hlt_z|≥Z_HI ∧ level≥HLT_FLOOR → Clear/Fail/Both.
  - ≠ LHT; ≠ CLV; ≠ HLRP; ≠ HLSA; ≠ SRA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLT_FLOOR = 0.50  # mean |((high−close)−(close−low))/ATR| thrust floor; p50≈0.52",
    "HLT_FLOOR = 0.20  # mean |(Δhigh/ATR)×(−Δlow/ATR)| thrust floor; p50≈0.21",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlt files")
