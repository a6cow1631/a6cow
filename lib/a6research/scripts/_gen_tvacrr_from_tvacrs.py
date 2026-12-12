"""Generate tick-volume-abs-change-rise-run-htf from sealed abs-change-rise-share.

Sign(window close displacement) × longest consecutive rise of the
absolute tick-volume change series, divided by look length.
Uses first differences of tick volume, not the volume level.
Not sealed #1130 abs-change-rise-share. Not sealed #1123 signed
change-rise-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_rise_share_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_rise_share_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_rise_share_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacrs_z_level|is_tvacrs_arm|tvacrs_.*|TVACRS_.*|TVACRS|TF_TVACRS|_TVACRS.*|TVACRSHTF|THICK_EDGE_TVACRSHTF.*|Tvacrs.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Rr][Ss][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACRS" in tok or "tvacrs" in tok or "Tvacrs" in tok:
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
    "TVACRSHTF": "@@XXTVACRSHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacrs_z_level", "compute_tvacrr_z_level"),
    (
        "assert_tick_volume_abs_change_rise_share_htf_geometry",
        "assert_tick_volume_abs_change_rise_run_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_rise_share_htf_runners",
        "register_tick_volume_abs_change_rise_run_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_rise_share_htf",
        "strat_tick_volume_abs_change_rise_run_htf",
    ),
    ("is_tvacrs_arm", "is_tvacrr_arm"),
    (
        "tick_volume_abs_change_rise_share_htf",
        "tick_volume_abs_change_rise_run_htf",
    ),
    (
        "tick-volume-abs-change-rise-share-htf",
        "tick-volume-abs-change-rise-run-htf",
    ),
    (
        "tick-volume-abs-change-rise-share",
        "tick-volume-abs-change-rise-run",
    ),
    (
        "Tick-Volume-Abs-Change-Rise-Share",
        "Tick-Volume-Abs-Change-Rise-Run",
    ),
    ("@@XXTVACRSHTF@@", "TVACRRHTF"),
    ("TvacrsFail", "TvacrrFail"),
    ("TvacrsClear", "TvacrrClear"),
    ("Tvacrs@@XXBTH@@", "Tvacrr@@XXBTH@@"),
    ("TvacrsMin", "TvacrrMin"),
    ("Tvacrs", "Tvacrr"),
    ("tvacrs_z", "tvacrr_z"),
    ("tvacrs_level", "tvacrr_level"),
    ("tvacrs_floor", "tvacrr_floor"),
    ("TVACRS_FLOOR", "TVACRR_FLOOR"),
    ("TVACRS_MIN", "TVACRR_MIN"),
    ("tvacrs_min", "tvacrr_min"),
    ("TVACRS_EPS", "TVACRR_EPS"),
    ("tvacrs_eps", "tvacrr_eps"),
    ("TF_TVACRS", "TF_TVACRR"),
    ("_TVACRS", "_TVACRR"),
    ("TVACRS", "TVACRR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACRSHTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-rise-run-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-fall-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-rise-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-fall-share-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_RISE_SHARE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_RISE_SHARE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacrr_z_level\(.*?\n    return tvacrr_z, tvacrr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacrr_z_level(
    bars: np.ndarray,
    look: int,
    tvacrr_eps: float = TVACRR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-rise-run: sign(window close displacement) ×
    longest consecutive rise of the absolute tick-volume change, divided
    by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. An absolute-change rise is
    |Δtv[j]| > |Δtv[j−1]|. This is not sealed #1130, which counts the
    fraction of those rises. This is not sealed #1123, which counts a
    longest rise of the signed change series.

    tvacrr_z=z(signed abs-change-rise-run); level=mean(abs-change-rise-run).
    Not sealed #1130. Not sealed #1125 signed change-rise-share. Not
    sealed #1127 change-sign-flip-run. Not change-nonzero-run,
    change-series flat-share, change-nonzero-share, zero-share,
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
            prev = abs(float(b) - float(a))
            cur = abs(float(c) - float(b))
            tot += 1
            if cur > float(dmax):
                dmax = cur
            if cur > prev + float(tvacrr_eps):
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if dmax <= float(tvacrr_eps):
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
    tvacrr_z = rolling_zscore(signed, look)
    tvacrr_level = rolling_mean(level_raw, look)
    return tvacrr_z, tvacrr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-rise-run: sign(window close displacement) ×
    longest consecutive rise of the absolute tick-volume change,
    divided by look length. Change series = first difference of tick
    volume, not the volume level. An absolute-change rise is
    |Δtv[j]| > |Δtv[j−1]|.
  - Arm |tvacrr_z|≥Z_HI ∧ level≥TVACRR_FLOOR → Clear/Fail/Both.
  - Not sealed #1130 abs-change-rise-share. Not sealed #1123 signed
    change-rise-run. Not sealed #1125. Not sealed #1127.
    Not change-nonzero-run, change-series flat-share,
    change-nonzero-share, zero-share, change-flip-share,
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × fraction of pairs where the absolute tick-volume change rises",
    "Signal: sign(window close displacement) × longest consecutive rise of the absolute tick-volume change, divided by look length",
)
v = v.replace(
    "Setup: |tvacrr_z|≥Z_HI ∧ mean tick-volume abs-change-rise-share≥TVACRR_FLOOR ×TvacrrMin → Clear/Fail/Both",
    "Setup: |tvacrr_z|≥Z_HI ∧ mean tick-volume abs-change-rise-run≥TVACRR_FLOOR ×TvacrrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-fall-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-fall-share-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-rise-run-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-fall-share-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-rise-share Clear/Fail."""',
    '"""Tick-volume-abs-change-rise-run Clear/Fail."""',
)

s = s.replace(
    "TVACRR_FLOOR = 0.49  # mean tick-volume abs-change-rise-share floor; near EURUSD median ~0.487",
    "TVACRR_FLOOR = 0.11  # mean tick-volume abs-change-rise-run floor; near EURUSD median ~0.113",
)
s = s.replace(
    "if not is_tvacrr_arm(2.0, 0.60, 1.5, 0.49):",
    "if not is_tvacrr_arm(2.0, 0.18, 1.5, 0.11):",
)
s = s.replace(
    "if is_tvacrr_arm(2.0, 0.20, 1.5, 0.49):",
    "if is_tvacrr_arm(2.0, 0.06, 1.5, 0.11):",
)
s = s.replace(
    "if abs(TVACRR_FLOOR - 0.49) > 1e-12:",
    "if abs(TVACRR_FLOOR - 0.11) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacrr_floor must stay locked at 0.49")',
    'raise RuntimeError("tvacrr_floor must stay locked at 0.11")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_rise_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_rise_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_rise_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacrr files")
print("preserved", preserve)
