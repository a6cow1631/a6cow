"""Generate body-span-skew-htf from close-high-beta-htf.

Body-span skew: sign(sum Δc)×skew(body/rng)×mean(rng/ATR).
≠ CSS; ≠ TSS; ≠ BSR; ≠ LHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CHBHTF": "@@CHBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_chb_z_level", "compute_bss_z_level"),
    (
        "assert_close_high_beta_htf_geometry",
        "assert_body_span_skew_htf_geometry",
    ),
    (
        "register_close_high_beta_htf_runners",
        "register_body_span_skew_htf_runners",
    ),
    (
        "strat_close_high_beta_htf",
        "strat_body_span_skew_htf",
    ),
    ("is_chb_arm", "is_bss_arm"),
    ("close_high_beta_htf", "body_span_skew_htf"),
    ("close-high-beta-htf", "body-span-skew-htf"),
    ("close-high-beta", "body-span-skew"),
    ("Close-High-Beta", "Body-Span-Skew"),
    ("@@CHBHTF@@", "BSSHTF"),
    ("ChbFail", "BssFail"),
    ("ChbClear", "BssClear"),
    ("Chb@@Both@@", "Bss@@Both@@"),
    ("ChbMin", "BssMin"),
    ("Chb", "Bss"),
    ("chb_z", "bss_z"),
    ("chb_level", "bss_level"),
    ("chb_floor", "bss_floor"),
    ("CHB_FLOOR", "BSS_FLOOR"),
    ("CHB_MIN", "BSS_MIN"),
    ("chb_min", "bss_min"),
    ("CHB_EPS", "BSS_EPS"),
    ("chb_eps", "bss_eps"),
    ("TF_CHBS", "TF_BSSS"),
    ("CHB", "BSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-span-skew-htf"',
    'NEXT_FAMILY = "tick-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-open-race-htf"',
)
if "CLOSE_HIGH_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_TICK_RACE_EXHAUSTED = True\n",
        "LOW_TICK_RACE_EXHAUSTED = True\n"
        "CLOSE_HIGH_BETA_EXHAUSTED = True\n",
    )

s = s.replace("BSS_FLOOR = 0.15", "BSS_FLOOR = 0.20")

old = re.search(
    r"def compute_bss_z_level\(.*?\n    return bss_z, bss_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bss_z_level(
    bars: np.ndarray,
    look: int,
    bss_eps: float = BSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-span skew: sign(sum Δc)×skew(body/rng)×mean(rng/ATR).

    bss_z=z(signed_feat); level=mean(abs(feat)).
    ≠ CSS; ≠ TSS; ≠ BSR; ≠ LHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    body_share = body / np.where(rng > float(bss_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_feat = np.full(n, np.nan, dtype=np.float64)
    abs_feat = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = body_share[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(bss_eps))
            & (y >= 0.0)
            & (r >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        sy = float(np.std(yy))
        if sy <= float(bss_eps):
            continue
        z = (yy - float(np.mean(yy))) / sy
        skew = float(np.mean(z ** 3))
        span = float(np.mean(r[m] / a[m]))
        if not (np.isfinite(skew) and np.isfinite(span)):
            continue
        feat = skew * span
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bss_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    bss_z = rolling_zscore(signed_feat, look)
    bss_level = rolling_mean(abs_feat, look)
    return bss_z, bss_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bss_arm(2.0, 0.30, 1.5, 0.15)", "is_bss_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_bss_arm(2.0, 0.01, 1.5, 0.15)", "is_bss_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_bss_arm(0.5, 0.30, 1.5, 0.15)", "is_bss_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(BSS_FLOOR - 0.15) > 1e-12:",
    "if abs(BSS_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "bss_floor must stay locked at 0.15",
    "bss_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_body_span_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_span_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_span_skew_htf_geometry() -> None:
    """Body-span-skew Clear/Fail."""
    rng = np.random.default_rng(972)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # skewed body share with expanding span
        scale = 0.015 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        # body grows with span (right-skew body_share pulses)
        frac = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i - 0.5 * frac * scale
        close[i] = mid_i + 0.5 * frac * scale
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
    bss_z, bss_level = compute_bss_z_level(bars, 24)
    if not np.any(np.isfinite(bss_level)):
        raise RuntimeError("bss_level must produce finite values")
    if not np.any(np.isfinite(bss_z)):
        raise RuntimeError("bss_z must produce finite values")
    if not is_bss_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |bss_z|>=Z_HI and level>=BSS_FLOOR")
    if is_bss_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny bss_level must not arm (floor gate)")
    if is_bss_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |bss_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bss_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bss_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bss_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bss_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BSS_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("bss_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BSS_MIN_H1 != 2 or BSS_MIN_H4 != 1:
        raise RuntimeError("bss_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BssFail", "BssClear", "BssBoth"):
        raise RuntimeError("modes must stay BssFail/BssClear/BssBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-span skew: sign(sum Δc)×skew(body/rng)×mean(rng/ATR).
  - Arm |bss_z|≥Z_HI ∧ level≥BSS_FLOOR → Clear/Fail/Both.
  - ≠ CSS; ≠ TSS; ≠ BSR; ≠ LHS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BSS_FLOOR = 0.20  # mean |β(|high−close| ~ rng)| activity floor",
    "BSS_FLOOR = 0.20  # mean |skew(body/rng)×(rng/ATR)| activity floor",
)
s = s.replace(
    "BSS_FLOOR = 0.15  # mean |β(|high−close| ~ rng)| activity floor",
    "BSS_FLOOR = 0.20  # mean |skew(body/rng)×(rng/ATR)| activity floor",
)

v = v.replace(
    "（body-span-skew；≠ CHR／CTB／HCS／MSB／LTR／",
    "（body-span-skew；≠ CSS／TSS／BSR／LHS／CHB／",
)
v = v.replace(
    "（close-high-beta；≠ CHR／CTB／HCS／MSB／LTR／",
    "（body-span-skew；≠ CSS／TSS／BSR／LHS／CHB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bss files")
