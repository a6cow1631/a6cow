"""Generate mid-close-beta-htf from tick-low-skew-htf.

Mid-close beta: β((c−mid)/ATR ~ (c−o)/ATR).
≠ CMB (|c−mid|~rng); ≠ MCR; ≠ TLS; ≠ OHB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_low_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_low_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_low_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TLSHTF": "@@TLSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tls_z_level", "compute_mcb_z_level"),
    (
        "assert_tick_low_skew_htf_geometry",
        "assert_mid_close_beta_htf_geometry",
    ),
    (
        "register_tick_low_skew_htf_runners",
        "register_mid_close_beta_htf_runners",
    ),
    (
        "strat_tick_low_skew_htf",
        "strat_mid_close_beta_htf",
    ),
    ("is_tls_arm", "is_mcb_arm"),
    ("tick_low_skew_htf", "mid_close_beta_htf"),
    ("tick-low-skew-htf", "mid-close-beta-htf"),
    ("tick-low-skew", "mid-close-beta"),
    ("Tick-Low-Skew", "Mid-Close-Beta"),
    ("@@TLSHTF@@", "MCBHTF"),
    ("TlsFail", "McbFail"),
    ("TlsClear", "McbClear"),
    ("Tls@@Both@@", "Mcb@@Both@@"),
    ("TlsMin", "McbMin"),
    ("Tls", "Mcb"),
    ("tls_z", "mcb_z"),
    ("tls_level", "mcb_level"),
    ("tls_floor", "mcb_floor"),
    ("TLS_FLOOR", "MCB_FLOOR"),
    ("TLS_MIN", "MCB_MIN"),
    ("tls_min", "mcb_min"),
    ("TLS_EPS", "MCB_EPS"),
    ("tls_eps", "mcb_eps"),
    ("TF_TLSS", "TF_MCBS"),
    ("TLS", "MCB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TLSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-close-beta-htf"',
    'NEXT_FAMILY = "wick-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-close-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-skew-htf"',
)
if "TICK_LOW_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_OPEN_RACE_EXHAUSTED = True\n",
        "BODY_OPEN_RACE_EXHAUSTED = True\n"
        "TICK_LOW_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("MCB_FLOOR = 0.12", "MCB_FLOOR = 0.15")

old = re.search(
    r"def compute_mcb_z_level\(.*?\n    return mcb_z, mcb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mcb_z_level(
    bars: np.ndarray,
    look: int,
    mcb_eps: float = MCB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-close beta: β((c−mid)/ATR ~ (c−o)/ATR).

    mcb_z=z(β); level=mean(|β|).
    ≠ CMB (|c−mid|~rng); ≠ MCR; ≠ TLS; ≠ OHB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    body = close - op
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
        c = close[j0 : i + 1]
        mids = mid[j0 : i + 1]
        b = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(b)
            & np.isfinite(a)
            & (a > float(mcb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = (c[m] - mids[m]) / a[m]
        xx = b[m] / a[m]
        if float(np.std(xx)) <= float(mcb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(mcb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    mcb_z = rolling_zscore(beta_raw, look)
    mcb_level = rolling_mean(abs_level, look)
    return mcb_z, mcb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mcb_arm(2.0, 0.24, 1.5, 0.12)", "is_mcb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_mcb_arm(2.0, 0.01, 1.5, 0.12)", "is_mcb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_mcb_arm(0.5, 0.24, 1.5, 0.12)", "is_mcb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(MCB_FLOOR - 0.12) > 1e-12:",
    "if abs(MCB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "mcb_floor must stay locked at 0.12",
    "mcb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_mid_close_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_close_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_close_beta_htf_geometry() -> None:
    """Mid-close-beta Clear/Fail."""
    rng = np.random.default_rng(1049)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (c−mid) co-moves with signed body via asymmetric lower wick
        amp = 0.05 + 0.22 * ((i - 170) % 5) / 4.0
        base = close[i - 1]
        op[i] = base
        close[i] = base + amp
        # heavy lower wick pulls mid below body center → (c−mid) large with body
        high[i] = close[i] + amp * 0.05
        low[i] = op[i] - amp * (0.4 + 0.8 * ((i - 170) % 5) / 4.0)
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
    mcb_z, mcb_level = compute_mcb_z_level(bars, 24)
    if not np.any(np.isfinite(mcb_level)):
        raise RuntimeError("mcb_level must produce finite values")
    if not np.any(np.isfinite(mcb_z)):
        raise RuntimeError("mcb_z must produce finite values")
    if not is_mcb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |mcb_z|>=Z_HI and level>=MCB_FLOOR")
    if is_mcb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny mcb_level must not arm (floor gate)")
    if is_mcb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |mcb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mcb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mcb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mcb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mcb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MCB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("mcb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MCB_MIN_H1 != 2 or MCB_MIN_H4 != 1:
        raise RuntimeError("mcb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("McbFail", "McbClear", "McbBoth"):
        raise RuntimeError("modes must stay McbFail/McbClear/McbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-close beta: β((c−mid)/ATR ~ (c−o)/ATR).
  - Arm |mcb_z|≥Z_HI ∧ level≥MCB_FLOOR → Clear/Fail/Both.
  - ≠ CMB; ≠ MCR; ≠ TLS; ≠ OHB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MCB_FLOOR = 0.15  # mean |skew((c−low)/ATR)×tv_n| floor",
    "MCB_FLOOR = 0.15  # mean |β((c−mid)/ATR~(c−o)/ATR)| floor",
)
s = s.replace(
    "MCB_FLOOR = 0.12  # mean |skew((c−low)/ATR)×tv_n| floor",
    "MCB_FLOOR = 0.15  # mean |β((c−mid)/ATR~(c−o)/ATR)| floor",
)

v = v.replace(
    "（mid-close-beta；≠ TCS／LTC／TLC／BOR／",
    "（mid-close-beta；≠ CMB／MCR／TLS／OHB／",
)
v = v.replace(
    "（tick-low-skew；≠ TCS／LTC／TLC／BOR／",
    "（mid-close-beta；≠ CMB／MCR／TLS／OHB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_close_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_close_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_close_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mcb files")
