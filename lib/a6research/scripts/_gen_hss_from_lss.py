"""Generate high-span-skew-htf from low-span-skew-htf.

High-span skew: skew(upper_wick/ATR)×mean(span/ATR),
upper = high − max(open, close).
≠ WHS skew(upper/ATR)×mean((high−c)/ATR); ≠ SHS skew(span)×mean(high−c).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_span_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_span_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_span_skew_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "SIGNED_QUOTE_PSLSSURE_EXHAUSTED",
    "RANGE_COMPSLSSION_EXHAUSTED",
    "PRESCREEN_SYMBSLS",
    "SYMBSLS_CANDIDATE",
    "SYMBSLS",
    "atr_matched_clss_floor",
    "clss_floor",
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
    "LSSHTF": "@@XXLSSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_lss_z_level", "compute_hss_z_level"),
    (
        "assert_low_span_skew_htf_geometry",
        "assert_high_span_skew_htf_geometry",
    ),
    (
        "register_low_span_skew_htf_runners",
        "register_high_span_skew_htf_runners",
    ),
    (
        "strat_low_span_skew_htf",
        "strat_high_span_skew_htf",
    ),
    ("is_lss_arm", "is_hss_arm"),
    ("low_span_skew_htf", "high_span_skew_htf"),
    ("low-span-skew-htf", "high-span-skew-htf"),
    ("low-span-skew", "high-span-skew"),
    ("Low-Span-Skew", "High-Span-Skew"),
    ("@@XXLSSHTF@@", "HSSHTF"),
    ("LssFail", "HssFail"),
    ("LssClear", "HssClear"),
    ("Lss@@XXBTH@@", "Hss@@XXBTH@@"),
    ("LssMin", "HssMin"),
    ("Lss", "Hss"),
    ("lss_z", "hss_z"),
    ("lss_level", "hss_level"),
    ("lss_floor", "hss_floor"),
    ("LSS_FLOOR", "HSS_FLOOR"),
    ("LSS_MIN", "HSS_MIN"),
    ("lss_min", "hss_min"),
    ("LSS_EPS", "HSS_EPS"),
    ("lss_eps", "hss_eps"),
    ("TF_LSSS", "TF_HSSS"),
    ("_LSSS", "_HSSS"),
    ("LSSS", "HSSS"),
    ("LSS", "HSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LSSHTF":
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
    'NEXT_FAMILY = "high-span-skew-htf"',
    'NEXT_FAMILY = "high-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-beta-htf"',
)
if "LOW_SPAN_SKEW_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "LOW_SPAN_SKEW_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_hss_z_level\(.*?\n    return hss_z, hss_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hss_z_level(
    bars: np.ndarray,
    look: int,
    hss_eps: float = HSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-span skew: skew(upper_wick/ATR)×mean(span/ATR).

    upper = high − max(open, close).
    hss_z=z(raw); level=mean(|raw|).
    ≠ WHS upper skew × high−close; ≠ SHS span skew × high−close.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    upper = high - np.maximum(open_, close)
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
        sp = span[j0 : i + 1]
        uw = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(uw)
            & np.isfinite(a)
            & (a > float(hss_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = uw[m] / a[m]
        if float(np.std(yy)) <= float(hss_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        span_n = float(np.mean(sp[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(span_n):
            continue
        val = sk * span_n
        raw[i] = val
        abs_level[i] = abs(val)
    hss_z = rolling_zscore(raw, look)
    hss_level = rolling_mean(abs_level, look)
    return hss_z, hss_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-span skew: skew(upper_wick/ATR)×mean(span/ATR).
  - Arm |hss_z|≥Z_HI ∧ level≥HSS_FLOOR → Clear/Fail/Both.
  - ≠ WHS upper skew × high−close; ≠ SHS span skew × high−close.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HSS_FLOOR = 1.25  # mean |skew(lower_wick/ATR)×span/ATR| floor",
    "HSS_FLOOR = 1.25  # mean |skew(upper_wick/ATR)×span/ATR| floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hss files")
