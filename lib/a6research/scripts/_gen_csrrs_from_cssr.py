"""Generate close-step-range-rank-spread-htf from close-step-size-rank-htf.

Close-step range rank spread: sign(window close displacement) × absolute
difference between the latest absolute close-step rank and the latest
bar-range rank inside the look window. Not latest-step rank alone, not
close-range beta, and not return autocorrelation.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_step_size_rank_htf_strats_v1.py",
    ROOT / "lib/a6research/close_step_size_rank_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_step_size_rank_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cssr_z_level|is_cssr_arm|cssr_.*|CSSR_.*|CSSRS|TF_CSSRS|_CSSRS.*|CSSRHTF|THICK_EDGE_CSSRHTF.*|Cssr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Ss][Ss][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CSSR" in tok or "cssr" in tok or "Cssr" in tok:
        preserve.append(tok)
s, v, r = texts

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
    "CSSRHTF": "@@XXCSSRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cssr_z_level", "compute_csrrs_z_level"),
    (
        "assert_close_step_size_rank_htf_geometry",
        "assert_close_step_range_rank_spread_htf_geometry",
    ),
    (
        "register_close_step_size_rank_htf_runners",
        "register_close_step_range_rank_spread_htf_runners",
    ),
    ("strat_close_step_size_rank_htf", "strat_close_step_range_rank_spread_htf"),
    ("is_cssr_arm", "is_csrrs_arm"),
    ("close_step_size_rank_htf", "close_step_range_rank_spread_htf"),
    ("close-step-size-rank-htf", "close-step-range-rank-spread-htf"),
    ("close-step-size-rank", "close-step-range-rank-spread"),
    ("Close-Step-Size-Rank", "Close-Step-Range-Rank-Spread"),
    ("@@XXCSSRHTF@@", "CSRRSHTF"),
    ("CssrFail", "CsrrsFail"),
    ("CssrClear", "CsrrsClear"),
    ("Cssr@@XXBTH@@", "Csrrs@@XXBTH@@"),
    ("CssrMin", "CsrrsMin"),
    ("Cssr", "Csrrs"),
    ("cssr_z", "csrrs_z"),
    ("cssr_level", "csrrs_level"),
    ("cssr_floor", "csrrs_floor"),
    ("CSSR_FLOOR", "CSRRS_FLOOR"),
    ("CSSR_MIN", "CSRRS_MIN"),
    ("cssr_min", "csrrs_min"),
    ("CSSR_EPS", "CSRRS_EPS"),
    ("cssr_eps", "csrrs_eps"),
    ("TF_CSSRS", "TF_CSRRSS"),
    ("_CSSRS", "_CSRRSS"),
    ("CSSRS", "CSRRSS"),
    ("CSSR", "CSRRS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSSRHTF":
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
    'NEXT_FAMILY = "close-step-range-rank-spread-htf"',
    'NEXT_FAMILY = "tick-volume-latest-rank-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-range-rank-spread-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-latest-rank-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-step-range-rank-spread-htf",
    "  - Next shortest non-paused mechanism = tick-volume-latest-rank-htf",
)
if "CLOSE_STEP_SIZE_RANK_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_STEP_SIZE_RANK_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_csrrs_z_level\(.*?\n    return csrrs_z, csrrs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_csrrs_z_level(
    bars: np.ndarray,
    look: int,
    csrrs_eps: float = CSRRS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-step range rank spread: sign(window close displacement) ×
    absolute gap between the latest close-step rank and the latest
    bar-range rank in the look window.

    csrrs_z=z(signed spread); level=mean(spread).
    Not latest close-step rank alone. Not close-range beta.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        steps = []
        ranges = []
        ok = True
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            hi = high[j]
            lo = low[j]
            if not (
                np.isfinite(c0)
                and np.isfinite(c1)
                and np.isfinite(hi)
                and np.isfinite(lo)
            ):
                ok = False
                break
            steps.append(abs(float(c1 - c0)))
            ranges.append(float(hi - lo))
        if (not ok) or len(steps) < 2:
            continue
        step_arr = np.asarray(steps, dtype=np.float64)
        range_arr = np.asarray(ranges, dtype=np.float64)
        if float(np.max(step_arr)) <= float(csrrs_eps):
            continue
        if float(np.max(range_arr)) <= float(csrrs_eps):
            continue
        step_rank = float(np.mean(step_arr <= step_arr[-1]))
        range_rank = float(np.mean(range_arr <= range_arr[-1]))
        spread = abs(step_rank - range_rank)
        if not np.isfinite(spread):
            continue
        if spread < 0.0:
            spread = 0.0
        if spread > 1.0:
            spread = 1.0
        signed[i] = side * spread
        level_raw[i] = spread
    csrrs_z = rolling_zscore(signed, look)
    csrrs_level = rolling_mean(level_raw, look)
    return csrrs_z, csrrs_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-step range rank spread: sign(window close displacement) × absolute
    gap between the latest absolute close-step rank and the latest bar-range
    rank inside the look window.
  - Arm |csrrs_z|≥Z_HI ∧ level≥CSRRS_FLOOR → Clear/Fail/Both.
  - Rank disagreement. Not close-step size rank alone. Not close-range beta.
    Not return autocorrelation at any lag.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSRRS_FLOOR = 0.52  # mean close-step-size-rank floor; near median ~0.52",
    "CSRRS_FLOOR = 0.18  # mean close-step-range-rank-spread floor; lock after probe",
)
s = s.replace(
    '"""Close-step-size-rank Clear/Fail."""',
    '"""Close-step-range-rank-spread Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_step_range_rank_spread_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_step_range_rank_spread_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_step_range_rank_spread_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote csrrs files")
print("preserved", preserve)
