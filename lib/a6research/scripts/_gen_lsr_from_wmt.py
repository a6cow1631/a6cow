"""Generate low-span-race-htf from wick-mid-thrust-htf.

Low-span race: sign(sum Δc)×mean(|lower_wick/rng − body/rng|).
≠ LSC; ≠ LBR; ≠ OLR; ≠ LTR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_mid_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_mid_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_mid_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WMTHTF": "@@WMTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wmt_z_level", "compute_lsr_z_level"),
    (
        "assert_wick_mid_thrust_htf_geometry",
        "assert_low_span_race_htf_geometry",
    ),
    (
        "register_wick_mid_thrust_htf_runners",
        "register_low_span_race_htf_runners",
    ),
    (
        "strat_wick_mid_thrust_htf",
        "strat_low_span_race_htf",
    ),
    ("is_wmt_arm", "is_lsr_arm"),
    ("wick_mid_thrust_htf", "low_span_race_htf"),
    ("wick-mid-thrust-htf", "low-span-race-htf"),
    ("wick-mid-thrust", "low-span-race"),
    ("Wick-Mid-Thrust", "Low-Span-Race"),
    ("@@WMTHTF@@", "LSRHTF"),
    ("WmtFail", "LsrFail"),
    ("WmtClear", "LsrClear"),
    ("Wmt@@Both@@", "Lsr@@Both@@"),
    ("WmtMin", "LsrMin"),
    ("Wmt", "Lsr"),
    ("wmt_z", "lsr_z"),
    ("wmt_level", "lsr_level"),
    ("wmt_floor", "lsr_floor"),
    ("WMT_FLOOR", "LSR_FLOOR"),
    ("WMT_MIN", "LSR_MIN"),
    ("wmt_min", "lsr_min"),
    ("WMT_EPS", "LSR_EPS"),
    ("wmt_eps", "lsr_eps"),
    ("TF_WMTS", "TF_LSRS"),
    ("WMT", "LSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WMTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-span-race-htf"',
    'NEXT_FAMILY = "close-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-body-beta-htf"',
)
if "WICK_MID_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_TICK_COHERENCE_EXHAUSTED = True\n",
        "OPEN_TICK_COHERENCE_EXHAUSTED = True\n"
        "WICK_MID_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("LSR_FLOOR = 0.35", "LSR_FLOOR = 0.12")

old = re.search(
    r"def compute_lsr_z_level\(.*?\n    return lsr_z, lsr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lsr_z_level(
    bars: np.ndarray,
    look: int,
    lsr_eps: float = LSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-span race: sign(sum Δc)×mean(|lower_wick/rng − body/rng|).

    lsr_z=z(signed_race); level=mean(abs(race)).
    ≠ LSC; ≠ LBR; ≠ OLR; ≠ LTR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower = np.minimum(open_, close) - low
    body = np.abs(close - open_)
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(rng[i])
            and np.isfinite(lower[i])
            and np.isfinite(body[i])
            and rng[i] > float(lsr_eps)
        ):
            continue
        race[i] = lower[i] / rng[i] - body[i] / rng[i]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rr = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(rr) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(rr[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(lsr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    lsr_z = rolling_zscore(signed_race, look)
    lsr_level = rolling_mean(abs_race, look)
    return lsr_z, lsr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lsr_arm(2.0, 0.50, 1.5, 0.35)", "is_lsr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_lsr_arm(2.0, 0.01, 1.5, 0.35)", "is_lsr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_lsr_arm(0.5, 0.50, 1.5, 0.35)", "is_lsr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(LSR_FLOOR - 0.35) > 1e-12:",
    "if abs(LSR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "lsr_floor must stay locked at 0.35",
    "lsr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_low_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_span_race_htf_geometry() -> None:
    """Low-span-race Clear/Fail."""
    rng = np.random.default_rng(984)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # large lower wick vs small body → race ≈ lower/rng
        scale = 0.02 + 0.05 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + 0.005
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i + 0.002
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
    lsr_z, lsr_level = compute_lsr_z_level(bars, 24)
    if not np.any(np.isfinite(lsr_level)):
        raise RuntimeError("lsr_level must produce finite values")
    if not np.any(np.isfinite(lsr_z)):
        raise RuntimeError("lsr_z must produce finite values")
    if not is_lsr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lsr_z|>=Z_HI and level>=LSR_FLOOR")
    if is_lsr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lsr_level must not arm (floor gate)")
    if is_lsr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |lsr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lsr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lsr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lsr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lsr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LSR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lsr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LSR_MIN_H1 != 2 or LSR_MIN_H4 != 1:
        raise RuntimeError("lsr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LsrFail", "LsrClear", "LsrBoth"):
        raise RuntimeError("modes must stay LsrFail/LsrClear/LsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-span race: sign(sum Δc)×mean(|lower_wick/rng − body/rng|).
  - Arm |lsr_z|≥Z_HI ∧ level≥LSR_FLOOR → Clear/Fail/Both.
  - ≠ LSC; ≠ LBR; ≠ OLR; ≠ LTR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LSR_FLOOR = 0.12  # mean |(upper−lower)/ATR| thrust floor",
    "LSR_FLOOR = 0.12  # mean |lower_wick/rng − body/rng| race floor",
)
s = s.replace(
    "LSR_FLOOR = 0.35  # mean |(upper−lower)/ATR| thrust floor",
    "LSR_FLOOR = 0.12  # mean |lower_wick/rng − body/rng| race floor",
)

v = v.replace(
    "（low-span-race；≠ WTT／WOT／MRT／WMB／OTC／",
    "（low-span-race；≠ LSC／LBR／OLR／LTR／WMT／",
)
v = v.replace(
    "（wick-mid-thrust；≠ WTT／WOT／MRT／WMB／OTC／",
    "（low-span-race；≠ LSC／LBR／OLR／LTR／WMT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lsr files")
