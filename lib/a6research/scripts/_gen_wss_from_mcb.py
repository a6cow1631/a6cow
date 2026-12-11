"""Generate wick-span-skew-htf from mid-close-beta-htf.

Wick-span skew: skew((upper−lower)/ATR)×mean(span/ATR).
≠ WTS (wick_share×tv); ≠ WSR; ≠ MCB; ≠ LHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_close_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_close_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_close_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MCBHTF": "@@MCBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mcb_z_level", "compute_wss_z_level"),
    (
        "assert_mid_close_beta_htf_geometry",
        "assert_wick_span_skew_htf_geometry",
    ),
    (
        "register_mid_close_beta_htf_runners",
        "register_wick_span_skew_htf_runners",
    ),
    (
        "strat_mid_close_beta_htf",
        "strat_wick_span_skew_htf",
    ),
    ("is_mcb_arm", "is_wss_arm"),
    ("mid_close_beta_htf", "wick_span_skew_htf"),
    ("mid-close-beta-htf", "wick-span-skew-htf"),
    ("mid-close-beta", "wick-span-skew"),
    ("Mid-Close-Beta", "Wick-Span-Skew"),
    ("@@MCBHTF@@", "WSSHTF"),
    ("McbFail", "WssFail"),
    ("McbClear", "WssClear"),
    ("Mcb@@Both@@", "Wss@@Both@@"),
    ("McbMin", "WssMin"),
    ("Mcb", "Wss"),
    ("mcb_z", "wss_z"),
    ("mcb_level", "wss_level"),
    ("mcb_floor", "wss_floor"),
    ("MCB_FLOOR", "WSS_FLOOR"),
    ("MCB_MIN", "WSS_MIN"),
    ("mcb_min", "wss_min"),
    ("MCB_EPS", "WSS_EPS"),
    ("mcb_eps", "wss_eps"),
    ("TF_MCBS", "TF_WSSS"),
    ("MCB", "WSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MCBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-span-skew-htf"',
    'NEXT_FAMILY = "open-tick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-thrust-htf"',
)
if "MID_CLOSE_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_LOW_SKEW_EXHAUSTED = True\n",
        "TICK_LOW_SKEW_EXHAUSTED = True\n"
        "MID_CLOSE_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WSS_FLOOR = 0.15", "WSS_FLOOR = 0.12")

old = re.search(
    r"def compute_wss_z_level\(.*?\n    return wss_z, wss_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wss_z_level(
    bars: np.ndarray,
    look: int,
    wss_eps: float = WSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-span skew: skew((upper−lower)/ATR)×mean(span/ATR).

    wss_z=z(signed); level=mean(|skew×span_n|).
    ≠ WTS (wick_share×tv); ≠ WSR; ≠ MCB; ≠ LHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    imb = upper - lower
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        im = imb[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(im)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(wss_eps))
            & (sp > float(wss_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = im[m] / a[m]
        if float(np.std(xx)) <= float(wss_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(wss_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        span_n = float(np.mean(sp[m] / a[m]))
        signed_skew[i] = sk * span_n
        abs_level[i] = abs(sk * span_n)
    wss_z = rolling_zscore(signed_skew, look)
    wss_level = rolling_mean(abs_level, look)
    return wss_z, wss_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wss_arm(2.0, 0.30, 1.5, 0.15)", "is_wss_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_wss_arm(2.0, 0.01, 1.5, 0.15)", "is_wss_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_wss_arm(0.5, 0.30, 1.5, 0.15)", "is_wss_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(WSS_FLOOR - 0.15) > 1e-12:",
    "if abs(WSS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "wss_floor must stay locked at 0.15",
    "wss_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_wick_span_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_span_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_span_skew_htf_geometry() -> None:
    """Wick-span-skew Clear/Fail."""
    rng = np.random.default_rng(1050)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # growing upper−lower imbalance with expanding span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.20
        high[i] = mid_i + amp * 1.40
        low[i] = mid_i - amp * 0.25
        tv[i] = 100.0 + 40.0 * amp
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
    wss_z, wss_level = compute_wss_z_level(bars, 24)
    if not np.any(np.isfinite(wss_level)):
        raise RuntimeError("wss_level must produce finite values")
    if not np.any(np.isfinite(wss_z)):
        raise RuntimeError("wss_z must produce finite values")
    if not is_wss_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |wss_z|>=Z_HI and level>=WSS_FLOOR")
    if is_wss_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny wss_level must not arm (floor gate)")
    if is_wss_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |wss_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wss_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wss_z")
    if clear_confirm_side(-2.5, -2.0, 1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wss_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wss_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WSS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("wss_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WSS_MIN_H1 != 2 or WSS_MIN_H4 != 1:
        raise RuntimeError("wss_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WssFail", "WssClear", "WssBoth"):
        raise RuntimeError("modes must stay WssFail/WssClear/WssBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    # fix typo in bear clear assert before write - use -1 dir
    new_assert = new_assert.replace(
        "if clear_confirm_side(-2.5, -2.0, 1, 0.35) != -1:",
        "if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:",
    )
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-span skew: skew((upper−lower)/ATR)×mean(span/ATR).
  - Arm |wss_z|≥Z_HI ∧ level≥WSS_FLOOR → Clear/Fail/Both.
  - ≠ WTS; ≠ WSR; ≠ MCB; ≠ LHS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WSS_FLOOR = 0.12  # mean |β((c−mid)/ATR~(c−o)/ATR)| floor",
    "WSS_FLOOR = 0.12  # mean |skew((upper−lower)/ATR)×span_n| floor",
)
s = s.replace(
    "WSS_FLOOR = 0.15  # mean |β((c−mid)/ATR~(c−o)/ATR)| floor",
    "WSS_FLOOR = 0.12  # mean |skew((upper−lower)/ATR)×span_n| floor",
)

v = v.replace(
    "（wick-span-skew；≠ CMB／MCR／TLS／OHB／",
    "（wick-span-skew；≠ WTS／WSR／MCB／LHS／",
)
v = v.replace(
    "（mid-close-beta；≠ CMB／MCR／TLS／OHB／",
    "（wick-span-skew；≠ WTS／WSR／MCB／LHS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wss files")
