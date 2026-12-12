"""Generate tick-volume-quiet-run-htf from close-aligned-volume-share-htf.

Tick-volume quiet run: sign(window close displacement) × longest consecutive
run of bars whose tick volume sits below the window median tick volume,
divided by the look length. Not a close-step volume share, not aligned
volume share, and not a location inside a bar.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_aligned_volume_share_htf_strats_v1.py",
    ROOT / "lib/a6research/close_aligned_volume_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_aligned_volume_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_cavs_z_level|is_cavs_arm|cavs_.*|CAVS_.*|CAVSS|TF_CAVSS|_CAVSS.*|CAVSHTF|THICK_EDGE_CAVSHTF.*|Cavs.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Aa][Vv][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CAVS" in tok or "cavs" in tok or "Cavs" in tok:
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
    "CAVSHTF": "@@XXCAVSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cavs_z_level", "compute_tvqr_z_level"),
    (
        "assert_close_aligned_volume_share_htf_geometry",
        "assert_tick_volume_quiet_run_htf_geometry",
    ),
    (
        "register_close_aligned_volume_share_htf_runners",
        "register_tick_volume_quiet_run_htf_runners",
    ),
    ("strat_close_aligned_volume_share_htf", "strat_tick_volume_quiet_run_htf"),
    ("is_cavs_arm", "is_tvqr_arm"),
    ("close_aligned_volume_share_htf", "tick_volume_quiet_run_htf"),
    ("close-aligned-volume-share-htf", "tick-volume-quiet-run-htf"),
    ("close-aligned-volume-share", "tick-volume-quiet-run"),
    ("Close-Aligned-Volume-Share", "Tick-Volume-Quiet-Run"),
    ("@@XXCAVSHTF@@", "TVQRHTF"),
    ("CavsFail", "TvqrFail"),
    ("CavsClear", "TvqrClear"),
    ("Cavs@@XXBTH@@", "Tvqr@@XXBTH@@"),
    ("CavsMin", "TvqrMin"),
    ("Cavs", "Tvqr"),
    ("cavs_z", "tvqr_z"),
    ("cavs_level", "tvqr_level"),
    ("cavs_floor", "tvqr_floor"),
    ("CAVS_FLOOR", "TVQR_FLOOR"),
    ("CAVS_MIN", "TVQR_MIN"),
    ("cavs_min", "tvqr_min"),
    ("CAVS_EPS", "TVQR_EPS"),
    ("cavs_eps", "tvqr_eps"),
    ("TF_CAVSS", "TF_TVQRS"),
    ("_CAVSS", "_TVQRS"),
    ("CAVSS", "TVQRS"),
    ("CAVS", "TVQR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CAVSHTF":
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
    'NEXT_FAMILY = "close-volume-lag-share-htf"',
    'NEXT_FAMILY = "tick-volume-loud-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-volume-lag-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-loud-run-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-volume-lag-share-htf",
    "  - Next shortest non-paused mechanism = tick-volume-loud-run-htf",
)
if "CLOSE_ALIGNED_VOLUME_SHARE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_ALIGNED_VOLUME_SHARE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvqr_z_level\(.*?\n    return tvqr_z, tvqr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvqr_z_level(
    bars: np.ndarray,
    look: int,
    tvqr_eps: float = TVQR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume quiet run: sign(window close displacement) × longest
    consecutive run of below-median tick volume, divided by look length.

    tvqr_z=z(signed run share); level=mean(run share).
    Not a close-step volume share. Not a location inside a bar.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    span = max(int(look), 1)
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        vols = []
        for j in range(j0, i + 1):
            vol = tv[j]
            if np.isfinite(vol):
                vols.append(float(vol))
        if not vols:
            continue
        med = float(np.median(np.asarray(vols, dtype=np.float64)))
        best = 0
        run = 0
        for j in range(j0, i + 1):
            vol = tv[j]
            if np.isfinite(vol) and float(vol) + float(tvqr_eps) < med:
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        frac = float(best) / float(span)
        if frac < 0.0:
            frac = 0.0
        if frac > 1.0:
            frac = 1.0
        signed[i] = side * frac
        level_raw[i] = frac
    tvqr_z = rolling_zscore(signed, look)
    tvqr_level = rolling_mean(level_raw, look)
    return tvqr_z, tvqr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume quiet run: sign(window close displacement) × longest consecutive
    run of bars whose tick volume sits below the window median, divided by look.
  - Arm |tvqr_z|≥Z_HI ∧ level≥TVQR_FLOOR → Clear/Fail/Both.
  - Quiet-volume run length. Not a close-step volume share. Not aligned volume
    share. Not a high-volume path split. Not a location inside a bar.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TVQR_FLOOR = 0.57  # mean close-aligned-volume-share floor; near median ~0.57",
    "TVQR_FLOOR = 0.20  # mean tick-volume-quiet-run floor; lock after probe",
)
s = s.replace(
    '"""Close-aligned-volume-share Clear/Fail."""',
    '"""Tick-volume-quiet-run Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_quiet_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_quiet_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_quiet_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvqr files")
print("preserved", preserve)
