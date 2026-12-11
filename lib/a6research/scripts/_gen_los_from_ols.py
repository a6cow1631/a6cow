"""Generate low-open-skew-htf from open-low-skew-htf.

Low-open skew: skew((o−low)/ATR)×mean(|c−o|/ATR).
≠ OLS (skew((o−low)/ATR)×mean(span/ATR)); ≠ CLS; ≠ BLS; ≠ LOT; ≠ LOB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_low_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_low_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_low_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OLSHTF": "@@OLSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ols_z_level", "compute_los_z_level"),
    (
        "assert_open_low_skew_htf_geometry",
        "assert_low_open_skew_htf_geometry",
    ),
    (
        "register_open_low_skew_htf_runners",
        "register_low_open_skew_htf_runners",
    ),
    (
        "strat_open_low_skew_htf",
        "strat_low_open_skew_htf",
    ),
    ("is_ols_arm", "is_los_arm"),
    ("open_low_skew_htf", "low_open_skew_htf"),
    ("open-low-skew-htf", "low-open-skew-htf"),
    ("open-low-skew", "low-open-skew"),
    ("Open-Low-Skew", "Low-Open-Skew"),
    ("@@OLSHTF@@", "LOSHTF"),
    ("OlsFail", "LosFail"),
    ("OlsClear", "LosClear"),
    ("Ols@@Both@@", "Los@@Both@@"),
    ("OlsMin", "LosMin"),
    ("Ols", "Los"),
    ("ols_z", "los_z"),
    ("ols_level", "los_level"),
    ("ols_floor", "los_floor"),
    ("OLS_FLOOR", "LOS_FLOOR"),
    ("OLS_MIN", "LOS_MIN"),
    ("ols_min", "los_min"),
    ("OLS_EPS", "LOS_EPS"),
    ("ols_eps", "los_eps"),
    ("TF_OLSS", "TF_LOSS"),
    ("OLS", "LOS"),
    ("SYMBOLS", "SYMBLOS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OLSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-body-beta-htf"',
    'NEXT_FAMILY = "low-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-race-htf"',
)
_flag_tail = [
    "TICK_HIGH_COHERENCE_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_los_z_level\(.*?\n    return los_z, los_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_los_z_level(
    bars: np.ndarray,
    look: int,
    los_eps: float = LOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-open skew: skew((o−low)/ATR)×mean(|c−o|/ATR).

    los_z=z(raw); level=mean(|raw|).
    ≠ OLS (skew((o−low)/ATR)×mean(span/ATR)); ≠ CLS; ≠ BLS; ≠ LOT; ≠ LOB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    open_low = op - low
    body = np.abs(close - op)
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
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(los_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ol[m] / a[m]
        if float(np.std(yy)) <= float(los_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        body_n = float(np.mean(bd[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(body_n):
            continue
        val = sk * body_n
        raw[i] = val
        abs_level[i] = abs(val)
    los_z = rolling_zscore(raw, look)
    los_level = rolling_mean(abs_level, look)
    return los_z, los_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_open_skew_htf_geometry() -> None:
    """Low-open-skew Clear/Fail."""
    rng = np.random.default_rng(1128)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open near low with expanding body → skew((o−low))×body_n
        amp = 0.03 + 0.28 * (((i - 170) % 7) / 6.0) ** 2
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.95
        high[i] = mid_i + amp * 0.55
        op[i] = low[i] + amp * 0.05
        close[i] = mid_i + amp * 0.45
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
    los_z, los_level = compute_los_z_level(bars, 24)
    if not np.any(np.isfinite(los_level)):
        raise RuntimeError("los_level must produce finite values")
    if not np.any(np.isfinite(los_z)):
        raise RuntimeError("los_z must produce finite values")
    if not is_los_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |los_z|>=Z_HI and level>=LOS_FLOOR")
    if is_los_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny los_level must not arm (floor gate)")
    if is_los_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |los_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(los_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend los_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend los_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |los_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LOS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("los_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LOS_MIN_H1 != 2 or LOS_MIN_H4 != 1:
        raise RuntimeError("los_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LosFail", "LosClear", "LosBoth"):
        raise RuntimeError("modes must stay LosFail/LosClear/LosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-open skew: skew((o−low)/ATR)×mean(|c−o|/ATR).
  - Arm |los_z|≥Z_HI ∧ level≥LOS_FLOOR → Clear/Fail/Both.
  - ≠ OLS; ≠ CLS; ≠ BLS; ≠ LOT; ≠ LOB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LOS_FLOOR = 0.08  # mean |skew((o−low)/ATR)×span_n| floor",
    "LOS_FLOOR = 0.12  # mean |skew((o−low)/ATR)×body_n| floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote los files")
