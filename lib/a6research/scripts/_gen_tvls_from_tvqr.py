"""Generate tick-volume-late-share-htf from tick-volume-quiet-run-htf.

Tick-volume late share: sign(window close displacement) × share of window
tick volume sitting on the later half of the look window. Not a quiet-volume
run length, not tick-volume persistence, and not a close-step volume share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_quiet_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_quiet_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_quiet_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvqr_z_level|is_tvqr_arm|tvqr_.*|TVQR_.*|TVQRS|TF_TVQRS|_TVQRS.*|TVQRHTF|THICK_EDGE_TVQRHTF.*|Tvqr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Qq][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVQR" in tok or "tvqr" in tok or "Tvqr" in tok:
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
    "TVQRHTF": "@@XXTVQRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvqr_z_level", "compute_tvls_z_level"),
    (
        "assert_tick_volume_quiet_run_htf_geometry",
        "assert_tick_volume_late_share_htf_geometry",
    ),
    (
        "register_tick_volume_quiet_run_htf_runners",
        "register_tick_volume_late_share_htf_runners",
    ),
    ("strat_tick_volume_quiet_run_htf", "strat_tick_volume_late_share_htf"),
    ("is_tvqr_arm", "is_tvls_arm"),
    ("tick_volume_quiet_run_htf", "tick_volume_late_share_htf"),
    ("tick-volume-quiet-run-htf", "tick-volume-late-share-htf"),
    ("tick-volume-quiet-run", "tick-volume-late-share"),
    ("Tick-Volume-Quiet-Run", "Tick-Volume-Late-Share"),
    ("@@XXTVQRHTF@@", "TVLSHTF"),
    ("TvqrFail", "TvlsFail"),
    ("TvqrClear", "TvlsClear"),
    ("Tvqr@@XXBTH@@", "Tvls@@XXBTH@@"),
    ("TvqrMin", "TvlsMin"),
    ("Tvqr", "Tvls"),
    ("tvqr_z", "tvls_z"),
    ("tvqr_level", "tvls_level"),
    ("tvqr_floor", "tvls_floor"),
    ("TVQR_FLOOR", "TVLS_FLOOR"),
    ("TVQR_MIN", "TVLS_MIN"),
    ("tvqr_min", "tvls_min"),
    ("TVQR_EPS", "TVLS_EPS"),
    ("tvqr_eps", "tvls_eps"),
    ("TF_TVQRS", "TF_TVLSS"),
    ("_TVQRS", "_TVLSS"),
    ("TVQRS", "TVLSS"),
    ("TVQR", "TVLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVQRHTF":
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
    'NEXT_FAMILY = "close-median-revisit-count-htf"',
    'NEXT_FAMILY = "close-path-half-timing-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-median-revisit-count-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-path-half-timing-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-median-revisit-count-htf",
    "  - Next shortest non-paused mechanism = close-path-half-timing-htf",
)
if "TICK_VOLUME_QUIET_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_QUIET_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvls_z_level\(.*?\n    return tvls_z, tvls_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvls_z_level(
    bars: np.ndarray,
    look: int,
    tvls_eps: float = TVLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume late share: sign(window close displacement) × share of
    window tick volume sitting on the later half of the look window.

    tvls_z=z(signed late share); level=mean(late share).
    Not a quiet-volume run length. Not a close-step volume share.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look), 2)
    half = span // 2
    late0 = span - half
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        total = 0.0
        late = 0.0
        for k, j in enumerate(range(j0, i + 1)):
            vol = tv[j]
            if not np.isfinite(vol):
                continue
            w = float(vol)
            if w < 0.0:
                w = 0.0
            total += w
            if k >= late0:
                late += w
        if total <= float(tvls_eps):
            continue
        frac = late / total
        if frac < 0.0:
            frac = 0.0
        if frac > 1.0:
            frac = 1.0
        signed[i] = side * frac
        level_raw[i] = frac
    tvls_z = rolling_zscore(signed, look)
    tvls_level = rolling_mean(level_raw, look)
    return tvls_z, tvls_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume late share: sign(window close displacement) × share of window
    tick volume sitting on the later half of the look window.
  - Arm |tvls_z|≥Z_HI ∧ level≥TVLS_FLOOR → Clear/Fail/Both.
  - Late volume mass. Not a quiet-volume run length. Not tick-volume persistence.
    Not a close-step volume share. Not a location inside a bar.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVLS_FLOOR = 0.22  # mean tick-volume-quiet-run floor; near XAUUSD median ~0.23",
    "TVLS_FLOOR = 0.52  # mean tick-volume-late-share floor; lock after probe",
)
s = s.replace(
    '"""Tick-volume-quiet-run Clear/Fail."""',
    '"""Tick-volume-late-share Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_late_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_late_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_late_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvls files")
print("preserved", preserve)
