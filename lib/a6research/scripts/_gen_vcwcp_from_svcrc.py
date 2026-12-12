"""Generate volume-change-wick-coupling-htf from signed range coupling.

Sign(window close displacement) × Pearson correlation of contemporaneous
look-window absolute tick-volume changes and bar wick lengths. Not
volume-change versus range coupling, and not a standalone wick feature.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/signed_volume_change_range_coupling_htf_strats_v1.py",
    ROOT / "lib/a6research/signed_volume_change_range_coupling_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_signed_volume_change_range_coupling_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_svcrc_z_level|is_svcrc_arm|svcrc_.*|SVCRC_.*|SVCRC|TF_SVCRC|_SVCRC.*|SVCRCHTF|THICK_EDGE_SVCRCHTF.*|Svcrc.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ss][Vv][Cc][Rr][Cc][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "SVCRC" in tok or "svcrc" in tok or "Svcrc" in tok:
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
    "SVCRCHTF": "@@XXSVCRCHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_svcrc_z_level", "compute_vcwcp_z_level"),
    (
        "assert_signed_volume_change_range_coupling_htf_geometry",
        "assert_volume_change_wick_coupling_htf_geometry",
    ),
    (
        "register_signed_volume_change_range_coupling_htf_runners",
        "register_volume_change_wick_coupling_htf_runners",
    ),
    (
        "strat_signed_volume_change_range_coupling_htf",
        "strat_volume_change_wick_coupling_htf",
    ),
    ("is_svcrc_arm", "is_vcwcp_arm"),
    (
        "signed_volume_change_range_coupling_htf",
        "volume_change_wick_coupling_htf",
    ),
    (
        "signed-volume-change-range-coupling-htf",
        "volume-change-wick-coupling-htf",
    ),
    (
        "signed-volume-change-range-coupling",
        "volume-change-wick-coupling",
    ),
    (
        "Signed-Volume-Change-Range-Coupling",
        "Volume-Change-Wick-Coupling",
    ),
    ("@@XXSVCRCHTF@@", "VCWCPHTF"),
    ("SvcrcFail", "VcwcpFail"),
    ("SvcrcClear", "VcwcpClear"),
    ("Svcrc@@XXBTH@@", "Vcwcp@@XXBTH@@"),
    ("SvcrcMin", "VcwcpMin"),
    ("Svcrc", "Vcwcp"),
    ("svcrc_z", "vcwcp_z"),
    ("svcrc_level", "vcwcp_level"),
    ("svcrc_floor", "vcwcp_floor"),
    ("SVCRC_FLOOR", "VCWCP_FLOOR"),
    ("SVCRC_MIN", "VCWCP_MIN"),
    ("svcrc_min", "vcwcp_min"),
    ("SVCRC_EPS", "VCWCP_EPS"),
    ("svcrc_eps", "vcwcp_eps"),
    ("TF_SVCRC", "TF_VCWCP"),
    ("_SVCRC", "_VCWCP"),
    ("SVCRC", "VCWCP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SVCRCHTF":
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
    'NEXT_FAMILY = "volume-change-wick-coupling-htf"',
    'NEXT_FAMILY = "tick-volume-change-flat-share-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "volume-change-wick-coupling-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-volume-change-flat-share-htf"',
)
if "SIGNED_VOLUME_CHANGE_RANGE_COUPLING_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SIGNED_VOLUME_CHANGE_RANGE_COUPLING_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def _pearson\(.*?\n    return vcwcp_z, vcwcp_level\n",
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


def compute_vcwcp_z_level(
    bars: np.ndarray,
    look: int,
    vcwcp_eps: float = VCWCP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Volume-change wick coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute
    tick-volume changes and bar wick lengths. Level maps (corr+1)/2.

    Wick length is high-low minus absolute body. Not range coupling.
    Not a standalone wick share or wick rank.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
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
        wicks = []
        for j in range(j0 + 1, i + 1):
            a = tv[j - 1]
            b = tv[j]
            hi = high[j]
            lo = low[j]
            op = open_[j]
            cl = close[j]
            if not (
                np.isfinite(a)
                and np.isfinite(b)
                and np.isfinite(hi)
                and np.isfinite(lo)
                and np.isfinite(op)
                and np.isfinite(cl)
            ):
                continue
            wick = (float(hi) - float(lo)) - abs(float(cl) - float(op))
            if wick < 0.0:
                wick = 0.0
            vol_chg.append(abs(float(b) - float(a)))
            wicks.append(wick)
        if len(vol_chg) < 5:
            continue
        vol_arr = np.asarray(vol_chg, dtype=np.float64)
        wick_arr = np.asarray(wicks, dtype=np.float64)
        if float(np.sum(vol_arr)) <= float(vcwcp_eps):
            continue
        if float(np.sum(wick_arr)) <= float(vcwcp_eps):
            continue
        corr = _pearson(vol_arr, wick_arr)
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
    vcwcp_z = rolling_zscore(signed, look)
    vcwcp_level = rolling_mean(level_raw, look)
    return vcwcp_z, vcwcp_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Volume-change wick coupling: sign(window close displacement) ×
    Pearson correlation of contemporaneous look-window absolute
    tick-volume changes and bar wick lengths. Level maps (corr+1)/2.
  - Arm |vcwcp_z|≥Z_HI ∧ level≥VCWCP_FLOOR → Clear/Fail/Both.
  - Wick length is high-low minus absolute body. Not range coupling.
    Not a standalone wick share or wick rank. Not a body or shadow
    variant opened as a follow-on chain.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)

v = v.replace(
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window signed tick-volume changes and bar ranges",
    "Signal: sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and bar wick lengths",
)
v = v.replace(
    "Setup: |vcwcp_z|≥Z_HI ∧ mean signed volume-change range coupling≥VCWCP_FLOOR ×VcwcpMin → Clear/Fail/Both",
    "Setup: |vcwcp_z|≥Z_HI ∧ mean volume-change wick coupling≥VCWCP_FLOOR ×VcwcpMin → Clear/Fail/Both",
)
v = v.replace(
    "Next shortest non-paused mechanism = volume-change-wick-coupling-htf",
    "Next shortest non-paused mechanism = tick-volume-change-flat-share-htf",
)

s = s.replace(
    "VCWCP_FLOOR = 0.71  # mean signed volume-change range coupling floor; near EURUSD median ~0.71",
    "VCWCP_FLOOR = 0.70  # mean volume-change wick coupling floor; placeholder until probe",
)
s = s.replace(
    '"""Signed-volume-change-range-coupling Clear/Fail."""',
    '"""Volume-change-wick-coupling Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/volume_change_wick_coupling_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/volume_change_wick_coupling_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_volume_change_wick_coupling_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote vcwcp files")
print("preserved", preserve)
