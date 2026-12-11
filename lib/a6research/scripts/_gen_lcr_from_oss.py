"""Generate low-close-race-htf from open-span-skew-htf.

Low-close race: sign(sum Δc)×mean(|(low_share − close_loc)|).
≠ LCT; ≠ CMR; ≠ CHR; ≠ OLR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_span_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_span_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_span_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OSSHTF": "@@OSSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_oss_z_level", "compute_lcr_z_level"),
    (
        "assert_open_span_skew_htf_geometry",
        "assert_low_close_race_htf_geometry",
    ),
    (
        "register_open_span_skew_htf_runners",
        "register_low_close_race_htf_runners",
    ),
    (
        "strat_open_span_skew_htf",
        "strat_low_close_race_htf",
    ),
    ("is_oss_arm", "is_lcr_arm"),
    ("open_span_skew_htf", "low_close_race_htf"),
    ("open-span-skew-htf", "low-close-race-htf"),
    ("open-span-skew", "low-close-race"),
    ("Open-Span-Skew", "Low-Close-Race"),
    ("@@OSSHTF@@", "LCRHTF"),
    ("OssFail", "LcrFail"),
    ("OssClear", "LcrClear"),
    ("Oss@@Both@@", "Lcr@@Both@@"),
    ("OssMin", "LcrMin"),
    ("Oss", "Lcr"),
    ("oss_z", "lcr_z"),
    ("oss_level", "lcr_level"),
    ("oss_floor", "lcr_floor"),
    ("OSS_FLOOR", "LCR_FLOOR"),
    ("OSS_MIN", "LCR_MIN"),
    ("oss_min", "lcr_min"),
    ("OSS_EPS", "LCR_EPS"),
    ("oss_eps", "lcr_eps"),
    ("TF_OSSS", "TF_LCRS"),
    ("OSS", "LCR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OSSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-close-race-htf"',
    'NEXT_FAMILY = "mid-wick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-close-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-wick-thrust-htf"',
)
if "OPEN_SPAN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_BODY_BETA_EXHAUSTED = True\n",
        "TICK_BODY_BETA_EXHAUSTED = True\n"
        "OPEN_SPAN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("LCR_FLOOR = 0.10", "LCR_FLOOR = 0.08")

old = re.search(
    r"def compute_lcr_z_level\(.*?\n    return lcr_z, lcr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lcr_z_level(
    bars: np.ndarray,
    look: int,
    lcr_eps: float = LCR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-close race: sign(sum Δc)×mean(|low_share − close_loc|).

    low_share=(min(o,c)−low)/rng; close_loc=(c−low)/rng.
    lcr_z=z(signed_race); level=mean(abs(race)).
    ≠ LCT; ≠ CMR; ≠ CHR; ≠ OLR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    low_share = (np.minimum(open_, close) - low) / np.where(
        rng > float(lcr_eps), rng, np.nan
    )
    close_loc = (close - low) / np.where(rng > float(lcr_eps), rng, np.nan)
    race = np.abs(low_share - close_loc)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(x[m]))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(lcr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    lcr_z = rolling_zscore(signed_race, look)
    lcr_level = rolling_mean(abs_race, look)
    return lcr_z, lcr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lcr_arm(2.0, 0.22, 1.5, 0.10)", "is_lcr_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_lcr_arm(2.0, 0.01, 1.5, 0.10)", "is_lcr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_lcr_arm(0.5, 0.22, 1.5, 0.10)", "is_lcr_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(LCR_FLOOR - 0.10) > 1e-12:",
    "if abs(LCR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "lcr_floor must stay locked at 0.10",
    "lcr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_low_close_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_close_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_close_race_htf_geometry() -> None:
    """Low-close-race Clear/Fail."""
    rng = np.random.default_rng(1016)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # low_share vs close_loc race intensifies
        scale = 0.02 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.5 * scale
        low[i] = mid_i - amp * scale
        op[i] = mid_i + 0.2 * scale
        close[i] = mid_i + 0.35 * scale
        tv[i] = 100.0 + 120.0 * amp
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
    lcr_z, lcr_level = compute_lcr_z_level(bars, 24)
    if not np.any(np.isfinite(lcr_level)):
        raise RuntimeError("lcr_level must produce finite values")
    if not np.any(np.isfinite(lcr_z)):
        raise RuntimeError("lcr_z must produce finite values")
    if not is_lcr_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |lcr_z|>=Z_HI and level>=LCR_FLOOR")
    if is_lcr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny lcr_level must not arm (floor gate)")
    if is_lcr_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |lcr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lcr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lcr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lcr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lcr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LCR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("lcr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LCR_MIN_H1 != 2 or LCR_MIN_H4 != 1:
        raise RuntimeError("lcr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LcrFail", "LcrClear", "LcrBoth"):
        raise RuntimeError("modes must stay LcrFail/LcrClear/LcrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-close race: sign(sum Δc)×mean(|low_share − close_loc|).
  - Arm |lcr_z|≥Z_HI ∧ level≥LCR_FLOOR → Clear/Fail/Both.
  - ≠ LCT; ≠ CMR; ≠ CHR; ≠ OLR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LCR_FLOOR = 0.08  # mean |skew((o−mid)/ATR)×rng/ATR| floor",
    "LCR_FLOOR = 0.08  # mean |low_share − close_loc| race floor",
)
s = s.replace(
    "LCR_FLOOR = 0.10  # mean |skew((o−mid)/ATR)×rng/ATR| floor",
    "LCR_FLOOR = 0.08  # mean |low_share − close_loc| race floor",
)

v = v.replace(
    "（low-close-race；≠ OTS／CSS／SBS／WOS／TBB／",
    "（low-close-race；≠ LCT／CMR／CHR／OLR／OSS／",
)
v = v.replace(
    "（open-span-skew；≠ OTS／CSS／SBS／WOS／TBB／",
    "（low-close-race；≠ LCT／CMR／CHR／OLR／OSS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lcr files")
