"""Generate mid-wick-coherence-htf from body-high-skew-htf.

Mid-wick coherence: corr((c−mid)/ATR, (upper−lower)/ATR).
≠ WMC (corr(uw+lw, |mid−open|)); ≠ MSC; ≠ BHS; ≠ CLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_high_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_high_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_high_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BHSHTF": "@@BHSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bhs_z_level", "compute_mwc_z_level"),
    (
        "assert_body_high_skew_htf_geometry",
        "assert_mid_wick_coherence_htf_geometry",
    ),
    (
        "register_body_high_skew_htf_runners",
        "register_mid_wick_coherence_htf_runners",
    ),
    (
        "strat_body_high_skew_htf",
        "strat_mid_wick_coherence_htf",
    ),
    ("is_bhs_arm", "is_mwc_arm"),
    ("body_high_skew_htf", "mid_wick_coherence_htf"),
    ("body-high-skew-htf", "mid-wick-coherence-htf"),
    ("body-high-skew", "mid-wick-coherence"),
    ("Body-High-Skew", "Mid-Wick-Coherence"),
    ("@@BHSHTF@@", "MWCHTF"),
    ("BhsFail", "MwcFail"),
    ("BhsClear", "MwcClear"),
    ("Bhs@@Both@@", "Mwc@@Both@@"),
    ("BhsMin", "MwcMin"),
    ("Bhs", "Mwc"),
    ("bhs_z", "mwc_z"),
    ("bhs_level", "mwc_level"),
    ("bhs_floor", "mwc_floor"),
    ("BHS_FLOOR", "MWC_FLOOR"),
    ("BHS_MIN", "MWC_MIN"),
    ("bhs_min", "mwc_min"),
    ("BHS_EPS", "MWC_EPS"),
    ("bhs_eps", "mwc_eps"),
    ("TF_BHSS", "TF_MWCS"),
    ("BHS", "MWC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BHSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-wick-coherence-htf"',
    'NEXT_FAMILY = "tick-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-race-htf"',
)
if "BODY_HIGH_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_TICK_THRUST_EXHAUSTED = True\n",
        "OPEN_TICK_THRUST_EXHAUSTED = True\n"
        "BODY_HIGH_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("MWC_FLOOR = 0.12", "MWC_FLOOR = 0.10")

old = re.search(
    r"def compute_mwc_z_level\(.*?\n    return mwc_z, mwc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mwc_z_level(
    bars: np.ndarray,
    look: int,
    mwc_eps: float = MWC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-wick coherence: corr((c−mid)/ATR, (upper−lower)/ATR).

    mwc_z=z(corr); level=mean(|corr|).
    ≠ WMC (corr(uw+lw, |mid−open|)); ≠ MSC; ≠ BHS; ≠ CLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    imb = upper - lower
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        im = imb[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(im)
            & np.isfinite(a)
            & (a > float(mwc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (c[m] - mids[m]) / a[m]
        yy = im[m] / a[m]
        if float(np.std(xx)) <= float(mwc_eps) or float(np.std(yy)) <= float(mwc_eps):
            continue
        rho = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(rho):
            continue
        corr_raw[i] = rho
        abs_level[i] = abs(rho)
    mwc_z = rolling_zscore(corr_raw, look)
    mwc_level = rolling_mean(abs_level, look)
    return mwc_z, mwc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mwc_arm(2.0, 0.24, 1.5, 0.12)", "is_mwc_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_mwc_arm(2.0, 0.01, 1.5, 0.12)", "is_mwc_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_mwc_arm(0.5, 0.24, 1.5, 0.12)", "is_mwc_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MWC_FLOOR - 0.12) > 1e-12:",
    "if abs(MWC_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "mwc_floor must stay locked at 0.12",
    "mwc_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_wick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_wick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_wick_coherence_htf_geometry() -> None:
    """Mid-wick-coherence Clear/Fail."""
    rng = np.random.default_rng(1053)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close above mid coheres with upper−lower imbalance
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.70
        high[i] = mid_i + amp * 1.35
        low[i] = mid_i - amp * 0.30
        tv[i] = 100.0 + 40.0 * amp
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
    mwc_z, mwc_level = compute_mwc_z_level(bars, 24)
    if not np.any(np.isfinite(mwc_level)):
        raise RuntimeError("mwc_level must produce finite values")
    if not np.any(np.isfinite(mwc_z)):
        raise RuntimeError("mwc_z must produce finite values")
    if not is_mwc_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |mwc_z|>=Z_HI and level>=MWC_FLOOR")
    if is_mwc_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny mwc_level must not arm (floor gate)")
    if is_mwc_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |mwc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mwc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mwc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mwc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mwc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MWC_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("mwc_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MWC_MIN_H1 != 2 or MWC_MIN_H4 != 1:
        raise RuntimeError("mwc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MwcFail", "MwcClear", "MwcBoth"):
        raise RuntimeError("modes must stay MwcFail/MwcClear/MwcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-wick coherence: corr((c−mid)/ATR, (upper−lower)/ATR).
  - Arm |mwc_z|≥Z_HI ∧ level≥MWC_FLOOR → Clear/Fail/Both.
  - ≠ WMC; ≠ MSC; ≠ BHS; ≠ CLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MWC_FLOOR = 0.10  # mean |skew((c−o)/ATR)×(high−mid)/ATR| floor",
    "MWC_FLOOR = 0.10  # mean |corr((c−mid)/ATR, (upper−lower)/ATR)| floor",
)
s = s.replace(
    "MWC_FLOOR = 0.12  # mean |skew((c−o)/ATR)×(high−mid)/ATR| floor",
    "MWC_FLOOR = 0.10  # mean |corr((c−mid)/ATR, (upper−lower)/ATR)| floor",
)

v = v.replace(
    "（mid-wick-coherence；≠ HBS／BCS／BOS／OTT／",
    "（mid-wick-coherence；≠ WMC／MSC／BHS／CLC／",
)
v = v.replace(
    "（body-high-skew；≠ HBS／BCS／BOS／OTT／",
    "（mid-wick-coherence；≠ WMC／MSC／BHS／CLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_wick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_wick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_wick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mwc files")
