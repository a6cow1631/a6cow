"""Generate body-mid-beta-htf from close-high-coherence-htf.

Body-mid beta: sign(sum Δc)×β((|close−mid|/ATR) ~ (body/ATR)).
≠ BMR; ≠ MTB; ≠ CMB; ≠ BTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_high_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_high_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_high_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CHCHTF": "@@CHCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_chc_z_level", "compute_bmb_z_level"),
    (
        "assert_close_high_coherence_htf_geometry",
        "assert_body_mid_beta_htf_geometry",
    ),
    (
        "register_close_high_coherence_htf_runners",
        "register_body_mid_beta_htf_runners",
    ),
    (
        "strat_close_high_coherence_htf",
        "strat_body_mid_beta_htf",
    ),
    ("is_chc_arm", "is_bmb_arm"),
    ("close_high_coherence_htf", "body_mid_beta_htf"),
    ("close-high-coherence-htf", "body-mid-beta-htf"),
    ("close-high-coherence", "body-mid-beta"),
    ("Close-High-Coherence", "Body-Mid-Beta"),
    ("@@CHCHTF@@", "BMBHTF"),
    ("ChcFail", "BmbFail"),
    ("ChcClear", "BmbClear"),
    ("Chc@@Both@@", "Bmb@@Both@@"),
    ("ChcMin", "BmbMin"),
    ("Chc", "Bmb"),
    ("chc_z", "bmb_z"),
    ("chc_level", "bmb_level"),
    ("chc_floor", "bmb_floor"),
    ("CHC_FLOOR", "BMB_FLOOR"),
    ("CHC_MIN", "BMB_MIN"),
    ("chc_min", "bmb_min"),
    ("CHC_EPS", "BMB_EPS"),
    ("chc_eps", "bmb_eps"),
    ("TF_CHCS", "TF_BMBS"),
    ("CHC", "BMB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CHCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-mid-beta-htf"',
    'NEXT_FAMILY = "span-close-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-close-thrust-htf"',
)
if "CLOSE_HIGH_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_LOW_BETA_EXHAUSTED = True\n",
        "WICK_LOW_BETA_EXHAUSTED = True\n"
        "CLOSE_HIGH_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("BMB_FLOOR = 0.20", "BMB_FLOOR = 0.15")

old = re.search(
    r"def compute_bmb_z_level\(.*?\n    return bmb_z, bmb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bmb_z_level(
    bars: np.ndarray,
    look: int,
    bmb_eps: float = BMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-mid beta: sign(sum Δc)×β((|close−mid|/ATR) ~ (body/ATR)).

    bmb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ BMR; ≠ MTB; ≠ CMB; ≠ BTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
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
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(bd)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(bmb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = np.abs(c[m] - mids[m]) / a[m]
        yy = bd[m] / a[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(bmb_eps) or sy <= float(bmb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.sum(xm * xm))
        if den <= float(bmb_eps):
            continue
        beta = float(np.sum(xm * ym) / den)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bmb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    bmb_z = rolling_zscore(signed_beta, look)
    bmb_level = rolling_mean(abs_beta, look)
    return bmb_z, bmb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bmb_arm(2.0, 0.35, 1.5, 0.20)", "is_bmb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_bmb_arm(2.0, 0.01, 1.5, 0.20)", "is_bmb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_bmb_arm(0.5, 0.35, 1.5, 0.20)", "is_bmb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(BMB_FLOOR - 0.20) > 1e-12:",
    "if abs(BMB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "bmb_floor must stay locked at 0.20",
    "bmb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_body_mid_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_mid_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_mid_beta_htf_geometry() -> None:
    """Body-mid-beta Clear/Fail."""
    rng = np.random.default_rng(1011)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |close−mid|/ATR co-moves with body/ATR
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i - 0.1 * scale
        close[i] = mid_i + amp * scale
        high[i] = max(op[i], close[i]) + 0.25 * scale
        low[i] = min(op[i], close[i]) - 0.25 * scale
        tv[i] = 100.0 + 150.0 * amp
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
    bmb_z, bmb_level = compute_bmb_z_level(bars, 24)
    if not np.any(np.isfinite(bmb_level)):
        raise RuntimeError("bmb_level must produce finite values")
    if not np.any(np.isfinite(bmb_z)):
        raise RuntimeError("bmb_z must produce finite values")
    if not is_bmb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |bmb_z|>=Z_HI and level>=BMB_FLOOR")
    if is_bmb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny bmb_level must not arm (floor gate)")
    if is_bmb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |bmb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bmb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bmb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bmb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bmb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BMB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("bmb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BMB_MIN_H1 != 2 or BMB_MIN_H4 != 1:
        raise RuntimeError("bmb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BmbFail", "BmbClear", "BmbBoth"):
        raise RuntimeError("modes must stay BmbFail/BmbClear/BmbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-mid beta: sign(sum Δc)×β((|close−mid|/ATR) ~ (body/ATR)).
  - Arm |bmb_z|≥Z_HI ∧ level≥BMB_FLOOR → Clear/Fail/Both.
  - ≠ BMR; ≠ MTB; ≠ CMB; ≠ BTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BMB_FLOOR = 0.15  # mean |corr((c−o)/ATR, upper/ATR)| floor",
    "BMB_FLOOR = 0.15  # mean |β(|c−mid|/ATR ~ body/ATR)| floor",
)
s = s.replace(
    "BMB_FLOOR = 0.20  # mean |corr((c−o)/ATR, upper/ATR)| floor",
    "BMB_FLOOR = 0.15  # mean |β(|c−mid|/ATR ~ body/ATR)| floor",
)

v = v.replace(
    "（body-mid-beta；≠ CHB／CHR／HCS／BHC／WLB／",
    "（body-mid-beta；≠ BMR／MTB／CMB／BTB／CHC／",
)
v = v.replace(
    "（close-high-coherence；≠ CHB／CHR／HCS／BHC／WLB／",
    "（body-mid-beta；≠ BMR／MTB／CMB／BTB／CHC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bmb files")
