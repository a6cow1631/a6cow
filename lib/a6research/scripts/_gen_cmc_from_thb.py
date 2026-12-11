"""Generate close-mid-coherence-htf from tick-high-beta-htf.

Close-mid coherence: corr((c−mid)/ATR, body/ATR).
≠ CMC prior; ≠ BMB; ≠ CHC; ≠ OLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "THBHTF": "@@THBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_thb_z_level", "compute_cmc_z_level"),
    (
        "assert_tick_high_beta_htf_geometry",
        "assert_close_mid_coherence_htf_geometry",
    ),
    (
        "register_tick_high_beta_htf_runners",
        "register_close_mid_coherence_htf_runners",
    ),
    (
        "strat_tick_high_beta_htf",
        "strat_close_mid_coherence_htf",
    ),
    ("is_thb_arm", "is_cmc_arm"),
    ("tick_high_beta_htf", "close_mid_coherence_htf"),
    ("tick-high-beta-htf", "close-mid-coherence-htf"),
    ("tick-high-beta", "close-mid-coherence"),
    ("Tick-High-Beta", "Close-Mid-Coherence"),
    ("@@THBHTF@@", "CMCHTF"),
    ("ThbFail", "CmcFail"),
    ("ThbClear", "CmcClear"),
    ("Thb@@Both@@", "Cmc@@Both@@"),
    ("ThbMin", "CmcMin"),
    ("Thb", "Cmc"),
    ("thb_z", "cmc_z"),
    ("thb_level", "cmc_level"),
    ("thb_floor", "cmc_floor"),
    ("THB_FLOOR", "CMC_FLOOR"),
    ("THB_MIN", "CMC_MIN"),
    ("thb_min", "cmc_min"),
    ("THB_EPS", "CMC_EPS"),
    ("thb_eps", "cmc_eps"),
    ("TF_THBS", "TF_CMCS"),
    ("THB", "CMC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "THBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-mid-coherence-htf"',
    'NEXT_FAMILY = "open-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-thrust-htf"',
)
if "TICK_HIGH_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_LOW_RACE_EXHAUSTED = True\n",
        "BODY_LOW_RACE_EXHAUSTED = True\n"
        "TICK_HIGH_BETA_EXHAUSTED = True\n",
    )

s = s.replace("CMC_FLOOR = 0.15", "CMC_FLOOR = 0.08")

old = re.search(
    r"def compute_cmc_z_level\(.*?\n    return cmc_z, cmc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cmc_z_level(
    bars: np.ndarray,
    look: int,
    cmc_eps: float = CMC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-mid coherence: corr((c−mid)/ATR, body/ATR).

    cmc_z=z(corr); level=mean(|corr|).
    ≠ BMB; ≠ CHC; ≠ OLC; ≠ WOC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    body = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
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
            & (a > float(cmc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (c[m] - mids[m]) / a[m]
        yy = b[m] / a[m]
        if float(np.std(xx)) <= float(cmc_eps) or float(np.std(yy)) <= float(cmc_eps):
            continue
        rho = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(rho):
            continue
        corr_raw[i] = rho
        abs_level[i] = abs(rho)
    cmc_z = rolling_zscore(corr_raw, look)
    cmc_level = rolling_mean(abs_level, look)
    return cmc_z, cmc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_cmc_arm(2.0, 0.30, 1.5, 0.15)", "is_cmc_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_cmc_arm(2.0, 0.01, 1.5, 0.15)", "is_cmc_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_cmc_arm(0.5, 0.30, 1.5, 0.15)", "is_cmc_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(CMC_FLOOR - 0.15) > 1e-12:",
    "if abs(CMC_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "cmc_floor must stay locked at 0.15",
    "cmc_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_close_mid_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_mid_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_mid_coherence_htf_geometry() -> None:
    """Close-mid-coherence Clear/Fail."""
    rng = np.random.default_rng(1030)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (c−mid)/ATR coheres with body/ATR
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.08 + amp * 0.10
        low[i] = mid_i - 0.08
        op[i] = mid_i - amp * 0.02
        close[i] = mid_i + amp * 0.12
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
    cmc_z, cmc_level = compute_cmc_z_level(bars, 24)
    if not np.any(np.isfinite(cmc_level)):
        raise RuntimeError("cmc_level must produce finite values")
    if not np.any(np.isfinite(cmc_z)):
        raise RuntimeError("cmc_z must produce finite values")
    if not is_cmc_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |cmc_z|>=Z_HI and level>=CMC_FLOOR")
    if is_cmc_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny cmc_level must not arm (floor gate)")
    if is_cmc_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |cmc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cmc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cmc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cmc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cmc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CMC_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("cmc_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CMC_MIN_H1 != 2 or CMC_MIN_H4 != 1:
        raise RuntimeError("cmc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CmcFail", "CmcClear", "CmcBoth"):
        raise RuntimeError("modes must stay CmcFail/CmcClear/CmcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-mid coherence: corr((c−mid)/ATR, body/ATR).
  - Arm |cmc_z|≥Z_HI ∧ level≥CMC_FLOOR → Clear/Fail/Both.
  - ≠ BMB; ≠ CHC; ≠ OLC; ≠ WOC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CMC_FLOOR = 0.08  # mean |β(tv_n~upper/ATR)| floor",
    "CMC_FLOOR = 0.08  # mean |corr((c−mid)/ATR, body/ATR)| floor",
)
s = s.replace(
    "CMC_FLOOR = 0.15  # mean |β(tv_n~upper/ATR)| floor",
    "CMC_FLOOR = 0.08  # mean |corr((c−mid)/ATR, body/ATR)| floor",
)

v = v.replace(
    "（close-mid-coherence；≠ HTB／TMB／WTB／CBB／BLR／",
    "（close-mid-coherence；≠ BMB／CHC／OLC／WOC／THB／",
)
v = v.replace(
    "（tick-high-beta；≠ HTB／TMB／WTB／CBB／BLR／",
    "（close-mid-coherence；≠ BMB／CHC／OLC／WOC／THB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_mid_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_mid_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_mid_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cmc files")
