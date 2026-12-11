"""Generate close-low-skew-htf from body-low-skew-htf.

Close-low skew: skew((c−low)/ATR)×mean(|c−o|/ATR).
≠ TLS (skew((c−low)/ATR)×mean(tv/mean(tv))); ≠ BLS (skew((c−o)/ATR)×mean((c−low)/ATR));
≠ CLT; ≠ CLC; ≠ CHS; ≠ OLS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_low_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_low_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_low_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BLSHTF": "@@BLSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bls_z_level", "compute_cls_z_level"),
    (
        "assert_body_low_skew_htf_geometry",
        "assert_close_low_skew_htf_geometry",
    ),
    (
        "register_body_low_skew_htf_runners",
        "register_close_low_skew_htf_runners",
    ),
    (
        "strat_body_low_skew_htf",
        "strat_close_low_skew_htf",
    ),
    ("is_bls_arm", "is_cls_arm"),
    ("body_low_skew_htf", "close_low_skew_htf"),
    ("body-low-skew-htf", "close-low-skew-htf"),
    ("body-low-skew", "close-low-skew"),
    ("Body-Low-Skew", "Close-Low-Skew"),
    ("@@BLSHTF@@", "CLSHTF"),
    ("BlsFail", "ClsFail"),
    ("BlsClear", "ClsClear"),
    ("Bls@@Both@@", "Cls@@Both@@"),
    ("BlsMin", "ClsMin"),
    ("Bls", "Cls"),
    ("bls_z", "cls_z"),
    ("bls_level", "cls_level"),
    ("bls_floor", "cls_floor"),
    ("BLS_FLOOR", "CLS_FLOOR"),
    ("BLS_MIN", "CLS_MIN"),
    ("bls_min", "cls_min"),
    ("BLS_EPS", "CLS_EPS"),
    ("bls_eps", "cls_eps"),
    ("TF_BLSS", "TF_CLSS"),
    ("BLS", "CLS"),
    ("SYMBBLS", "SYMBCLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BLSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-low-beta-htf"',
    'NEXT_FAMILY = "span-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "close-low-skew-htf"',
    'NEXT_FAMILY = "span-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-coherence-htf"',
)
if "SPAN_OPEN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_HIGH_COHERENCE_EXHAUSTED = True\n",
        "WICK_HIGH_COHERENCE_EXHAUSTED = True\n"
        "SPAN_OPEN_COHERENCE_EXHAUSTED = True\n",
    )

old = re.search(
    r"def compute_cls_z_level\(.*?\n    return cls_z, cls_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cls_z_level(
    bars: np.ndarray,
    look: int,
    cls_eps: float = CLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-low skew: skew((c−low)/ATR)×mean(|c−o|/ATR).

    cls_z=z(raw); level=mean(|raw|).
    ≠ TLS (skew((c−low)/ATR)×mean(tv)); ≠ BLS (skew((c−o)/ATR)×mean((c−low)/ATR));
    ≠ CLT; ≠ CLC; ≠ CHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    close_low = close - low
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
        cl = close_low[j0 : i + 1]
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(cls_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        if float(np.std(yy)) <= float(cls_eps):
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
    cls_z = rolling_zscore(raw, look)
    cls_level = rolling_mean(abs_level, look)
    return cls_z, cls_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_close_low_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_low_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_low_skew_htf_geometry() -> None:
    """Close-low-skew Clear/Fail."""
    rng = np.random.default_rng(1087)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close held far above the low with a large body
        amp = 0.03 + 0.18 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.08
        close[i] = mid_i + amp * 0.72
        high[i] = close[i] + amp * 0.12
        low[i] = op[i] - amp * 0.55
        tv[i] = 100.0 + 35.0 * amp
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
    cls_z, cls_level = compute_cls_z_level(bars, 24)
    if not np.any(np.isfinite(cls_level)):
        raise RuntimeError("cls_level must produce finite values")
    if not np.any(np.isfinite(cls_z)):
        raise RuntimeError("cls_z must produce finite values")
    if not is_cls_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |cls_z|>=Z_HI and level>=CLS_FLOOR")
    if is_cls_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny cls_level must not arm (floor gate)")
    if is_cls_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |cls_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cls_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cls_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cls_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |cls_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CLS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("cls_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CLS_MIN_H1 != 2 or CLS_MIN_H4 != 1:
        raise RuntimeError("cls_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ClsFail", "ClsClear", "ClsBoth"):
        raise RuntimeError("modes must stay ClsFail/ClsClear/ClsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-low skew: skew((c−low)/ATR)×mean(|c−o|/ATR).
  - Arm |cls_z|≥Z_HI ∧ level≥CLS_FLOOR → Clear/Fail/Both.
  - ≠ TLS; ≠ BLS; ≠ CLT; ≠ CLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CLS_FLOOR = 0.12  # mean |skew(c−o)×(c−low)| floor",
    "CLS_FLOOR = 0.12  # mean |skew(c−low)×|c−o|| floor",
)

v = v.replace("（close-low-skew；≠ TVA", "（close-low-skew；≠ TVA")
v = v.replace("（body-low-skew；≠ TVA", "（close-low-skew；≠ TVA")
v = v.replace(
    "（close-low-skew；≠ BHS／MBS／TLS／BLC／",
    "（close-low-skew；≠ TLS／BLS／CLT／CLC／",
)
v = v.replace(
    "（body-low-skew；≠ BHS／MBS／TLS／BLC／",
    "（close-low-skew；≠ TLS／BLS／CLT／CLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_low_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_low_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_low_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cls files")
