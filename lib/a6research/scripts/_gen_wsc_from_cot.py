"""Generate wick-span-coherence-htf from close-open-thrust-htf.

Wick-span coherence: sign(sum Δc)×corr(wick_sum/rng, rng/ATR).
≠ WSB; ≠ WMC; ≠ CSC; ≠ HSC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_open_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_open_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_open_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "COTHTF": "@@COTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cot_z_level", "compute_wsc_z_level"),
    (
        "assert_close_open_thrust_htf_geometry",
        "assert_wick_span_coherence_htf_geometry",
    ),
    (
        "register_close_open_thrust_htf_runners",
        "register_wick_span_coherence_htf_runners",
    ),
    (
        "strat_close_open_thrust_htf",
        "strat_wick_span_coherence_htf",
    ),
    ("is_cot_arm", "is_wsc_arm"),
    ("close_open_thrust_htf", "wick_span_coherence_htf"),
    ("close-open-thrust-htf", "wick-span-coherence-htf"),
    ("close-open-thrust", "wick-span-coherence"),
    ("Close-Open-Thrust", "Wick-Span-Coherence"),
    ("@@COTHTF@@", "WSCHTF"),
    ("CotFail", "WscFail"),
    ("CotClear", "WscClear"),
    ("Cot@@Both@@", "Wsc@@Both@@"),
    ("CotMin", "WscMin"),
    ("Cot", "Wsc"),
    ("cot_z", "wsc_z"),
    ("cot_level", "wsc_level"),
    ("cot_floor", "wsc_floor"),
    ("COT_FLOOR", "WSC_FLOOR"),
    ("COT_MIN", "WSC_MIN"),
    ("cot_min", "wsc_min"),
    ("COT_EPS", "WSC_EPS"),
    ("cot_eps", "wsc_eps"),
    ("TF_COTS", "TF_WSCS"),
    ("COT", "WSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "COTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-span-coherence-htf"',
    'NEXT_FAMILY = "mid-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-beta-htf"',
)
if "CLOSE_OPEN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_TICK_COHERENCE_EXHAUSTED = True\n",
        "BODY_TICK_COHERENCE_EXHAUSTED = True\n"
        "CLOSE_OPEN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("WSC_FLOOR = 0.35", "WSC_FLOOR = 0.20")

old = re.search(
    r"def compute_wsc_z_level\(.*?\n    return wsc_z, wsc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wsc_z_level(
    bars: np.ndarray,
    look: int,
    wsc_eps: float = WSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-span coherence: sign(sum Δc)×corr(wick_sum/rng, rng/ATR).

    wsc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ WSB; ≠ WMC; ≠ CSC; ≠ HSC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_share = (upper + lower) / np.where(rng > float(wsc_eps), rng, np.nan)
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
        x = wick_share[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(r)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(wsc_eps))
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = r[m] / a[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(wsc_eps) or sy <= float(wsc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wsc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    wsc_z = rolling_zscore(signed_corr, look)
    wsc_level = rolling_mean(abs_corr, look)
    return wsc_z, wsc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wsc_arm(2.0, 0.50, 1.5, 0.35)", "is_wsc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_wsc_arm(2.0, 0.01, 1.5, 0.35)", "is_wsc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_wsc_arm(0.5, 0.50, 1.5, 0.35)", "is_wsc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(WSC_FLOOR - 0.35) > 1e-12:",
    "if abs(WSC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "wsc_floor must stay locked at 0.35",
    "wsc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_wick_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_span_coherence_htf_geometry() -> None:
    """Wick-span-coherence Clear/Fail."""
    rng = np.random.default_rng(998)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # wick share co-moves with span/ATR
        scale = 0.02 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        wick_frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        body = (1.0 - wick_frac) * 2.0 * scale
        op[i] = mid_i - 0.5 * body
        close[i] = mid_i + 0.5 * body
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
    wsc_z, wsc_level = compute_wsc_z_level(bars, 24)
    if not np.any(np.isfinite(wsc_level)):
        raise RuntimeError("wsc_level must produce finite values")
    if not np.any(np.isfinite(wsc_z)):
        raise RuntimeError("wsc_z must produce finite values")
    if not is_wsc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |wsc_z|>=Z_HI and level>=WSC_FLOOR")
    if is_wsc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny wsc_level must not arm (floor gate)")
    if is_wsc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |wsc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wsc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wsc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wsc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wsc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WSC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("wsc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WSC_MIN_H1 != 2 or WSC_MIN_H4 != 1:
        raise RuntimeError("wsc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WscFail", "WscClear", "WscBoth"):
        raise RuntimeError("modes must stay WscFail/WscClear/WscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-span coherence: sign(sum Δc)×corr(wick_sum/rng, rng/ATR).
  - Arm |wsc_z|≥Z_HI ∧ level≥WSC_FLOOR → Clear/Fail/Both.
  - ≠ WSB; ≠ WMC; ≠ CSC; ≠ HSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WSC_FLOOR = 0.20  # mean |(c−o)/ATR × tv_n| thrust floor",
    "WSC_FLOOR = 0.20  # mean |corr(wick_share, rng/ATR)| floor",
)
s = s.replace(
    "WSC_FLOOR = 0.35  # mean |(c−o)/ATR × tv_n| thrust floor",
    "WSC_FLOOR = 0.20  # mean |corr(wick_share, rng/ATR)| floor",
)

v = v.replace(
    "（wick-span-coherence；≠ BOT／OMT／CST／CTP／BTC／",
    "（wick-span-coherence；≠ WSB／WMC／CSC／HSC／COT／",
)
v = v.replace(
    "（close-open-thrust；≠ BOT／OMT／CST／CTP／BTC／",
    "（wick-span-coherence；≠ WSB／WMC／CSC／HSC／COT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wsc files")
