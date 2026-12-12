"""Generate span-mid-beta-htf from span-tick-beta-htf.

Span-mid beta: unsigned β(rng/mean(rng) ~ |close−mid|/mean(rng)).
Reverse of the unsigned beta inside signed mid-span; reverse is not isomorphic.
Distinct from range-mid, which uses bar-local |close−mid|/rng.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/span_tick_beta_htf_strats_v1.py",
    ROOT / "lib/a6research/span_tick_beta_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_span_tick_beta_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_stb_z_level|is_stb_arm|stb_.*|STB_.*|STBS|TF_STBS|_STBS.*|STBHTF|THICK_EDGE_STBHTF.*|Stb.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ss][Tt][Bb][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "STB" in tok or "stb" in tok or "Stb" in tok:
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
    "STBHTF": "@@XXSTBHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_stb_z_level", "compute_smb_z_level"),
    (
        "assert_span_tick_beta_htf_geometry",
        "assert_span_mid_beta_htf_geometry",
    ),
    (
        "register_span_tick_beta_htf_runners",
        "register_span_mid_beta_htf_runners",
    ),
    (
        "strat_span_tick_beta_htf",
        "strat_span_mid_beta_htf",
    ),
    ("is_stb_arm", "is_smb_arm"),
    ("span_tick_beta_htf", "span_mid_beta_htf"),
    ("span-tick-beta-htf", "span-mid-beta-htf"),
    ("span-tick-beta", "span-mid-beta"),
    ("Span-Tick-Beta", "Span-Mid-Beta"),
    ("@@XXSTBHTF@@", "SMBHTF"),
    ("StbFail", "SmbFail"),
    ("StbClear", "SmbClear"),
    ("Stb@@XXBTH@@", "Smb@@XXBTH@@"),
    ("StbMin", "SmbMin"),
    ("Stb", "Smb"),
    ("stb_z", "smb_z"),
    ("stb_level", "smb_level"),
    ("stb_floor", "smb_floor"),
    ("STB_FLOOR", "SMB_FLOOR"),
    ("STB_MIN", "SMB_MIN"),
    ("stb_min", "smb_min"),
    ("STB_EPS", "SMB_EPS"),
    ("stb_eps", "smb_eps"),
    ("TF_STBS", "TF_SMBS"),
    ("_STBS", "_SMBS"),
    ("STBS", "SMBS"),
    ("STB", "SMB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "STBHTF":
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
    'NEXT_FAMILY = "span-mid-beta-htf"',
    'NEXT_FAMILY = "span-body-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-beta-htf"',
)
if "SPAN_TICK_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SPAN_TICK_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_smb_z_level\(.*?\n    return smb_z, smb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_smb_z_level(
    bars: np.ndarray,
    look: int,
    smb_eps: float = SMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-mid beta: unsigned β(rng/mean(rng) ~ |close−mid|/mean(rng)).

    smb_z=z(β); level=mean(|β|).
    Reverse of signed mid-span unsigned core; reverse is not isomorphic.
    Distinct from range-mid, which uses bar-local |close−mid|/rng.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    close_mid = np.abs(close - mid)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = close_mid[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & (x >= 0.0)
            & (y > float(smb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        yy_raw = y[m]
        mean_x = float(np.mean(xx_raw))
        mean_y = float(np.mean(yy_raw))
        if mean_x <= float(smb_eps) or mean_y <= float(smb_eps):
            continue
        xx = xx_raw / mean_x
        yy = yy_raw / mean_y
        if float(np.std(xx)) <= float(smb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(smb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    smb_z = rolling_zscore(beta_raw, look)
    smb_level = rolling_mean(abs_level, look)
    return smb_z, smb_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-mid beta: unsigned β(rng/mean(rng) ~ |close−mid|/mean(rng)).
  - Arm |smb_z|≥Z_HI ∧ level≥SMB_FLOOR → Clear/Fail/Both.
  - Reverse of signed mid-span unsigned core; reverse is not isomorphic.
  - Distinct from range-mid bar-local |close−mid|/rng.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SMB_FLOOR = 0.82  # mean |β(tv ~ span)| floor",
    "SMB_FLOOR = 0.82  # mean |β(rng ~ |close−mid|)| floor; lock after probe",
)
s = s.replace(
    '"""Span-tick-beta Clear/Fail."""',
    '"""Span-mid-beta Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote smb files")
print("preserved", preserve)
