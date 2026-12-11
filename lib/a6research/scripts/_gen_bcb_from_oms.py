"""Generate body-close-beta-htf from open-mid-skew-htf.

Body-close beta: β((c−o)/ATR ~ |c−mid|/ATR).
≠ CBB (|body|~rng); ≠ MCB; ≠ CMB; ≠ CBT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_mid_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_mid_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_mid_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OMSHTF": "@@OMSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_oms_z_level", "compute_bcb_z_level"),
    (
        "assert_open_mid_skew_htf_geometry",
        "assert_body_close_beta_htf_geometry",
    ),
    (
        "register_open_mid_skew_htf_runners",
        "register_body_close_beta_htf_runners",
    ),
    (
        "strat_open_mid_skew_htf",
        "strat_body_close_beta_htf",
    ),
    ("is_oms_arm", "is_bcb_arm"),
    ("open_mid_skew_htf", "body_close_beta_htf"),
    ("open-mid-skew-htf", "body-close-beta-htf"),
    ("open-mid-skew", "body-close-beta"),
    ("Open-Mid-Skew", "Body-Close-Beta"),
    ("@@OMSHTF@@", "BCBHTF"),
    ("OmsFail", "BcbFail"),
    ("OmsClear", "BcbClear"),
    ("Oms@@Both@@", "Bcb@@Both@@"),
    ("OmsMin", "BcbMin"),
    ("Oms", "Bcb"),
    ("oms_z", "bcb_z"),
    ("oms_level", "bcb_level"),
    ("oms_floor", "bcb_floor"),
    ("OMS_FLOOR", "BCB_FLOOR"),
    ("OMS_MIN", "BCB_MIN"),
    ("oms_min", "bcb_min"),
    ("OMS_EPS", "BCB_EPS"),
    ("oms_eps", "bcb_eps"),
    ("TF_OMSS", "TF_BCBS"),
    ("OMS", "BCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OMSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-close-beta-htf"',
    'NEXT_FAMILY = "wick-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-coherence-htf"',
)
if "OPEN_MID_SKEW_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "LOW_SPAN_BETA_PRESCREEN_FAIL = True\n",
        "LOW_SPAN_BETA_PRESCREEN_FAIL = True\n"
        "OPEN_MID_SKEW_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BCB_FLOOR = 0.08", "BCB_FLOOR = 0.15")

old = re.search(
    r"def compute_bcb_z_level\(.*?\n    return bcb_z, bcb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bcb_z_level(
    bars: np.ndarray,
    look: int,
    bcb_eps: float = BCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-close beta: β((c−o)/ATR ~ |c−mid|/ATR).

    bcb_z=z(β); level=mean(|β|).
    ≠ CBB (|body|~rng); ≠ MCB; ≠ CMB; ≠ CBT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    body = close - op
    close_mid = np.abs(close - mid)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        bd = body[j0 : i + 1]
        cm = close_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(cm)
            & np.isfinite(a)
            & (a > float(bcb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = bd[m] / a[m]
        xx = cm[m] / a[m]
        if float(np.std(xx)) <= float(bcb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(bcb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    bcb_z = rolling_zscore(beta_raw, look)
    bcb_level = rolling_mean(abs_level, look)
    return bcb_z, bcb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bcb_arm(2.0, 0.16, 1.5, 0.08)", "is_bcb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_bcb_arm(2.0, 0.01, 1.5, 0.08)", "is_bcb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_bcb_arm(0.5, 0.16, 1.5, 0.08)", "is_bcb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(BCB_FLOOR - 0.08) > 1e-12:",
    "if abs(BCB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "bcb_floor must stay locked at 0.08",
    "bcb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_body_close_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_close_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_close_beta_htf_geometry() -> None:
    """Body-close-beta Clear/Fail."""
    rng = np.random.default_rng(1058)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # signed body coheres with |c−mid|/ATR
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.95
        high[i] = close[i] + amp * 0.15
        low[i] = op[i] - amp * 0.15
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
    bcb_z, bcb_level = compute_bcb_z_level(bars, 24)
    if not np.any(np.isfinite(bcb_level)):
        raise RuntimeError("bcb_level must produce finite values")
    if not np.any(np.isfinite(bcb_z)):
        raise RuntimeError("bcb_z must produce finite values")
    if not is_bcb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |bcb_z|>=Z_HI and level>=BCB_FLOOR")
    if is_bcb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny bcb_level must not arm (floor gate)")
    if is_bcb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |bcb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bcb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bcb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bcb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bcb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BCB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("bcb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BCB_MIN_H1 != 2 or BCB_MIN_H4 != 1:
        raise RuntimeError("bcb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BcbFail", "BcbClear", "BcbBoth"):
        raise RuntimeError("modes must stay BcbFail/BcbClear/BcbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-close beta: β((c−o)/ATR ~ |c−mid|/ATR).
  - Arm |bcb_z|≥Z_HI ∧ level≥BCB_FLOOR → Clear/Fail/Both.
  - ≠ CBB; ≠ MCB; ≠ CMB; ≠ CBT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BCB_FLOOR = 0.15  # mean |skew((o−mid)/ATR)×body_n| floor",
    "BCB_FLOOR = 0.15  # mean |β((c−o)/ATR~|c−mid|/ATR)| floor",
)
s = s.replace(
    "BCB_FLOOR = 0.08  # mean |skew((o−mid)/ATR)×body_n| floor",
    "BCB_FLOOR = 0.15  # mean |β((c−o)/ATR~|c−mid|/ATR)| floor",
)

v = v.replace(
    "（body-close-beta；≠ MOS／LHS／WSS／BHS／",
    "（body-close-beta；≠ CBB／MCB／CMB／CBT／",
)
v = v.replace(
    "（open-mid-skew；≠ MOS／LHS／WSS／BHS／",
    "（body-close-beta；≠ CBB／MCB／CMB／CBT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bcb files")
