"""Generate close-path-hold-htf from signed-wick-order-htf.

Close path hold: sign(close - window-start close) × fraction of window bars
whose close stays on that same side of the window-start close.
Hold of path side, not close-thrust persistence and not wick order.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/signed_wick_order_htf_strats_v1.py",
    ROOT / "lib/a6research/signed_wick_order_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_signed_wick_order_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_swo_z_level|is_swo_arm|swo_.*|SWO_.*|SWOS|TF_SWOS|_SWOS.*|SWOHTF|THICK_EDGE_SWOHTF.*|Swo.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Ss][Ww][Oo][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "SWO" in tok or "swo" in tok or "Swo" in tok:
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
    "SWOHTF": "@@XXSWOHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_swo_z_level", "compute_cph_z_level"),
    (
        "assert_signed_wick_order_htf_geometry",
        "assert_close_path_hold_htf_geometry",
    ),
    (
        "register_signed_wick_order_htf_runners",
        "register_close_path_hold_htf_runners",
    ),
    ("strat_signed_wick_order_htf", "strat_close_path_hold_htf"),
    ("is_swo_arm", "is_cph_arm"),
    ("signed_wick_order_htf", "close_path_hold_htf"),
    ("signed-wick-order-htf", "close-path-hold-htf"),
    ("signed-wick-order", "close-path-hold"),
    ("Signed-Wick-Order", "Close-Path-Hold"),
    ("@@XXSWOHTF@@", "CPHHTF"),
    ("SwoFail", "CphFail"),
    ("SwoClear", "CphClear"),
    ("Swo@@XXBTH@@", "Cph@@XXBTH@@"),
    ("SwoMin", "CphMin"),
    ("Swo", "Cph"),
    ("swo_z", "cph_z"),
    ("swo_level", "cph_level"),
    ("swo_floor", "cph_floor"),
    ("SWO_FLOOR", "CPH_FLOOR"),
    ("SWO_MIN", "CPH_MIN"),
    ("swo_min", "cph_min"),
    ("SWO_EPS", "CPH_EPS"),
    ("swo_eps", "cph_eps"),
    ("TF_SWOS", "TF_CPHS"),
    ("_SWOS", "_CPHS"),
    ("SWOS", "CPHS"),
    ("SWO", "CPH"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SWOHTF":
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
    'NEXT_FAMILY = "close-path-hold-htf"',
    'NEXT_FAMILY = "range-wick-count-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-path-hold-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-wick-count-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-path-hold-htf",
    "  - Next shortest non-paused mechanism = range-wick-count-htf",
)
if "SIGNED_WICK_ORDER_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "SIGNED_WICK_ORDER_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_cph_z_level\(.*?\n    return cph_z, cph_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cph_z_level(
    bars: np.ndarray,
    look: int,
    cph_eps: float = CPH_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close path hold: sign(close − start close) × fraction of window bars
    whose close stays on that same side of the window-start close.

    cph_z=z(signed fraction); level=mean(fraction).
    Hold of path side. Distinct from close-thrust persistence.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        start = close[j0]
        end_disp = close[i] - start
        if not np.isfinite(start) or not np.isfinite(end_disp):
            continue
        side = 1.0 if end_disp >= 0.0 else -1.0
        hits = 0
        used = 0
        for j in range(j0, i + 1):
            if not np.isfinite(close[j]):
                continue
            used += 1
            disp = close[j] - start
            if abs(disp) <= float(cph_eps):
                hits += 1
            elif (disp > 0.0 and side > 0.0) or (disp < 0.0 and side < 0.0):
                hits += 1
        if used <= 0:
            continue
        frac = hits / float(used)
        signed[i] = side * frac
        level_raw[i] = frac
    cph_z = rolling_zscore(signed, look)
    cph_level = rolling_mean(level_raw, look)
    return cph_z, cph_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close path hold: sign(close − window-start close) × fraction of window bars
    whose close stays on that same side of the window-start close.
  - Arm |cph_z|≥Z_HI ∧ level≥CPH_FLOOR → Clear/Fail/Both.
  - Hold of path side. Distinct from close-thrust persistence.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CPH_FLOOR = 0.48  # mean signed-wick-order floor",
    "CPH_FLOOR = 0.48  # mean close-path-hold floor; lock after probe",
)
s = s.replace(
    '"""Signed-wick-order Clear/Fail."""',
    '"""Close-path-hold Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_path_hold_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_path_hold_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_path_hold_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cph files")
print("preserved", preserve)
