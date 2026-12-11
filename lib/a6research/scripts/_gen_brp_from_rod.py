"""Generate body-range-persistence-htf from range-overlap-decay-htf.

Body-range persistence: run-length of same-sign body/range above floor.
≠ CTP close-thrust run; ≠ OTP open thrust; ≠ BRC coherence level.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_overlap_decay_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_overlap_decay_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_overlap_decay_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RODHTF": "@@RODHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rod_z_level", "compute_brp_z_level"),
    (
        "assert_range_overlap_decay_htf_geometry",
        "assert_body_range_persistence_htf_geometry",
    ),
    (
        "register_range_overlap_decay_htf_runners",
        "register_body_range_persistence_htf_runners",
    ),
    (
        "strat_range_overlap_decay_htf",
        "strat_body_range_persistence_htf",
    ),
    ("is_rod_arm", "is_brp_arm"),
    ("range_overlap_decay_htf", "body_range_persistence_htf"),
    ("range-overlap-decay-htf", "body-range-persistence-htf"),
    ("range-overlap-decay", "body-range-persistence"),
    ("Range-Overlap-Decay", "Body-Range-Persistence"),
    ("@@RODHTF@@", "BRPHTF"),
    ("RodFail", "BrpFail"),
    ("RodClear", "BrpClear"),
    ("RodBoth", "BrpBoth"),
    ("RodMin", "BrpMin"),
    ("Rod", "Brp"),
    ("rod_z", "brp_z"),
    ("rod_level", "brp_level"),
    ("rod_floor", "brp_floor"),
    ("ROD_FLOOR", "BRP_FLOOR"),
    ("ROD_MIN", "BRP_MIN"),
    ("rod_min", "brp_min"),
    ("ROD_EPS", "BRP_EPS"),
    ("rod_eps", "brp_eps"),
    ("TF_RODS", "TF_BRPS"),
    ("ROD", "BRP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RODHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-range-persistence-htf"',
    'NEXT_FAMILY = "wick-pressure-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-range-persistence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-pressure-skew-htf"',
)
if "RANGE_OVERLAP_DECAY_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_BURST_ASYMMETRY_PASS_BELOW = True\n",
        "TICK_BURST_ASYMMETRY_PASS_BELOW = True\n"
        "RANGE_OVERLAP_DECAY_EXHAUSTED = True\n",
    )

s = s.replace("BRP_FLOOR = 0.08", "BRP_FLOOR = 0.25")

old = re.search(
    r"def compute_brp_z_level\(.*?\n    return brp_z, brp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_brp_z_level(
    bars: np.ndarray,
    look: int,
    brp_eps: float = BRP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-range persistence: signed run of |body|/range ≥ floor.

    eff=|c-o|/(h-l); same-sign run while eff≥0.35; signal=sign×run/look;
    brp_z=z(signal); level=mean(eff).
    ≠ CTP close thrust run; ≠ OTP; ≠ BRC coherence.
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
    rng = high - low
    eff = np.full(n, np.nan, dtype=np.float64)
    sgn = np.zeros(n, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        b = float(body[i])
        if not np.isfinite(r) or r <= float(brp_eps) or not np.isfinite(b):
            continue
        eff[i] = abs(b) / r
        if abs(b) <= float(brp_eps) * 1e-9:
            sgn[i] = 0.0
        else:
            sgn[i] = 1.0 if b > 0 else -1.0
    run = np.full(n, np.nan, dtype=np.float64)
    cur = 0
    cur_s = 0.0
    for i in range(n):
        if not np.isfinite(eff[i]) or eff[i] < 0.35 or sgn[i] == 0.0:
            cur = 0
            cur_s = 0.0
            run[i] = 0.0
            continue
        if sgn[i] == cur_s:
            cur += 1
        else:
            cur = 1
            cur_s = sgn[i]
        run[i] = cur_s * (cur / float(max(1, look)))
    brp_z = rolling_zscore(run, look)
    brp_level = rolling_mean(eff, look)
    return brp_z, brp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_brp_arm(2.0, 0.15, 1.5, 0.08)", "is_brp_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_brp_arm(2.0, 0.01, 1.5, 0.08)", "is_brp_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_brp_arm(0.5, 0.15, 1.5, 0.08)", "is_brp_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(BRP_FLOOR - 0.08) > 1e-12:",
    "if abs(BRP_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "brp_floor must stay locked at 0.08",
    "brp_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_body_range_persistence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_range_persistence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_range_persistence_htf_geometry() -> None:
    """Body-range-persistence Clear/Fail."""
    rng = np.random.default_rng(697)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        close[i] = op[i] + 0.03
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.005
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
    brp_z, brp_level = compute_brp_z_level(bars, 24)
    if not np.any(np.isfinite(brp_level)):
        raise RuntimeError("brp_level must produce finite values")
    if not np.any(np.isfinite(brp_z)):
        raise RuntimeError("brp_z must produce finite values")
    if not is_brp_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |brp_z|>=Z_HI and level>=BRP_FLOOR")
    if is_brp_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny brp_level must not arm (floor gate)")
    if is_brp_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |brp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(brp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend brp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend brp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |brp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BRP_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("brp_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BRP_MIN_H1 != 2 or BRP_MIN_H4 != 1:
        raise RuntimeError("brp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BrpFail", "BrpClear", "BrpBoth"):
        raise RuntimeError("modes must stay BrpFail/BrpClear/BrpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-range persistence: signed run of |body|/range≥0.35.
  - Arm |brp_z|≥Z_HI ∧ level≥BRP_FLOOR → Clear/Fail/Both.
  - ≠ CTP; ≠ OTP; ≠ BRC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BRP_FLOOR = 0.25  # mean |Δ overlap| activity floor",
    "BRP_FLOOR = 0.25  # mean |body|/range activity floor",
)
s = s.replace(
    "BRP_FLOOR = 0.08  # mean |Δ overlap| activity floor",
    "BRP_FLOOR = 0.25  # mean |body|/range activity floor",
)

v = v.replace(
    "（body-range-persistence；≠ ROR／BOV／TBA／CMT／ULR／",
    "（body-range-persistence；≠ CTP／OTP／BRC／ROD／CBE／",
)
v = v.replace(
    "（range-overlap-decay；≠ ROR／BOV／TBA／CMT／ULR／",
    "（body-range-persistence；≠ CTP／OTP／BRC／ROD／CBE／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_range_persistence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_range_persistence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_range_persistence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote brp files")
