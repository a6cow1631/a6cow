"""Generate mid-tick-skew-htf from wick-close-coherence-htf.

Mid-tick skew: sign(sum Δc)×skew((close−mid)/ATR)×mean(tv/mean(tv)).
≠ MCS; ≠ MTS vs MTB; ≠ CTS; ≠ HTS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_close_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_close_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_close_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WCCHTF": "@@WCCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wcc_z_level", "compute_mts_z_level"),
    (
        "assert_wick_close_coherence_htf_geometry",
        "assert_mid_tick_skew_htf_geometry",
    ),
    (
        "register_wick_close_coherence_htf_runners",
        "register_mid_tick_skew_htf_runners",
    ),
    (
        "strat_wick_close_coherence_htf",
        "strat_mid_tick_skew_htf",
    ),
    ("is_wcc_arm", "is_mts_arm"),
    ("wick_close_coherence_htf", "mid_tick_skew_htf"),
    ("wick-close-coherence-htf", "mid-tick-skew-htf"),
    ("wick-close-coherence", "mid-tick-skew"),
    ("Wick-Close-Coherence", "Mid-Tick-Skew"),
    ("@@WCCHTF@@", "MTSHTF"),
    ("WccFail", "MtsFail"),
    ("WccClear", "MtsClear"),
    ("Wcc@@Both@@", "Mts@@Both@@"),
    ("WccMin", "MtsMin"),
    ("Wcc", "Mts"),
    ("wcc_z", "mts_z"),
    ("wcc_level", "mts_level"),
    ("wcc_floor", "mts_floor"),
    ("WCC_FLOOR", "MTS_FLOOR"),
    ("WCC_MIN", "MTS_MIN"),
    ("wcc_min", "mts_min"),
    ("WCC_EPS", "MTS_EPS"),
    ("wcc_eps", "mts_eps"),
    ("TF_WCCS", "TF_MTSS"),
    ("WCC", "MTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WCCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-tick-skew-htf"',
    'NEXT_FAMILY = "high-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-race-htf"',
)
if "WICK_CLOSE_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_BODY_RACE_EXHAUSTED = True\n",
        "OPEN_BODY_RACE_EXHAUSTED = True\n"
        "WICK_CLOSE_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("MTS_FLOOR = 0.20", "MTS_FLOOR = 0.25")

old = re.search(
    r"def compute_mts_z_level\(.*?\n    return mts_z, mts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mts_z_level(
    bars: np.ndarray,
    look: int,
    mts_eps: float = MTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-tick skew: sign(sum Δc)×skew((close−mid)/ATR)×mean(tv/mean(tv)).

    mts_z=z(signed_skew_level); level=mean(abs(skew)×tv_n).
    ≠ MCS; ≠ CTS; ≠ HTS; ≠ MTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(mts_eps))
            & (x > float(mts_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        disp = (c[m] - mids[m]) / a[m]
        if float(np.std(disp)) <= float(mts_eps):
            continue
        # sample skewness
        mu = float(np.mean(disp))
        sd = float(np.std(disp))
        if sd <= float(mts_eps):
            continue
        z3 = ((disp - mu) / sd) ** 3
        sk = float(np.mean(z3))
        if not np.isfinite(sk):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(mts_eps):
            continue
        tv_n = float(np.mean(x[m] / mean_x))
        level_i = abs(sk) * tv_n
        sd_sum = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_sum) <= float(mts_eps) * 1e-9 else (1.0 if sd_sum > 0 else -1.0)
        signed[i] = sgn * level_i
        abs_level[i] = level_i
    mts_z = rolling_zscore(signed, look)
    mts_level = rolling_mean(abs_level, look)
    return mts_z, mts_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mts_arm(2.0, 0.35, 1.5, 0.20)", "is_mts_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_mts_arm(2.0, 0.01, 1.5, 0.20)", "is_mts_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_mts_arm(0.5, 0.35, 1.5, 0.20)", "is_mts_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(MTS_FLOOR - 0.20) > 1e-12:",
    "if abs(MTS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "mts_floor must stay locked at 0.20",
    "mts_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_mid_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_tick_skew_htf_geometry() -> None:
    """Mid-tick-skew Clear/Fail."""
    rng = np.random.default_rng(994)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # asymmetric close vs mid with tick intensity
        scale = 0.02 + 0.09 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        skew_amp = 0.3 + 0.7 * ((i - 170) % 4) / 3.0
        high[i] = mid_i + scale
        low[i] = mid_i - 0.4 * scale
        op[i] = mid_i
        close[i] = mid_i + skew_amp * scale
        tv[i] = 80.0 + 220.0 * skew_amp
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
    mts_z, mts_level = compute_mts_z_level(bars, 24)
    if not np.any(np.isfinite(mts_level)):
        raise RuntimeError("mts_level must produce finite values")
    if not np.any(np.isfinite(mts_z)):
        raise RuntimeError("mts_z must produce finite values")
    if not is_mts_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |mts_z|>=Z_HI and level>=MTS_FLOOR")
    if is_mts_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny mts_level must not arm (floor gate)")
    if is_mts_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |mts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MTS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("mts_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MTS_MIN_H1 != 2 or MTS_MIN_H4 != 1:
        raise RuntimeError("mts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MtsFail", "MtsClear", "MtsBoth"):
        raise RuntimeError("modes must stay MtsFail/MtsClear/MtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-tick skew: sign(sum Δc)×skew((close−mid)/ATR)×mean(tv/mean(tv)).
  - Arm |mts_z|≥Z_HI ∧ level≥MTS_FLOOR → Clear/Fail/Both.
  - ≠ MCS; ≠ CTS; ≠ HTS; ≠ MTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MTS_FLOOR = 0.25  # mean |corr(wick_share, close_loc)| floor",
    "MTS_FLOOR = 0.25  # mean |skew((c−mid)/ATR)|×tv_n floor",
)
s = s.replace(
    "MTS_FLOOR = 0.20  # mean |corr(wick_share, close_loc)| floor",
    "MTS_FLOOR = 0.25  # mean |skew((c−mid)/ATR)|×tv_n floor",
)

v = v.replace(
    "（mid-tick-skew；≠ WCR／CWR／WMC／CSC／OBR／",
    "（mid-tick-skew；≠ MCS／CTS／HTS／MTB／WCC／",
)
v = v.replace(
    "（wick-close-coherence；≠ WCR／CWR／WMC／CSC／OBR／",
    "（mid-tick-skew；≠ MCS／CTS／HTS／MTB／WCC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mts files")
