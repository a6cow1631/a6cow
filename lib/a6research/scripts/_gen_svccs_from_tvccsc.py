"""Generate signed-volume-change-close-step-htf from absolute coupling.

Sign(window close displacement) × Pearson correlation of contemporaneous
look-window signed tick-volume changes and signed close steps.
Not absolute-size coupling, not sign agreement, and not a lag of the sealed coupling.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_close_step_coupling_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_close_step_coupling_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_close_step_coupling_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvccsc_z_level|is_tvccsc_arm|tvccsc_.*|TVCCSC_.*|TVCCSC|TF_TVCCSC|_TVCCSC.*|TVCCSCHTF|THICK_EDGE_TVCCSCHTF.*|Tvccsc.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Cc][Ss][Cc][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCCSC" in tok or "tvccsc" in tok or "Tvccsc" in tok:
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
    "TVCCSCHTF": "@@XXTVCCSCHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvccsc_z_level", "compute_svccs_z_level"),
    (
        "assert_tick_volume_change_close_step_coupling_htf_geometry",
        "assert_signed_volume_change_close_step_htf_geometry",
    ),
    (
        "register_tick_volume_change_close_step_coupling_htf_runners",
        "register_signed_volume_change_close_step_htf_runners",
    ),
    (
        "strat_tick_volume_change_close_step_coupling_htf",
        "strat_signed_volume_change_close_step_htf",
    ),
    ("is_tvccsc_arm", "is_svccs_arm"),
    (
        "tick_volume_change_close_step_coupling_htf",
        "signed_volume_change_close_step_htf",
    ),
    (
        "tick-volume-change-close-step-coupling-htf",
        "signed-volume-change-close-step-htf",
    ),
    (
        "tick-volume-change-close-step-coupling",
        "signed-volume-change-close-step",
    ),
    (
        "Tick-Volume-Change-Close-Step-Coupling",
        "Signed-Volume-Change-Close-Step",
    ),
    ("@@XXTVCCSCHTF@@", "SVCCSHTF"),
    ("TvccscFail", "SvccsFail"),
    ("TvccscClear", "SvccsClear"),
    ("Tvccsc@@XXBTH@@", "Svccs@@XXBTH@@"),
    ("TvccscMin", "SvccsMin"),
    ("Tvccsc", "Svccs"),
    ("tvccsc_z", "svccs_z"),
    ("tvccsc_level", "svccs_level"),
    ("tvccsc_floor", "svccs_floor"),
    ("TVCCSC_FLOOR", "SVCCS_FLOOR"),
    ("TVCCSC_MIN", "SVCCS_MIN"),
    ("tvccsc_min", "svccs_min"),
    ("TVCCSC_EPS", "SVCCS_EPS"),
    ("tvccsc_eps", "svccs_eps"),
    ("TF_TVCCSC", "TF_SVCCS"),
    ("_TVCCSC", "_SVCCS"),
    ("TVCCSC", "SVCCS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCCSCHTF":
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
    'NEXT_FAMILY = "volume-level-turn-share-htf"',
    'NEXT_FAMILY = "close-step-range-coupling-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-level-turn-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-step-range-coupling-htf"',
)
if "TICK_VOLUME_CHANGE_CLOSE_STEP_COUPLING_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_CLOSE_STEP_COUPLING_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _pearson\(.*?\n    return svccs_z, svccs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    if a.size < 4 or a.size != b.size:
        return float("nan")
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
        return float("nan")
    da = a - float(np.mean(a))
    db = b - float(np.mean(b))
    va = float(np.dot(da, da))
    vb = float(np.dot(db, db))
    if va <= 0.0 or vb <= 0.0:
        return float("nan")
    return float(np.dot(da, db) / np.sqrt(va * vb))


def compute_svccs_z_level(
    bars: np.ndarray,
    look: int,
    svccs_eps: float = SVCCS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed volume-change close-step: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window signed tick-volume
    changes and signed close steps. Level maps (corr+1)/2.

    Uses signed steps. Not absolute-size coupling. Not step-sign agreement.
    Not a lag of the sealed absolute coupling. Not sign persist.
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
        vol_chg = []
        px_chg = []
        for j in range(j0 + 1, i + 1):
            c0 = close[j - 1]
            c1 = close[j]
            a = tv[j - 1]
            b = tv[j]
            if not (
                np.isfinite(c0)
                and np.isfinite(c1)
                and np.isfinite(a)
                and np.isfinite(b)
            ):
                continue
            vol_chg.append(float(b) - float(a))
            px_chg.append(float(c1) - float(c0))
        if len(vol_chg) < 5:
            continue
        vol_arr = np.asarray(vol_chg, dtype=np.float64)
        px_arr = np.asarray(px_chg, dtype=np.float64)
        if float(np.sum(np.abs(vol_arr))) <= float(svccs_eps):
            continue
        if float(np.sum(np.abs(px_arr))) <= float(svccs_eps):
            continue
        corr = _pearson(vol_arr, px_arr)
        if not np.isfinite(corr):
            continue
        if corr < -1.0:
            corr = -1.0
        if corr > 1.0:
            corr = 1.0
        level = (corr + 1.0) / 2.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * level
        level_raw[i] = level
    svccs_z = rolling_zscore(signed, look)
    svccs_level = rolling_mean(level_raw, look)
    return svccs_z, svccs_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed volume-change close-step: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window signed tick-volume
    changes and signed close steps. Level maps (corr+1)/2.
  - Arm |svccs_z|≥Z_HI ∧ level≥SVCCS_FLOOR → Clear/Fail/Both.
  - Signed cross-series coupling. Not absolute-size coupling.
    Not step-sign agreement. Not a lag of the sealed coupling.
    Not sign persist. Not a concentration of one series.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and absolute close steps",
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window signed tick-volume changes and signed close steps",
)
v = v.replace(
    "Setup: |svccs_z|≥Z_HI ∧ mean change-size close-step coupling≥SVCCS_FLOOR ×SvccsMin → Clear/Fail/Both",
    "Setup: |svccs_z|≥Z_HI ∧ mean signed volume-change close-step coupling≥SVCCS_FLOOR ×SvccsMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = volume-level-turn-share-htf",
    "Next shortest non-paused mechanism = close-step-range-coupling-htf",
)

s = s.replace(
    "SVCCS_FLOOR = 0.64  # mean change-size close-step coupling floor; near EURUSD median ~0.64",
    "SVCCS_FLOOR = 0.50  # mean signed volume-change close-step floor; placeholder until probe",
)
s = s.replace(
    '"""Tick-volume-change-close-step-coupling Clear/Fail."""',
    '"""Signed-volume-change-close-step Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_volume_change_close_step_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_volume_change_close_step_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_signed_volume_change_close_step_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote svccs files")
print("preserved", preserve)
