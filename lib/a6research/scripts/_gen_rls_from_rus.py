"""Generate range-lower-skew-htf from range-upper-skew-htf.

Range-lower skew: sign(sum Δc)×skew(lower_wick/rng)×mean(rng/ATR),
lower = min(open, close) − low.
≠ RUS upper-wick share skew; ≠ HCS skew((close−low)/rng).
upper share + lower share = wick share, not 1, so skew(lower) is not −skew(upper).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_upper_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_upper_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_upper_skew_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "CRWSS_BETA_PASS_BELOW",
    "CRWSS_VOL_EXHAUSTED",
    "CRWSS_CORR_EXHAUSTED",
    "CRWSS_DISPERSION_EXHAUSTED",
    "CRWSS_RANK_EXHAUSTED",
    "CRWSS_RANK_HTF",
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
    "RUSHTF": "@@XXRUHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rus_z_level", "compute_rls_z_level"),
    (
        "assert_range_upper_skew_htf_geometry",
        "assert_range_lower_skew_htf_geometry",
    ),
    (
        "register_range_upper_skew_htf_runners",
        "register_range_lower_skew_htf_runners",
    ),
    (
        "strat_range_upper_skew_htf",
        "strat_range_lower_skew_htf",
    ),
    ("is_rus_arm", "is_rls_arm"),
    ("range_upper_skew_htf", "range_lower_skew_htf"),
    ("range-upper-skew-htf", "range-lower-skew-htf"),
    ("range-upper-skew", "range-lower-skew"),
    ("Range-Upper-Skew", "Range-Lower-Skew"),
    ("@@XXRUHTF@@", "RLSHTF"),
    ("RusFail", "RlsFail"),
    ("RusClear", "RlsClear"),
    ("Rus@@XXBTH@@", "Rls@@XXBTH@@"),
    ("RusMin", "RlsMin"),
    ("Rus", "Rls"),
    ("rus_z", "rls_z"),
    ("rus_level", "rls_level"),
    ("rus_floor", "rls_floor"),
    ("RUS_FLOOR", "RLS_FLOOR"),
    ("RUS_MIN", "RLS_MIN"),
    ("rus_min", "rls_min"),
    ("RUS_EPS", "RLS_EPS"),
    ("rus_eps", "rls_eps"),
    ("TF_RUSS", "TF_RLSS"),
    ("_RUSS", "_RLSS"),
    ("RUSS", "RLSS"),
    ("RUS", "RLS"),
    ("SYMBRUS", "SYMBRLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RUSHTF":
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
    'NEXT_FAMILY = "range-lower-skew-htf"',
    'NEXT_FAMILY = "range-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-lower-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-close-race-htf"',
)
if "RANGE_UPPER_SKEW_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_UPPER_SKEW_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rls_z_level\(.*?\n    return rls_z, rls_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rls_z_level(
    bars: np.ndarray,
    look: int,
    rls_eps: float = RLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-lower skew: sign(sum Δc)×skew(lower_wick/rng)×mean(rng/ATR).

    lower = min(open, close) − low.
    rls_z=z(signed_raw); level=mean(abs(raw)).
    ≠ RUS upper-wick share skew; ≠ HCS close−low share skew.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower = np.minimum(open_, close) - low
    loc = lower / np.where(rng > float(rls_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_raw = np.full(n, np.nan, dtype=np.float64)
    abs_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        yy = loc[j0 : i + 1]
        rg = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(yy)
            & np.isfinite(rg)
            & np.isfinite(a)
            & np.isfinite(d)
            & (rg > float(rls_eps))
            & (a > float(rls_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        vals = yy[m]
        sd = float(np.std(vals))
        if sd <= float(rls_eps):
            continue
        sk = float(np.mean(((vals - float(np.mean(vals))) / (sd + 1e-12)) ** 3))
        rng_n = float(np.mean(rg[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(rng_n):
            continue
        sd_c = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_c) <= float(rls_eps) * 1e-9 else (1.0 if sd_c > 0 else -1.0)
        raw = sk * rng_n
        signed_raw[i] = sgn * raw
        abs_raw[i] = abs(raw)
    rls_z = rolling_zscore(signed_raw, look)
    rls_level = rolling_mean(abs_raw, look)
    return rls_z, rls_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-lower skew: sign(sum Δc)×skew(lower_wick/rng)×mean(rng/ATR).
  - Arm |rls_z|≥Z_HI ∧ level≥RLS_FLOOR → Clear/Fail/Both.
  - ≠ RUS upper-wick share skew; ≠ HCS close−low share skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RLS_FLOOR = 0.65  # mean |skew(upper_wick/rng)×mean(rng/ATR)| floor",
    "RLS_FLOOR = 0.65  # mean |skew(lower_wick/rng)×mean(rng/ATR)| floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_lower_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_lower_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_lower_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rls files")
