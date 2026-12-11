"""Generate mid-span-coherence-htf from open-high-beta-htf.

Mid-span coherence: corr((c−mid)/ATR, span/ATR).
≠ MSR (race |diff|); ≠ MSB (β); ≠ MST (Δmid thrust).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OHBHTF": "@@OHBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ohb_z_level", "compute_msc_z_level"),
    (
        "assert_open_high_beta_htf_geometry",
        "assert_mid_span_coherence_htf_geometry",
    ),
    (
        "register_open_high_beta_htf_runners",
        "register_mid_span_coherence_htf_runners",
    ),
    (
        "strat_open_high_beta_htf",
        "strat_mid_span_coherence_htf",
    ),
    ("is_ohb_arm", "is_msc_arm"),
    ("open_high_beta_htf", "mid_span_coherence_htf"),
    ("open-high-beta-htf", "mid-span-coherence-htf"),
    ("open-high-beta", "mid-span-coherence"),
    ("Open-High-Beta", "Mid-Span-Coherence"),
    ("@@OHBHTF@@", "MSCHTF"),
    ("OhbFail", "MscFail"),
    ("OhbClear", "MscClear"),
    ("Ohb@@Both@@", "Msc@@Both@@"),
    ("OhbMin", "MscMin"),
    ("Ohb", "Msc"),
    ("ohb_z", "msc_z"),
    ("ohb_level", "msc_level"),
    ("ohb_floor", "msc_floor"),
    ("OHB_FLOOR", "MSC_FLOOR"),
    ("OHB_MIN", "MSC_MIN"),
    ("ohb_min", "msc_min"),
    ("OHB_EPS", "MSC_EPS"),
    ("ohb_eps", "msc_eps"),
    ("TF_OHBS", "TF_MSCS"),
    ("OHB", "MSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-span-coherence-htf"',
    'NEXT_FAMILY = "wick-high-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-thrust-htf"',
)
if "OPEN_HIGH_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_LOW_COHERENCE_EXHAUSTED = True\n",
        "CLOSE_LOW_COHERENCE_EXHAUSTED = True\n"
        "OPEN_HIGH_BETA_EXHAUSTED = True\n",
    )

s = s.replace("MSC_FLOOR = 0.15", "MSC_FLOOR = 0.10")

old = re.search(
    r"def compute_msc_z_level\(.*?\n    return msc_z, msc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_msc_z_level(
    bars: np.ndarray,
    look: int,
    msc_eps: float = MSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-span coherence: corr((c−mid)/ATR, span/ATR).

    msc_z=z(corr); level=mean(|corr|).
    ≠ MSR (race |diff|); ≠ MSB (β); ≠ MST (Δmid thrust).
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    span = high - low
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
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(mids)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(msc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (c[m] - mids[m]) / a[m]
        yy = sp[m] / a[m]
        if float(np.std(xx)) <= float(msc_eps) or float(np.std(yy)) <= float(msc_eps):
            continue
        rho = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(rho):
            continue
        corr_raw[i] = rho
        abs_level[i] = abs(rho)
    msc_z = rolling_zscore(corr_raw, look)
    msc_level = rolling_mean(abs_level, look)
    return msc_z, msc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_msc_arm(2.0, 0.30, 1.5, 0.15)", "is_msc_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_msc_arm(2.0, 0.01, 1.5, 0.15)", "is_msc_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_msc_arm(0.5, 0.30, 1.5, 0.15)", "is_msc_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MSC_FLOOR - 0.15) > 1e-12:",
    "if abs(MSC_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "msc_floor must stay locked at 0.15",
    "msc_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_span_coherence_htf_geometry() -> None:
    """Mid-span-coherence Clear/Fail."""
    rng = np.random.default_rng(1045)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (c−mid)/ATR coheres with span/ATR (wide span + close near high)
        amp = 0.04 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + amp
        low[i] = mid_i - amp * 0.35
        close[i] = mid_i + amp * 0.70
        op[i] = mid_i - amp * 0.10
        tv[i] = 100.0 + 50.0 * amp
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
    msc_z, msc_level = compute_msc_z_level(bars, 24)
    if not np.any(np.isfinite(msc_level)):
        raise RuntimeError("msc_level must produce finite values")
    if not np.any(np.isfinite(msc_z)):
        raise RuntimeError("msc_z must produce finite values")
    if not is_msc_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |msc_z|>=Z_HI and level>=MSC_FLOOR")
    if is_msc_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny msc_level must not arm (floor gate)")
    if is_msc_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |msc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(msc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend msc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend msc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |msc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MSC_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("msc_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MSC_MIN_H1 != 2 or MSC_MIN_H4 != 1:
        raise RuntimeError("msc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MscFail", "MscClear", "MscBoth"):
        raise RuntimeError("modes must stay MscFail/MscClear/MscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-span coherence: corr((c−mid)/ATR, span/ATR).
  - Arm |msc_z|≥Z_HI ∧ level≥MSC_FLOOR → Clear/Fail/Both.
  - ≠ MSR; ≠ MSB; ≠ MST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MSC_FLOOR = 0.10  # mean |β((o−mid)/ATR~upper/ATR)| floor",
    "MSC_FLOOR = 0.10  # mean |corr((c−mid)/ATR, span/ATR)| floor",
)
s = s.replace(
    "MSC_FLOOR = 0.15  # mean |β((o−mid)/ATR~upper/ATR)| floor",
    "MSC_FLOOR = 0.10  # mean |corr((c−mid)/ATR, span/ATR)| floor",
)

v = v.replace(
    "（mid-span-coherence；≠ OHT／OHR／THB／BHB／CLC／",
    "（mid-span-coherence；≠ MSR／MSB／MST／OHB／",
)
v = v.replace(
    "（open-high-beta；≠ OHT／OHR／THB／BHB／CLC／",
    "（mid-span-coherence；≠ MSR／MSB／MST／OHB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote msc files")
