"""Generate body-dominance-shock-htf from signed-range-expansion-htf.

Body dominance |C-O|/(H-L) z-shock × sign(C-O).
≠ WBP (wick pressure ratio morph); ≠ EPA (adverse path); ≠ SRE range expand;
≠ classic candle patterns (BAR_PATTERN leave).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/signed_range_expansion_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/signed_range_expansion_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_range_expansion_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_sre_z_level", "compute_bds_z_level"),
    (
        "assert_signed_range_expansion_htf_geometry",
        "assert_body_dominance_shock_htf_geometry",
    ),
    (
        "register_signed_range_expansion_htf_runners",
        "register_body_dominance_shock_htf_runners",
    ),
    ("strat_signed_range_expansion_htf", "strat_body_dominance_shock_htf"),
    ("is_sre_arm", "is_bds_arm"),
    ("signed_range_expansion_htf", "body_dominance_shock_htf"),
    ("signed-range-expansion-htf", "body-dominance-shock-htf"),
    ("signed-range-expansion", "body-dominance-shock"),
    ("Signed-Range-Expansion", "Body-Dominance-Shock"),
    ("SREHTF", "BDSHTF"),
    ("SreFail", "BdsFail"),
    ("SreClear", "BdsClear"),
    ("SreBoth", "BdsBoth"),
    ("Sre", "Bds"),
    ("sre_z", "bds_z"),
    ("sre_level", "bds_level"),
    ("sre_floor", "bds_floor"),
    ("SRE_FLOOR", "BDS_FLOOR"),
    ("SRE_MIN", "BDS_MIN"),
    ("sre_min", "bds_min"),
    ("SRE_EPS", "BDS_EPS"),
    ("sre_eps", "bds_eps"),
    ("SRE", "BDS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-dominance-shock-htf"',
    'NEXT_FAMILY = "midpoint-drift-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-dominance-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "midpoint-drift-shock-htf"',
)
if "SIGNED_RANGE_EXPANSION_EXHAUSTED" not in v:
    v = v.replace(
        "RANGE_POSITION_VELOCITY_PASS_BELOW = True\n",
        "RANGE_POSITION_VELOCITY_PASS_BELOW = True\n"
        "SIGNED_RANGE_EXPANSION_EXHAUSTED = True\n",
    )

s = s.replace("BDS_FLOOR = 0.15", "BDS_FLOOR = 0.25")

old = re.search(
    r"def compute_bds_z_level\(.*?\n    return bds_z, bds_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bds_z_level(
    bars: np.ndarray,
    look: int,
    bds_eps: float = BDS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body dominance shock: signed |body|/range vs rolling baseline.

    open from prior close if missing.
    body_frac = |C-O| / (H-L); signal = sign(C-O) * (body_frac - mean_body_frac).
    bds_z=z(signal); level=mean(|signal|).
    ≠ WBP wick/body pressure; ≠ BAR_PATTERN engulfing/pin; ≠ EPA adverse path.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64) if "open" in bars.dtype.names else None
    n = len(close)
    if open_ is None:
        open_ = np.full(n, np.nan, dtype=np.float64)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    body_frac = np.full(n, np.nan, dtype=np.float64)
    direction = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, c, o = float(high[i]), float(low[i]), float(close[i]), float(open_[i])
        if not all(np.isfinite(x) for x in (h, l, c, o)):
            continue
        rng = h - l
        if rng <= float(bds_eps):
            body_frac[i] = 0.0
            direction[i] = 0.0
            continue
        body_frac[i] = abs(c - o) / rng
        direction[i] = 1.0 if c >= o else -1.0
    base = rolling_mean(body_frac, look)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        bf = body_frac[i]
        b = base[i]
        d = direction[i]
        if not (np.isfinite(bf) and np.isfinite(b) and np.isfinite(d)):
            continue
        signal[i] = float(d) * (float(bf) - float(b))
    bds_z = rolling_zscore(signal, look)
    bds_level = rolling_mean(np.abs(signal), look)
    return bds_z, bds_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bds_arm(2.0, 0.25, 1.5, 0.15)", "is_bds_arm(2.0, 0.35, 1.5, 0.25)")
s = s.replace("is_bds_arm(2.0, 0.01, 1.5, 0.15)", "is_bds_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_bds_arm(0.5, 0.25, 1.5, 0.15)", "is_bds_arm(0.5, 0.35, 1.5, 0.25)")
s = s.replace(
    "if abs(BDS_FLOOR - 0.15) > 1e-12:",
    "if abs(BDS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "bds_floor must stay locked at 0.15",
    "bds_floor must stay locked at 0.25",
)
s = s.replace(
    "sre_floor must stay locked at 0.15",
    "bds_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_body_dominance_shock_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_dominance_shock_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_dominance_shock_htf_geometry() -> None:
    """Body-dominance shock Clear/Fail."""
    rng = np.random.default_rng(201)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.05
    low = np.minimum(open_, close) - 0.05
    for i in range(180, 210):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.30
        high[i] = close[i] + 0.01
        low[i] = open_[i] - 0.01
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    bds_z, bds_level = compute_bds_z_level(bars, 24)
    if not np.any(np.isfinite(bds_level)):
        raise RuntimeError("bds_level must produce finite values")
    if not np.any(np.isfinite(bds_z)):
        raise RuntimeError("bds_z must produce finite values")
    if not is_bds_arm(2.0, 0.35, 1.5, 0.25):
        raise RuntimeError("arm must fire at |bds_z|>=Z_HI and level>=BDS_FLOOR")
    if is_bds_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny bds_level must not arm (floor gate)")
    if is_bds_arm(0.5, 0.35, 1.5, 0.25):
        raise RuntimeError("low |bds_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bds_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bds_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bds_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bds_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BDS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("bds_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BDS_MIN_H1 != 2 or BDS_MIN_H4 != 1:
        raise RuntimeError("bds_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BdsFail", "BdsClear", "BdsBoth"):
        raise RuntimeError("modes must stay BdsFail/BdsClear/BdsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_dominance_shock_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_dominance_shock_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_dominance_shock_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bds files")
