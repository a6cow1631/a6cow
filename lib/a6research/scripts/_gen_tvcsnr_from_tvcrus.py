"""Generate tick-volume-change-sign-run-htf from sealed change-rise-share.

Sign(window close displacement) × longest consecutive run where the
tick-volume change series keeps the same nonzero sign, divided by look
length. Uses first differences of tick volume, not the volume level.
Not sealed change-sign persist, not #1125 change-rise-share, not #1123
change-rise-run, and not #1124 change-fall-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_change_rise_share_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_change_rise_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_change_rise_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvcrus_z_level|is_tvcrus_arm|tvcrus_.*|TVCRUS_.*|TVCRUS|TF_TVCRUS|_TVCRUS.*|TVCRUSHTF|THICK_EDGE_TVCRUSHTF.*|Tvcrus.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Cc][Rr][Uu][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVCRUS" in tok or "tvcrus" in tok or "Tvcrus" in tok:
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
    "TVCRUSHTF": "@@XXTVCRUSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvcrus_z_level", "compute_tvcsnr_z_level"),
    (
        "assert_tick_volume_change_rise_share_htf_geometry",
        "assert_tick_volume_change_sign_run_htf_geometry",
    ),
    (
        "register_tick_volume_change_rise_share_htf_runners",
        "register_tick_volume_change_sign_run_htf_runners",
    ),
    (
        "strat_tick_volume_change_rise_share_htf",
        "strat_tick_volume_change_sign_run_htf",
    ),
    ("is_tvcrus_arm", "is_tvcsnr_arm"),
    (
        "tick_volume_change_rise_share_htf",
        "tick_volume_change_sign_run_htf",
    ),
    (
        "tick-volume-change-rise-share-htf",
        "tick-volume-change-sign-run-htf",
    ),
    (
        "tick-volume-change-rise-share",
        "tick-volume-change-sign-run",
    ),
    (
        "Tick-Volume-Change-Rise-Share",
        "Tick-Volume-Change-Sign-Run",
    ),
    ("@@XXTVCRUSHTF@@", "TVCSNRHTF"),
    ("TvcrusFail", "TvcsnrFail"),
    ("TvcrusClear", "TvcsnrClear"),
    ("Tvcrus@@XXBTH@@", "Tvcsnr@@XXBTH@@"),
    ("TvcrusMin", "TvcsnrMin"),
    ("Tvcrus", "Tvcsnr"),
    ("tvcrus_z", "tvcsnr_z"),
    ("tvcrus_level", "tvcsnr_level"),
    ("tvcrus_floor", "tvcsnr_floor"),
    ("TVCRUS_FLOOR", "TVCSNR_FLOOR"),
    ("TVCRUS_MIN", "TVCSNR_MIN"),
    ("tvcrus_min", "tvcsnr_min"),
    ("TVCRUS_EPS", "TVCSNR_EPS"),
    ("tvcrus_eps", "tvcsnr_eps"),
    ("TF_TVCRUS", "TF_TVCSNR"),
    ("_TVCRUS", "_TVCSNR"),
    ("TVCRUS", "TVCSNR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCRUSHTF":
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
    'NEXT_FAMILY = "tick-volume-change-sign-run-htf"',
    'NEXT_FAMILY = "tick-volume-change-zero-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-sign-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-zero-run-htf"',
)
if "TICK_VOLUME_CHANGE_RISE_SHARE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_CHANGE_RISE_SHARE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvcsnr_z_level\(.*?\n    return tvcsnr_z, tvcsnr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcsnr_z_level(
    bars: np.ndarray,
    look: int,
    tvcsnr_eps: float = TVCSNR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change-sign-run: sign(window close displacement) ×
    longest consecutive run where the tick-volume change series keeps
    the same nonzero sign, divided by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. A sign-continue step keeps the same
    nonzero sign: sign(Δtv[j]) == sign(Δtv[j−1]) and both are nonzero.
    A zero change or a sign flip ends the run.

    tvcsnr_z=z(signed change-sign-run); level=mean(change-sign-run).
    Not sealed change-sign persist. Not sealed #1125 change-rise-share.
    Not sealed #1123 change-rise-run. Not sealed #1124 change-fall-run.
    Not change-fall-share, down-share, odd share, even share, modulo
    residue, flat share, or change-flat-run. Not a wick, body, or shadow
    coupling.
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
            same = (
                abs(prev) > float(tvcsnr_eps)
                and abs(cur) > float(tvcsnr_eps)
                and (
                    (prev > 0.0 and cur > 0.0)
                    or (prev < 0.0 and cur < 0.0)
                )
            )
            if same:
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if dmax <= float(tvcsnr_eps):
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
    tvcsnr_z = rolling_zscore(signed, look)
    tvcsnr_level = rolling_mean(level_raw, look)
    return tvcsnr_z, tvcsnr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change-sign-run: sign(window close displacement) ×
    longest consecutive run where the tick-volume change series keeps
    the same nonzero sign, divided by look length. Change series =
    first difference of tick volume, not the volume level.
  - Arm |tvcsnr_z|≥Z_HI ∧ level≥TVCSNR_FLOOR → Clear/Fail/Both.
  - Not sealed change-sign persist. Not sealed #1125 change-rise-share.
    Not sealed #1123 change-rise-run. Not sealed #1124 change-fall-run.
    Not change-fall-share, down-share, odd share, even share, modulo
    residue, flat share, or change-flat-run. Not a wick, body, or
    shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × fraction of pairs where the tick-volume change series rises",
    "Signal: sign(window close displacement) × longest consecutive run where the tick-volume change series keeps the same nonzero sign, divided by look length",
)
v = v.replace(
    "Setup: |tvcsnr_z|≥Z_HI ∧ mean tick-volume change-rise-share≥TVCSNR_FLOOR ×TvcsnrMin → Clear/Fail/Both",
    "Setup: |tvcsnr_z|≥Z_HI ∧ mean tick-volume change-sign-run≥TVCSNR_FLOOR ×TvcsnrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-sign-run-htf",
    "Next shortest non-paused mechanism = tick-volume-change-zero-run-htf",
)

s = s.replace(
    '"""Tick-volume-change-rise-share Clear/Fail."""',
    '"""Tick-volume-change-sign-run Clear/Fail."""',
)

s = s.replace(
    "TVCSNR_FLOOR = 0.56  # mean tick-volume change-rise-share floor; near EURUSD median ~0.557",
    "TVCSNR_FLOOR = 0.17  # mean tick-volume change-sign-run floor; near EURUSD median ~0.174",
)
s = s.replace(
    "TVCSNR_FLOOR = 0.56  # mean tick-volume change-sign-run floor; near EURUSD median ~0.557",
    "TVCSNR_FLOOR = 0.17  # mean tick-volume change-sign-run floor; near EURUSD median ~0.174",
)
s = s.replace(
    "if not is_tvcsnr_arm(2.0, 0.70, 1.5, 0.56):",
    "if not is_tvcsnr_arm(2.0, 0.25, 1.5, 0.17):",
)
s = s.replace(
    "if is_tvcsnr_arm(2.0, 0.20, 1.5, 0.56):",
    "if is_tvcsnr_arm(2.0, 0.05, 1.5, 0.17):",
)
s = s.replace(
    "if abs(TVCSNR_FLOOR - 0.56) > 1e-12:",
    "if abs(TVCSNR_FLOOR - 0.17) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvcsnr_floor must stay locked at 0.56")',
    'raise RuntimeError("tvcsnr_floor must stay locked at 0.17")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_sign_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_sign_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_sign_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcsnr files")
print("preserved", preserve)
