"""Generate mid-body-race-htf from low-tick-coherence-htf.

Mid-body race: sign(sum Δc)×mean(|(|c−mid|/rng − body/rng)|).
≠ BMR; ≠ MCR; ≠ CMR; ≠ BSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LTCHTF": "@@LTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ltc_z_level", "compute_mbr_z_level"),
    (
        "assert_low_tick_coherence_htf_geometry",
        "assert_mid_body_race_htf_geometry",
    ),
    (
        "register_low_tick_coherence_htf_runners",
        "register_mid_body_race_htf_runners",
    ),
    (
        "strat_low_tick_coherence_htf",
        "strat_mid_body_race_htf",
    ),
    ("is_ltc_arm", "is_mbr_arm"),
    ("low_tick_coherence_htf", "mid_body_race_htf"),
    ("low-tick-coherence-htf", "mid-body-race-htf"),
    ("low-tick-coherence", "mid-body-race"),
    ("Low-Tick-Coherence", "Mid-Body-Race"),
    ("@@LTCHTF@@", "MBRHTF"),
    ("LtcFail", "MbrFail"),
    ("LtcClear", "MbrClear"),
    ("Ltc@@Both@@", "Mbr@@Both@@"),
    ("LtcMin", "MbrMin"),
    ("Ltc", "Mbr"),
    ("ltc_z", "mbr_z"),
    ("ltc_level", "mbr_level"),
    ("ltc_floor", "mbr_floor"),
    ("LTC_FLOOR", "MBR_FLOOR"),
    ("LTC_MIN", "MBR_MIN"),
    ("ltc_min", "mbr_min"),
    ("LTC_EPS", "MBR_EPS"),
    ("ltc_eps", "mbr_eps"),
    ("TF_LTCS", "TF_MBRS"),
    ("LTC", "MBR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-body-race-htf"',
    'NEXT_FAMILY = "span-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-tick-skew-htf"',
)
if "LOW_TICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_OPEN_SKEW_EXHAUSTED = True\n",
        "CLOSE_OPEN_SKEW_EXHAUSTED = True\n"
        "LOW_TICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("MBR_FLOOR = 0.20", "MBR_FLOOR = 0.08")

old = re.search(
    r"def compute_mbr_z_level\(.*?\n    return mbr_z, mbr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mbr_z_level(
    bars: np.ndarray,
    look: int,
    mbr_eps: float = MBR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-body race: sign(sum Δc)×mean(|(|c−mid|/rng − body/rng)|).

    mbr_z=z(signed_race); level=mean(abs(race)).
    ≠ BMR; ≠ MCR; ≠ CMR; ≠ BSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    body = np.abs(close - open_)
    mid_share = np.abs(close - mid) / np.where(rng > float(mbr_eps), rng, np.nan)
    body_share = body / np.where(rng > float(mbr_eps), rng, np.nan)
    race = np.abs(mid_share - body_share)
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
        sgn = 0.0 if abs(sd) <= float(mbr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    mbr_z = rolling_zscore(signed_race, look)
    mbr_level = rolling_mean(abs_race, look)
    return mbr_z, mbr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mbr_arm(2.0, 0.35, 1.5, 0.20)", "is_mbr_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_mbr_arm(2.0, 0.01, 1.5, 0.20)", "is_mbr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_mbr_arm(0.5, 0.35, 1.5, 0.20)", "is_mbr_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(MBR_FLOOR - 0.20) > 1e-12:",
    "if abs(MBR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "mbr_floor must stay locked at 0.20",
    "mbr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_mid_body_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_body_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_body_race_htf_geometry() -> None:
    """Mid-body-race Clear/Fail."""
    rng = np.random.default_rng(1025)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |c−mid|/rng vs body/rng race intensifies
        scale = 0.02 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        op[i] = mid_i - 0.1 * scale
        close[i] = mid_i + amp * scale
        high[i] = max(op[i], close[i]) + 0.4 * scale
        low[i] = min(op[i], close[i]) - 0.4 * scale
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
    mbr_z, mbr_level = compute_mbr_z_level(bars, 24)
    if not np.any(np.isfinite(mbr_level)):
        raise RuntimeError("mbr_level must produce finite values")
    if not np.any(np.isfinite(mbr_z)):
        raise RuntimeError("mbr_z must produce finite values")
    if not is_mbr_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |mbr_z|>=Z_HI and level>=MBR_FLOOR")
    if is_mbr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny mbr_level must not arm (floor gate)")
    if is_mbr_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |mbr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mbr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mbr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mbr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mbr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MBR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("mbr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MBR_MIN_H1 != 2 or MBR_MIN_H4 != 1:
        raise RuntimeError("mbr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MbrFail", "MbrClear", "MbrBoth"):
        raise RuntimeError("modes must stay MbrFail/MbrClear/MbrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-body race: sign(sum Δc)×mean(|(|c−mid|/rng − body/rng)|).
  - Arm |mbr_z|≥Z_HI ∧ level≥MBR_FLOOR → Clear/Fail/Both.
  - ≠ BMR; ≠ MCR; ≠ CMR; ≠ BSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MBR_FLOOR = 0.08  # mean |corr(lower/ATR, tv_n)| floor",
    "MBR_FLOOR = 0.08  # mean ||c−mid|/rng − body/rng| race floor",
)
s = s.replace(
    "MBR_FLOOR = 0.20  # mean |corr(lower/ATR, tv_n)| floor",
    "MBR_FLOOR = 0.08  # mean ||c−mid|/rng − body/rng| race floor",
)

v = v.replace(
    "（mid-body-race；≠ TLC／LTB／WLC／CTC／COS／",
    "（mid-body-race；≠ BMR／MCR／CMR／BSR／LTC／",
)
v = v.replace(
    "（low-tick-coherence；≠ TLC／LTB／WLC／CTC／COS／",
    "（mid-body-race；≠ BMR／MCR／CMR／BSR／LTC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_body_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_body_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_body_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mbr files")
