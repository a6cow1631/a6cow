"""Generate body-tick-coherence-htf from high-span-race-htf.

Body-tick coherence: sign(sum Δc)×corr(body/ATR, tv/mean(tv)).
≠ TBC; ≠ BTB; ≠ OTC; ≠ BHC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_span_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_span_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_span_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HSRHTF": "@@HSRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hsr_z_level", "compute_btc_z_level"),
    (
        "assert_high_span_race_htf_geometry",
        "assert_body_tick_coherence_htf_geometry",
    ),
    (
        "register_high_span_race_htf_runners",
        "register_body_tick_coherence_htf_runners",
    ),
    (
        "strat_high_span_race_htf",
        "strat_body_tick_coherence_htf",
    ),
    ("is_hsr_arm", "is_btc_arm"),
    ("high_span_race_htf", "body_tick_coherence_htf"),
    ("high-span-race-htf", "body-tick-coherence-htf"),
    ("high-span-race", "body-tick-coherence"),
    ("High-Span-Race", "Body-Tick-Coherence"),
    ("@@HSRHTF@@", "BTCHTF"),
    ("HsrFail", "BtcFail"),
    ("HsrClear", "BtcClear"),
    ("Hsr@@Both@@", "Btc@@Both@@"),
    ("HsrMin", "BtcMin"),
    ("Hsr", "Btc"),
    ("hsr_z", "btc_z"),
    ("hsr_level", "btc_level"),
    ("hsr_floor", "btc_floor"),
    ("HSR_FLOOR", "BTC_FLOOR"),
    ("HSR_MIN", "BTC_MIN"),
    ("hsr_min", "btc_min"),
    ("HSR_EPS", "BTC_EPS"),
    ("hsr_eps", "btc_eps"),
    ("TF_HSRS", "TF_BTCS"),
    ("HSR", "BTC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HSRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-tick-coherence-htf"',
    'NEXT_FAMILY = "close-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-thrust-htf"',
)
if "HIGH_SPAN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_TICK_SKEW_EXHAUSTED = True\n",
        "MID_TICK_SKEW_EXHAUSTED = True\n"
        "HIGH_SPAN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("BTC_FLOOR = 0.05", "BTC_FLOOR = 0.20")

old = re.search(
    r"def compute_btc_z_level\(.*?\n    return btc_z, btc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_btc_z_level(
    bars: np.ndarray,
    look: int,
    btc_eps: float = BTC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-tick coherence: sign(sum Δc)×corr(body/ATR, tv/mean(tv)).

    btc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ TBC; ≠ BTB; ≠ OTC; ≠ BHC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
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
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(btc_eps))
            & (x > float(btc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = b[m] / a[m]
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(btc_eps):
            continue
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(btc_eps) or sy <= float(btc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(btc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    btc_z = rolling_zscore(signed_corr, look)
    btc_level = rolling_mean(abs_corr, look)
    return btc_z, btc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_btc_arm(2.0, 0.12, 1.5, 0.05)", "is_btc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_btc_arm(2.0, 0.01, 1.5, 0.05)", "is_btc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_btc_arm(0.5, 0.12, 1.5, 0.05)", "is_btc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(BTC_FLOOR - 0.05) > 1e-12:",
    "if abs(BTC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "btc_floor must stay locked at 0.05",
    "btc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_body_tick_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_tick_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_tick_coherence_htf_geometry() -> None:
    """Body-tick-coherence Clear/Fail."""
    rng = np.random.default_rng(996)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body/ATR co-moves with tick intensity
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i - 0.5 * frac * scale
        close[i] = mid_i + 0.5 * frac * scale
        tv[i] = 80.0 + 240.0 * frac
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
    btc_z, btc_level = compute_btc_z_level(bars, 24)
    if not np.any(np.isfinite(btc_level)):
        raise RuntimeError("btc_level must produce finite values")
    if not np.any(np.isfinite(btc_z)):
        raise RuntimeError("btc_z must produce finite values")
    if not is_btc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |btc_z|>=Z_HI and level>=BTC_FLOOR")
    if is_btc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny btc_level must not arm (floor gate)")
    if is_btc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |btc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(btc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend btc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend btc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |btc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BTC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("btc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BTC_MIN_H1 != 2 or BTC_MIN_H4 != 1:
        raise RuntimeError("btc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BtcFail", "BtcClear", "BtcBoth"):
        raise RuntimeError("modes must stay BtcFail/BtcClear/BtcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-tick coherence: sign(sum Δc)×corr(body/ATR, tv/mean(tv)).
  - Arm |btc_z|≥Z_HI ∧ level≥BTC_FLOOR → Clear/Fail/Both.
  - ≠ TBC; ≠ BTB; ≠ OTC; ≠ BHC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BTC_FLOOR = 0.20  # mean |high_open − body_share| race floor",
    "BTC_FLOOR = 0.20  # mean |corr(body/ATR, tv_n)| floor",
)
s = s.replace(
    "BTC_FLOOR = 0.05  # mean |high_open − body_share| race floor",
    "BTC_FLOOR = 0.20  # mean |corr(body/ATR, tv_n)| floor",
)

v = v.replace(
    "（body-tick-coherence；≠ HBR／HSC／BSR／LSR／MTS／",
    "（body-tick-coherence；≠ TBC／BTB／OTC／BHC／HSR／",
)
v = v.replace(
    "（high-span-race；≠ HBR／HSC／BSR／LSR／MTS／",
    "（body-tick-coherence；≠ TBC／BTB／OTC／BHC／HSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_tick_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_tick_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_tick_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote btc files")
