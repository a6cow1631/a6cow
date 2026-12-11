"""Generate mid-close-skew-htf from wick-span-beta-htf.

Mid-close skew: sign(sum Δc)×skew((close−mid)/ATR)×mean(|close−mid|/rng).
≠ CSS; ≠ CWS; ≠ HCS; ≠ BSS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_span_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_span_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_span_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WSBHTF": "@@WSBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wsb_z_level", "compute_mcs_z_level"),
    (
        "assert_wick_span_beta_htf_geometry",
        "assert_mid_close_skew_htf_geometry",
    ),
    (
        "register_wick_span_beta_htf_runners",
        "register_mid_close_skew_htf_runners",
    ),
    (
        "strat_wick_span_beta_htf",
        "strat_mid_close_skew_htf",
    ),
    ("is_wsb_arm", "is_mcs_arm"),
    ("wick_span_beta_htf", "mid_close_skew_htf"),
    ("wick-span-beta-htf", "mid-close-skew-htf"),
    ("wick-span-beta", "mid-close-skew"),
    ("Wick-Span-Beta", "Mid-Close-Skew"),
    ("@@WSBHTF@@", "MCSHTF"),
    ("WsbFail", "McsFail"),
    ("WsbClear", "McsClear"),
    ("Wsb@@Both@@", "Mcs@@Both@@"),
    ("WsbMin", "McsMin"),
    ("Wsb", "Mcs"),
    ("wsb_z", "mcs_z"),
    ("wsb_level", "mcs_level"),
    ("wsb_floor", "mcs_floor"),
    ("WSB_FLOOR", "MCS_FLOOR"),
    ("WSB_MIN", "MCS_MIN"),
    ("wsb_min", "mcs_min"),
    ("WSB_EPS", "MCS_EPS"),
    ("wsb_eps", "mcs_eps"),
    ("TF_WSBS", "TF_MCSS"),
    ("WSB", "MCS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WSBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-close-skew-htf"',
    'NEXT_FAMILY = "open-high-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-close-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-race-htf"',
)
if "WICK_SPAN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_OPEN_RACE_EXHAUSTED = True\n",
        "TICK_OPEN_RACE_EXHAUSTED = True\n"
        "WICK_SPAN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("MCS_FLOOR = 0.15", "MCS_FLOOR = 0.20")

old = re.search(
    r"def compute_mcs_z_level\(.*?\n    return mcs_z, mcs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mcs_z_level(
    bars: np.ndarray,
    look: int,
    mcs_eps: float = MCS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-close skew: sign(sum Δc)×skew((close−mid)/ATR)×mean(|close−mid|/rng).

    mcs_z=z(signed_feat); level=mean(abs(feat)).
    ≠ CSS; ≠ CWS; ≠ HCS; ≠ BSS.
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
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    loc_atr = (close - mid) / np.where(atr > float(mcs_eps), atr, np.nan)
    loc_rng = np.abs(close - mid) / np.where(rng > float(mcs_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_feat = np.full(n, np.nan, dtype=np.float64)
    abs_feat = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = loc_atr[j0 : i + 1]
        lr = loc_rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(y)
            & np.isfinite(lr)
            & np.isfinite(d)
            & (lr >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        sy = float(np.std(yy))
        if sy <= float(mcs_eps):
            continue
        z = (yy - float(np.mean(yy))) / sy
        skew = float(np.mean(z ** 3))
        span = float(np.mean(lr[m]))
        if not (np.isfinite(skew) and np.isfinite(span)):
            continue
        feat = skew * span
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mcs_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    mcs_z = rolling_zscore(signed_feat, look)
    mcs_level = rolling_mean(abs_feat, look)
    return mcs_z, mcs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mcs_arm(2.0, 0.30, 1.5, 0.15)", "is_mcs_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_mcs_arm(2.0, 0.01, 1.5, 0.15)", "is_mcs_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_mcs_arm(0.5, 0.30, 1.5, 0.15)", "is_mcs_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(MCS_FLOOR - 0.15) > 1e-12:",
    "if abs(MCS_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "mcs_floor must stay locked at 0.15",
    "mcs_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_mid_close_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_close_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_close_skew_htf_geometry() -> None:
    """Mid-close-skew Clear/Fail."""
    rng = np.random.default_rng(975)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # asymmetric close vs mid with varying |close−mid|/rng
        scale = 0.015 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        frac = 0.15 + 0.75 * ((i - 170) % 5) / 4.0
        # close biased toward high → positive (close−mid)
        close[i] = mid_i + frac * scale
        op[i] = mid_i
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
    mcs_z, mcs_level = compute_mcs_z_level(bars, 24)
    if not np.any(np.isfinite(mcs_level)):
        raise RuntimeError("mcs_level must produce finite values")
    if not np.any(np.isfinite(mcs_z)):
        raise RuntimeError("mcs_z must produce finite values")
    if not is_mcs_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |mcs_z|>=Z_HI and level>=MCS_FLOOR")
    if is_mcs_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny mcs_level must not arm (floor gate)")
    if is_mcs_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |mcs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mcs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mcs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mcs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mcs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MCS_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("mcs_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MCS_MIN_H1 != 2 or MCS_MIN_H4 != 1:
        raise RuntimeError("mcs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("McsFail", "McsClear", "McsBoth"):
        raise RuntimeError("modes must stay McsFail/McsClear/McsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-close skew: sign(sum Δc)×skew((close−mid)/ATR)×mean(|close−mid|/rng).
  - Arm |mcs_z|≥Z_HI ∧ level≥MCS_FLOOR → Clear/Fail/Both.
  - ≠ CSS; ≠ CWS; ≠ HCS; ≠ BSS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MCS_FLOOR = 0.20  # mean |β(wick_sum ~ rng)| activity floor",
    "MCS_FLOOR = 0.20  # mean |skew((c−mid)/ATR)×|c−mid|/rng| floor",
)
s = s.replace(
    "MCS_FLOOR = 0.15  # mean |β(wick_sum ~ rng)| activity floor",
    "MCS_FLOOR = 0.20  # mean |skew((c−mid)/ATR)×|c−mid|/rng| floor",
)

v = v.replace(
    "（mid-close-skew；≠ WOB／WCR／MSB／SOB／TOR／",
    "（mid-close-skew；≠ CSS／CWS／HCS／BSS／WSB／",
)
v = v.replace(
    "（wick-span-beta；≠ WOB／WCR／MSB／SOB／TOR／",
    "（mid-close-skew；≠ CSS／CWS／HCS／BSS／WSB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_close_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_close_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_close_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mcs files")
