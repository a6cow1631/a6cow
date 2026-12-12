"""Generate tick-volume-change-sign-persist-htf from close-median-time-htf.

Tick-volume change-sign persist: sign(window close displacement) × fraction of
comparable look-window triples where the later tick-volume change keeps the
same nonzero sign as the prior tick-volume change. Not volume-level
autocorrelation and not a comparison of volume-change sign to close-step sign.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/close_median_time_htf_strats_v1.py",
    ROOT / "lib/a6research/close_median_time_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_close_median_time_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_ccmt_z_level|is_ccmt_arm|ccmt_.*|CCMT_.*|CCMT|TF_CCMT|_CCMT.*|CCMTHTF|THICK_EDGE_CCMTHTF.*|Ccmt.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Cc][Cc][Mm][Tt][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "CCMT" in tok or "ccmt" in tok or "Ccmt" in tok:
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
    "CCMTHTF": "@@XXCCMTHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ccmt_z_level", "compute_tvcsp_z_level"),
    (
        "assert_close_median_time_htf_geometry",
        "assert_tick_volume_change_sign_persist_htf_geometry",
    ),
    (
        "register_close_median_time_htf_runners",
        "register_tick_volume_change_sign_persist_htf_runners",
    ),
    ("strat_close_median_time_htf", "strat_tick_volume_change_sign_persist_htf"),
    ("is_ccmt_arm", "is_tvcsp_arm"),
    ("close_median_time_htf", "tick_volume_change_sign_persist_htf"),
    ("close-median-time-htf", "tick-volume-change-sign-persist-htf"),
    ("close-median-time", "tick-volume-change-sign-persist"),
    ("Close-Median-Time", "Tick-Volume-Change-Sign-Persist"),
    ("@@XXCCMTHTF@@", "TVCSPHTF"),
    ("CcmtFail", "TvcspFail"),
    ("CcmtClear", "TvcspClear"),
    ("Ccmt@@XXBTH@@", "Tvcsp@@XXBTH@@"),
    ("CcmtMin", "TvcspMin"),
    ("Ccmt", "Tvcsp"),
    ("ccmt_z", "tvcsp_z"),
    ("ccmt_level", "tvcsp_level"),
    ("ccmt_floor", "tvcsp_floor"),
    ("CCMT_FLOOR", "TVCSP_FLOOR"),
    ("CCMT_MIN", "TVCSP_MIN"),
    ("ccmt_min", "tvcsp_min"),
    ("CCMT_EPS", "TVCSP_EPS"),
    ("ccmt_eps", "tvcsp_eps"),
    ("TF_CCMT", "TF_TVCSP"),
    ("_CCMT", "_TVCSP"),
    ("CCMT", "TVCSP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CCMTHTF":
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
    'NEXT_FAMILY = "close-median-cross-count-htf"',
    'NEXT_FAMILY = "close-step-zero-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-median-cross-count-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-zero-share-htf"',
)
if "CLOSE_MEDIAN_TIME_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "CLOSE_MEDIAN_TIME_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsp_z_level\(.*?\n    return tvcsp_z, tvcsp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcsp_z_level(
    bars: np.ndarray,
    look: int,
    tvcsp_eps: float = TVCSP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-sign persist: sign(window close displacement) ×
    fraction of comparable look-window triples where the later tick-volume
    change keeps the same nonzero sign as the prior tick-volume change.

    tvcsp_z=z(signed persist); level=mean(persist).
    Not volume-level autocorrelation. Not a volume-change versus close-step
    sign comparison. Not a lead or lag of that comparison.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        hits = 0
        comparable = 0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (np.isfinite(a) and np.isfinite(b) and np.isfinite(c)):
                continue
            prev = float(b) - float(a)
            cur = float(c) - float(b)
            if abs(prev) <= float(tvcsp_eps) or abs(cur) <= float(tvcsp_eps):
                continue
            comparable += 1
            if (prev > 0.0 and cur > 0.0) or (prev < 0.0 and cur < 0.0):
                hits += 1
        if comparable < 3:
            continue
        share = float(hits) / float(comparable)
        if not np.isfinite(share):
            continue
        if share < 0.0:
            share = 0.0
        if share > 1.0:
            share = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * share
        level_raw[i] = share
    tvcsp_z = rolling_zscore(signed, look)
    tvcsp_level = rolling_mean(level_raw, look)
    return tvcsp_z, tvcsp_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-sign persist: sign(window close displacement) × fraction
    of comparable look-window triples where the later tick-volume change keeps
    the same nonzero sign as the prior tick-volume change.
  - Arm |tvcsp_z|≥Z_HI ∧ level≥TVCSP_FLOOR → Clear/Fail/Both.
  - Persistence of tick-volume change sign. Not volume-level autocorrelation.
    Not a volume-change versus close-step or absolute-step sign comparison.
    Not a lead or lag of that comparison. Not a window-median-close timing.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × normalized index of the first look-window close nearest the window median close",
    "Signal: sign(window close displacement) × fraction of comparable look-window triples where the later tick-volume change keeps the same nonzero sign as the prior tick-volume change",
)
v = v.replace(
    "Setup: |tvcsp_z|≥Z_HI ∧ mean median-close time≥TVCSP_FLOOR ×TvcspMin → Clear/Fail/Both",
    "Setup: |tvcsp_z|≥Z_HI ∧ mean volume-change sign persist≥TVCSP_FLOOR ×TvcspMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = close-median-cross-count-htf",
    "Next shortest non-paused mechanism = close-step-zero-share-htf",
)

# Floor is locked after the quantile probe. Keep a placeholder that the
# geometry check will be rewritten to the probed value.
s = s.replace(
    "TVCSP_FLOOR = 0.42  # mean close-median-time floor; near median ~0.42",
    "TVCSP_FLOOR = 0.50  # mean tick-volume change-sign persist floor; placeholder until probe",
)
s = s.replace(
    '"""Close-median-time Clear/Fail."""',
    '"""Tick-volume-change-sign-persist Clear/Fail."""',
)
s = s.replace(
    '"""Tick-volume-change-sign-persist Clear/Fail."""',
    '"""Tick-volume-change-sign-persist Clear/Fail."""',
)
# Geometry docstring may have been rewritten by token swap only.
s = s.replace(
    '"""Close-median-time Clear/Fail."""',
    '"""Tick-volume-change-sign-persist Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_sign_persist_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_sign_persist_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_tick_volume_change_sign_persist_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote tvcsp files")
print("preserved", preserve)
