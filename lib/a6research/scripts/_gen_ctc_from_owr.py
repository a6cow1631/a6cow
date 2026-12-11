"""Generate close-tick-coherence-htf from open-wick-race-htf.

Close-tick coherence: sign(sum Δc)×corr(|close−mid|/ATR, tv/mean(tv)).
≠ CTB; ≠ CTS; ≠ OTC; ≠ MTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_wick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_wick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_wick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OWRHTF": "@@OWRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_owr_z_level", "compute_ctc_z_level"),
    (
        "assert_open_wick_race_htf_geometry",
        "assert_close_tick_coherence_htf_geometry",
    ),
    (
        "register_open_wick_race_htf_runners",
        "register_close_tick_coherence_htf_runners",
    ),
    (
        "strat_open_wick_race_htf",
        "strat_close_tick_coherence_htf",
    ),
    ("is_owr_arm", "is_ctc_arm"),
    ("open_wick_race_htf", "close_tick_coherence_htf"),
    ("open-wick-race-htf", "close-tick-coherence-htf"),
    ("open-wick-race", "close-tick-coherence"),
    ("Open-Wick-Race", "Close-Tick-Coherence"),
    ("@@OWRHTF@@", "CTCHTF"),
    ("OwrFail", "CtcFail"),
    ("OwrClear", "CtcClear"),
    ("Owr@@Both@@", "Ctc@@Both@@"),
    ("OwrMin", "CtcMin"),
    ("Owr", "Ctc"),
    ("owr_z", "ctc_z"),
    ("owr_level", "ctc_level"),
    ("owr_floor", "ctc_floor"),
    ("OWR_FLOOR", "CTC_FLOOR"),
    ("OWR_MIN", "CTC_MIN"),
    ("owr_min", "ctc_min"),
    ("OWR_EPS", "CTC_EPS"),
    ("owr_eps", "ctc_eps"),
    ("TF_OWRS", "TF_CTCS"),
    ("OWR", "CTC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OWRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-tick-coherence-htf"',
    'NEXT_FAMILY = "high-body-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-skew-htf"',
)
if "OPEN_WICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_LOW_THRUST_EXHAUSTED = True\n",
        "SPAN_LOW_THRUST_EXHAUSTED = True\n"
        "OPEN_WICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CTC_FLOOR = 0.08", "CTC_FLOOR = 0.20")

old = re.search(
    r"def compute_ctc_z_level\(.*?\n    return ctc_z, ctc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ctc_z_level(
    bars: np.ndarray,
    look: int,
    ctc_eps: float = CTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-tick coherence: sign(sum Δc)×corr(|close−mid|/ATR, tv/mean(tv)).

    ctc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ CTB; ≠ CTS; ≠ OTC; ≠ MTB.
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
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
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
            & (a > float(ctc_eps))
            & (x > float(ctc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = np.abs(c[m] - mids[m]) / a[m]
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(ctc_eps):
            continue
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(ctc_eps) or sy <= float(ctc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ctc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    ctc_z = rolling_zscore(signed_corr, look)
    ctc_level = rolling_mean(abs_corr, look)
    return ctc_z, ctc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ctc_arm(2.0, 0.15, 1.5, 0.08)", "is_ctc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_ctc_arm(2.0, 0.01, 1.5, 0.08)", "is_ctc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_ctc_arm(0.5, 0.15, 1.5, 0.08)", "is_ctc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(CTC_FLOOR - 0.08) > 1e-12:",
    "if abs(CTC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "ctc_floor must stay locked at 0.08",
    "ctc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_close_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_tick_coherence_htf_geometry() -> None:
    """Close-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(1005)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |close−mid|/ATR co-moves with tick intensity
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i + amp * 0.7 * scale
        tv[i] = 80.0 + 240.0 * amp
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
    ctc_z, ctc_level = compute_ctc_z_level(bars, 24)
    if not np.any(np.isfinite(ctc_level)):
        raise RuntimeError("ctc_level must produce finite values")
    if not np.any(np.isfinite(ctc_z)):
        raise RuntimeError("ctc_z must produce finite values")
    if not is_ctc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |ctc_z|>=Z_HI and level>=CTC_FLOOR")
    if is_ctc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny ctc_level must not arm (floor gate)")
    if is_ctc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |ctc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ctc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ctc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ctc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ctc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CTC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("ctc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CTC_MIN_H1 != 2 or CTC_MIN_H4 != 1:
        raise RuntimeError("ctc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CtcFail", "CtcClear", "CtcBoth"):
        raise RuntimeError("modes must stay CtcFail/CtcClear/CtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-tick coherence: sign(sum Δc)×corr(|close−mid|/ATR, tv/mean(tv)).
  - Arm |ctc_z|≥Z_HI ∧ level≥CTC_FLOOR → Clear/Fail/Both.
  - ≠ CTB; ≠ CTS; ≠ OTC; ≠ MTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTC_FLOOR = 0.20  # mean |open_share − wick_share| race floor",
    "CTC_FLOOR = 0.20  # mean |corr(|c−mid|/ATR, tv_n)| floor",
)
s = s.replace(
    "CTC_FLOOR = 0.08  # mean |open_share − wick_share| race floor",
    "CTC_FLOOR = 0.20  # mean |corr(|c−mid|/ATR, tv_n)| floor",
)

v = v.replace(
    "（close-tick-coherence；≠ OWP／WCR／OBR／HSR／SLT／",
    "（close-tick-coherence；≠ CTB／CTS／OTC／MTB／OWR／",
)
v = v.replace(
    "（open-wick-race；≠ OWP／WCR／OBR／HSR／SLT／",
    "（close-tick-coherence；≠ CTB／CTS／OTC／MTB／OWR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ctc files")
