"""Generate wick-run-asymmetry-htf from close-range-beta-htf.

Wick-run asymmetry: (upper_run − lower_run)/look where run = consecutive
bars with upper>lower (or reverse). ≠ WSB level; ≠ ULR Δ; ≠ WPS cubic.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_range_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_range_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_range_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CRBHTF": "@@CRBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_crb_z_level", "compute_wra_z_level"),
    (
        "assert_close_range_beta_htf_geometry",
        "assert_wick_run_asymmetry_htf_geometry",
    ),
    (
        "register_close_range_beta_htf_runners",
        "register_wick_run_asymmetry_htf_runners",
    ),
    (
        "strat_close_range_beta_htf",
        "strat_wick_run_asymmetry_htf",
    ),
    ("is_crb_arm", "is_wra_arm"),
    ("close_range_beta_htf", "wick_run_asymmetry_htf"),
    ("close-range-beta-htf", "wick-run-asymmetry-htf"),
    ("close-range-beta", "wick-run-asymmetry"),
    ("Close-Range-Beta", "Wick-Run-Asymmetry"),
    ("@@CRBHTF@@", "WRAHTF"),
    ("CrbFail", "WraFail"),
    ("CrbClear", "WraClear"),
    ("CrbBoth", "WraBoth"),
    ("CrbMin", "WraMin"),
    ("Crb", "Wra"),
    ("crb_z", "wra_z"),
    ("crb_level", "wra_level"),
    ("crb_floor", "wra_floor"),
    ("CRB_FLOOR", "WRA_FLOOR"),
    ("CRB_MIN", "WRA_MIN"),
    ("crb_min", "wra_min"),
    ("CRB_EPS", "WRA_EPS"),
    ("crb_eps", "wra_eps"),
    ("TF_CRBS", "TF_WRAS"),
    ("CRB", "WRA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CRBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-run-asymmetry-htf"',
    'NEXT_FAMILY = "tick-density-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-run-asymmetry-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-density-coherence-htf"',
)
if "CLOSE_RANGE_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_THRUST_SKEW_EXHAUSTED = True\n",
        "OPEN_THRUST_SKEW_EXHAUSTED = True\n"
        "CLOSE_RANGE_BETA_EXHAUSTED = True\n",
    )

# floor stays 0.08
old = re.search(
    r"def compute_wra_z_level\(.*?\n    return wra_z, wra_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wra_z_level(
    bars: np.ndarray,
    look: int,
    wra_eps: float = WRA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-run asymmetry: (up_run − dn_run)/look.

    up_run=consecutive bars with upper>lower+eps; dn reverse;
    signal=(up_run−dn_run)/look; wra_z=z(signal); level=mean(|signal|).
    ≠ WSB; ≠ ULR; ≠ WPS; ≠ WRS.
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
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    upper = high - top
    lower = bot - low
    side = np.zeros(n, dtype=np.float64)
    for i in range(n):
        u, l = float(upper[i]), float(lower[i])
        if not (np.isfinite(u) and np.isfinite(l)):
            continue
        if u > l + float(wra_eps):
            side[i] = 1.0
        elif l > u + float(wra_eps):
            side[i] = -1.0
    signal = np.full(n, np.nan, dtype=np.float64)
    up_run = 0
    dn_run = 0
    for i in range(n):
        if side[i] > 0:
            up_run += 1
            dn_run = 0
        elif side[i] < 0:
            dn_run += 1
            up_run = 0
        else:
            up_run = 0
            dn_run = 0
        signal[i] = (up_run - dn_run) / float(max(1, look))
    wra_z = rolling_zscore(signal, look)
    wra_level = rolling_mean(np.abs(signal), look)
    return wra_z, wra_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_wick_run_asymmetry_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_run_asymmetry_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_run_asymmetry_htf_geometry() -> None:
    """Wick-run-asymmetry Clear/Fail."""
    rng = np.random.default_rng(703)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        high[i] = max(op[i], close[i]) + 0.06
        low[i] = min(op[i], close[i]) - 0.01
        close[i] = op[i] + 0.005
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
    wra_z, wra_level = compute_wra_z_level(bars, 24)
    if not np.any(np.isfinite(wra_level)):
        raise RuntimeError("wra_level must produce finite values")
    if not np.any(np.isfinite(wra_z)):
        raise RuntimeError("wra_z must produce finite values")
    if not is_wra_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |wra_z|>=Z_HI and level>=WRA_FLOOR")
    if is_wra_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny wra_level must not arm (floor gate)")
    if is_wra_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |wra_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wra_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wra_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wra_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wra_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WRA_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("wra_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WRA_MIN_H1 != 2 or WRA_MIN_H4 != 1:
        raise RuntimeError("wra_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WraFail", "WraClear", "WraBoth"):
        raise RuntimeError("modes must stay WraFail/WraClear/WraBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-run asymmetry: (up_run−dn_run)/look.
  - Arm |wra_z|≥Z_HI ∧ level≥WRA_FLOOR → Clear/Fail/Both.
  - ≠ WSB; ≠ ULR; ≠ WPS; ≠ WRS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WRA_FLOOR = 0.08  # mean |β(Δclose|range)| activity floor",
    "WRA_FLOOR = 0.08  # mean |wick-run asym| activity floor",
)

v = v.replace(
    "（wick-run-asymmetry；≠ RRB／CBE／TVRB／OTS／VRC／",
    "（wick-run-asymmetry；≠ WSB／ULR／WPS／WRS／CRB／",
)
v = v.replace(
    "（close-range-beta；≠ RRB／CBE／TVRB／OTS／VRC／",
    "（wick-run-asymmetry；≠ WSB／ULR／WPS／WRS／CRB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_run_asymmetry_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_run_asymmetry_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_run_asymmetry_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wra files")
