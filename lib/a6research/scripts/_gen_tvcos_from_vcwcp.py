"""Generate tick-volume-change-odd-share-htf from volume-change wick coupling.

Sign(window close displacement) × fraction of look-window absolute
tick-volume changes whose integer size is odd. Not flat share, not
above-median share, and not a wick, body, or shadow coupling.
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
    ("compute_vcwcp_z_level", "compute_tvcos_z_level"),
    (
        "assert_volume_change_wick_coupling_htf_geometry",
        "assert_tick_volume_change_odd_share_htf_geometry",
    ),
    (
        "register_volume_change_wick_coupling_htf_runners",
        "register_tick_volume_change_odd_share_htf_runners",
    ),
    (
        "strat_volume_change_wick_coupling_htf",
        "strat_tick_volume_change_odd_share_htf",
    ),
    ("is_vcwcp_arm", "is_tvcos_arm"),
    (
        "volume_change_wick_coupling_htf",
        "tick_volume_change_odd_share_htf",
    ),
    (
        "volume-change-wick-coupling-htf",
        "tick-volume-change-odd-share-htf",
    ),
    (
        "volume-change-wick-coupling",
        "tick-volume-change-odd-share",
    ),
    (
        "Volume-Change-Wick-Coupling",
        "Tick-Volume-Change-Odd-Share",
    ),
    ("@@XXVCWCPHTF@@", "TVCOSHTF"),
    ("VcwcpFail", "TvcosFail"),
    ("VcwcpClear", "TvcosClear"),
    ("Vcwcp@@XXBTH@@", "Tvcos@@XXBTH@@"),
    ("VcwcpMin", "TvcosMin"),
    ("Vcwcp", "Tvcos"),
    ("vcwcp_z", "tvcos_z"),
    ("vcwcp_level", "tvcos_level"),
    ("vcwcp_floor", "tvcos_floor"),
    ("VCWCP_FLOOR", "TVCOS_FLOOR"),
    ("VCWCP_MIN", "TVCOS_MIN"),
    ("vcwcp_min", "tvcos_min"),
    ("VCWCP_EPS", "TVCOS_EPS"),
    ("vcwcp_eps", "tvcos_eps"),
    ("TF_VCWCP", "TF_TVCOS"),
    ("_VCWCP", "_TVCOS"),
    ("VCWCP", "TVCOS"),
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
    'NEXT_FAMILY = "tick-volume-change-relative-size-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flat-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-relative-size-htf"',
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
    r"def _pearson\(.*?\n    return tvcos_z, tvcos_level\n",
    s,
    re.S,
)
if not old:
    old = re.search(
        r"def compute_tvcos_z_level\(.*?\n    return tvcos_z, tvcos_level\n",
        s,
        re.S,
    )
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tvcos_z_level(
    bars: np.ndarray,
    look: int,
    tvcos_eps: float = TVCOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-volume change odd share: sign(window close displacement) ×
    fraction of look-window absolute tick-volume changes whose integer
    size is odd.

    tvcos_z=z(signed share); level=mean(share).
    Not flat share. Not above-median share. Not a wick, body, or shadow
    coupling. Not a concentration statistic of absolute tick-volume changes.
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
        odds = 0
        count = 0
        mag_sum = 0.0
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            mag = abs(float(b) - float(a))
            count += 1
            mag_sum += mag
            if int(round(mag)) % 2 == 1:
                odds += 1
        if count < 3:
            continue
        if mag_sum <= float(tvcos_eps):
            continue
        share = float(odds) / float(count)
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
    tvcos_z = rolling_zscore(signed, look)
    tvcos_level = rolling_mean(level_raw, look)
    return tvcos_z, tvcos_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-volume change odd share: sign(window close displacement) ×
    fraction of look-window absolute tick-volume changes whose integer
    size is odd.
  - Arm |tvcos_z|≥Z_HI ∧ level≥TVCOS_FLOOR → Clear/Fail/Both.
  - Not flat share. Flat-share rolling level is nearly constant and was
    not handed. Not above-median share. Not a wick, body, or shadow
    coupling. Not concentration of absolute tick-volume changes.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and bar wick lengths",
    "Signal: sign(window close displacement) × fraction of look-window absolute tick-volume changes whose integer size is odd",
)
v = v.replace(
    "Setup: |tvcos_z|≥Z_HI ∧ mean volume-change wick coupling≥TVCOS_FLOOR ×TvcosMin → Clear/Fail/Both",
    "Setup: |tvcos_z|≥Z_HI ∧ mean tick-volume-change odd share≥TVCOS_FLOOR ×TvcosMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = tick-volume-change-flat-share-htf",
    "Next shortest non-paused mechanism = tick-volume-change-relative-size-htf",
)

s = s.replace(
    "TVCOS_FLOOR = 0.66  # mean volume-change wick coupling floor; near EURUSD median ~0.66",
    "TVCOS_FLOOR = 0.49  # mean tick-volume-change odd share floor; near EURUSD median ~0.495",
)
s = s.replace(
    'raise RuntimeError("tvcos_floor must stay locked at 0.66")',
    'raise RuntimeError("tvcos_floor must stay locked at 0.49")',
)
s = s.replace(
    "if abs(TVCOS_FLOOR - 0.66) > 1e-12:",
    "if abs(TVCOS_FLOOR - 0.49) > 1e-12:",
)
s = s.replace(
    '"""Volume-change-wick-coupling Clear/Fail."""',
    '"""Tick-volume-change-odd-share Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_volume_change_odd_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_volume_change_odd_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_volume_change_odd_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tvcos files")
print("preserved", preserve)
