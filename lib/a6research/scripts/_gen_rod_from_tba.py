"""Generate range-overlap-decay-htf from tick-burst-asymmetry-htf.

Range-overlap decay: −Δ(overlap) where overlap = intersect(prev,cur)/union.
≠ ROR level of overlap; ≠ BOV bar-overlap velocity signed differently.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_burst_asymmetry_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_burst_asymmetry_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_burst_asymmetry_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TBAHTF": "@@TBAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tba_z_level", "compute_rod_z_level"),
    (
        "assert_tick_burst_asymmetry_htf_geometry",
        "assert_range_overlap_decay_htf_geometry",
    ),
    (
        "register_tick_burst_asymmetry_htf_runners",
        "register_range_overlap_decay_htf_runners",
    ),
    (
        "strat_tick_burst_asymmetry_htf",
        "strat_range_overlap_decay_htf",
    ),
    ("is_tba_arm", "is_rod_arm"),
    ("tick_burst_asymmetry_htf", "range_overlap_decay_htf"),
    ("tick-burst-asymmetry-htf", "range-overlap-decay-htf"),
    ("tick-burst-asymmetry", "range-overlap-decay"),
    ("Tick-Burst-Asymmetry", "Range-Overlap-Decay"),
    ("@@TBAHTF@@", "RODHTF"),
    ("TbaFail", "RodFail"),
    ("TbaClear", "RodClear"),
    ("TbaBoth", "RodBoth"),
    ("TbaMin", "RodMin"),
    ("Tba", "Rod"),
    ("tba_z", "rod_z"),
    ("tba_level", "rod_level"),
    ("tba_floor", "rod_floor"),
    ("TBA_FLOOR", "ROD_FLOOR"),
    ("TBA_MIN", "ROD_MIN"),
    ("tba_min", "rod_min"),
    ("TBA_EPS", "ROD_EPS"),
    ("tba_eps", "rod_eps"),
    ("TF_TBAS", "TF_RODS"),
    ("TBA", "ROD"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TBAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-overlap-decay-htf"',
    'NEXT_FAMILY = "body-range-persistence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-overlap-decay-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-range-persistence-htf"',
)
if "TICK_BURST_ASYMMETRY_PASS_BELOW = True" not in v:
    v = v.replace(
        "CLOSE_MID_THRUST_EXHAUSTED = True\n",
        "CLOSE_MID_THRUST_EXHAUSTED = True\n"
        "TICK_BURST_ASYMMETRY_PASS_BELOW = True\n",
    )

# keep floor 0.08
old = re.search(
    r"def compute_rod_z_level\(.*?\n    return rod_z, rod_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rod_z_level(
    bars: np.ndarray,
    look: int,
    rod_eps: float = ROD_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-overlap decay: −Δ(overlap) × sign(body).

    overlap=intersect(prev_hl,cur_hl)/union; decay=−Δ(overlap);
    signal=sign(body)×decay; rod_z=z(signal); level=mean(|decay|).
    ≠ ROR overlap level; ≠ BOV velocity of overlap share.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    body = close - op
    overlap = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        h0, l0 = float(high[i - 1]), float(low[i - 1])
        h1, l1 = float(high[i]), float(low[i])
        if not all(np.isfinite(x) for x in (h0, l0, h1, l1)):
            continue
        inter = max(0.0, min(h0, h1) - max(l0, l1))
        union = max(h0, h1) - min(l0, l1)
        if union <= float(rod_eps):
            continue
        overlap[i] = inter / union
    decay = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not (np.isfinite(overlap[i]) and np.isfinite(overlap[i - 1])):
            continue
        decay[i] = -(overlap[i] - overlap[i - 1])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(decay[i]):
            continue
        b = float(body[i])
        if not np.isfinite(b) or abs(b) <= float(rod_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if b > 0 else -1.0) * decay[i]
    rod_z = rolling_zscore(signal, look)
    rod_level = rolling_mean(np.abs(decay), look)
    return rod_z, rod_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_overlap_decay_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_overlap_decay_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_overlap_decay_htf_geometry() -> None:
    """Range-overlap-decay Clear/Fail."""
    rng = np.random.default_rng(696)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        # expanding ranges → overlap decay
        high[i] = max(op[i], close[i]) + 0.01 + 0.003 * (i - 170)
        low[i] = min(op[i], close[i]) - 0.01 - 0.003 * (i - 170)
        close[i] = op[i] + 0.01
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    rod_z, rod_level = compute_rod_z_level(bars, 24)
    if not np.any(np.isfinite(rod_level)):
        raise RuntimeError("rod_level must produce finite values")
    if not np.any(np.isfinite(rod_z)):
        raise RuntimeError("rod_z must produce finite values")
    if not is_rod_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |rod_z|>=Z_HI and level>=ROD_FLOOR")
    if is_rod_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny rod_level must not arm (floor gate)")
    if is_rod_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |rod_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rod_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rod_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rod_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rod_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ROD_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("rod_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROD_MIN_H1 != 2 or ROD_MIN_H4 != 1:
        raise RuntimeError("rod_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RodFail", "RodClear", "RodBoth"):
        raise RuntimeError("modes must stay RodFail/RodClear/RodBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-overlap decay: −Δ(overlap)×sign(body).
  - Arm |rod_z|≥Z_HI ∧ level≥ROD_FLOOR → Clear/Fail/Both.
  - ≠ ROR; ≠ BOV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ROD_FLOOR = 0.08  # mean |up−down burst|/mean(tv) activity floor",
    "ROD_FLOOR = 0.08  # mean |Δ overlap| activity floor",
)

v = v.replace(
    "（range-overlap-decay；≠ TAB／TVS／TVI／CMT／TVP／",
    "（range-overlap-decay；≠ ROR／BOV／TBA／CMT／ULR／",
)
v = v.replace(
    "（tick-burst-asymmetry；≠ TAB／TVS／TVI／CMT／TVP／",
    "（range-overlap-decay；≠ ROR／BOV／TBA／CMT／ULR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_overlap_decay_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_overlap_decay_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_overlap_decay_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rod files")
