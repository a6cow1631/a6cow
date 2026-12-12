"""Generate tick-volume-up-share-htf from tick-volume-change relative size.

Sign(window close displacement) × fraction of consecutive look-window
pairs where tick volume rises. Not #1095 rise-fall, not relative size,
and not a wick, body, or shadow coupling.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_relative_size_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_relative_size_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_relative_size_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcrs_z_level|is_tvcrs_arm|tvcrs_.*|TVCRS_.*|TVCRS|TF_TVCRS|_TVCRS.*|TVCRSHTF|THICK_EDGE_TVCRSHTF.*|Tvcrs.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Rr][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCRS" in tok or "tvcrs" in tok or "Tvcrs" in tok:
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
    "TVCRSHTF": "@@XXTVCRSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcrs_z_level", "compute_tvus_z_level"),
    (
        "assert_tick_volume_change_relative_size_htf_geometry",
        "assert_tick_volume_up_share_htf_geometry",
    ),
    (
        "register_tick_volume_change_relative_size_htf_runners",
        "register_tick_volume_up_share_htf_runners",
    ),
    (
        "strat_tick_volume_change_relative_size_htf",
        "strat_tick_volume_up_share_htf",
    ),
    ("is_tvcrs_arm", "is_tvus_arm"),
    (
        "tick_volume_change_relative_size_htf",
        "tick_volume_up_share_htf",
    ),
    (
        "tick-volume-change-relative-size-htf",
        "tick-volume-up-share-htf",
    ),
    (
        "tick-volume-change-relative-size",
        "tick-volume-up-share",
    ),
    (
        "Tick-Volume-Change-Relative-Size",
        "Tick-Volume-Up-Share",
    ),
    ("@@XXTVCRSHTF@@", "TVUSHTF"),
    ("TvcrsFail", "TvusFail"),
    ("TvcrsClear", "TvusClear"),
    ("Tvcrs@@XXBTH@@", "Tvus@@XXBTH@@"),
    ("TvcrsMin", "TvusMin"),
    ("Tvcrs", "Tvus"),
    ("tvcrs_z", "tvus_z"),
    ("tvcrs_level", "tvus_level"),
    ("tvcrs_floor", "tvus_floor"),
    ("TVCRS_FLOOR", "TVUS_FLOOR"),
    ("TVCRS_MIN", "TVUS_MIN"),
    ("tvcrs_min", "tvus_min"),
    ("TVCRS_EPS", "TVUS_EPS"),
    ("tvcrs_eps", "tvus_eps"),
    ("TF_TVCRS", "TF_TVUS"),
    ("_TVCRS", "_TVUS"),
    ("TVCRS", "TVUS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCRSHTF":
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
    'NEXT_FAMILY = "tick-volume-up-share-htf"',
    'NEXT_FAMILY = "tick-volume-up-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-up-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-up-run-htf"',
)
if "TICK_VOLUME_CHANGE_RELATIVE_SIZE_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_RELATIVE_SIZE_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvus_z_level\(.*?\n    return tvus_z, tvus_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvus_z_level(
    bars: np.ndarray,
    look: int,
    tvus_eps: float = TVUS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume up-share: sign(window close displacement) ×
    fraction of consecutive look-window pairs where tick volume rises.

    tvus_z=z(signed up-share); level=mean(up-share).
    Not sealed #1095 rise-fall. Not a tick-volume change relative
    size. Not odd share, even share, modulo residue, or flat share.
    Not a wick, body, or shadow coupling.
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
        ups = 0
        tot = 0
        vmax = 0.0
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            tot += 1
            if float(b) > float(vmax):
                vmax = float(b)
            if float(b) > float(a):
                ups += 1
        if tot < 3:
            continue
        if vmax <= float(tvus_eps):
            continue
        share = float(ups) / float(tot)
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
    tvus_z = rolling_zscore(signed, look)
    tvus_level = rolling_mean(level_raw, look)
    return tvus_z, tvus_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume up-share: sign(window close displacement) ×
    fraction of consecutive look-window pairs where tick volume rises.
  - Arm |tvus_z|≥Z_HI ∧ level≥TVUS_FLOOR → Clear/Fail/Both.
  - Not sealed #1095 rise-fall. Not relative size. Not odd share,
    even share, modulo residue, or flat share. Not a wick, body,
    or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × look-window mean of absolute tick-volume change divided by the bar tick count",
    "Signal: sign(window close displacement) × fraction of consecutive look-window pairs where tick volume rises",
)
v = v.replace(
    "Setup: |tvus_z|≥Z_HI ∧ mean tick-volume-change relative size≥TVUS_FLOOR ×TvusMin → Clear/Fail/Both",
    "Setup: |tvus_z|≥Z_HI ∧ mean tick-volume up-share≥TVUS_FLOOR ×TvusMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-up-share-htf",
    "Next shortest non-paused mechanism = tick-volume-up-run-htf",
)

s = s.replace(
    "TVUS_FLOOR = 0.30  # mean tick-volume-change relative size floor; near EURUSD median ~0.305",
    "TVUS_FLOOR = 0.45  # mean tick-volume up-share floor; near EURUSD median ~0.449",
)
s = s.replace(
    'raise RuntimeError("tvus_floor must stay locked at 0.30")',
    'raise RuntimeError("tvus_floor must stay locked at 0.45")',
)
s = s.replace(
    "if abs(TVUS_FLOOR - 0.30) > 1e-12:",
    "if abs(TVUS_FLOOR - 0.45) > 1e-12:",
)
s = s.replace(
    '"""Tick-volume-change-relative-size Clear/Fail."""',
    '"""Tick-volume-up-share Clear/Fail."""',
)
s = s.replace(
    "if not is_tvus_arm(2.0, 0.66, 1.5, 0.66):",
    "if not is_tvus_arm(2.0, 0.45, 1.5, 0.45):",
)
s = s.replace(
    "if is_tvus_arm(2.0, 0.10, 1.5, 0.66):",
    "if is_tvus_arm(2.0, 0.10, 1.5, 0.45):",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_up_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_up_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_up_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvus files")
print("preserved", preserve)
