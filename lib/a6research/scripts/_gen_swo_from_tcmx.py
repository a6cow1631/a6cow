"""Generate signed-wick-order-htf from tick-close-median-cross-htf.

Signed wick order: sign(sum Δc) × fraction of bars where upper wick > lower wick.
Order count, not wick-imbalance velocity and not a median-cross rename.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    ROOT / "lib/a6research/tick_close_median_cross_htf_strats_v1.py",
    ROOT / "lib/a6research/tick_close_median_cross_htf_v1.py",
    ROOT / "lib/a6research/scripts/run_tick_close_median_cross_htf_v1.py",
]
texts = [p.read_text(encoding="utf-8") for p in FILES]
blob = "\n".join(texts)
family_re = re.compile(
    r"^(?:compute_tcmx_z_level|is_tcmx_arm|tcmx_.*|TCMX_.*|TCMXS|TF_TCMXS|_TCMXS.*|TCMXHTF|THICK_EDGE_TCMXHTF.*|Tcmx.*)$"
)
preserve = []
for tok in sorted(
    set(re.findall(r"[A-Za-z0-9_]*[Tt][Cc][Mm][Xx][A-Za-z0-9_]*", blob)),
    key=len,
    reverse=True,
):
    if family_re.match(tok):
        continue
    if "TCMX" in tok or "tcmx" in tok or "Tcmx" in tok:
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
    "TCMXHTF": "@@XXTCMXHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tcmx_z_level", "compute_swo_z_level"),
    (
        "assert_tick_close_median_cross_htf_geometry",
        "assert_signed_wick_order_htf_geometry",
    ),
    (
        "register_tick_close_median_cross_htf_runners",
        "register_signed_wick_order_htf_runners",
    ),
    ("strat_tick_close_median_cross_htf", "strat_signed_wick_order_htf"),
    ("is_tcmx_arm", "is_swo_arm"),
    ("tick_close_median_cross_htf", "signed_wick_order_htf"),
    ("tick-close-median-cross-htf", "signed-wick-order-htf"),
    ("tick-close-median-cross", "signed-wick-order"),
    ("Tick-Close-Median-Cross", "Signed-Wick-Order"),
    ("@@XXTCMXHTF@@", "SWOHTF"),
    ("TcmxFail", "SwoFail"),
    ("TcmxClear", "SwoClear"),
    ("Tcmx@@XXBTH@@", "Swo@@XXBTH@@"),
    ("TcmxMin", "SwoMin"),
    ("Tcmx", "Swo"),
    ("tcmx_z", "swo_z"),
    ("tcmx_level", "swo_level"),
    ("tcmx_floor", "swo_floor"),
    ("TCMX_FLOOR", "SWO_FLOOR"),
    ("TCMX_MIN", "SWO_MIN"),
    ("tcmx_min", "swo_min"),
    ("TCMX_EPS", "SWO_EPS"),
    ("tcmx_eps", "swo_eps"),
    ("TF_TCMXS", "TF_SWOS"),
    ("_TCMXS", "_SWOS"),
    ("TCMXS", "SWOS"),
    ("TCMX", "SWO"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TCMXHTF":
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
    'NEXT_FAMILY = "close-open-gap-count-htf"',
    'NEXT_FAMILY = "tick-span-order-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-gap-count-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-order-htf"',
)
v = v.replace(
    "  - Next shortest non-paused mechanism = close-open-gap-count-htf",
    "  - Next shortest non-paused mechanism = tick-span-order-htf",
)
if "TICK_CLOSE_MEDIAN_CROSS_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "TICK_CLOSE_MEDIAN_CROSS_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_swo_z_level\(.*?\n    return swo_z, swo_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_swo_z_level(
    bars: np.ndarray,
    look: int,
    swo_eps: float = SWO_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed wick order: sign(sum Δc) × fraction of bars with upper wick > lower wick.

    upper = high − max(open, close); lower = min(open, close) − low.
    swo_z=z(signed fraction); level=mean(fraction).
    Order count. Distinct from wick-imbalance velocity.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(close)
    if "open" in bars.dtype.names:
        open_ = np.asarray(bars["open"], dtype=np.float64)
    else:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    order = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if not (np.isfinite(upper[i]) and np.isfinite(lower[i])):
            continue
        if upper[i] > lower[i] + float(swo_eps):
            order[i] = 1.0
    ret = np.full(n, np.nan, dtype=np.float64)
    ret[1:] = close[1:] - close[:-1]
    signed = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        frac = float(np.mean(order[j0 : i + 1]))
        net = float(np.nansum(ret[j0 : i + 1]))
        if not np.isfinite(frac) or not np.isfinite(net):
            continue
        signed[i] = (1.0 if net >= 0.0 else -1.0) * frac
        level_raw[i] = frac
    swo_z = rolling_zscore(signed, look)
    swo_level = rolling_mean(level_raw, look)
    return swo_z, swo_level

'''
s = s[: old.start()] + new + s[old.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed wick order: sign(sum Δc) × fraction of bars where upper wick exceeds lower wick.
  - Arm |swo_z|≥Z_HI ∧ level≥SWO_FLOOR → Clear/Fail/Both.
  - Order count. Distinct from wick-imbalance velocity Δ((upper−lower)/range).
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SWO_FLOOR = 0.02  # mean tick-close median-cross floor",
    "SWO_FLOOR = 0.02  # mean signed-wick-order floor; lock after probe",
)
s = s.replace(
    '"""Tick-close-median-cross Clear/Fail."""',
    '"""Signed-wick-order Clear/Fail."""',
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_wick_order_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_wick_order_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_wick_order_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote swo files")
print("preserved", preserve)
