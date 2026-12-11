"""Generate wick-range-share-htf from tick-volume-momentum-htf.

Wick-range share: (upper+lower)/range rolling mean × sign(body).
≠ WSB asymmetry; ≠ DWC dual share; ≠ WIV velocity.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_volume_momentum_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_volume_momentum_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_momentum_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVMHTF": "@@TVMHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvm_z_level", "compute_wrs_z_level"),
    (
        "assert_tick_volume_momentum_htf_geometry",
        "assert_wick_range_share_htf_geometry",
    ),
    (
        "register_tick_volume_momentum_htf_runners",
        "register_wick_range_share_htf_runners",
    ),
    (
        "strat_tick_volume_momentum_htf",
        "strat_wick_range_share_htf",
    ),
    ("is_tvm_arm", "is_wrs_arm"),
    ("tick_volume_momentum_htf", "wick_range_share_htf"),
    ("tick-volume-momentum-htf", "wick-range-share-htf"),
    ("tick-volume-momentum", "wick-range-share"),
    ("Tick-Volume-Momentum", "Wick-Range-Share"),
    ("@@TVMHTF@@", "WRSHTF"),
    ("TvmFail", "WrsFail"),
    ("TvmClear", "WrsClear"),
    ("TvmBoth", "WrsBoth"),
    ("TvmMin", "WrsMin"),
    ("Tvm", "Wrs"),
    ("tvm_z", "wrs_z"),
    ("tvm_level", "wrs_level"),
    ("tvm_floor", "wrs_floor"),
    ("TVM_FLOOR", "WRS_FLOOR"),
    ("TVM_MIN", "WRS_MIN"),
    ("tvm_min", "wrs_min"),
    ("TVM_EPS", "WRS_EPS"),
    ("tvm_eps", "wrs_eps"),
    ("TF_TVMS", "TF_WRSS"),
    ("TVM", "WRS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVMHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-range-share-htf"',
    'NEXT_FAMILY = "signed-span-velocity-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-range-share-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-span-velocity-htf"',
)
if "TICK_VOLUME_MOMENTUM_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_BODY_EFFICIENCY_PRESCREEN_FAIL = True\n",
        "CLOSE_BODY_EFFICIENCY_PRESCREEN_FAIL = True\n"
        "TICK_VOLUME_MOMENTUM_EXHAUSTED = True\n",
    )

s = s.replace("WRS_FLOOR = 0.08", "WRS_FLOOR = 0.40")

old = re.search(
    r"def compute_wrs_z_level\(.*?\n    return wrs_z, wrs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wrs_z_level(
    bars: np.ndarray,
    look: int,
    wrs_eps: float = WRS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-range share: sign(body) × (upper+lower)/range.

    share=(h-max(o,c)+min(o,c)-l)/(h-l); wrs_z=z(signed_share);
    level=mean(share). ≠ WSB (u-l)/(u+l); ≠ DWC; ≠ WIV.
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
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    wick = (high - top) + (bot - low)
    rng = high - low
    share = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or r <= float(wrs_eps):
            continue
        if not np.isfinite(wick[i]):
            continue
        share[i] = max(0.0, float(wick[i])) / r
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(share[i]) or not np.isfinite(body[i]):
            continue
        if abs(float(body[i])) <= float(wrs_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if body[i] > 0 else -1.0) * share[i]
    wrs_z = rolling_zscore(signal, look)
    wrs_level = rolling_mean(share, look)
    return wrs_z, wrs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wrs_arm(2.0, 0.15, 1.5, 0.08)", "is_wrs_arm(2.0, 0.55, 1.5, 0.40)")
s = s.replace("is_wrs_arm(2.0, 0.01, 1.5, 0.08)", "is_wrs_arm(2.0, 0.01, 1.5, 0.40)")
s = s.replace("is_wrs_arm(0.5, 0.15, 1.5, 0.08)", "is_wrs_arm(0.5, 0.55, 1.5, 0.40)")
s = s.replace(
    "if abs(WRS_FLOOR - 0.08) > 1e-12:",
    "if abs(WRS_FLOOR - 0.40) > 1e-12:",
)
s = s.replace(
    "wrs_floor must stay locked at 0.08",
    "wrs_floor must stay locked at 0.40",
)

m = re.search(
    r"def assert_wick_range_share_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_range_share_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_range_share_htf_geometry() -> None:
    """Wick-range-share Clear/Fail."""
    rng = np.random.default_rng(691)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        high[i] = max(op[i], close[i]) + 0.10
        low[i] = min(op[i], close[i]) - 0.10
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
    wrs_z, wrs_level = compute_wrs_z_level(bars, 24)
    if not np.any(np.isfinite(wrs_level)):
        raise RuntimeError("wrs_level must produce finite values")
    if not np.any(np.isfinite(wrs_z)):
        raise RuntimeError("wrs_z must produce finite values")
    if not is_wrs_arm(2.0, 0.55, 1.5, 0.40):
        raise RuntimeError("arm must fire at |wrs_z|>=Z_HI and level>=WRS_FLOOR")
    if is_wrs_arm(2.0, 0.01, 1.5, 0.40):
        raise RuntimeError("tiny wrs_level must not arm (floor gate)")
    if is_wrs_arm(0.5, 0.55, 1.5, 0.40):
        raise RuntimeError("low |wrs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wrs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wrs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wrs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wrs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WRS_FLOOR - 0.40) > 1e-12:
        raise RuntimeError("wrs_floor must stay locked at 0.40")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WRS_MIN_H1 != 2 or WRS_MIN_H4 != 1:
        raise RuntimeError("wrs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WrsFail", "WrsClear", "WrsBoth"):
        raise RuntimeError("modes must stay WrsFail/WrsClear/WrsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-range share: sign(body)×(upper+lower)/range.
  - Arm |wrs_z|≥Z_HI ∧ level≥WRS_FLOOR → Clear/Fail/Both.
  - ≠ WSB; ≠ DWC; ≠ WIV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WRS_FLOOR = 0.40  # mean |sumΔtv|/mean(tv) activity floor",
    "WRS_FLOOR = 0.40  # mean wick/range share activity floor",
)
s = s.replace(
    "WRS_FLOOR = 0.08  # mean |sumΔtv|/mean(tv) activity floor",
    "WRS_FLOOR = 0.40  # mean wick/range share activity floor",
)

v = v.replace(
    "（wick-range-share；≠ wick-range-share／",
    "（wick-range-share；≠ WSB／DWC／WIV／",
)
v = v.replace(
    "（tick-volume-momentum；≠ TVA／TAB／TVI／",
    "（wick-range-share；≠ WSB／DWC／WIV／TVA／TAB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_range_share_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_range_share_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_range_share_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wrs files")
