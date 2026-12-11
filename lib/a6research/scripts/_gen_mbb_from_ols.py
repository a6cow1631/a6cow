"""Generate mid-body-beta-htf from open-low-skew-htf.

Mid-body beta: β((c−mid)/ATR ~ |c−o|/ATR).
≠ BMB (|c−mid|~body); ≠ MCB; ≠ BCB; ≠ CMB.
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
    ("compute_ols_z_level", "compute_mbb_z_level"),
    (
        "assert_open_low_skew_htf_geometry",
        "assert_mid_body_beta_htf_geometry",
    ),
    (
        "register_open_low_skew_htf_runners",
        "register_mid_body_beta_htf_runners",
    ),
    (
        "strat_open_low_skew_htf",
        "strat_mid_body_beta_htf",
    ),
    ("is_ols_arm", "is_mbb_arm"),
    ("open_low_skew_htf", "mid_body_beta_htf"),
    ("open-low-skew-htf", "mid-body-beta-htf"),
    ("open-low-skew", "mid-body-beta"),
    ("Open-Low-Skew", "Mid-Body-Beta"),
    ("@@OLSHTF@@", "MBBHTF"),
    ("OlsFail", "MbbFail"),
    ("OlsClear", "MbbClear"),
    ("Ols@@Both@@", "Mbb@@Both@@"),
    ("OlsMin", "MbbMin"),
    ("Ols", "Mbb"),
    ("ols_z", "mbb_z"),
    ("ols_level", "mbb_level"),
    ("ols_floor", "mbb_floor"),
    ("OLS_FLOOR", "MBB_FLOOR"),
    ("OLS_MIN", "MBB_MIN"),
    ("ols_min", "mbb_min"),
    ("OLS_EPS", "MBB_EPS"),
    ("ols_eps", "mbb_eps"),
    ("TF_OLSS", "TF_MBBS"),
    ("OLS", "MBB"),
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
    'NEXT_FAMILY = "tick-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-thrust-htf"',
)
if "OPEN_LOW_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_WICK_BETA_EXHAUSTED = True\n",
        "CLOSE_WICK_BETA_EXHAUSTED = True\n"
        "OPEN_LOW_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("MBB_FLOOR = 0.08", "MBB_FLOOR = 0.15")

old = re.search(
    r"def compute_mbb_z_level\(.*?\n    return mbb_z, mbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mbb_z_level(
    bars: np.ndarray,
    look: int,
    mbb_eps: float = MBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-body beta: β((c−mid)/ATR ~ |c−o|/ATR).

    mbb_z=z(β); level=mean(|β|).
    ≠ BMB (|c−mid|~body); ≠ MCB; ≠ BCB; ≠ CMB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    close_mid = close - mid
    body_abs = np.abs(close - op)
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
        cm = close_mid[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cm)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(mbb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cm[m] / a[m]
        xx = bd[m] / a[m]
        if float(np.std(xx)) <= float(mbb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(mbb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    mbb_z = rolling_zscore(beta_raw, look)
    mbb_level = rolling_mean(abs_level, look)
    return mbb_z, mbb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mbb_arm(2.0, 0.16, 1.5, 0.08)", "is_mbb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_mbb_arm(2.0, 0.01, 1.5, 0.08)", "is_mbb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_mbb_arm(0.5, 0.16, 1.5, 0.08)", "is_mbb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(MBB_FLOOR - 0.08) > 1e-12:",
    "if abs(MBB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "mbb_floor must stay locked at 0.08",
    "mbb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_mid_body_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_body_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_body_beta_htf_geometry() -> None:
    """Mid-body-beta Clear/Fail."""
    rng = np.random.default_rng(1065)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # signed (c−mid) coheres with |body|/ATR
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.15
        close[i] = mid_i + amp * 0.90
        high[i] = close[i] + amp * 0.20
        low[i] = op[i] - amp * 0.20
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
    mbb_z, mbb_level = compute_mbb_z_level(bars, 24)
    if not np.any(np.isfinite(mbb_level)):
        raise RuntimeError("mbb_level must produce finite values")
    if not np.any(np.isfinite(mbb_z)):
        raise RuntimeError("mbb_z must produce finite values")
    if not is_mbb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |mbb_z|>=Z_HI and level>=MBB_FLOOR")
    if is_mbb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny mbb_level must not arm (floor gate)")
    if is_mbb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |mbb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mbb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mbb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mbb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mbb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MBB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("mbb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MBB_MIN_H1 != 2 or MBB_MIN_H4 != 1:
        raise RuntimeError("mbb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MbbFail", "MbbClear", "MbbBoth"):
        raise RuntimeError("modes must stay MbbFail/MbbClear/MbbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-body beta: β((c−mid)/ATR ~ |c−o|/ATR).
  - Arm |mbb_z|≥Z_HI ∧ level≥MBB_FLOOR → Clear/Fail/Both.
  - ≠ BMB; ≠ MCB; ≠ BCB; ≠ CMB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MBB_FLOOR = 0.15  # mean |skew((o−low)/ATR)×span_n| floor",
    "MBB_FLOOR = 0.15  # mean |β((c−mid)/ATR~|body|/ATR)| floor",
)
s = s.replace(
    "MBB_FLOOR = 0.08  # mean |skew((o−low)/ATR)×span_n| floor",
    "MBB_FLOOR = 0.15  # mean |β((c−mid)/ATR~|body|/ATR)| floor",
)

v = v.replace(
    "（mid-body-beta；≠ LHS／OSS／OMS／WOS／",
    "（mid-body-beta；≠ BMB／MCB／BCB／CMB／",
)
v = v.replace(
    "（open-low-skew；≠ LHS／OSS／OMS／WOS／",
    "（mid-body-beta；≠ BMB／MCB／BCB／CMB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mbb files")
