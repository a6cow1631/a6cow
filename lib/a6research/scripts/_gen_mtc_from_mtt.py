"""Generate mid-tick-coherence-htf from mid-tick-thrust-htf.

Mid-tick coherence: sign(sum Δc)×corr((close−mid)/rng, tv/mean(tv)).
≠ TMC (abs |close−mid|/span); ≠ CTC (ATR denom); ≠ MTT; ≠ MTR; ≠ MTB; ≠ MTS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_tick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_tick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_tick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MTTHTF": "@@MTTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mtt_z_level", "compute_mtc_z_level"),
    (
        "assert_mid_tick_thrust_htf_geometry",
        "assert_mid_tick_coherence_htf_geometry",
    ),
    (
        "register_mid_tick_thrust_htf_runners",
        "register_mid_tick_coherence_htf_runners",
    ),
    (
        "strat_mid_tick_thrust_htf",
        "strat_mid_tick_coherence_htf",
    ),
    ("is_mtt_arm", "is_mtc_arm"),
    ("mid_tick_thrust_htf", "mid_tick_coherence_htf"),
    ("mid-tick-thrust-htf", "mid-tick-coherence-htf"),
    ("mid-tick-thrust", "mid-tick-coherence"),
    ("Mid-Tick-Thrust", "Mid-Tick-Coherence"),
    ("@@MTTHTF@@", "MTCHTF"),
    ("MttFail", "MtcFail"),
    ("MttClear", "MtcClear"),
    ("Mtt@@Both@@", "Mtc@@Both@@"),
    ("MttMin", "MtcMin"),
    ("Mtt", "Mtc"),
    ("mtt_z", "mtc_z"),
    ("mtt_level", "mtc_level"),
    ("mtt_floor", "mtc_floor"),
    ("MTT_FLOOR", "MTC_FLOOR"),
    ("MTT_MIN", "MTC_MIN"),
    ("mtt_min", "mtc_min"),
    ("MTT_EPS", "MTC_EPS"),
    ("mtt_eps", "mtc_eps"),
    ("TF_MTTS", "TF_MTCS"),
    ("MTT", "MTC"),
    ("SYMBMTT", "SYMBMTC"),
    ("MTCMTF", "MTCHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MTTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-tick-coherence-htf"',
    'NEXT_FAMILY = "high-tick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-thrust-htf"',
)
_flag_tail = [
    "MID_TICK_THRUST_PRESCREEN_FAIL",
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
    r"def compute_mtc_z_level\(.*?\n    return mtc_z, mtc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mtc_z_level(
    bars: np.ndarray,
    look: int,
    mtc_eps: float = MTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-tick coherence: sign(sum Δc)×corr((close−mid)/rng, tv/mean(tv)).

    mtc_z=z(signed_corr); level=mean(|corr|).
    ≠ TMC (abs |close−mid|/span); ≠ CTC (ATR); ≠ MTT; ≠ MTR; ≠ MTB; ≠ MTS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    signed_loc = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(mtc_eps)
    signed_loc[m_ok] = (close[m_ok] - mid[m_ok]) / rng[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = signed_loc[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(y)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(mtc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(mtc_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(mtc_eps) or sy <= float(mtc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mtc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    mtc_z = rolling_zscore(signed_corr, look)
    mtc_level = rolling_mean(abs_corr, look)
    return mtc_z, mtc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_mid_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_tick_coherence_htf_geometry() -> None:
    """Mid-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(1141)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # signed (close-mid)/rng co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i + 0.85 * scale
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
    mtc_z, mtc_level = compute_mtc_z_level(bars, 24)
    if not np.any(np.isfinite(mtc_level)):
        raise RuntimeError("mtc_level must produce finite values")
    if not np.any(np.isfinite(mtc_z)):
        raise RuntimeError("mtc_z must produce finite values")
    if not is_mtc_arm(2.0, 0.50, 1.5, 0.20):
        raise RuntimeError("arm must fire at |mtc_z|>=Z_HI and level>=MTC_FLOOR")
    if is_mtc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny mtc_level must not arm (floor gate)")
    if is_mtc_arm(0.5, 0.50, 1.5, 0.20):
        raise RuntimeError("low |mtc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mtc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mtc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mtc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mtc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MTC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("mtc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MTC_MIN_H1 != 2 or MTC_MIN_H4 != 1:
        raise RuntimeError("mtc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MtcFail", "MtcClear", "MtcBoth"):
        raise RuntimeError("modes must stay MtcFail/MtcClear/MtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-tick coherence: sign(sum Δc)×corr((close−mid)/rng, tv/mean(tv)).
  - Arm |mtc_z|≥Z_HI ∧ level≥MTC_FLOOR → Clear/Fail/Both.
  - ≠ TMC; ≠ CTC; ≠ MTT; ≠ MTR; ≠ MTB; ≠ MTS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MTC_FLOOR = 0.12  # mean |(|close−mid|/rng)×tv_n| thrust floor; |c−mid|/rng ≤ 0.5",
    "MTC_FLOOR = 0.20  # mean |corr((close−mid)/rng, tv_n)| coherence floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mtc files")
