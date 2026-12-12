"""Generate tick-volume-change-sign-flip-run-htf from sealed change-sign-run.

Sign(window close displacement) × longest consecutive run of opposite
nonzero signs of the tick-volume change series, divided by look length.
Uses first differences of tick volume, not the volume level.
Not sealed #1126 change-sign-run, not sealed change-sign persist, not
#1125 change-rise-share, not #1123, and not #1124. Not a flip share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_sign_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_sign_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_sign_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcsnr_z_level|is_tvcsnr_arm|tvcsnr_.*|TVCSNR_.*|TVCSNR|TF_TVCSNR|_TVCSNR.*|TVCSNRHTF|THICK_EDGE_TVCSNRHTF.*|Tvcsnr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Ss][Nn][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCSNR" in tok or "tvcsnr" in tok or "Tvcsnr" in tok:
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
    "TVCSNRHTF": "@@XXTVCSNRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcsnr_z_level", "compute_tvcsfr_z_level"),
    (
        "assert_tick_volume_change_sign_run_htf_geometry",
        "assert_tick_volume_change_sign_flip_run_htf_geometry",
    ),
    (
        "register_tick_volume_change_sign_run_htf_runners",
        "register_tick_volume_change_sign_flip_run_htf_runners",
    ),
    (
        "strat_tick_volume_change_sign_run_htf",
        "strat_tick_volume_change_sign_flip_run_htf",
    ),
    ("is_tvcsnr_arm", "is_tvcsfr_arm"),
    (
        "tick_volume_change_sign_run_htf",
        "tick_volume_change_sign_flip_run_htf",
    ),
    (
        "tick-volume-change-sign-run-htf",
        "tick-volume-change-sign-flip-run-htf",
    ),
    (
        "tick-volume-change-sign-run",
        "tick-volume-change-sign-flip-run",
    ),
    (
        "Tick-Volume-Change-Sign-Run",
        "Tick-Volume-Change-Sign-Flip-Run",
    ),
    ("@@XXTVCSNRHTF@@", "TVCSFRHTF"),
    ("TvcsnrFail", "TvcsfrFail"),
    ("TvcsnrClear", "TvcsfrClear"),
    ("Tvcsnr@@XXBTH@@", "Tvcsfr@@XXBTH@@"),
    ("TvcsnrMin", "TvcsfrMin"),
    ("Tvcsnr", "Tvcsfr"),
    ("tvcsnr_z", "tvcsfr_z"),
    ("tvcsnr_level", "tvcsfr_level"),
    ("tvcsnr_floor", "tvcsfr_floor"),
    ("TVCSNR_FLOOR", "TVCSFR_FLOOR"),
    ("TVCSNR_MIN", "TVCSFR_MIN"),
    ("tvcsnr_min", "tvcsfr_min"),
    ("TVCSNR_EPS", "TVCSFR_EPS"),
    ("tvcsnr_eps", "tvcsfr_eps"),
    ("TF_TVCSNR", "TF_TVCSFR"),
    ("_TVCSNR", "_TVCSFR"),
    ("TVCSNR", "TVCSFR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCSNRHTF":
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
    'NEXT_FAMILY = "tick-volume-change-zero-run-htf"',
    'NEXT_FAMILY = "tick-volume-change-flip-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-zero-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flip-share-htf"',
)
if "TICK_VOLUME_CHANGE_SIGN_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_SIGN_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsfr_z_level\(.*?\n    return tvcsfr_z, tvcsfr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcsfr_z_level(
    bars: np.ndarray,
    look: int,
    tvcsfr_eps: float = TVCSFR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-sign-flip-run: sign(window close displacement) ×
    longest consecutive run of opposite nonzero signs of the tick-volume
    change series, divided by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. A sign-flip step is a pair of consecutive
    nonzero changes with opposite signs: sign(Δtv[j]) != sign(Δtv[j−1])
    and both are nonzero. A zero change, a missing bar, or a same-sign
    step ends the run.

    tvcsfr_z=z(signed change-sign-flip-run); level=mean(change-sign-flip-run).
    Not sealed #1126 change-sign-run. Not sealed change-sign persist.
    Not sealed #1125 change-rise-share. Not sealed #1123 change-rise-run.
    Not sealed #1124 change-fall-run. Not a flip share, which would be
    nearly the complement of sealed change-sign persist. Not
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share. Not a wick,
    body, or shadow coupling.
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
    for i in range(look, n):
        j0 = i - look + 1
        start = close[j0]
        end = close[i]
        if not (np.isfinite(start) and np.isfinite(end)):
            continue
        best = 0
        run = 0
        tot = 0
        dmax = 0.0
        for j in range(j0 + 2, i + 1):
            a = tv[j - 2]
            b = tv[j - 1]
            c = tv[j]
            if not (
                np.isfinite(a) and np.isfinite(b) and np.isfinite(c)
            ):
                run = 0
                continue
            prev = float(b) - float(a)
            cur = float(c) - float(b)
            tot += 1
            if abs(cur) > float(dmax):
                dmax = abs(cur)
            flip = (
                abs(prev) > float(tvcsfr_eps)
                and abs(cur) > float(tvcsfr_eps)
                and (
                    (prev > 0.0 and cur < 0.0)
                    or (prev < 0.0 and cur > 0.0)
                )
            )
            if flip:
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if dmax <= float(tvcsfr_eps):
            continue
        share = float(best) / float(span)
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
    tvcsfr_z = rolling_zscore(signed, look)
    tvcsfr_level = rolling_mean(level_raw, look)
    return tvcsfr_z, tvcsfr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-sign-flip-run: sign(window close displacement) ×
    longest consecutive run of opposite nonzero signs of the tick-volume
    change series, divided by look length. Change series = first
    difference of tick volume, not the volume level. A sign-flip step
    requires both changes nonzero and opposite signs. A zero change or
    a same-sign step ends the run.
  - Arm |tvcsfr_z|≥Z_HI ∧ level≥TVCSFR_FLOOR → Clear/Fail/Both.
  - Not sealed #1126 change-sign-run. Not sealed change-sign persist.
    Not sealed #1125 change-rise-share. Not sealed #1123 change-rise-run.
    Not sealed #1124 change-fall-run. Not a flip share. Not
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share. Not a wick,
    body, or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive run where the tick-volume change series keeps the same nonzero sign, divided by look length",
    "Signal: sign(window close displacement) × longest consecutive run of opposite nonzero signs of the tick-volume change series, divided by look length",
)
v = v.replace(
    "Setup: |tvcsfr_z|≥Z_HI ∧ mean tick-volume change-sign-run≥TVCSFR_FLOOR ×TvcsfrMin → Clear/Fail/Both",
    "Setup: |tvcsfr_z|≥Z_HI ∧ mean tick-volume change-sign-flip-run≥TVCSFR_FLOOR ×TvcsfrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-sign-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-flip-share-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-zero-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-flip-share-htf",
)

s = s.replace(
    '"""Tick-volume-change-sign-run Clear/Fail."""',
    '"""Tick-volume-change-sign-flip-run Clear/Fail."""',
)

s = s.replace(
    "TVCSFR_FLOOR = 0.17  # mean tick-volume change-sign-run floor; near EURUSD median ~0.174",
    "TVCSFR_FLOOR = 0.12  # mean tick-volume change-sign-flip-run floor; near EURUSD median ~0.118",
)
s = s.replace(
    "TVCSFR_FLOOR = 0.17  # mean tick-volume change-sign-flip-run floor; near EURUSD median ~0.174",
    "TVCSFR_FLOOR = 0.12  # mean tick-volume change-sign-flip-run floor; near EURUSD median ~0.118",
)
s = s.replace(
    "if not is_tvcsfr_arm(2.0, 0.25, 1.5, 0.17):",
    "if not is_tvcsfr_arm(2.0, 0.20, 1.5, 0.12):",
)
s = s.replace(
    "if is_tvcsfr_arm(2.0, 0.05, 1.5, 0.17):",
    "if is_tvcsfr_arm(2.0, 0.04, 1.5, 0.12):",
)
s = s.replace(
    "if abs(TVCSFR_FLOOR - 0.17) > 1e-12:",
    "if abs(TVCSFR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvcsfr_floor must stay locked at 0.17")',
    'raise RuntimeError("tvcsfr_floor must stay locked at 0.12")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_sign_flip_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_sign_flip_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_sign_flip_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcsfr files")
print("preserved", preserve)
