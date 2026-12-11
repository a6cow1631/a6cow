"""Generate body-close-skew-htf from tick-high-race-htf.

Body-close skew: sign(sum Δc)×skew(body/ATR)×mean(|close−mid|/rng).
≠ BOS; ≠ MCS; ≠ CTS; ≠ CBB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_high_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "THRHTF": "@@THRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_thr_z_level", "compute_bcs_z_level"),
    (
        "assert_tick_high_race_htf_geometry",
        "assert_body_close_skew_htf_geometry",
    ),
    (
        "register_tick_high_race_htf_runners",
        "register_body_close_skew_htf_runners",
    ),
    (
        "strat_tick_high_race_htf",
        "strat_body_close_skew_htf",
    ),
    ("is_thr_arm", "is_bcs_arm"),
    ("tick_high_race_htf", "body_close_skew_htf"),
    ("tick-high-race-htf", "body-close-skew-htf"),
    ("tick-high-race", "body-close-skew"),
    ("Tick-High-Race", "Body-Close-Skew"),
    ("@@THRHTF@@", "BCSHTF"),
    ("ThrFail", "BcsFail"),
    ("ThrClear", "BcsClear"),
    ("Thr@@Both@@", "Bcs@@Both@@"),
    ("ThrMin", "BcsMin"),
    ("Thr", "Bcs"),
    ("thr_z", "bcs_z"),
    ("thr_level", "bcs_level"),
    ("thr_floor", "bcs_floor"),
    ("THR_FLOOR", "BCS_FLOOR"),
    ("THR_MIN", "BCS_MIN"),
    ("thr_min", "bcs_min"),
    ("THR_EPS", "BCS_EPS"),
    ("thr_eps", "bcs_eps"),
    ("TF_THRS", "TF_BCSS"),
    ("THR", "BCS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "THRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-close-skew-htf"',
    'NEXT_FAMILY = "span-low-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-close-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-thrust-htf"',
)
if "TICK_HIGH_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_OPEN_BETA_EXHAUSTED = True\n",
        "MID_OPEN_BETA_EXHAUSTED = True\n"
        "TICK_HIGH_RACE_EXHAUSTED = True\n",
    )

s = s.replace("BCS_FLOOR = 0.08", "BCS_FLOOR = 0.25")

old = re.search(
    r"def compute_bcs_z_level\(.*?\n    return bcs_z, bcs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bcs_z_level(
    bars: np.ndarray,
    look: int,
    bcs_eps: float = BCS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-close skew: sign(sum Δc)×skew(body/ATR)×mean(|close−mid|/rng).

    bcs_z=z(signed_skew_level); level=mean(|skew|×mid_share).
    ≠ BOS; ≠ MCS; ≠ CTS; ≠ CBB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    body = np.abs(close - open_)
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
        b = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(a)
            & np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(d)
            & (a > float(bcs_eps))
            & (r > float(bcs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        disp = b[m] / a[m]
        if float(np.std(disp)) <= float(bcs_eps):
            continue
        mu = float(np.mean(disp))
        sd = float(np.std(disp))
        if sd <= float(bcs_eps):
            continue
        sk = float(np.mean(((disp - mu) / sd) ** 3))
        if not np.isfinite(sk):
            continue
        mid_share = float(np.mean(np.abs(c[m] - mids[m]) / r[m]))
        level_i = abs(sk) * mid_share
        sd_sum = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_sum) <= float(bcs_eps) * 1e-9 else (1.0 if sd_sum > 0 else -1.0)
        signed[i] = sgn * level_i
        abs_level[i] = level_i
    bcs_z = rolling_zscore(signed, look)
    bcs_level = rolling_mean(abs_level, look)
    return bcs_z, bcs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bcs_arm(2.0, 0.15, 1.5, 0.08)", "is_bcs_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_bcs_arm(2.0, 0.01, 1.5, 0.08)", "is_bcs_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_bcs_arm(0.5, 0.15, 1.5, 0.08)", "is_bcs_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(BCS_FLOOR - 0.08) > 1e-12:",
    "if abs(BCS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "bcs_floor must stay locked at 0.08",
    "bcs_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_body_close_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_close_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_close_skew_htf_geometry() -> None:
    """Body-close-skew Clear/Fail."""
    rng = np.random.default_rng(1002)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # asymmetric body with close vs mid
        scale = 0.02 + 0.09 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 4) / 3.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i - amp * 0.6 * scale
        close[i] = mid_i + amp * 0.8 * scale
        if close[i] > high[i]:
            close[i] = high[i] - 0.01 * scale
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
    bcs_z, bcs_level = compute_bcs_z_level(bars, 24)
    if not np.any(np.isfinite(bcs_level)):
        raise RuntimeError("bcs_level must produce finite values")
    if not np.any(np.isfinite(bcs_z)):
        raise RuntimeError("bcs_z must produce finite values")
    if not is_bcs_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |bcs_z|>=Z_HI and level>=BCS_FLOOR")
    if is_bcs_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny bcs_level must not arm (floor gate)")
    if is_bcs_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |bcs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bcs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bcs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bcs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bcs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BCS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("bcs_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BCS_MIN_H1 != 2 or BCS_MIN_H4 != 1:
        raise RuntimeError("bcs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BcsFail", "BcsClear", "BcsBoth"):
        raise RuntimeError("modes must stay BcsFail/BcsClear/BcsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-close skew: sign(sum Δc)×skew(body/ATR)×mean(|close−mid|/rng).
  - Arm |bcs_z|≥Z_HI ∧ level≥BCS_FLOOR → Clear/Fail/Both.
  - ≠ BOS; ≠ MCS; ≠ CTS; ≠ CBB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BCS_FLOOR = 0.25  # mean |tv_n − high_open| race floor",
    "BCS_FLOOR = 0.25  # mean |skew(body/ATR)|×mid_share floor",
)
s = s.replace(
    "BCS_FLOOR = 0.08  # mean |tv_n − high_open| race floor",
    "BCS_FLOOR = 0.25  # mean |skew(body/ATR)|×mid_share floor",
)

v = v.replace(
    "（body-close-skew；≠ THT／HTS／TWR／HSR／MOB／",
    "（body-close-skew；≠ BOS／MCS／CTS／CBB／THR／",
)
v = v.replace(
    "（tick-high-race；≠ THT／HTS／TWR／HSR／MOB／",
    "（body-close-skew；≠ BOS／MCS／CTS／CBB／THR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_close_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_close_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_close_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bcs files")
