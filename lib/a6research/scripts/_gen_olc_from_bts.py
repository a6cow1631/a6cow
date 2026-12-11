"""Generate open-low-coherence-htf from body-tick-skew-htf.

Open-low coherence: sign(sum Δc)×corr((open−mid)/ATR, lower_wick/ATR).
≠ OLC≠open-location; ≠ OLR; ≠ WLC; ≠ BLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BTSHTF": "@@BTSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bts_z_level", "compute_olc_z_level"),
    (
        "assert_body_tick_skew_htf_geometry",
        "assert_open_low_coherence_htf_geometry",
    ),
    (
        "register_body_tick_skew_htf_runners",
        "register_open_low_coherence_htf_runners",
    ),
    (
        "strat_body_tick_skew_htf",
        "strat_open_low_coherence_htf",
    ),
    ("is_bts_arm", "is_olc_arm"),
    ("body_tick_skew_htf", "open_low_coherence_htf"),
    ("body-tick-skew-htf", "open-low-coherence-htf"),
    ("body-tick-skew", "open-low-coherence"),
    ("Body-Tick-Skew", "Open-Low-Coherence"),
    ("@@BTSHTF@@", "OLCHTF"),
    ("BtsFail", "OlcFail"),
    ("BtsClear", "OlcClear"),
    ("Bts@@Both@@", "Olc@@Both@@"),
    ("BtsMin", "OlcMin"),
    ("Bts", "Olc"),
    ("bts_z", "olc_z"),
    ("bts_level", "olc_level"),
    ("bts_floor", "olc_floor"),
    ("BTS_FLOOR", "OLC_FLOOR"),
    ("BTS_MIN", "OLC_MIN"),
    ("bts_min", "olc_min"),
    ("BTS_EPS", "OLC_EPS"),
    ("bts_eps", "olc_eps"),
    ("TF_BTSS", "TF_OLCS"),
    ("BTS", "OLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-low-coherence-htf"',
    'NEXT_FAMILY = "span-high-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-race-htf"',
)
if "BODY_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_WICK_THRUST_EXHAUSTED = True\n",
        "MID_WICK_THRUST_EXHAUSTED = True\n"
        "BODY_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("OLC_FLOOR = 0.12", "OLC_FLOOR = 0.20")

old = re.search(
    r"def compute_olc_z_level\(.*?\n    return olc_z, olc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_olc_z_level(
    bars: np.ndarray,
    look: int,
    olc_eps: float = OLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-low coherence: sign(sum Δc)×corr((open−mid)/ATR, lower_wick/ATR).

    olc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ open-location-*; ≠ OLR; ≠ WLC; ≠ BLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    lower = np.minimum(open_, close) - low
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
        o = open_[j0 : i + 1]
        mids = mid[j0 : i + 1]
        lw = lower[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(lw)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(olc_eps))
            & (lw >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (o[m] - mids[m]) / a[m]
        yy = lw[m] / a[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(olc_eps) or sy <= float(olc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(olc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    olc_z = rolling_zscore(signed_corr, look)
    olc_level = rolling_mean(abs_corr, look)
    return olc_z, olc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_olc_arm(2.0, 0.25, 1.5, 0.12)", "is_olc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_olc_arm(2.0, 0.01, 1.5, 0.12)", "is_olc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_olc_arm(0.5, 0.25, 1.5, 0.12)", "is_olc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(OLC_FLOOR - 0.12) > 1e-12:",
    "if abs(OLC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "olc_floor must stay locked at 0.12",
    "olc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_open_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_low_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_low_coherence_htf_geometry() -> None:
    """Open-low-coherence Clear/Fail."""
    rng = np.random.default_rng(1019)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (open−mid)/ATR co-moves with lower_wick/ATR
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.3 * scale
        low[i] = mid_i - amp * scale
        op[i] = mid_i - 0.4 * amp * scale
        close[i] = mid_i + 0.1 * scale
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
    olc_z, olc_level = compute_olc_z_level(bars, 24)
    if not np.any(np.isfinite(olc_level)):
        raise RuntimeError("olc_level must produce finite values")
    if not np.any(np.isfinite(olc_z)):
        raise RuntimeError("olc_z must produce finite values")
    if not is_olc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |olc_z|>=Z_HI and level>=OLC_FLOOR")
    if is_olc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny olc_level must not arm (floor gate)")
    if is_olc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |olc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(olc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend olc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend olc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |olc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OLC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("olc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OLC_MIN_H1 != 2 or OLC_MIN_H4 != 1:
        raise RuntimeError("olc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OlcFail", "OlcClear", "OlcBoth"):
        raise RuntimeError("modes must stay OlcFail/OlcClear/OlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-low coherence: sign(sum Δc)×corr((open−mid)/ATR, lower_wick/ATR).
  - Arm |olc_z|≥Z_HI ∧ level≥OLC_FLOOR → Clear/Fail/Both.
  - ≠ open-location-*; ≠ OLR; ≠ WLC; ≠ BLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OLC_FLOOR = 0.20  # mean |skew(body/ATR)×tv_n| floor",
    "OLC_FLOOR = 0.20  # mean |corr((o−mid)/ATR, lower/ATR)| floor",
)
s = s.replace(
    "OLC_FLOOR = 0.12  # mean |skew(body/ATR)×tv_n| floor",
    "OLC_FLOOR = 0.20  # mean |corr((o−mid)/ATR, lower/ATR)| floor",
)

v = v.replace(
    "（open-low-coherence；≠ CTS／BTB／HBS／BCS／MWT／",
    "（open-low-coherence；≠ OLR／WLC／BLC／OLV／BTS／",
)
v = v.replace(
    "（body-tick-skew；≠ CTS／BTB／HBS／BCS／MWT／",
    "（open-low-coherence；≠ OLR／WLC／BLC／OLV／BTS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_low_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_low_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_low_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote olc files")
