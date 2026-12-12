"""Generate close-tick-rank-htf from range-gap-persist-htf.

Close-tick rank: sign(sum Δc) × Spearman rank correlation of close and
tick_volume inside the look window.
Within-symbol rank coupling. Not cross-rank, not median-gap persistence,
and not an acceleration field.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/range_gap_persist_htf_strats_v1.py",
    ROOT / "lib/a6research/range_gap_persist_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_range_gap_persist_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_rgps_z_level|is_rgps_arm|rgps_.*|RGPS_.*|RGPSS|TF_RGPSS|_RGPSS.*|RGPSHTF|THICK_EDGE_RGPSHTF.*|Rgps.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Rr][Gg][Pp][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "RGPS" in tok or "rgps" in tok or "Rgps" in tok:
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
    "RGPSHTF": "@@XXRGPSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rgps_z_level", "compute_ctrank_z_level"),
    (
        "assert_range_gap_persist_htf_geometry",
        "assert_close_tick_rank_htf_geometry",
    ),
    (
        "register_range_gap_persist_htf_runners",
        "register_close_tick_rank_htf_runners",
    ),
    ("strat_range_gap_persist_htf", "strat_close_tick_rank_htf"),
    ("is_rgps_arm", "is_ctrank_arm"),
    ("range_gap_persist_htf", "close_tick_rank_htf"),
    ("range-gap-persist-htf", "close-tick-rank-htf"),
    ("range-gap-persist", "close-tick-rank"),
    ("Range-Gap-Persist", "Close-Tick-Rank"),
    ("@@XXRGPSHTF@@", "CTRANKHTF"),
    ("RgpsFail", "CtrankFail"),
    ("RgpsClear", "CtrankClear"),
    ("Rgps@@XXBTH@@", "Ctrank@@XXBTH@@"),
    ("RgpsMin", "CtrankMin"),
    ("Rgps", "Ctrank"),
    ("rgps_z", "ctrank_z"),
    ("rgps_level", "ctrank_level"),
    ("rgps_floor", "ctrank_floor"),
    ("RGPS_FLOOR", "CTRANK_FLOOR"),
    ("RGPS_MIN", "CTRANK_MIN"),
    ("rgps_min", "ctrank_min"),
    ("RGPS_EPS", "CTRANK_EPS"),
    ("rgps_eps", "ctrank_eps"),
    ("TF_RGPSS", "TF_CTRANKS"),
    ("_RGPSS", "_CTRANKS"),
    ("RGPSS", "CTRANKS"),
    ("RGPS", "CTRANK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RGPSHTF":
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
    'NEXT_FAMILY = "close-tick-rank-htf"',
    'NEXT_FAMILY = "wick-tick-rank-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-rank-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-rank-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-tick-rank-htf",
    "  - Next shortest non-paused mechanism = wick-tick-rank-htf",
)
if "RANGE_GAP_PERSIST_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_GAP_PERSIST_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_ctrank_z_level\(.*?\n    return ctrank_z, ctrank_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    n = len(a)
    if n < 4:
        return float("nan")
    ra = np.argsort(np.argsort(a, kind="mergesort"), kind="mergesort").astype(np.float64)
    rb = np.argsort(np.argsort(b, kind="mergesort"), kind="mergesort").astype(np.float64)
    ra = ra - float(np.mean(ra))
    rb = rb - float(np.mean(rb))
    da = float(np.sqrt(np.sum(ra * ra)))
    db = float(np.sqrt(np.sum(rb * rb)))
    if da <= 0.0 or db <= 0.0:
        return float("nan")
    return float(np.sum(ra * rb) / (da * db))


def compute_ctrank_z_level(
    bars: np.ndarray,
    look: int,
    ctrank_eps: float = CTRANK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-tick rank: sign(sum Δc) × Spearman(close, tick_volume) in the look window.

    ctrank_z=z(signed rho); level=mean(|rho|).
    Within one book. Distinct from cross-sectional cross-rank.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cw = close[j0 : i + 1]
        tw = tv[j0 : i + 1]
        if not (np.all(np.isfinite(cw)) and np.all(np.isfinite(tw))):
            continue
        if float(np.max(cw) - np.min(cw)) <= float(ctrank_eps):
            rho = 0.0
        elif float(np.max(tw) - np.min(tw)) <= float(ctrank_eps):
            rho = 0.0
        else:
            rho = _spearman(cw, tw)
        if not np.isfinite(rho):
            continue
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * float(rho)
        level_raw[i] = abs(float(rho))
    ctrank_z = rolling_zscore(signed, look)
    ctrank_level = rolling_mean(level_raw, look)
    return ctrank_z, ctrank_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-tick rank: sign(sum Δc) × Spearman rank correlation of close and tick_volume in the look window.
  - Arm |ctrank_z|≥Z_HI ∧ level≥CTRANK_FLOOR → Clear/Fail/Both.
  - Within one book. Distinct from cross-sectional cross-rank and from Pearson coherence.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CTRANK_FLOOR = 0.11  # mean range-gap persist floor",
    "CTRANK_FLOOR = 0.11  # mean close-tick rank floor; lock after probe",
)
s = s.replace(
    '"""Range-gap-persist Clear/Fail."""',
    '"""Close-tick-rank Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_tick_rank_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_tick_rank_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_tick_rank_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ctrank files")
print("preserved", preserve)
