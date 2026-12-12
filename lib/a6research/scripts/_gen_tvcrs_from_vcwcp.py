"""Generate tick-volume-change-relative-size-htf from volume-change wick coupling.

Sign(window close displacement) × look-window mean of
|tv[j]-tv[j-1]| / max(tv[j], 1). Not parity, not flat share, and not a
wick, body, or shadow coupling.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/volume_change_wick_coupling_htf_strats_v1.py",
    ROOT / "lib/a6research/volume_change_wick_coupling_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_volume_change_wick_coupling_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_vcwcp_z_level|is_vcwcp_arm|vcwcp_.*|VCWCP_.*|VCWCP|TF_VCWCP|_VCWCP.*|VCWCPHTF|THICK_EDGE_VCWCPHTF.*|Vcwcp.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Vv][Cc][Ww][Cc][Pp][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "VCWCP" in tok or "vcwcp" in tok or "Vcwcp" in tok:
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
    "VCWCPHTF": "@@XXVCWCPHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_vcwcp_z_level", "compute_tvcrs_z_level"),
    (
        "assert_volume_change_wick_coupling_htf_geometry",
        "assert_tick_volume_change_relative_size_htf_geometry",
    ),
    (
        "register_volume_change_wick_coupling_htf_runners",
        "register_tick_volume_change_relative_size_htf_runners",
    ),
    (
        "strat_volume_change_wick_coupling_htf",
        "strat_tick_volume_change_relative_size_htf",
    ),
    ("is_vcwcp_arm", "is_tvcrs_arm"),
    (
        "volume_change_wick_coupling_htf",
        "tick_volume_change_relative_size_htf",
    ),
    (
        "volume-change-wick-coupling-htf",
        "tick-volume-change-relative-size-htf",
    ),
    (
        "volume-change-wick-coupling",
        "tick-volume-change-relative-size",
    ),
    (
        "Volume-Change-Wick-Coupling",
        "Tick-Volume-Change-Relative-Size",
    ),
    ("@@XXVCWCPHTF@@", "TVCRSHTF"),
    ("VcwcpFail", "TvcrsFail"),
    ("VcwcpClear", "TvcrsClear"),
    ("Vcwcp@@XXBTH@@", "Tvcrs@@XXBTH@@"),
    ("VcwcpMin", "TvcrsMin"),
    ("Vcwcp", "Tvcrs"),
    ("vcwcp_z", "tvcrs_z"),
    ("vcwcp_level", "tvcrs_level"),
    ("vcwcp_floor", "tvcrs_floor"),
    ("VCWCP_FLOOR", "TVCRS_FLOOR"),
    ("VCWCP_MIN", "TVCRS_MIN"),
    ("vcwcp_min", "tvcrs_min"),
    ("VCWCP_EPS", "TVCRS_EPS"),
    ("vcwcp_eps", "tvcrs_eps"),
    ("TF_VCWCP", "TF_TVCRS"),
    ("_VCWCP", "_TVCRS"),
    ("VCWCP", "TVCRS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "VCWCPHTF":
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
    'NEXT_FAMILY = "tick-volume-change-flat-share-htf"',
    'NEXT_FAMILY = "tick-volume-up-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flat-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-up-share-htf"',
)
if "VOLUME_CHANGE_WICK_COUPLING_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "VOLUME_CHANGE_WICK_COUPLING_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _pearson\(.*?\n    return tvcrs_z, tvcrs_level\n",
    s,
    re.S,
)
if not old:
    old = re.search(
        r"def compute_tvcrs_z_level\(.*?\n    return tvcrs_z, tvcrs_level\n",
        s,
        re.S,
    )
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcrs_z_level(
    bars: np.ndarray,
    look: int,
    tvcrs_eps: float = TVCRS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change relative size: sign(window close displacement) ×
    look-window mean of |tv[j]-tv[j-1]| / max(tv[j], 1).

    tvcrs_z=z(signed relative size); level=mean(relative size).
    Not parity of the tick-volume counter. Not flat share. Not a
    concentration statistic of absolute tick-volume changes alone.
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
        vals = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            denom = float(b) if float(b) > 1.0 else 1.0
            vals.append(abs(float(b) - float(a)) / denom)
        if len(vals) < 3:
            continue
        rel = float(np.mean(vals))
        if not np.isfinite(rel):
            continue
        if rel <= float(tvcrs_eps):
            continue
        net = float(end - start)
        side = 1.0 if net >= 0.0 else -1.0
        signed[i] = side * rel
        level_raw[i] = rel
    tvcrs_z = rolling_zscore(signed, look)
    tvcrs_level = rolling_mean(level_raw, look)
    return tvcrs_z, tvcrs_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change relative size: sign(window close displacement) ×
    look-window mean of |tv[j]-tv[j-1]| / max(tv[j], 1).
  - Arm |tvcrs_z|≥Z_HI ∧ level≥TVCRS_FLOOR → Clear/Fail/Both.
  - Not parity of the tick-volume counter. Not flat share. Not odd
    share or even share. Not a concentration statistic of absolute
    tick-volume changes alone. Not a wick, body, or shadow coupling.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and bar wick lengths",
    "Signal: sign(window close displacement) × look-window mean of absolute tick-volume change divided by the bar tick count",
)
v = v.replace(
    "Setup: |tvcrs_z|≥Z_HI ∧ mean volume-change wick coupling≥TVCRS_FLOOR ×TvcrsMin → Clear/Fail/Both",
    "Setup: |tvcrs_z|≥Z_HI ∧ mean tick-volume-change relative size≥TVCRS_FLOOR ×TvcrsMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-flat-share-htf",
    "Next shortest non-paused mechanism = tick-volume-up-share-htf",
)

s = s.replace(
    "TVCRS_FLOOR = 0.66  # mean volume-change wick coupling floor; near EURUSD median ~0.66",
    "TVCRS_FLOOR = 0.30  # mean tick-volume-change relative size floor; near EURUSD median ~0.305",
)
s = s.replace(
    'raise RuntimeError("tvcrs_floor must stay locked at 0.66")',
    'raise RuntimeError("tvcrs_floor must stay locked at 0.30")',
)
s = s.replace(
    "if abs(TVCRS_FLOOR - 0.66) > 1e-12:",
    "if abs(TVCRS_FLOOR - 0.30) > 1e-12:",
)
s = s.replace(
    '"""Volume-change-wick-coupling Clear/Fail."""',
    '"""Tick-volume-change-relative-size Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_relative_size_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_relative_size_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_relative_size_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcrs files")
print("preserved", preserve)
