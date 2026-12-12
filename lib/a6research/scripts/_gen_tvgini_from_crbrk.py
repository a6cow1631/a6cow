"""Generate tick-volume-gini-htf from close-range-break-count-htf.

Tick-volume Gini: sign(sum Δc) × Gini concentration of tick_volume over the
look window. Concentration, not Δ² volume acceleration and not a break count.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_range_break_count_htf_strats_v1.py",
    ROOT / "lib/a6research/close_range_break_count_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_range_break_count_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_crbrk_z_level|is_crbrk_arm|crbrk_.*|CRBRK_.*|CRBRKS|TF_CRBRKS|_CRBRKS.*|CRBRKHTF|THICK_EDGE_CRBRKHTF.*|Crbrk.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Rr][Bb][Rr][Kk][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CRBRK" in tok or "crbrk" in tok or "Crbrk" in tok:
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
    "CRBRKHTF": "@@XXCRBRKHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_crbrk_z_level", "compute_tvgini_z_level"),
    (
        "assert_close_range_break_count_htf_geometry",
        "assert_tick_volume_gini_htf_geometry",
    ),
    (
        "register_close_range_break_count_htf_runners",
        "register_tick_volume_gini_htf_runners",
    ),
    ("strat_close_range_break_count_htf", "strat_tick_volume_gini_htf"),
    ("is_crbrk_arm", "is_tvgini_arm"),
    ("close_range_break_count_htf", "tick_volume_gini_htf"),
    ("close-range-break-count-htf", "tick-volume-gini-htf"),
    ("close-range-break-count", "tick-volume-gini"),
    ("Close-Range-Break-Count", "Tick-Volume-Gini"),
    ("@@XXCRBRKHTF@@", "TVGINIHTF"),
    ("CrbrkFail", "TvginiFail"),
    ("CrbrkClear", "TvginiClear"),
    ("Crbrk@@XXBTH@@", "Tvgini@@XXBTH@@"),
    ("CrbrkMin", "TvginiMin"),
    ("Crbrk", "Tvgini"),
    ("crbrk_z", "tvgini_z"),
    ("crbrk_level", "tvgini_level"),
    ("crbrk_floor", "tvgini_floor"),
    ("CRBRK_FLOOR", "TVGINI_FLOOR"),
    ("CRBRK_MIN", "TVGINI_MIN"),
    ("crbrk_min", "tvgini_min"),
    ("CRBRK_EPS", "TVGINI_EPS"),
    ("crbrk_eps", "tvgini_eps"),
    ("TF_CRBRKS", "TF_TVGINIS"),
    ("_CRBRKS", "_TVGINIS"),
    ("CRBRKS", "TVGINIS"),
    ("CRBRK", "TVGINI"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CRBRKHTF":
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
    'NEXT_FAMILY = "wick-body-cross-htf"',
    'NEXT_FAMILY = "range-gini-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-body-cross-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-gini-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = wick-body-cross-htf",
    "  - Next shortest non-paused mechanism = range-gini-htf",
)
if "CLOSE_RANGE_BREAK_COUNT_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_RANGE_BREAK_COUNT_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvgini_z_level\(.*?\n    return tvgini_z, tvgini_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def _gini(vals: np.ndarray) -> float:
    x = np.asarray(vals, dtype=np.float64)
    x = x[np.isfinite(x)]
    n = int(x.size)
    if n <= 1:
        return float("nan")
    x = np.sort(np.maximum(x, 0.0))
    total = float(np.sum(x))
    if total <= 0.0:
        return 0.0
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float((2.0 * np.sum(idx * x) / (n * total)) - (n + 1.0) / n)


def compute_tvgini_z_level(
    bars: np.ndarray,
    look: int,
    tvgini_eps: float = TVGINI_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume Gini: sign(sum Δc) × Gini of tick_volume over the look window.

    tvgini_z=z(signed gini); level=mean(gini).
    Concentration. Distinct from Δ² log(tick_volume).
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.zeros(n, dtype=np.float64)
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        g = _gini(tv[j0 : i + 1])
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(g) or not np.isfinite(net):
            continue
        if g < 0.0:
            g = 0.0
        signed[i] = (1.0 if net >= 0.0 else -1.0) * g
        level_raw[i] = g
    tvgini_z = rolling_zscore(signed, look)
    tvgini_level = rolling_mean(level_raw, look)
    return tvgini_z, tvgini_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume Gini: sign(sum Δc) × Gini concentration of tick_volume
    over the look window.
  - Arm |tvgini_z|≥Z_HI ∧ level≥TVGINI_FLOOR → Clear/Fail/Both.
  - Concentration. Distinct from Δ² log(tick_volume).
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVGINI_FLOOR = 0.15  # mean close-range-break-count floor",
    "TVGINI_FLOOR = 0.15  # mean tick-volume-gini floor; lock after probe",
)
s = s.replace(
    '"""Close-range-break-count Clear/Fail."""',
    '"""Tick-volume-gini Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_gini_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_gini_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_gini_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvgini files")
print("preserved", preserve)
