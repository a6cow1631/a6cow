"""Generate tick-volume-change-size-skew-htf from size-dispersion.

Tick-volume change-size skew: sign(window close displacement) × bounded
skewness of look-window absolute tick-volume changes. Not volume-level skew,
not size dispersion, not size rank, and not expand-share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_size_dispersion_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_size_dispersion_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_size_dispersion_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsd_z_level|is_tvcsd_arm|tvcsd_.*|TVCSD_.*|TVCSD|TF_TVCSD|_TVCSD.*|TVCSDHTF|THICK_EDGE_TVCSDHTF.*|Tvcsd.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Dd][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSD" in tok or "tvcsd" in tok or "Tvcsd" in tok:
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
    "TVCSDHTF": "@@XXTVCSDHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsd_z_level", "compute_tvcsk_z_level"),
    (
        "assert_tick_volume_change_size_dispersion_htf_geometry",
        "assert_tick_volume_change_size_skew_htf_geometry",
    ),
    (
        "register_tick_volume_change_size_dispersion_htf_runners",
        "register_tick_volume_change_size_skew_htf_runners",
    ),
    (
        "strat_tick_volume_change_size_dispersion_htf",
        "strat_tick_volume_change_size_skew_htf",
    ),
    ("is_tvcsd_arm", "is_tvcsk_arm"),
    ("tick_volume_change_size_dispersion_htf", "tick_volume_change_size_skew_htf"),
    ("tick-volume-change-size-dispersion-htf", "tick-volume-change-size-skew-htf"),
    ("tick-volume-change-size-dispersion", "tick-volume-change-size-skew"),
    ("Tick-Volume-Change-Size-Dispersion", "Tick-Volume-Change-Size-Skew"),
    ("@@XXTVCSDHTF@@", "TVCSKHTF"),
    ("TvcsdFail", "TvcskFail"),
    ("TvcsdClear", "TvcskClear"),
    ("Tvcsd@@XXBTH@@", "Tvcsk@@XXBTH@@"),
    ("TvcsdMin", "TvcskMin"),
    ("Tvcsd", "Tvcsk"),
    ("tvcsd_z", "tvcsk_z"),
    ("tvcsd_level", "tvcsk_level"),
    ("tvcsd_floor", "tvcsk_floor"),
    ("TVCSD_FLOOR", "TVCSK_FLOOR"),
    ("TVCSD_MIN", "TVCSK_MIN"),
    ("tvcsd_min", "tvcsk_min"),
    ("TVCSD_EPS", "TVCSK_EPS"),
    ("tvcsd_eps", "tvcsk_eps"),
    ("TF_TVCSD", "TF_TVCSK"),
    ("_TVCSD", "_TVCSK"),
    ("TVCSD", "TVCSK"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSDHTF":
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
    'NEXT_FAMILY = "tick-volume-change-expand-share-htf"',
    'NEXT_FAMILY = "tick-volume-change-size-kurtosis-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-expand-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-size-kurtosis-htf"',
)
if "TICK_VOLUME_CHANGE_SIZE_DISPERSION_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIZE_DISPERSION_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsk_z_level\(.*?\n    return tvcsk_z, tvcsk_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcsk_z_level(
    bars: np.ndarray,
    look: int,
    tvcsk_eps: float = TVCSK_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-size skew: sign(window close displacement) ×
    bounded skewness of look-window absolute tick-volume changes.

    level = abs(skew) / (1 + abs(skew)).
    tvcsk_z=z(signed level); level=mean(bounded skew).
    Not volume-level skew. Not size dispersion. Not a rank of the latest
    volume-change size. Not expand-share. Not close-step change-size skew.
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
        changes = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            changes.append(abs(float(b) - float(a)))
        if len(changes) < 4:
            continue
        arr = np.asarray(changes, dtype=np.float64)
        mu = float(np.mean(arr))
        if mu <= float(tvcsk_eps):
            continue
        sd = float(np.std(arr, ddof=1))
        if not np.isfinite(sd) or sd <= float(tvcsk_eps):
            continue
        m3 = float(np.mean((arr - mu) ** 3))
        skew = m3 / (sd ** 3)
        if not np.isfinite(skew):
            continue
        level = abs(skew) / (1.0 + abs(skew))
        if level < 0.0:
            level = 0.0
        if level > 1.0:
            level = 1.0
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * level
        level_raw[i] = level
    tvcsk_z = rolling_zscore(signed, look)
    tvcsk_level = rolling_mean(level_raw, look)
    return tvcsk_z, tvcsk_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-size skew: sign(window close displacement) ×
    bounded skewness of look-window absolute tick-volume changes.
  - Arm |tvcsk_z|≥Z_HI ∧ level≥TVCSK_FLOOR → Clear/Fail/Both.
  - Distribution skew of volume-change sizes. Not volume-level skew.
    Not size dispersion. Not a rank of the latest volume-change size.
    Not expand-share. Not close-step change-size skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × coefficient of variation of look-window absolute tick-volume changes",
    "Signal: sign(window close displacement) × bounded skewness of look-window absolute tick-volume changes",
)
v = v.replace(
    "Setup: |tvcsk_z|≥Z_HI ∧ mean volume-change size dispersion≥TVCSK_FLOOR ×TvcskMin → Clear/Fail/Both",
    "Setup: |tvcsk_z|≥Z_HI ∧ mean volume-change size skew≥TVCSK_FLOOR ×TvcskMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-expand-share-htf",
    "Next shortest non-paused mechanism = tick-volume-change-size-kurtosis-htf",
)

s = s.replace(
    "TVCSK_FLOOR = 0.95  # mean tick-volume change-size dispersion floor; near median ~0.95",
    "TVCSK_FLOOR = 0.70  # mean tick-volume change-size skew floor; placeholder until probe",
)
s = s.replace(
    '"""Tick-volume-change-size-dispersion Clear/Fail."""',
    '"""Tick-volume-change-size-skew Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_size_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_size_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_tick_volume_change_size_skew_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote tvcsk files")
print("preserved", preserve)
