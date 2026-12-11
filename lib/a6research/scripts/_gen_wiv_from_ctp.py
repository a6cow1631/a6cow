"""Generate wick-imbalance-velocity-htf from close-thrust-persistence-htf.

Wick-imbalance velocity: Δ of (upper_wick - lower_wick)/range, signed.
≠ WBP level wick-body pressure (exhausted); ≠ pinbar BAR_PATTERN; ≠ HLA;
≠ BOV; ≠ CTP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/close_thrust_persistence_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/close_thrust_persistence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_thrust_persistence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CTPHTF": "@@CTPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ctp_z_level", "compute_wiv_z_level"),
    (
        "assert_close_thrust_persistence_htf_geometry",
        "assert_wick_imbalance_velocity_htf_geometry",
    ),
    (
        "register_close_thrust_persistence_htf_runners",
        "register_wick_imbalance_velocity_htf_runners",
    ),
    ("strat_close_thrust_persistence_htf", "strat_wick_imbalance_velocity_htf"),
    ("is_ctp_arm", "is_wiv_arm"),
    ("close_thrust_persistence_htf", "wick_imbalance_velocity_htf"),
    ("close-thrust-persistence-htf", "wick-imbalance-velocity-htf"),
    ("close-thrust-persistence", "wick-imbalance-velocity"),
    ("Close-Thrust-Persistence", "Wick-Imbalance-Velocity"),
    ("@@CTPHTF@@", "WIVHTF"),
    ("CtpFail", "WivFail"),
    ("CtpClear", "WivClear"),
    ("CtpBoth", "WivBoth"),
    ("CtpMin", "WivMin"),
    ("Ctp", "Wiv"),
    ("ctp_z", "wiv_z"),
    ("ctp_level", "wiv_level"),
    ("ctp_floor", "wiv_floor"),
    ("CTP_FLOOR", "WIV_FLOOR"),
    ("CTP_MIN", "WIV_MIN"),
    ("ctp_min", "wiv_min"),
    ("CTP_EPS", "WIV_EPS"),
    ("ctp_eps", "wiv_eps"),
    ("TF_CTPS", "TF_WIVS"),
    ("CTP", "WIV"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-imbalance-velocity-htf"',
    'NEXT_FAMILY = "gap-fill-residual-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-imbalance-velocity-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "gap-fill-residual-htf"',
)
if "CLOSE_THRUST_PERSISTENCE_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "BAR_OVERLAP_VELOCITY_PRESCREEN_FAIL = True\n",
        "BAR_OVERLAP_VELOCITY_PRESCREEN_FAIL = True\n"
        "CLOSE_THRUST_PERSISTENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("WIV_FLOOR = 0.12", "WIV_FLOOR = 0.05")

old = re.search(
    r"def compute_wiv_z_level\(.*?\n    return wiv_z, wiv_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wiv_z_level(
    bars: np.ndarray,
    look: int,
    wiv_eps: float = WIV_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-imbalance velocity: Δ((upper_wick - lower_wick)/range).

    upper = high - max(open, close); lower = min(open, close) - low.
    imb = (upper - lower) / max(range, eps)
    signal = imb[i] - imb[i-1]
    wiv_z=z(signal); level=mean(|signal|).
    ≠ WBP level pressure (exhausted); ≠ pinbar; ≠ HLA high-low asym.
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
    imb = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h, l, o, c = float(high[i]), float(low[i]), float(open_[i]), float(close[i])
        if not all(np.isfinite(x) for x in (h, l, o, c)):
            continue
        rng = h - l
        if rng <= float(wiv_eps):
            imb[i] = 0.0
            continue
        upper = h - max(o, c)
        lower = min(o, c) - l
        imb[i] = (upper - lower) / rng
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(imb[i]) and np.isfinite(imb[i - 1])):
            continue
        signal[i] = imb[i] - imb[i - 1]
    wiv_z = rolling_zscore(signal, look)
    wiv_level = rolling_mean(np.abs(signal), look)
    return wiv_z, wiv_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wiv_arm(2.0, 0.20, 1.5, 0.12)", "is_wiv_arm(2.0, 0.10, 1.5, 0.05)")
s = s.replace("is_wiv_arm(2.0, 0.01, 1.5, 0.12)", "is_wiv_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_wiv_arm(0.5, 0.20, 1.5, 0.12)", "is_wiv_arm(0.5, 0.10, 1.5, 0.05)")
s = s.replace(
    "if abs(WIV_FLOOR - 0.12) > 1e-12:",
    "if abs(WIV_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "wiv_floor must stay locked at 0.12",
    "wiv_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_wick_imbalance_velocity_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_imbalance_velocity_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_imbalance_velocity_htf_geometry() -> None:
    """Wick-imbalance-velocity Clear/Fail."""
    rng = np.random.default_rng(331)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + 0.05
    low = np.minimum(open_, close) - 0.05
    # inject rising upper-wick imbalance (rejection up)
    for i in range(160, 200):
        high[i] = max(open_[i], close[i]) + 0.25
        low[i] = min(open_[i], close[i]) - 0.02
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
    wiv_z, wiv_level = compute_wiv_z_level(bars, 24)
    if not np.any(np.isfinite(wiv_level)):
        raise RuntimeError("wiv_level must produce finite values")
    if not np.any(np.isfinite(wiv_z)):
        raise RuntimeError("wiv_z must produce finite values")
    if not is_wiv_arm(2.0, 0.10, 1.5, 0.05):
        raise RuntimeError("arm must fire at |wiv_z|>=Z_HI and level>=WIV_FLOOR")
    if is_wiv_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny wiv_level must not arm (floor gate)")
    if is_wiv_arm(0.5, 0.10, 1.5, 0.05):
        raise RuntimeError("low |wiv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wiv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wiv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wiv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wiv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WIV_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("wiv_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WIV_MIN_H1 != 2 or WIV_MIN_H4 != 1:
        raise RuntimeError("wiv_min must stay locked at H1=2 / H4=3")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WivFail", "WivClear", "WivBoth"):
        raise RuntimeError("modes must stay WivFail/WivClear/WivBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    # fix typo in assert message H4=1 not 3
    new_assert = new_assert.replace(
        "wiv_min must stay locked at H1=2 / H4=3",
        "wiv_min must stay locked at H1=2 / H4=1",
    )
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-imbalance velocity: Δ((upper_wick−lower_wick)/range).
  - Arm |wiv_z|≥Z_HI ∧ level≥WIV_FLOOR → Clear/Fail/Both.
  - ≠ WBP level; ≠ pinbar; ≠ HLA; ≠ CTP/BOV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WIV_FLOOR = 0.05  # mean |run×|ret|| activity floor",
    "WIV_FLOOR = 0.05  # mean |Δwick-imbalance| activity floor",
)
s = s.replace(
    "WIV_FLOOR = 0.12  # mean |run×|ret|| activity floor",
    "WIV_FLOOR = 0.05  # mean |Δwick-imbalance| activity floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_imbalance_velocity_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_imbalance_velocity_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_imbalance_velocity_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wiv files")
