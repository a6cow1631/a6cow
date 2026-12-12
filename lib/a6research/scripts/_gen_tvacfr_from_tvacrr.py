"""Generate tick-volume-abs-change-fall-run-htf from sealed abs-change-rise-run.

Sign(window close displacement) × longest consecutive fall of the
absolute tick-volume change series, divided by look length.
Uses first differences of tick volume, not the volume level.
Not sealed #1131 abs-change-rise-run. Not held abs-change fall share.
Not sealed #1124 signed change-fall-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_volume_abs_change_rise_run_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_volume_abs_change_rise_run_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_rise_run_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tvacrr_z_level|is_tvacrr_arm|tvacrr_.*|TVACRR_.*|TVACRR|TF_TVACRR|_TVACRR.*|TVACRRHTF|THICK_EDGE_TVACRRHTF.*|Tvacrr.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Vv][Aa][Cc][Rr][Rr][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TVACRR" in tok or "tvacrr" in tok or "Tvacrr" in tok:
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
    "TVACRRHTF": "@@XXTVACRRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvacrr_z_level", "compute_tvacfr_z_level"),
    (
        "assert_tick_volume_abs_change_rise_run_htf_geometry",
        "assert_tick_volume_abs_change_fall_run_htf_geometry",
    ),
    (
        "register_tick_volume_abs_change_rise_run_htf_runners",
        "register_tick_volume_abs_change_fall_run_htf_runners",
    ),
    (
        "strat_tick_volume_abs_change_rise_run_htf",
        "strat_tick_volume_abs_change_fall_run_htf",
    ),
    ("is_tvacrr_arm", "is_tvacfr_arm"),
    (
        "tick_volume_abs_change_rise_run_htf",
        "tick_volume_abs_change_fall_run_htf",
    ),
    (
        "tick-volume-abs-change-rise-run-htf",
        "tick-volume-abs-change-fall-run-htf",
    ),
    (
        "tick-volume-abs-change-rise-run",
        "tick-volume-abs-change-fall-run",
    ),
    (
        "Tick-Volume-Abs-Change-Rise-Run",
        "Tick-Volume-Abs-Change-Fall-Run",
    ),
    ("@@XXTVACRRHTF@@", "TVACFRHTF"),
    ("TvacrrFail", "TvacfrFail"),
    ("TvacrrClear", "TvacfrClear"),
    ("Tvacrr@@XXBTH@@", "Tvacfr@@XXBTH@@"),
    ("TvacrrMin", "TvacfrMin"),
    ("Tvacrr", "Tvacfr"),
    ("tvacrr_z", "tvacfr_z"),
    ("tvacrr_level", "tvacfr_level"),
    ("tvacrr_floor", "tvacfr_floor"),
    ("TVACRR_FLOOR", "TVACFR_FLOOR"),
    ("TVACRR_MIN", "TVACFR_MIN"),
    ("tvacrr_min", "tvacfr_min"),
    ("TVACRR_EPS", "TVACFR_EPS"),
    ("tvacrr_eps", "tvacfr_eps"),
    ("TF_TVACRR", "TF_TVACFR"),
    ("_TVACRR", "_TVACFR"),
    ("TVACRR", "TVACFR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVACRRHTF":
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
    'NEXT_FAMILY = "tick-volume-abs-change-fall-share-htf"',
    'NEXT_FAMILY = "tick-volume-abs-change-flat-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-fall-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-abs-change-flat-share-htf"',
)
if "TICK_VOLUME_ABS_CHANGE_RISE_RUN_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_VOLUME_ABS_CHANGE_RISE_RUN_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_tvacfr_z_level\(.*?\n    return tvacfr_z, tvacfr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvacfr_z_level(
    bars: np.ndarray,
    look: int,
    tvacfr_eps: float = TVACFR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume abs-change-fall-run: sign(window close displacement) ×
    longest consecutive fall of the absolute tick-volume change, divided
    by look length.

    The change series is the first difference of tick volume:
    Δtv[j] = tv[j] − tv[j−1]. An absolute-change fall is
    |Δtv[j]| < |Δtv[j−1]|. This is not sealed #1131, which counts a
    longest rise of the absolute change. This is not the held
    abs-change fall share. This is not sealed #1124, which counts a
    longest fall of the signed change series.

    tvacfr_z=z(signed abs-change-fall-run); level=mean(abs-change-fall-run).
    Not sealed #1130. Not sealed #1131. Not sealed #1125. Not sealed
    #1127. Not abs-change fall share, change-nonzero-run, change-series
    flat-share, change-nonzero-share, zero-share, change-flip-share,
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share.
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
            if prev > float(dmax):
                dmax = prev
            if cur + float(tvacfr_eps) < prev:
                run += 1
                if run > best:
                    best = run
            else:
                run = 0
        if tot < 3:
            continue
        if dmax <= float(tvacfr_eps):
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
    tvacfr_z = rolling_zscore(signed, look)
    tvacfr_level = rolling_mean(level_raw, look)
    return tvacfr_z, tvacfr_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume abs-change-fall-run: sign(window close displacement) ×
    longest consecutive fall of the absolute tick-volume change,
    divided by look length. Change series = first difference of tick
    volume, not the volume level. An absolute-change fall is
    |Δtv[j]| < |Δtv[j−1]|.
  - Arm |tvacfr_z|≥Z_HI ∧ level≥TVACFR_FLOOR → Clear/Fail/Both.
  - Not sealed #1131 abs-change-rise-run. Not held abs-change fall
    share. Not sealed #1124 signed change-fall-run. Not sealed #1130,
    #1125, or #1127. Not change-nonzero-run, change-series flat-share,
    change-nonzero-share, zero-share, change-flip-share,
    change-zero-run, change-flat-run, change-fall-share, down-share,
    odd share, even share, modulo residue, or flat share.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × longest consecutive rise of the absolute tick-volume change, divided by look length",
    "Signal: sign(window close displacement) × longest consecutive fall of the absolute tick-volume change, divided by look length",
)
v = v.replace(
    "Setup: |tvacfr_z|≥Z_HI ∧ mean tick-volume abs-change-rise-run≥TVACFR_FLOOR ×TvacfrMin → Clear/Fail/Both",
    "Setup: |tvacfr_z|≥Z_HI ∧ mean tick-volume abs-change-fall-run≥TVACFR_FLOOR ×TvacfrMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-fall-share-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-flat-share-htf",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-abs-change-fall-run-htf",
    "Next shortest non-paused mechanism = tick-volume-abs-change-flat-share-htf",
)

s = s.replace(
    '"""Tick-volume-abs-change-rise-run Clear/Fail."""',
    '"""Tick-volume-abs-change-fall-run Clear/Fail."""',
)

s = s.replace(
    "TVACFR_FLOOR = 0.11  # mean tick-volume abs-change-rise-run floor; near EURUSD median ~0.113",
    "TVACFR_FLOOR = 0.12  # mean tick-volume abs-change-fall-run floor; near EURUSD median ~0.118",
)
s = s.replace(
    "if not is_tvacfr_arm(2.0, 0.18, 1.5, 0.11):",
    "if not is_tvacfr_arm(2.0, 0.18, 1.5, 0.12):",
)
s = s.replace(
    "if is_tvacfr_arm(2.0, 0.06, 1.5, 0.11):",
    "if is_tvacfr_arm(2.0, 0.06, 1.5, 0.12):",
)
s = s.replace(
    "if abs(TVACFR_FLOOR - 0.11) > 1e-12:",
    "if abs(TVACFR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    'raise RuntimeError("tvacfr_floor must stay locked at 0.11")',
    'raise RuntimeError("tvacfr_floor must stay locked at 0.12")',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_abs_change_fall_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_abs_change_fall_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_abs_change_fall_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvacfr files")
print("preserved", preserve)
