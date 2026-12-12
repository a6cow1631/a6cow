"""Generate tick-volume-abs-change-rise-share-htf from sealed change-sign-flip-run.

Sign(window close displacement) × fraction of pairs where the absolute
tick-volume change rises. Uses first differences of tick volume, not the
volume level. Not sealed #1125 signed change-rise-share. Not sealed
size rank or size memory. Not a banned share or a held counter.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_sign_flip_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_sign_flip_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_sign_flip_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsfr_z_level|is_tvcsfr_arm|tvcsfr_.*|TVCSFR_.*|TVCSFR|TF_TVCSFR|_TVCSFR.*|TVCSFRHTF|THICK_EDGE_TVCSFRHTF.*|Tvcsfr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Ff][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSFR" in tok or "tvcsfr" in tok or "Tvcsfr" in tok:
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
    "TVCSFRHTF": "@@XXTVCSFRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsfr_z_level", "compute_tvacrs_z_level"),
    (
        "assert_tick_volume_change_sign_flip_run_htf_geometry",
        "assert_tick_volume_abs_change_rise_share_htf_geometry",
    ),
    (
        "register_tick_volume_change_sign_flip_run_htf_runners",
        "register_tick_volume_abs_change_rise_share_htf_runners",
    ),
    (
        "strat_tick_volume_change_sign_flip_run_htf",
        "strat_tick_volume_abs_change_rise_share_htf",
    ),
    ("is_tvcsfr_arm", "is_tvacrs_arm"),
    (
        "tick_volume_change_sign_flip_run_htf",
        "tick_volume_abs_change_rise_share_htf",
    ),
    (
        "tick-volume-change-sign-flip-run-htf",
        "tick-volume-abs-change-rise-share-htf",
    ),
    (
        "tick-volume-change-sign-flip-run",
        "tick-volume-abs-change-rise-share",
    ),
    (
        "Tick-Volume-Change-Sign-Flip-Run",
        "Tick-Volume-Abs-Change-Rise-Share",
    ),
    ("@@XXTVCSFRHTF@@", "TVACRSHTF"),
    ("TvcsfrFail", "TvacrsFail"),
    ("TvcsfrClear", "TvacrsClear"),
    ("Tvcsfr@@XXBTH@@", "Tvacrs@@XXBTH@@"),
    ("TvcsfrMin", "TvacrsMin"),
    ("Tvcsfr", "Tvacrs"),
    ("tvcsfr_z", "tvacrs_z"),
    ("tvcsfr_level", "tvacrs_level"),
    ("tvcsfr_floor", "tvacrs_floor"),
    ("TVCSFR_FLOOR", "TVACRS_FLOOR"),
    ("TVCSFR_MIN", "TVACRS_MIN"),
    ("tvcsfr_min", "tvacrs_min"),
    ("TVCSFR_EPS", "TVACRS_EPS"),
    ("tvcsfr_eps", "tvacrs_eps"),
    ("TF_TVCSFR", "TF_TVACRS"),
    ("_TVCSFR", "_TVACRS"),
    ("TVCSFR", "TVACRS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSFRHTF":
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
    'NEXT_FAMILY = "tick-volume-change-flip-share-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-rise-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flip-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-rise-run-htf"',
)
if "TICK_VOLUME_CHANGE_SIGN_FLIP_RUN_PASS_BELOW = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIGN_FLIP_RUN_PASS_BELOW = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacrs_z_level\(.*?\n    return tvacrs_z, tvacrs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacrs_z_level(
    bars: np.ndarray,
    look: int,
    tvacrs_eps: float = TVACRS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-rise-share: sign(window close displacement) ×
    fraction of pairs where the absolute tick-volume change rises.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. An absolute-change rise is
    |Δtv[j]| > |Δtv[j−1]|. This is not a rise of the signed change
    series. Signed change-rise-share is sealed #1125.

    tvacrs_z=z(signed abs-change-rise-share); level=mean(abs-change-rise-share).
    Not sealed #1125 change-rise-share. Not sealed size rank or size
    memory. Not sealed #1127 change-sign-flip-run. Not sealed
    change-sign persist. Not change-nonzero-share, zero-share,
    change-flip-share, change-zero-run, change-flat-run,
    change-fall-share, down-share, odd share, even share, modulo
    residue, or flat share.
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
        tot = 0
        dmax = 0.0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (
                np.isfinite(a) and np.isfinite(b) and np.isfinite(c)
            ):
                continue
            prev = abs(float(b) - float(a))
            cur = abs(float(c) - float(b))
            tot += 1
            if cur > float(dmax):
                dmax = cur
            if cur > prev + float(tvacrs_eps):
                hits += 1
        if tot < 3:
            continue
        if dmax <= float(tvacrs_eps):
            continue
        share = float(hits) / float(tot)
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
    tvacrs_z = rolling_zscore(signed, look)
    tvacrs_level = rolling_mean(level_raw, look)
    return tvacrs_z, tvacrs_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-rise-share: sign(window close displacement) ×
    fraction of pairs where the absolute tick-volume change rises.
    Change series = first difference of tick volume, not the volume
    level. An absolute-change rise is |Δtv[j]| > |Δtv[j−1]|.
  - Arm |tvacrs_z|≥Z_HI ∧ level≥TVACRS_FLOOR → Clear/Fail/Both.
  - Not sealed #1125 signed change-rise-share. Not sealed size rank
    or size memory. Not sealed #1127. Not sealed change-sign persist.
    Not change-nonzero-share, zero-share, change-flip-share,
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive run of opposite nonzero signs of the tick-volume change series, divided by look length",
    "Signal: sign(window close displacement) × fraction of pairs where the absolute tick-volume change rises",
)
v = v.replace(
    "Setup: |tvacrs_z|≥Z_HI ∧ mean tick-volume change-sign-flip-run≥TVACRS_FLOOR ×TvacrsMin → Clear/Fail/Both",
    "Setup: |tvacrs_z|≥Z_HI ∧ mean tick-volume abs-change-rise-share≥TVACRS_FLOOR ×TvacrsMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-flip-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-rise-run-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-rise-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-rise-run-htf",
)

s = s.replace(
    '"""Tick-volume-change-sign-flip-run Clear/Fail."""',
    '"""Tick-volume-abs-change-rise-share Clear/Fail."""',
)

s = s.replace(
    "TVACRS_FLOOR = 0.12  # mean tick-volume change-sign-flip-run floor; near EURUSD median ~0.118",
    "TVACRS_FLOOR = 0.49  # mean tick-volume abs-change-rise-share floor; near EURUSD median ~0.487",
)
s = s.replace(
    "TVACRS_FLOOR = 0.12  # mean tick-volume abs-change-rise-share floor; near EURUSD median ~0.118",
    "TVACRS_FLOOR = 0.49  # mean tick-volume abs-change-rise-share floor; near EURUSD median ~0.487",
)
s = s.replace(
    "if not is_tvacrs_arm(2.0, 0.20, 1.5, 0.12):",
    "if not is_tvacrs_arm(2.0, 0.60, 1.5, 0.49):",
)
s = s.replace(
    "if is_tvacrs_arm(2.0, 0.04, 1.5, 0.12):",
    "if is_tvacrs_arm(2.0, 0.20, 1.5, 0.49):",
)
s = s.replace(
    "if abs(TVACRS_FLOOR - 0.12) > 1e-12:",
    "if abs(TVACRS_FLOOR - 0.49) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacrs_floor must stay locked at 0.12")',
    'raise RuntimeError("tvacrs_floor must stay locked at 0.49")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_rise_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_rise_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_rise_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacrs files")
print("preserved", preserve)
