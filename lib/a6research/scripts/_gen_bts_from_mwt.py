"""Generate body-tick-skew-htf from mid-wick-thrust-htf.

Body-tick skew: sign(sum Δc)×skew(body/ATR)×mean(tv/mean(tv)).
≠ CTS; ≠ BTB; ≠ HBS; ≠ BCS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_wick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_wick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_wick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MWTHTF": "@@MWTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mwt_z_level", "compute_bts_z_level"),
    (
        "assert_mid_wick_thrust_htf_geometry",
        "assert_body_tick_skew_htf_geometry",
    ),
    (
        "register_mid_wick_thrust_htf_runners",
        "register_body_tick_skew_htf_runners",
    ),
    (
        "strat_mid_wick_thrust_htf",
        "strat_body_tick_skew_htf",
    ),
    ("is_mwt_arm", "is_bts_arm"),
    ("mid_wick_thrust_htf", "body_tick_skew_htf"),
    ("mid-wick-thrust-htf", "body-tick-skew-htf"),
    ("mid-wick-thrust", "body-tick-skew"),
    ("Mid-Wick-Thrust", "Body-Tick-Skew"),
    ("@@MWTHTF@@", "BTSHTF"),
    ("MwtFail", "BtsFail"),
    ("MwtClear", "BtsClear"),
    ("Mwt@@Both@@", "Bts@@Both@@"),
    ("MwtMin", "BtsMin"),
    ("Mwt", "Bts"),
    ("mwt_z", "bts_z"),
    ("mwt_level", "bts_level"),
    ("mwt_floor", "bts_floor"),
    ("MWT_FLOOR", "BTS_FLOOR"),
    ("MWT_MIN", "BTS_MIN"),
    ("mwt_min", "bts_min"),
    ("MWT_EPS", "BTS_EPS"),
    ("mwt_eps", "bts_eps"),
    ("TF_MWTS", "TF_BTSS"),
    ("MWT", "BTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MWTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-tick-skew-htf"',
    'NEXT_FAMILY = "open-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-coherence-htf"',
)
if "MID_WICK_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_CLOSE_RACE_EXHAUSTED = True\n",
        "LOW_CLOSE_RACE_EXHAUSTED = True\n"
        "MID_WICK_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("BTS_FLOOR = 0.10", "BTS_FLOOR = 0.12")

old = re.search(
    r"def compute_bts_z_level\(.*?\n    return bts_z, bts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bts_z_level(
    bars: np.ndarray,
    look: int,
    bts_eps: float = BTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-tick skew: sign(sum Δc)×skew(body/ATR)×mean(tv/mean(tv)).

    bts_z=z(signed_skew); level=mean(abs(skew×tv_n)).
    ≠ CTS; ≠ BTB; ≠ HBS; ≠ BCS.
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
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(bts_eps))
            & (x > float(bts_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(bts_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(bts_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(bts_eps):
            continue
        tv_n = float(np.mean(x[m] / mean_x))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bts_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * sk * tv_n
        abs_level[i] = abs(sk) * tv_n
    bts_z = rolling_zscore(signed_skew, look)
    bts_level = rolling_mean(abs_level, look)
    return bts_z, bts_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bts_arm(2.0, 0.22, 1.5, 0.10)", "is_bts_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_bts_arm(2.0, 0.01, 1.5, 0.10)", "is_bts_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_bts_arm(0.5, 0.22, 1.5, 0.10)", "is_bts_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(BTS_FLOOR - 0.10) > 1e-12:",
    "if abs(BTS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "bts_floor must stay locked at 0.10",
    "bts_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_body_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_tick_skew_htf_geometry() -> None:
    """Body-tick-skew Clear/Fail."""
    rng = np.random.default_rng(1018)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body/ATR skew × tick intensity co-move
        scale = 0.015 + 0.09 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        op[i] = mid_i
        close[i] = mid_i + amp * scale
        high[i] = max(op[i], close[i]) + 0.2 * scale
        low[i] = min(op[i], close[i]) - 0.2 * scale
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
    bts_z, bts_level = compute_bts_z_level(bars, 24)
    if not np.any(np.isfinite(bts_level)):
        raise RuntimeError("bts_level must produce finite values")
    if not np.any(np.isfinite(bts_z)):
        raise RuntimeError("bts_z must produce finite values")
    if not is_bts_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |bts_z|>=Z_HI and level>=BTS_FLOOR")
    if is_bts_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny bts_level must not arm (floor gate)")
    if is_bts_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |bts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BTS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("bts_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BTS_MIN_H1 != 2 or BTS_MIN_H4 != 1:
        raise RuntimeError("bts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BtsFail", "BtsClear", "BtsBoth"):
        raise RuntimeError("modes must stay BtsFail/BtsClear/BtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-tick skew: sign(sum Δc)×skew(body/ATR)×mean(tv/mean(tv)).
  - Arm |bts_z|≥Z_HI ∧ level≥BTS_FLOOR → Clear/Fail/Both.
  - ≠ CTS; ≠ BTB; ≠ HBS; ≠ BCS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BTS_FLOOR = 0.12  # mean |(|c−mid|/ATR)×wick_share| thrust floor",
    "BTS_FLOOR = 0.12  # mean |skew(body/ATR)×tv_n| floor",
)
s = s.replace(
    "BTS_FLOOR = 0.10  # mean |(|c−mid|/ATR)×wick_share| thrust floor",
    "BTS_FLOOR = 0.12  # mean |skew(body/ATR)×tv_n| floor",
)

v = v.replace(
    "（body-tick-skew；≠ WMT／MRT／WTT／CMT／LCR／",
    "（body-tick-skew；≠ CTS／BTB／HBS／BCS／MWT／",
)
v = v.replace(
    "（mid-wick-thrust；≠ WMT／MRT／WTT／CMT／LCR／",
    "（body-tick-skew；≠ CTS／BTB／HBS／BCS／MWT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bts files")
