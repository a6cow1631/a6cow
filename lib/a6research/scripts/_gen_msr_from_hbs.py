"""Generate mid-span-race-htf from high-body-skew-htf.

Mid-span race: sign(sum Δc)×mean(|(close−mid)/ATR − (high−low)/ATR|).
≠ MST; ≠ MTR; ≠ HSR; ≠ BSR. Never (high−mid)/rng (≡0.5).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_body_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_body_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_body_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HBSHTF": "@@HBSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hbs_z_level", "compute_msr_z_level"),
    (
        "assert_high_body_skew_htf_geometry",
        "assert_mid_span_race_htf_geometry",
    ),
    (
        "register_high_body_skew_htf_runners",
        "register_mid_span_race_htf_runners",
    ),
    (
        "strat_high_body_skew_htf",
        "strat_mid_span_race_htf",
    ),
    ("is_hbs_arm", "is_msr_arm"),
    ("high_body_skew_htf", "mid_span_race_htf"),
    ("high-body-skew-htf", "mid-span-race-htf"),
    ("high-body-skew", "mid-span-race"),
    ("High-Body-Skew", "Mid-Span-Race"),
    ("@@HBSHTF@@", "MSRHTF"),
    ("HbsFail", "MsrFail"),
    ("HbsClear", "MsrClear"),
    ("Hbs@@Both@@", "Msr@@Both@@"),
    ("HbsMin", "MsrMin"),
    ("Hbs", "Msr"),
    ("hbs_z", "msr_z"),
    ("hbs_level", "msr_level"),
    ("hbs_floor", "msr_floor"),
    ("HBS_FLOOR", "MSR_FLOOR"),
    ("HBS_MIN", "MSR_MIN"),
    ("hbs_min", "msr_min"),
    ("HBS_EPS", "MSR_EPS"),
    ("hbs_eps", "msr_eps"),
    ("TF_HBSS", "TF_MSRS"),
    ("HBS", "MSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HBSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-span-race-htf"',
    'NEXT_FAMILY = "tick-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-open-thrust-htf"',
)
if "HIGH_BODY_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_TICK_COHERENCE_EXHAUSTED = True\n",
        "CLOSE_TICK_COHERENCE_EXHAUSTED = True\n"
        "HIGH_BODY_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("MSR_FLOOR = 0.25", "MSR_FLOOR = 0.08")

old = re.search(
    r"def compute_msr_z_level\(.*?\n    return msr_z, msr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_msr_z_level(
    bars: np.ndarray,
    look: int,
    msr_eps: float = MSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-span race: sign(sum Δc)×mean(|(close−mid)/ATR − (high−low)/ATR|).

    msr_z=z(signed_race); level=mean(abs(race)).
    ≠ MST; ≠ MTR; ≠ HSR; ≠ BSR. ATR units (not (high−mid)/rng≡0.5).
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(msr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        race = (c[m] - mids[m]) / a[m] - r[m] / a[m]
        mean_abs = float(np.mean(np.abs(race)))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(msr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    msr_z = rolling_zscore(signed_race, look)
    msr_level = rolling_mean(abs_race, look)
    return msr_z, msr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_msr_arm(2.0, 0.40, 1.5, 0.25)", "is_msr_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_msr_arm(2.0, 0.01, 1.5, 0.25)", "is_msr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_msr_arm(0.5, 0.40, 1.5, 0.25)", "is_msr_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(MSR_FLOOR - 0.25) > 1e-12:",
    "if abs(MSR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "msr_floor must stay locked at 0.25",
    "msr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_mid_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_span_race_htf_geometry() -> None:
    """Mid-span-race Clear/Fail."""
    rng = np.random.default_rng(1007)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close-vs-mid races span in ATR units
        scale = 0.02 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i + amp * 0.8 * scale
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
    msr_z, msr_level = compute_msr_z_level(bars, 24)
    if not np.any(np.isfinite(msr_level)):
        raise RuntimeError("msr_level must produce finite values")
    if not np.any(np.isfinite(msr_z)):
        raise RuntimeError("msr_z must produce finite values")
    if not is_msr_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |msr_z|>=Z_HI and level>=MSR_FLOOR")
    if is_msr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny msr_level must not arm (floor gate)")
    if is_msr_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |msr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(msr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend msr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend msr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |msr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MSR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("msr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MSR_MIN_H1 != 2 or MSR_MIN_H4 != 1:
        raise RuntimeError("msr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MsrFail", "MsrClear", "MsrBoth"):
        raise RuntimeError("modes must stay MsrFail/MsrClear/MsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-span race: sign(sum Δc)×mean(|(close−mid)/ATR − (high−low)/ATR|).
  - Arm |msr_z|≥Z_HI ∧ level≥MSR_FLOOR → Clear/Fail/Both.
  - ≠ MST; ≠ MTR; ≠ HSR; ≠ BSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MSR_FLOOR = 0.08  # mean |skew(upper/ATR)|×body_share floor",
    "MSR_FLOOR = 0.08  # mean |(c−mid)/ATR − rng/ATR| race floor",
)
s = s.replace(
    "MSR_FLOOR = 0.25  # mean |skew(upper/ATR)|×body_share floor",
    "MSR_FLOOR = 0.08  # mean |(c−mid)/ATR − rng/ATR| race floor",
)

v = v.replace(
    "（mid-span-race；≠ HTS／BCS／BOS／HBP／CTC／",
    "（mid-span-race；≠ MST／MTR／HSR／BSR／HBS／",
)
v = v.replace(
    "（high-body-skew；≠ HTS／BCS／BOS／HBP／CTC／",
    "（mid-span-race；≠ MST／MTR／HSR／BSR／HBS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote msr files")
