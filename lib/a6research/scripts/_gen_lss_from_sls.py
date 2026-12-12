"""Generate low-span-skew-htf from span-low-skew-htf.

Low-span skew: skew(lower_wick/ATR)×mean(span/ATR),
lower = min(open, close) − low.
≠ SLS skew(span)×mean(c−low); ≠ WSS skew(upper−lower)×span;
≠ CLS/TLS skew((c−low)/ATR).
mid−low ≡ span/2, so skew((mid−low)/ATR) ≡ skew(span/ATR); do not use that core.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_low_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_low_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_low_skew_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "ENGULFING_SLSUST_PRESCREEN_FAIL",
    "RUN_LSLSTH_EXHAUSTED",
    "CRSLS_BETA_PASS_BELOW",
    "CRSLS_VOL_EXHAUSTED",
    "CRSLS_CORR_EXHAUSTED",
    "CRSLS_DISPERSION_EXHAUSTED",
    "CRSLS_RANK_EXHAUSTED",
    "CRSLS_RANK_HTF",
    "SIGNED_QUOTE_PSLSSURE_EXHAUSTED",
    "RANGE_COMPSLSSION_EXHAUSTED",
    "AUSLSORR_REGIME_PRESCREEN_FAIL",
    "SLS_EXHAUSTED",
    "MSS_SLS_EXHAUSTED",
    "CLOSE_SLSUST_PERSISTENCE_PRESCREEN_FAIL",
    "CLOSE_SLSUST_TO_RANGE_PRESCREEN_FAIL",
    "RANGE_MIDPOINT_SLSUST_EXHAUSTED",
    "OPEN_SLSUST_PERSISTENCE_EXHAUSTED",
    "CLOSE_MID_SLSUST_EXHAUSTED",
    "OPEN_SLSUST_SKEW_EXHAUSTED",
    "MIDPOINT_SLSUST_PERSIST_PASS_BELOW",
    "RANGE_SLSUST_SKEW_EXHAUSTED",
    "LOW_OPEN_SLSUST_EXHAUSTED",
    "MID_RANGE_SLSUST_EXHAUSTED",
    "OPEN_MID_SLSUST_EXHAUSTED",
    "BODY_OPEN_SLSUST_EXHAUSTED",
    "LOW_CLOSE_SLSUST_EXHAUSTED",
    "MID_SPAN_SLSUST_EXHAUSTED",
    "BODY_SPAN_SLSUST_EXHAUSTED",
    "CLOSE_SPAN_SLSUST_EXHAUSTED",
    "MID_OPEN_SLSUST_EXHAUSTED",
    "WICK_TICK_SLSUST_EXHAUSTED",
    "OPEN_HIGH_SLSUST_EXHAUSTED",
    "BODY_LOW_SLSUST_EXHAUSTED",
    "WICK_OPEN_SLSUST_EXHAUSTED",
    "TICK_HIGH_SLSUST_EXHAUSTED",
    "WICK_MID_SLSUST_EXHAUSTED",
    "SPAN_TICK_SLSUST_EXHAUSTED",
    "CLOSE_OPEN_SLSUST_EXHAUSTED",
    "PRESCREEN_SYMBSLS",
    "SYMBSLS_CANDIDATE",
    "SYMBSLS",
    "SLST_MULT",
    "PSLS",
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
    "SLSHTF": "@@XXSLSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sls_z_level", "compute_lss_z_level"),
    (
        "assert_span_low_skew_htf_geometry",
        "assert_low_span_skew_htf_geometry",
    ),
    (
        "register_span_low_skew_htf_runners",
        "register_low_span_skew_htf_runners",
    ),
    (
        "strat_span_low_skew_htf",
        "strat_low_span_skew_htf",
    ),
    ("is_sls_arm", "is_lss_arm"),
    ("span_low_skew_htf", "low_span_skew_htf"),
    ("span-low-skew-htf", "low-span-skew-htf"),
    ("span-low-skew", "low-span-skew"),
    ("Span-Low-Skew", "Low-Span-Skew"),
    ("@@XXSLSHTF@@", "LSSHTF"),
    ("SlsFail", "LssFail"),
    ("SlsClear", "LssClear"),
    ("Sls@@XXBTH@@", "Lss@@XXBTH@@"),
    ("SlsMin", "LssMin"),
    ("Sls", "Lss"),
    ("sls_z", "lss_z"),
    ("sls_level", "lss_level"),
    ("sls_floor", "lss_floor"),
    ("SLS_FLOOR", "LSS_FLOOR"),
    ("SLS_MIN", "LSS_MIN"),
    ("sls_min", "lss_min"),
    ("SLS_EPS", "LSS_EPS"),
    ("sls_eps", "lss_eps"),
    ("TF_SLSS", "TF_LSSS"),
    ("_SLSS", "_LSSS"),
    ("SLSS", "LSSS"),
    ("SLS", "LSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SLSHTF":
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
    'NEXT_FAMILY = "tick-low-beta-htf"',
    'NEXT_FAMILY = "high-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-skew-htf"',
)
if "HIGH_SPAN_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "HIGH_SPAN_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_lss_z_level\(.*?\n    return lss_z, lss_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lss_z_level(
    bars: np.ndarray,
    look: int,
    lss_eps: float = LSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-span skew: skew(lower_wick/ATR)×mean(span/ATR).

    lower = min(open, close) − low.
    lss_z=z(raw); level=mean(|raw|).
    ≠ SLS span skew × close−low; ≠ WSS upper−lower skew;
    ≠ CLS/TLS close−low skew.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    lower = np.minimum(open_, close) - low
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
        lw = lower[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(lw)
            & np.isfinite(a)
            & (a > float(lss_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = lw[m] / a[m]
        if float(np.std(yy)) <= float(lss_eps):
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
    lss_z = rolling_zscore(raw, look)
    lss_level = rolling_mean(abs_level, look)
    return lss_z, lss_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-span skew: skew(lower_wick/ATR)×mean(span/ATR).
  - Arm |lss_z|≥Z_HI ∧ level≥LSS_FLOOR → Clear/Fail/Both.
  - ≠ SLS span skew × close−low; ≠ WSS; ≠ CLS/TLS close−low skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LSS_FLOOR = 0.12  # mean |skew(span)×(c−low)| floor",
    "LSS_FLOOR = 0.12  # mean |skew(lower_wick/ATR)×span/ATR| floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lss files")
