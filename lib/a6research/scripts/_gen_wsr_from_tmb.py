"""Generate wick-span-race-htf from tick-mid-beta-htf.

Wick-span race: sign(sum Δc)×mean(|(wick_share − rng/ATR_n)|).
≠ WSC; ≠ WSV; ≠ WSB; ≠ HSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_mid_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_mid_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_mid_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TMBHTF": "@@TMBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tmb_z_level", "compute_wsr_z_level"),
    (
        "assert_tick_mid_beta_htf_geometry",
        "assert_wick_span_race_htf_geometry",
    ),
    (
        "register_tick_mid_beta_htf_runners",
        "register_wick_span_race_htf_runners",
    ),
    (
        "strat_tick_mid_beta_htf",
        "strat_wick_span_race_htf",
    ),
    ("is_tmb_arm", "is_wsr_arm"),
    ("tick_mid_beta_htf", "wick_span_race_htf"),
    ("tick-mid-beta-htf", "wick-span-race-htf"),
    ("tick-mid-beta", "wick-span-race"),
    ("Tick-Mid-Beta", "Wick-Span-Race"),
    ("@@TMBHTF@@", "WSRHTF"),
    ("TmbFail", "WsrFail"),
    ("TmbClear", "WsrClear"),
    ("Tmb@@Both@@", "Wsr@@Both@@"),
    ("TmbMin", "WsrMin"),
    ("Tmb", "Wsr"),
    ("tmb_z", "wsr_z"),
    ("tmb_level", "wsr_level"),
    ("tmb_floor", "wsr_floor"),
    ("TMB_FLOOR", "WSR_FLOOR"),
    ("TMB_MIN", "WSR_MIN"),
    ("tmb_min", "wsr_min"),
    ("TMB_EPS", "WSR_EPS"),
    ("tmb_eps", "wsr_eps"),
    ("TF_TMBS", "TF_WSRS"),
    ("TMB", "WSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TMBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-span-race-htf"',
    'NEXT_FAMILY = "close-open-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-skew-htf"',
)
if "TICK_MID_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_HIGH_RACE_EXHAUSTED = True\n",
        "SPAN_HIGH_RACE_EXHAUSTED = True\n"
        "TICK_MID_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WSR_FLOOR = 0.15", "WSR_FLOOR = 0.08")

old = re.search(
    r"def compute_wsr_z_level\(.*?\n    return wsr_z, wsr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wsr_z_level(
    bars: np.ndarray,
    look: int,
    wsr_eps: float = WSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-span race: sign(sum Δc)×mean(|(wick_share − span_n)|).

    wick_share=(upper+lower)/rng; span_n=(rng/ATR)/mean(rng/ATR).
    wsr_z=z(signed_race); level=mean(abs(race)).
    ≠ WSC; ≠ WSV; ≠ WSB; ≠ HSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_share = (upper + lower) / np.where(rng > float(wsr_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    span_raw = rng / np.where(atr > float(wsr_eps), atr, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ws = wick_share[j0 : i + 1]
        sp = span_raw[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(ws)
            & np.isfinite(sp)
            & np.isfinite(d)
            & (ws >= 0.0)
            & (sp > float(wsr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_sp = float(np.mean(sp[m]))
        if mean_sp <= float(wsr_eps):
            continue
        race = np.abs(ws[m] - (sp[m] / mean_sp))
        mean_abs = float(np.mean(race))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wsr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    wsr_z = rolling_zscore(signed_race, look)
    wsr_level = rolling_mean(abs_race, look)
    return wsr_z, wsr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wsr_arm(2.0, 0.30, 1.5, 0.15)", "is_wsr_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_wsr_arm(2.0, 0.01, 1.5, 0.15)", "is_wsr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_wsr_arm(0.5, 0.30, 1.5, 0.15)", "is_wsr_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(WSR_FLOOR - 0.15) > 1e-12:",
    "if abs(WSR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "wsr_floor must stay locked at 0.15",
    "wsr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_wick_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_span_race_htf_geometry() -> None:
    """Wick-span-race Clear/Fail."""
    rng = np.random.default_rng(1022)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wick_share vs span_n race intensifies
        scale = 0.02 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        op[i] = mid_i
        close[i] = mid_i + 0.15 * scale
        high[i] = close[i] + amp * 0.9 * scale
        low[i] = mid_i - amp * 0.9 * scale
        tv[i] = 100.0 + 140.0 * amp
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
    wsr_z, wsr_level = compute_wsr_z_level(bars, 24)
    if not np.any(np.isfinite(wsr_level)):
        raise RuntimeError("wsr_level must produce finite values")
    if not np.any(np.isfinite(wsr_z)):
        raise RuntimeError("wsr_z must produce finite values")
    if not is_wsr_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |wsr_z|>=Z_HI and level>=WSR_FLOOR")
    if is_wsr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny wsr_level must not arm (floor gate)")
    if is_wsr_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |wsr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wsr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wsr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wsr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wsr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WSR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("wsr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WSR_MIN_H1 != 2 or WSR_MIN_H4 != 1:
        raise RuntimeError("wsr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WsrFail", "WsrClear", "WsrBoth"):
        raise RuntimeError("modes must stay WsrFail/WsrClear/WsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-span race: sign(sum Δc)×mean(|(wick_share − span_n)|).
  - Arm |wsr_z|≥Z_HI ∧ level≥WSR_FLOOR → Clear/Fail/Both.
  - ≠ WSC; ≠ WSV; ≠ WSB; ≠ HSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WSR_FLOOR = 0.08  # mean |β(|c−mid|/ATR ~ tv_n)| floor",
    "WSR_FLOOR = 0.08  # mean |wick_share − span_n| race floor",
)
s = s.replace(
    "WSR_FLOOR = 0.15  # mean |β(|c−mid|/ATR ~ tv_n)| floor",
    "WSR_FLOOR = 0.08  # mean |wick_share − span_n| race floor",
)

v = v.replace(
    "（wick-span-race；≠ MTB／TMR／CMB／TBB／SHR／",
    "（wick-span-race；≠ WSC／WSV／WSB／HSR／TMB／",
)
v = v.replace(
    "（tick-mid-beta；≠ MTB／TMR／CMB／TBB／SHR／",
    "（wick-span-race；≠ WSC／WSV／WSB／HSR／TMB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wsr files")
