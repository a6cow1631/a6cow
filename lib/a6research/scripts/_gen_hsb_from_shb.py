"""Generate high-span-beta-htf from span-high-beta-htf.

High-span beta: β((high−c)/ATR ~ span/ATR).
Reverse of sealed span-high beta β(span/ATR ~ (high−c)/ATR).
Beta reverse is not iso. ≠ range-high beta of bar shares.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "ENGULFING_SHBUST_PRESCREEN_FAIL",
    "RUN_LSHBTH_EXHAUSTED",
    "CRSHB_BETA_PASS_BELOW",
    "CRSHB_VOL_EXHAUSTED",
    "CRSHB_CORR_EXHAUSTED",
    "CRSHB_DISPERSION_EXHAUSTED",
    "CRSHB_RANK_EXHAUSTED",
    "CRSHB_RANK_HTF",
    "SIGNED_QUOTE_PSHBSURE_EXHAUSTED",
    "RANGE_COMPSHBSION_EXHAUSTED",
    "AUSHBORR_REGIME_PRESCREEN_FAIL",
    "SHB_EXHAUSTED",
    "MSS_SHB_EXHAUSTED",
    "CLOSE_SHBUST_PERSISTENCE_PRESCREEN_FAIL",
    "CLOSE_SHBUST_TO_RANGE_PRESCREEN_FAIL",
    "RANGE_MIDPOINT_SHBUST_EXHAUSTED",
    "OPEN_SHBUST_PERSISTENCE_EXHAUSTED",
    "CLOSE_MID_SHBUST_EXHAUSTED",
    "OPEN_SHBUST_SKEW_EXHAUSTED",
    "MIDPOINT_SHBUST_PERSIST_PASS_BELOW",
    "RANGE_SHBUST_SKEW_EXHAUSTED",
    "LOW_OPEN_SHBUST_EXHAUSTED",
    "MID_RANGE_SHBUST_EXHAUSTED",
    "OPEN_MID_SHBUST_EXHAUSTED",
    "BODY_OPEN_SHBUST_EXHAUSTED",
    "LOW_CLOSE_SHBUST_EXHAUSTED",
    "MID_SPAN_SHBUST_EXHAUSTED",
    "BODY_SPAN_SHBUST_EXHAUSTED",
    "CLOSE_SPAN_SHBUST_EXHAUSTED",
    "MID_OPEN_SHBUST_EXHAUSTED",
    "WICK_TICK_SHBUST_EXHAUSTED",
    "OPEN_HIGH_SHBUST_EXHAUSTED",
    "BODY_LOW_SHBUST_EXHAUSTED",
    "WICK_OPEN_SHBUST_EXHAUSTED",
    "TICK_HIGH_SHBUST_EXHAUSTED",
    "WICK_MID_SHBUST_EXHAUSTED",
    "SPAN_TICK_SHBUST_EXHAUSTED",
    "CLOSE_OPEN_SHBUST_EXHAUSTED",
    "PRESCREEN_SYMBSHB",
    "SYMBSHB_CANDIDATE",
    "SYMBSHB",
    "SHBT_MULT",
    "cshb_floor",
    "PSHB",
]
for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "SHBHTF": "@@XXSHBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_shb_z_level", "compute_hsb_z_level"),
    (
        "assert_span_high_beta_htf_geometry",
        "assert_high_span_beta_htf_geometry",
    ),
    (
        "register_span_high_beta_htf_runners",
        "register_high_span_beta_htf_runners",
    ),
    (
        "strat_span_high_beta_htf",
        "strat_high_span_beta_htf",
    ),
    ("is_shb_arm", "is_hsb_arm"),
    ("span_high_beta_htf", "high_span_beta_htf"),
    ("span-high-beta-htf", "high-span-beta-htf"),
    ("span-high-beta", "high-span-beta"),
    ("Span-High-Beta", "High-Span-Beta"),
    ("@@XXSHBHTF@@", "HSBHTF"),
    ("ShbFail", "HsbFail"),
    ("ShbClear", "HsbClear"),
    ("Shb@@XXBTH@@", "Hsb@@XXBTH@@"),
    ("ShbMin", "HsbMin"),
    ("Shb", "Hsb"),
    ("shb_z", "hsb_z"),
    ("shb_level", "hsb_level"),
    ("shb_floor", "hsb_floor"),
    ("SHB_FLOOR", "HSB_FLOOR"),
    ("SHB_MIN", "HSB_MIN"),
    ("shb_min", "hsb_min"),
    ("SHB_EPS", "HSB_EPS"),
    ("shb_eps", "hsb_eps"),
    ("TF_SHBS", "TF_HSBS"),
    ("_SHBS", "_HSBS"),
    ("SHBS", "HSBS"),
    ("SHB", "HSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "wick-high-beta-htf"',
    'NEXT_FAMILY = "low-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-skew-htf"',
)
if "RANGE_CLOSE_RACE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_CLOSE_RACE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_hsb_z_level\(.*?\n    return hsb_z, hsb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hsb_z_level(
    bars: np.ndarray,
    look: int,
    hsb_eps: float = HSB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-span beta: β((high−c)/ATR ~ span/ATR).

    hsb_z=z(β); level=mean(|β|).
    Reverse of SHB β(span/ATR ~ (high−c)/ATR). Beta reverse is not iso.
    ≠ RHB share beta; ≠ HST span product.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    high_close = high - close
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
        sp = span[j0 : i + 1]
        hc = high_close[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(hc)
            & np.isfinite(a)
            & (a > float(hsb_eps))
            & (sp > float(hsb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = hc[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(xx)) <= float(hsb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(hsb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    hsb_z = rolling_zscore(beta_raw, look)
    hsb_level = rolling_mean(abs_level, look)
    return hsb_z, hsb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-span beta: β((high−c)/ATR ~ span/ATR).
  - Arm |hsb_z|≥Z_HI ∧ level≥HSB_FLOOR → Clear/Fail/Both.
  - Reverse of SHB; beta reverse is not iso. ≠ RHB share beta.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HSB_FLOOR = 0.15  # mean |β(span/ATR~(high−c)/ATR)| floor",
    "HSB_FLOOR = 0.15  # mean |β((high−c)/ATR~span/ATR)| floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_span_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_span_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_span_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hsb files")
