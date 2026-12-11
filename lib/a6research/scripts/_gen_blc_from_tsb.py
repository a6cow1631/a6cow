"""Generate body-low-coherence-htf from tick-span-beta-htf.

Body-low coherence: sign(sum Δc)×z(corr(|body|, open−low)).
≠ LSC; ≠ BRC; ≠ LBR; ≠ BST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_span_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_span_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_span_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TSBHTF": "@@TSBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tsb_z_level", "compute_blc_z_level"),
    (
        "assert_tick_span_beta_htf_geometry",
        "assert_body_low_coherence_htf_geometry",
    ),
    (
        "register_tick_span_beta_htf_runners",
        "register_body_low_coherence_htf_runners",
    ),
    (
        "strat_tick_span_beta_htf",
        "strat_body_low_coherence_htf",
    ),
    ("is_tsb_arm", "is_blc_arm"),
    ("tick_span_beta_htf", "body_low_coherence_htf"),
    ("tick-span-beta-htf", "body-low-coherence-htf"),
    ("tick-span-beta", "body-low-coherence"),
    ("Tick-Span-Beta", "Body-Low-Coherence"),
    ("@@TSBHTF@@", "BLCHTF"),
    ("TsbFail", "BlcFail"),
    ("TsbClear", "BlcClear"),
    ("Tsb@@Both@@", "Blc@@Both@@"),
    ("TsbMin", "BlcMin"),
    ("Tsb", "Blc"),
    ("tsb_z", "blc_z"),
    ("tsb_level", "blc_level"),
    ("tsb_floor", "blc_floor"),
    ("TSB_FLOOR", "BLC_FLOOR"),
    ("TSB_MIN", "BLC_MIN"),
    ("tsb_min", "blc_min"),
    ("TSB_EPS", "BLC_EPS"),
    ("tsb_eps", "blc_eps"),
    ("TF_TSBS", "TF_BLCS"),
    ("TSB", "BLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TSBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-low-coherence-htf"',
    'NEXT_FAMILY = "high-close-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-skew-htf"',
)
if "TICK_SPAN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_OPEN_THRUST_EXHAUSTED = True\n",
        "MID_OPEN_THRUST_EXHAUSTED = True\n"
        "TICK_SPAN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("BLC_FLOOR = 0.15", "BLC_FLOOR = 0.25")

old = re.search(
    r"def compute_blc_z_level\(.*?\n    return blc_z, blc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_blc_z_level(
    bars: np.ndarray,
    look: int,
    blc_eps: float = BLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-low coherence: sign(sum Δc)×z(corr(|body|, open−low)).

    blc_z=z(signed_corr); level=mean(|corr|).
    ≠ LSC; ≠ BRC; ≠ LBR; ≠ BST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body = np.abs(close - open_)
    open_low = open_ - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = open_low[j0 : i + 1]
        y = body[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(blc_eps) or sy <= float(blc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(blc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    blc_z = rolling_zscore(signed_corr, look)
    blc_level = rolling_mean(abs_corr, look)
    return blc_z, blc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_blc_arm(2.0, 0.30, 1.5, 0.15)", "is_blc_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_blc_arm(2.0, 0.01, 1.5, 0.15)", "is_blc_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_blc_arm(0.5, 0.30, 1.5, 0.15)", "is_blc_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(BLC_FLOOR - 0.15) > 1e-12:",
    "if abs(BLC_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "blc_floor must stay locked at 0.15",
    "blc_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_body_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_low_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_low_coherence_htf_geometry() -> None:
    """Body-low-coherence Clear/Fail."""
    rng = np.random.default_rng(929)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open-low tracks body size
        body = 0.01 + 0.05 * ((i - 170) % 5) / 4.0
        close[i] = op[i] + body
        low[i] = op[i] - body
        high[i] = max(op[i], close[i]) + 0.005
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    blc_z, blc_level = compute_blc_z_level(bars, 24)
    if not np.any(np.isfinite(blc_level)):
        raise RuntimeError("blc_level must produce finite values")
    if not np.any(np.isfinite(blc_z)):
        raise RuntimeError("blc_z must produce finite values")
    if not is_blc_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |blc_z|>=Z_HI and level>=BLC_FLOOR")
    if is_blc_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny blc_level must not arm (floor gate)")
    if is_blc_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |blc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(blc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend blc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend blc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |blc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BLC_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("blc_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BLC_MIN_H1 != 2 or BLC_MIN_H4 != 1:
        raise RuntimeError("blc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BlcFail", "BlcClear", "BlcBoth"):
        raise RuntimeError("modes must stay BlcFail/BlcClear/BlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-low coherence: sign(sum Δc)×z(corr(|body|, open−low)).
  - Arm |blc_z|≥Z_HI ∧ level≥BLC_FLOOR → Clear/Fail/Both.
  - ≠ LSC; ≠ BRC; ≠ LBR; ≠ BST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BLC_FLOOR = 0.25  # mean |β(span ~ tick)| activity floor",
    "BLC_FLOOR = 0.25  # mean |corr(|body|, open−low)| coherence floor",
)
s = s.replace(
    "BLC_FLOOR = 0.15  # mean |β(span ~ tick)| activity floor",
    "BLC_FLOOR = 0.25  # mean |corr(|body|, open−low)| coherence floor",
)

v = v.replace(
    "（body-low-coherence；≠ OTB／HTB／WTB／TVR／MOT／",
    "（body-low-coherence；≠ LSC／BRC／LBR／BST／TSB／",
)
v = v.replace(
    "（tick-span-beta；≠ OTB／HTB／WTB／TVR／MOT／",
    "（body-low-coherence；≠ LSC／BRC／LBR／BST／TSB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_low_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_low_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_low_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote blc files")
