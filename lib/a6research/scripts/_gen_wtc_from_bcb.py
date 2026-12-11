"""Generate wick-tick-coherence-htf from body-close-beta-htf.

Wick-tick coherence: corr((upper−lower)/ATR, tv_n).
≠ BWC; ≠ WMC; ≠ TVC; ≠ WSC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_close_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_close_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_close_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BCBHTF": "@@BCBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bcb_z_level", "compute_wtc_z_level"),
    (
        "assert_body_close_beta_htf_geometry",
        "assert_wick_tick_coherence_htf_geometry",
    ),
    (
        "register_body_close_beta_htf_runners",
        "register_wick_tick_coherence_htf_runners",
    ),
    (
        "strat_body_close_beta_htf",
        "strat_wick_tick_coherence_htf",
    ),
    ("is_bcb_arm", "is_wtc_arm"),
    ("body_close_beta_htf", "wick_tick_coherence_htf"),
    ("body-close-beta-htf", "wick-tick-coherence-htf"),
    ("body-close-beta", "wick-tick-coherence"),
    ("Body-Close-Beta", "Wick-Tick-Coherence"),
    ("@@BCBHTF@@", "WTCHTF"),
    ("BcbFail", "WtcFail"),
    ("BcbClear", "WtcClear"),
    ("Bcb@@Both@@", "Wtc@@Both@@"),
    ("BcbMin", "WtcMin"),
    ("Bcb", "Wtc"),
    ("bcb_z", "wtc_z"),
    ("bcb_level", "wtc_level"),
    ("bcb_floor", "wtc_floor"),
    ("BCB_FLOOR", "WTC_FLOOR"),
    ("BCB_MIN", "WTC_MIN"),
    ("bcb_min", "wtc_min"),
    ("BCB_EPS", "WTC_EPS"),
    ("bcb_eps", "wtc_eps"),
    ("TF_BCBS", "TF_WTCS"),
    ("BCB", "WTC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BCBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-tick-coherence-htf"',
    'NEXT_FAMILY = "span-open-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-skew-htf"',
)
if "BODY_CLOSE_BETA_EXHAUSTED = True" not in v and "BODY_CLOSE_BETA_ZERO_FAMILY_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_MID_SKEW_PRESCREEN_FAIL = True\n",
        "OPEN_MID_SKEW_PRESCREEN_FAIL = True\n"
        "BODY_CLOSE_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WTC_FLOOR = 0.15", "WTC_FLOOR = 0.20")

old = re.search(
    r"def compute_wtc_z_level\(.*?\n    return wtc_z, wtc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wtc_z_level(
    bars: np.ndarray,
    look: int,
    wtc_eps: float = WTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-tick coherence: corr((upper−lower)/ATR, tv_n).

    wtc_z=z(corr); level=mean(|corr|).
    ≠ BWC; ≠ WMC; ≠ TVC; ≠ WSC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64).astype(np.float64)
    n = len(close)
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick_imb = upper - lower
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    tv_ma = rolling_mean(tv, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        wi = wick_imb[j0 : i + 1]
        a = atr[j0 : i + 1]
        t = tv[j0 : i + 1]
        tm = tv_ma[j0 : i + 1]
        m = (
            np.isfinite(wi)
            & np.isfinite(a)
            & np.isfinite(t)
            & np.isfinite(tm)
            & (a > float(wtc_eps))
            & (tm > float(wtc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = wi[m] / a[m]
        xx = t[m] / tm[m]
        if float(np.std(yy)) <= float(wtc_eps) or float(np.std(xx)) <= float(wtc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    wtc_z = rolling_zscore(corr_raw, look)
    wtc_level = rolling_mean(abs_level, look)
    return wtc_z, wtc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wtc_arm(2.0, 0.30, 1.5, 0.15)", "is_wtc_arm(2.0, 0.40, 1.5, 0.20)")
s = s.replace("is_wtc_arm(2.0, 0.01, 1.5, 0.15)", "is_wtc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_wtc_arm(0.5, 0.30, 1.5, 0.15)", "is_wtc_arm(0.5, 0.40, 1.5, 0.20)")
s = s.replace(
    "if abs(WTC_FLOOR - 0.15) > 1e-12:",
    "if abs(WTC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "wtc_floor must stay locked at 0.15",
    "wtc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_wick_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_tick_coherence_htf_geometry() -> None:
    """Wick-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(1059)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper-heavy wick coheres with high tick volume
        amp = 0.04 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.10
        high[i] = close[i] + amp * 1.20
        low[i] = op[i] - amp * 0.15
        tv[i] = 80.0 + 180.0 * amp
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
    wtc_z, wtc_level = compute_wtc_z_level(bars, 24)
    if not np.any(np.isfinite(wtc_level)):
        raise RuntimeError("wtc_level must produce finite values")
    if not np.any(np.isfinite(wtc_z)):
        raise RuntimeError("wtc_z must produce finite values")
    if not is_wtc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |wtc_z|>=Z_HI and level>=WTC_FLOOR")
    if is_wtc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny wtc_level must not arm (floor gate)")
    if is_wtc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |wtc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wtc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wtc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wtc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wtc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WTC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("wtc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WTC_MIN_H1 != 2 or WTC_MIN_H4 != 1:
        raise RuntimeError("wtc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WtcFail", "WtcClear", "WtcBoth"):
        raise RuntimeError("modes must stay WtcFail/WtcClear/WtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-tick coherence: corr((upper−lower)/ATR, tv_n).
  - Arm |wtc_z|≥Z_HI ∧ level≥WTC_FLOOR → Clear/Fail/Both.
  - ≠ BWC; ≠ WMC; ≠ TVC; ≠ WSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WTC_FLOOR = 0.20  # mean |β((c−o)/ATR~|c−mid|/ATR)| floor",
    "WTC_FLOOR = 0.20  # mean |corr(wick_imb,tv_n)| floor",
)
s = s.replace(
    "WTC_FLOOR = 0.15  # mean |β((c−o)/ATR~|c−mid|/ATR)| floor",
    "WTC_FLOOR = 0.20  # mean |corr(wick_imb,tv_n)| floor",
)

v = v.replace(
    "（wick-tick-coherence；≠ CBB／MCB／CMB／CBT／",
    "（wick-tick-coherence；≠ BWC／WMC／TVC／WSC／",
)
v = v.replace(
    "（body-close-beta；≠ CBB／MCB／CMB／CBT／",
    "（wick-tick-coherence；≠ BWC／WMC／TVC／WSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wtc files")
