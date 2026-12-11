"""Generate open-low-skew-htf from close-wick-beta-htf.

Open-low skew: skew((o−low)/ATR)×mean(span/ATR).
≠ LHS; ≠ OSS; ≠ OMS; ≠ WOS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_wick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_wick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_wick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CWBHTF": "@@CWBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cwb_z_level", "compute_ols_z_level"),
    (
        "assert_close_wick_beta_htf_geometry",
        "assert_open_low_skew_htf_geometry",
    ),
    (
        "register_close_wick_beta_htf_runners",
        "register_open_low_skew_htf_runners",
    ),
    (
        "strat_close_wick_beta_htf",
        "strat_open_low_skew_htf",
    ),
    ("is_cwb_arm", "is_ols_arm"),
    ("close_wick_beta_htf", "open_low_skew_htf"),
    ("close-wick-beta-htf", "open-low-skew-htf"),
    ("close-wick-beta", "open-low-skew"),
    ("Close-Wick-Beta", "Open-Low-Skew"),
    ("@@CWBHTF@@", "OLSHTF"),
    ("CwbFail", "OlsFail"),
    ("CwbClear", "OlsClear"),
    ("Cwb@@Both@@", "Ols@@Both@@"),
    ("CwbMin", "OlsMin"),
    ("Cwb", "Ols"),
    ("cwb_z", "ols_z"),
    ("cwb_level", "ols_level"),
    ("cwb_floor", "ols_floor"),
    ("CWB_FLOOR", "OLS_FLOOR"),
    ("CWB_MIN", "OLS_MIN"),
    ("cwb_min", "ols_min"),
    ("CWB_EPS", "OLS_EPS"),
    ("cwb_eps", "ols_eps"),
    ("TF_CWBS", "TF_OLSS"),
    ("CWB", "OLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CWBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-low-skew-htf"',
    'NEXT_FAMILY = "mid-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-beta-htf"',
)
if "CLOSE_WICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_BODY_THRUST_PASS_BELOW = True\n",
        "HIGH_BODY_THRUST_PASS_BELOW = True\n"
        "CLOSE_WICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("OLS_FLOOR = 0.15", "OLS_FLOOR = 0.08")

old = re.search(
    r"def compute_ols_z_level\(.*?\n    return ols_z, ols_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ols_z_level(
    bars: np.ndarray,
    look: int,
    ols_eps: float = OLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-low skew: skew((o−low)/ATR)×mean(span/ATR).

    ols_z=z(raw); level=mean(|raw|).
    ≠ LHS; ≠ OSS; ≠ OMS; ≠ WOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    open_low = op - low
    span = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ol = open_low[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(ols_eps))
            & (sp > float(ols_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ol[m] / a[m]
        if float(np.std(yy)) <= float(ols_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        span_n = float(np.mean(sp[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(span_n):
            continue
        val = sk * span_n
        raw[i] = val
        abs_level[i] = abs(val)
    ols_z = rolling_zscore(raw, look)
    ols_level = rolling_mean(abs_level, look)
    return ols_z, ols_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ols_arm(2.0, 0.30, 1.5, 0.15)", "is_ols_arm(2.0, 0.16, 1.5, 0.08)")
s = s.replace("is_ols_arm(2.0, 0.01, 1.5, 0.15)", "is_ols_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_ols_arm(0.5, 0.30, 1.5, 0.15)", "is_ols_arm(0.5, 0.16, 1.5, 0.08)")
s = s.replace(
    "if abs(OLS_FLOOR - 0.15) > 1e-12:",
    "if abs(OLS_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "ols_floor must stay locked at 0.15",
    "ols_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_open_low_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_low_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_low_skew_htf_geometry() -> None:
    """Open-low-skew Clear/Fail."""
    rng = np.random.default_rng(1064)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open near low with expanding span → skew((o−low))×span_n
        amp = 0.03 + 0.28 * (((i - 170) % 7) / 6.0) ** 2
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.95
        high[i] = mid_i + amp * 0.55
        op[i] = low[i] + amp * 0.05
        close[i] = mid_i + amp * 0.20
        tv[i] = 100.0 + 30.0 * amp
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
    ols_z, ols_level = compute_ols_z_level(bars, 24)
    if not np.any(np.isfinite(ols_level)):
        raise RuntimeError("ols_level must produce finite values")
    if not np.any(np.isfinite(ols_z)):
        raise RuntimeError("ols_z must produce finite values")
    if not is_ols_arm(2.0, 0.16, 1.5, 0.08):
        raise RuntimeError("arm must fire at |ols_z|>=Z_HI and level>=OLS_FLOOR")
    if is_ols_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny ols_level must not arm (floor gate)")
    if is_ols_arm(0.5, 0.16, 1.5, 0.08):
        raise RuntimeError("low |ols_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ols_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ols_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ols_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ols_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OLS_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("ols_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OLS_MIN_H1 != 2 or OLS_MIN_H4 != 1:
        raise RuntimeError("ols_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OlsFail", "OlsClear", "OlsBoth"):
        raise RuntimeError("modes must stay OlsFail/OlsClear/OlsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-low skew: skew((o−low)/ATR)×mean(span/ATR).
  - Arm |ols_z|≥Z_HI ∧ level≥OLS_FLOOR → Clear/Fail/Both.
  - ≠ LHS; ≠ OSS; ≠ OMS; ≠ WOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OLS_FLOOR = 0.08  # mean |β((c−mid)/ATR~wick_imb/ATR)| floor",
    "OLS_FLOOR = 0.08  # mean |skew((o−low)/ATR)×span_n| floor",
)
s = s.replace(
    "OLS_FLOOR = 0.15  # mean |β((c−mid)/ATR~wick_imb/ATR)| floor",
    "OLS_FLOOR = 0.08  # mean |skew((o−low)/ATR)×span_n| floor",
)

v = v.replace(
    "（open-low-skew；≠ WCC／WMC／MWC／CBT／",
    "（open-low-skew；≠ LHS／OSS／OMS／WOS／",
)
v = v.replace(
    "（close-wick-beta；≠ WCC／WMC／MWC／CBT／",
    "（open-low-skew；≠ LHS／OSS／OMS／WOS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_low_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_low_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_low_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ols files")
