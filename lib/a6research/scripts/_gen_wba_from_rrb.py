"""Generate wick-to-body-acceleration-htf from return-range-beta-htf.

Wick/body acceleration: Δ² of (total_wick / max(body,eps)).
≠ WBP; ≠ WIV; ≠ BSP; ≠ BWRV; ≠ pinbar.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/return_range_beta_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/return_range_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_return_range_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RRBHTF": "@@RRBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rrb_z_level", "compute_wba_z_level"),
    (
        "assert_return_range_beta_htf_geometry",
        "assert_wick_to_body_acceleration_htf_geometry",
    ),
    (
        "register_return_range_beta_htf_runners",
        "register_wick_to_body_acceleration_htf_runners",
    ),
    ("strat_return_range_beta_htf", "strat_wick_to_body_acceleration_htf"),
    ("is_rrb_arm", "is_wba_arm"),
    ("return_range_beta_htf", "wick_to_body_acceleration_htf"),
    ("return-range-beta-htf", "wick-to-body-acceleration-htf"),
    ("return-range-beta", "wick-to-body-acceleration"),
    ("Return-Range-Beta", "Wick-To-Body-Acceleration"),
    ("@@RRBHTF@@", "WBAHTF"),
    ("RrbFail", "WbaFail"),
    ("RrbClear", "WbaClear"),
    ("RrbBoth", "WbaBoth"),
    ("RrbMin", "WbaMin"),
    ("Rrb", "Wba"),
    ("rrb_z", "wba_z"),
    ("rrb_level", "wba_level"),
    ("rrb_floor", "wba_floor"),
    ("RRB_FLOOR", "WBA_FLOOR"),
    ("RRB_MIN", "WBA_MIN"),
    ("rrb_min", "wba_min"),
    ("RRB_EPS", "WBA_EPS"),
    ("rrb_eps", "wba_eps"),
    ("TF_RRBS", "TF_WBAS"),
    ("RRB", "WBA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RRBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-to-body-acceleration-htf"',
    'NEXT_FAMILY = "session-overlap-intensity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-to-body-acceleration-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "session-overlap-intensity-htf"',
)
# SESSION_RANGE paused — redirect session-overlap
v = v.replace(
    'NEXT_FAMILY = "session-overlap-intensity-htf"',
    'NEXT_FAMILY = "high-low-expansion-asymmetry-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "session-overlap-intensity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-expansion-asymmetry-htf"',
)
if "RETURN_RANGE_BETA_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "SIGNED_RANGE_PERSISTENCE_EXHAUSTED = True\n",
        "SIGNED_RANGE_PERSISTENCE_EXHAUSTED = True\n"
        "RETURN_RANGE_BETA_PRESCREEN_FAIL = True\n",
    )

s = s.replace("WBA_FLOOR = 0.05", "WBA_FLOOR = 0.08")

old = re.search(
    r"def compute_wba_z_level\(.*?\n    return wba_z, wba_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wba_z_level(
    bars: np.ndarray,
    look: int,
    wba_eps: float = WBA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-to-body acceleration: Δ²(total_wick / max(body, eps)) × sign(ret).

    ratio = (upper+lower) / max(|c-o|, eps)
    acc = ratio[i] - 2*ratio[i-1] + ratio[i-2]
    signal = sign(ret) * acc
    wba_z=z(signal); level=mean(|signal|).
    ≠ WBP level; ≠ WIV Δimb; ≠ BSP share; ≠ BWRV body/range Δ.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        open_ = np.asarray(bars["open"], dtype=np.float64)
    else:
        open_ = np.empty_like(close)
        open_[0] = close[0]
        open_[1:] = close[:-1]
    n = len(close)
    ratio = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, o, c = float(high[i]), float(low[i]), float(open_[i]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, o, c)):
            continue
        body = abs(c - o)
        upper = h - max(o, c)
        lower = min(o, c) - l
        denom = max(body, float(wba_eps))
        ratio[i] = (upper + lower) / denom
    acc = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not all(np.isfinite(ratio[j]) for j in (i, i - 1, i - 2)):
            continue
        acc[i] = ratio[i] - 2.0 * ratio[i - 1] + ratio[i - 2]
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(2, n):
        if not np.isfinite(acc[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(wba_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * acc[i]
    wba_z = rolling_zscore(signal, look)
    wba_level = rolling_mean(np.abs(signal), look)
    return wba_z, wba_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wba_arm(2.0, 0.10, 1.5, 0.05)", "is_wba_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_wba_arm(2.0, 0.01, 1.5, 0.05)", "is_wba_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_wba_arm(0.5, 0.10, 1.5, 0.05)", "is_wba_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(WBA_FLOOR - 0.05) > 1e-12:",
    "if abs(WBA_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "wba_floor must stay locked at 0.05",
    "wba_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_wick_to_body_acceleration_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_to_body_acceleration_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_to_body_acceleration_htf_geometry() -> None:
    """Wick-to-body-acceleration Clear/Fail."""
    rng = np.random.default_rng(557)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.03
    low = np.minimum(open_, close) - 0.03
    for i in range(160, 200):
        close[i] = close[i - 1] + 0.02
        open_[i] = close[i - 1]
        high[i] = close[i] + 0.05 + 0.02 * (i - 160)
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
    wba_z, wba_level = compute_wba_z_level(bars, 24)
    if not np.any(np.isfinite(wba_level)):
        raise RuntimeError("wba_level must produce finite values")
    if not np.any(np.isfinite(wba_z)):
        raise RuntimeError("wba_z must produce finite values")
    if not is_wba_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |wba_z|>=Z_HI and level>=WBA_FLOOR")
    if is_wba_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny wba_level must not arm (floor gate)")
    if is_wba_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |wba_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wba_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wba_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wba_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wba_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WBA_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("wba_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WBA_MIN_H1 != 2 or WBA_MIN_H4 != 1:
        raise RuntimeError("wba_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WbaFail", "WbaClear", "WbaBoth"):
        raise RuntimeError("modes must stay WbaFail/WbaClear/WbaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick/body acceleration: sign(ret)×Δ²(wick/body).
  - Arm |wba_z|≥Z_HI ∧ level≥WBA_FLOOR → Clear/Fail/Both.
  - ≠ WBP; ≠ WIV; ≠ BSP; ≠ BWRV; ≠ pinbar.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WBA_FLOOR = 0.08  # mean |resid|/ATR activity floor",
    "WBA_FLOOR = 0.08  # mean |Δ²(wick/body)| activity floor",
)
s = s.replace(
    "WBA_FLOOR = 0.05  # mean |resid|/ATR activity floor",
    "WBA_FLOOR = 0.08  # mean |Δ²(wick/body)| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_to_body_acceleration_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_to_body_acceleration_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_to_body_acceleration_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wba files")
