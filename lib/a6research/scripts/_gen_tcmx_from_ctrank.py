"""Generate tick-close-median-cross-htf from close-tick-rank-htf.

Tick-close median cross: sign(sum Δc) × fraction of bars where close and
tick_volume cross their window medians in the same direction.
Not a rank correlation, not body-share shock, and not an acceleration field.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_tick_rank_htf_strats_v1.py",
    ROOT / "lib/a6research/close_tick_rank_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_tick_rank_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ctrank_z_level|is_ctrank_arm|ctrank_.*|CTRANK_.*|CTRANKS|TF_CTRANKS|_CTRANKS.*|CTRANKHTF|THICK_EDGE_CTRANKHTF.*|Ctrank.*|_spearman)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Tt][Rr][Aa][Nn][Kk][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CTRANK" in tok or "ctrank" in tok or "Ctrank" in tok:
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
    "CTRANKHTF": "@@XXCTRANKHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ctrank_z_level", "compute_tcmx_z_level"),
    (
        "assert_close_tick_rank_htf_geometry",
        "assert_tick_close_median_cross_htf_geometry",
    ),
    (
        "register_close_tick_rank_htf_runners",
        "register_tick_close_median_cross_htf_runners",
    ),
    ("strat_close_tick_rank_htf", "strat_tick_close_median_cross_htf"),
    ("is_ctrank_arm", "is_tcmx_arm"),
    ("close_tick_rank_htf", "tick_close_median_cross_htf"),
    ("close-tick-rank-htf", "tick-close-median-cross-htf"),
    ("close-tick-rank", "tick-close-median-cross"),
    ("Close-Tick-Rank", "Tick-Close-Median-Cross"),
    ("@@XXCTRANKHTF@@", "TCMXHTF"),
    ("CtrankFail", "TcmxFail"),
    ("CtrankClear", "TcmxClear"),
    ("Ctrank@@XXBTH@@", "Tcmx@@XXBTH@@"),
    ("CtrankMin", "TcmxMin"),
    ("Ctrank", "Tcmx"),
    ("ctrank_z", "tcmx_z"),
    ("ctrank_level", "tcmx_level"),
    ("ctrank_floor", "tcmx_floor"),
    ("CTRANK_FLOOR", "TCMX_FLOOR"),
    ("CTRANK_MIN", "TCMX_MIN"),
    ("ctrank_min", "tcmx_min"),
    ("CTRANK_EPS", "TCMX_EPS"),
    ("ctrank_eps", "tcmx_eps"),
    ("TF_CTRANKS", "TF_TCMXS"),
    ("_CTRANKS", "_TCMXS"),
    ("CTRANKS", "TCMXS"),
    ("CTRANK", "TCMX"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTRANKHTF":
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
    'NEXT_FAMILY = "body-span-ratio-shock-htf"',
    'NEXT_FAMILY = "range-tick-median-cross-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-ratio-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-median-cross-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = body-span-ratio-shock-htf",
    "  - Next shortest non-paused mechanism = range-tick-median-cross-htf",
)
if "CLOSE_TICK_RANK_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_TICK_RANK_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _spearman\(.*?\n    return tcmx_z, tcmx_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tcmx_z_level(
    bars: np.ndarray,
    look: int,
    tcmx_eps: float = TCMX_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-close median cross: sign(sum Δc) × fraction of same-direction median crosses.

    A bar counts when close and tick_volume both cross their window medians
    and the two crosses have the same sign.
    tcmx_z=z(signed cross fraction); level=mean(cross fraction).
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
        cmed = float(np.median(cw))
        tmed = float(np.median(tw))
        hits = 0
        denom = max(look - 1, 1)
        for k in range(1, look):
            c0 = float(cw[k - 1]) - cmed
            c1 = float(cw[k]) - cmed
            t0 = float(tw[k - 1]) - tmed
            t1 = float(tw[k]) - tmed
            if (
                abs(c0) <= float(tcmx_eps)
                or abs(c1) <= float(tcmx_eps)
                or abs(t0) <= float(tcmx_eps)
                or abs(t1) <= float(tcmx_eps)
            ):
                continue
            if (c0 > 0.0) == (c1 > 0.0) or (t0 > 0.0) == (t1 > 0.0):
                continue
            cdir = 1.0 if c1 > 0.0 else -1.0
            tdir = 1.0 if t1 > 0.0 else -1.0
            if cdir == tdir:
                hits += 1
        frac = float(hits) / float(denom)
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(frac) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * frac
        level_raw[i] = frac
    tcmx_z = rolling_zscore(signed, look)
    tcmx_level = rolling_mean(level_raw, look)
    return tcmx_z, tcmx_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-close median cross: sign(sum Δc) × fraction of bars where close and tick_volume cross their window medians in the same direction.
  - Arm |tcmx_z|≥Z_HI ∧ level≥TCMX_FLOOR → Clear/Fail/Both.
  - Cross event, not Spearman rank and not body-share shock.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TCMX_FLOOR = 0.30  # mean close-tick rank floor",
    "TCMX_FLOOR = 0.30  # mean tick-close median-cross floor; lock after probe",
)
s = s.replace(
    '"""Close-tick-rank Clear/Fail."""',
    '"""Tick-close-median-cross Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_close_median_cross_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_close_median_cross_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_close_median_cross_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tcmx files")
print("preserved", preserve)
