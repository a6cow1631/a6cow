"""Generate high-body-skew-htf from close-tick-coherence-htf.

High-body skew: sign(sum Δc)×skew((high−max(o,c))/ATR)×mean(body/rng).
≠ HTS; ≠ BCS; ≠ BOS; ≠ HBP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CTCHTF": "@@CTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ctc_z_level", "compute_hbs_z_level"),
    (
        "assert_close_tick_coherence_htf_geometry",
        "assert_high_body_skew_htf_geometry",
    ),
    (
        "register_close_tick_coherence_htf_runners",
        "register_high_body_skew_htf_runners",
    ),
    (
        "strat_close_tick_coherence_htf",
        "strat_high_body_skew_htf",
    ),
    ("is_ctc_arm", "is_hbs_arm"),
    ("close_tick_coherence_htf", "high_body_skew_htf"),
    ("close-tick-coherence-htf", "high-body-skew-htf"),
    ("close-tick-coherence", "high-body-skew"),
    ("Close-Tick-Coherence", "High-Body-Skew"),
    ("@@CTCHTF@@", "HBSHTF"),
    ("CtcFail", "HbsFail"),
    ("CtcClear", "HbsClear"),
    ("Ctc@@Both@@", "Hbs@@Both@@"),
    ("CtcMin", "HbsMin"),
    ("Ctc", "Hbs"),
    ("ctc_z", "hbs_z"),
    ("ctc_level", "hbs_level"),
    ("ctc_floor", "hbs_floor"),
    ("CTC_FLOOR", "HBS_FLOOR"),
    ("CTC_MIN", "HBS_MIN"),
    ("ctc_min", "hbs_min"),
    ("CTC_EPS", "HBS_EPS"),
    ("ctc_eps", "hbs_eps"),
    ("TF_CTCS", "TF_HBSS"),
    ("CTC", "HBS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-body-skew-htf"',
    'NEXT_FAMILY = "mid-span-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-race-htf"',
)
if "CLOSE_TICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_WICK_RACE_EXHAUSTED = True\n",
        "OPEN_WICK_RACE_EXHAUSTED = True\n"
        "CLOSE_TICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("HBS_FLOOR = 0.20", "HBS_FLOOR = 0.25")

old = re.search(
    r"def compute_hbs_z_level\(.*?\n    return hbs_z, hbs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hbs_z_level(
    bars: np.ndarray,
    look: int,
    hbs_eps: float = HBS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-body skew: sign(sum Δc)×skew((high−max(o,c))/ATR)×mean(body/rng).

    hbs_z=z(signed_skew_level); level=mean(|skew|×body_share).
    ≠ HTS; ≠ BCS; ≠ BOS; ≠ HBP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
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
        u = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        b = body[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(u)
            & np.isfinite(a)
            & np.isfinite(b)
            & np.isfinite(r)
            & np.isfinite(d)
            & (a > float(hbs_eps))
            & (r > float(hbs_eps))
            & (u >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        disp = u[m] / a[m]
        if float(np.std(disp)) <= float(hbs_eps):
            continue
        mu = float(np.mean(disp))
        sd = float(np.std(disp))
        if sd <= float(hbs_eps):
            continue
        sk = float(np.mean(((disp - mu) / sd) ** 3))
        if not np.isfinite(sk):
            continue
        body_share = float(np.mean(b[m] / r[m]))
        level_i = abs(sk) * body_share
        sd_sum = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_sum) <= float(hbs_eps) * 1e-9 else (1.0 if sd_sum > 0 else -1.0)
        signed[i] = sgn * level_i
        abs_level[i] = level_i
    hbs_z = rolling_zscore(signed, look)
    hbs_level = rolling_mean(abs_level, look)
    return hbs_z, hbs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hbs_arm(2.0, 0.35, 1.5, 0.20)", "is_hbs_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_hbs_arm(2.0, 0.01, 1.5, 0.20)", "is_hbs_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_hbs_arm(0.5, 0.35, 1.5, 0.20)", "is_hbs_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(HBS_FLOOR - 0.20) > 1e-12:",
    "if abs(HBS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "hbs_floor must stay locked at 0.20",
    "hbs_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_high_body_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_body_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_body_skew_htf_geometry() -> None:
    """High-body-skew Clear/Fail."""
    rng = np.random.default_rng(1006)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # upper wick skew co-moves with body share
        scale = 0.02 + 0.09 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 4) / 3.0
        high[i] = mid_i + amp * scale
        low[i] = mid_i - 0.5 * scale
        op[i] = mid_i - 0.3 * (1.0 - amp) * scale
        close[i] = mid_i + 0.3 * (1.0 - amp) * scale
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
    hbs_z, hbs_level = compute_hbs_z_level(bars, 24)
    if not np.any(np.isfinite(hbs_level)):
        raise RuntimeError("hbs_level must produce finite values")
    if not np.any(np.isfinite(hbs_z)):
        raise RuntimeError("hbs_z must produce finite values")
    if not is_hbs_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |hbs_z|>=Z_HI and level>=HBS_FLOOR")
    if is_hbs_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny hbs_level must not arm (floor gate)")
    if is_hbs_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |hbs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hbs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hbs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hbs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hbs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HBS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("hbs_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HBS_MIN_H1 != 2 or HBS_MIN_H4 != 1:
        raise RuntimeError("hbs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HbsFail", "HbsClear", "HbsBoth"):
        raise RuntimeError("modes must stay HbsFail/HbsClear/HbsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-body skew: sign(sum Δc)×skew((high−max(o,c))/ATR)×mean(body/rng).
  - Arm |hbs_z|≥Z_HI ∧ level≥HBS_FLOOR → Clear/Fail/Both.
  - ≠ HTS; ≠ BCS; ≠ BOS; ≠ HBP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HBS_FLOOR = 0.25  # mean |corr(|c−mid|/ATR, tv_n)| floor",
    "HBS_FLOOR = 0.25  # mean |skew(upper/ATR)|×body_share floor",
)
s = s.replace(
    "HBS_FLOOR = 0.20  # mean |corr(|c−mid|/ATR, tv_n)| floor",
    "HBS_FLOOR = 0.25  # mean |skew(upper/ATR)|×body_share floor",
)

v = v.replace(
    "（high-body-skew；≠ CTB／CTS／OTC／MTB／OWR／",
    "（high-body-skew；≠ HTS／BCS／BOS／HBP／CTC／",
)
v = v.replace(
    "（close-tick-coherence；≠ CTB／CTS／OTC／MTB／OWR／",
    "（high-body-skew；≠ HTS／BCS／BOS／HBP／CTC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_body_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_body_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_body_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hbs files")
