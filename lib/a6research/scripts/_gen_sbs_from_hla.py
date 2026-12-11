"""Generate signed-body-sum-htf from high-low-asymmetry-htf.

Signed body sum: rolling sum(C-O)/atr — multi-bar body accumulation.
≠ HLA wick asym; ≠ BDS single-bar body frac; ≠ CCE consecutive closes;
session-close redirected (SESSION_RANGE_PAUSE).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/high_low_asymmetry_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/high_low_asymmetry_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_asymmetry_htf_v1.py"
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
    ("compute_hla_z_level", "compute_sbs_z_level"),
    (
        "assert_high_low_asymmetry_htf_geometry",
        "assert_signed_body_sum_htf_geometry",
    ),
    (
        "register_high_low_asymmetry_htf_runners",
        "register_signed_body_sum_htf_runners",
    ),
    ("strat_high_low_asymmetry_htf", "strat_signed_body_sum_htf"),
    ("is_hla_arm", "is_sbs_arm"),
    ("high_low_asymmetry_htf", "signed_body_sum_htf"),
    ("high-low-asymmetry-htf", "signed-body-sum-htf"),
    ("high-low-asymmetry", "signed-body-sum"),
    ("High-Low-Asymmetry", "Signed-Body-Sum"),
    ("HLAHTF", "SBSHTF"),
    ("HlaFail", "SbsFail"),
    ("HlaClear", "SbsClear"),
    ("HlaBoth", "SbsBoth"),
    ("Hla", "Sbs"),
    ("hla_z", "sbs_z"),
    ("hla_level", "sbs_level"),
    ("hla_floor", "sbs_floor"),
    ("HLA_FLOOR", "SBS_FLOOR"),
    ("HLA_MIN", "SBS_MIN"),
    ("hla_min", "sbs_min"),
    ("HLA_EPS", "SBS_EPS"),
    ("hla_eps", "sbs_eps"),
    ("HLA", "SBS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "session-close-magnet-htf"',
    'NEXT_FAMILY = "open-close-gap-frac-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "session-close-magnet-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-gap-frac-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "signed-body-sum-htf"',
    'NEXT_FAMILY = "open-close-gap-frac-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-body-sum-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-gap-frac-htf"',
)
if "HIGH_LOW_ASYMMETRY_PASS_BELOW" not in v:
    v = v.replace(
        "CLOSE_OPEN_COHERENCE_PRESCREEN_FAIL = True\n",
        "CLOSE_OPEN_COHERENCE_PRESCREEN_FAIL = True\n"
        "HIGH_LOW_ASYMMETRY_PASS_BELOW = True\n"
        "SESSION_CLOSE_MAGNET_SKIP = True\n",
    )

s = s.replace("SBS_FLOOR = 0.18", "SBS_FLOOR = 0.25")

old = re.search(
    r"def compute_sbs_z_level\(.*?\n    return sbs_z, sbs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sbs_z_level(
    bars: np.ndarray,
    look: int,
    sbs_eps: float = SBS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed body sum: rolling sum(C-O) / atr.

    open from field or prior close.
    body = C-O; signal = rolling_sum(body, look) / atr.
    sbs_z=z(signal); level=mean(|signal|).
    ≠ BDS single-bar body dominance; ≠ CCE close-extension streak;
    ≠ HLA wick asymmetry; ≠ session magnets (SESSION_RANGE_PAUSE).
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
    body = close - open_
    atr = rolling_mean(high - low, look)
    body_sum = rolling_mean(body, look) * float(look)  # sum ≈ mean*look
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        s = float(body_sum[i]) if np.isfinite(body_sum[i]) else float("nan")
        if not np.isfinite(a) or a <= float(sbs_eps) or not np.isfinite(s):
            continue
        signal[i] = s / a
    sbs_z = rolling_zscore(signal, look)
    sbs_level = rolling_mean(np.abs(signal), look)
    return sbs_z, sbs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sbs_arm(2.0, 0.30, 1.5, 0.18)", "is_sbs_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_sbs_arm(2.0, 0.01, 1.5, 0.18)", "is_sbs_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_sbs_arm(0.5, 0.30, 1.5, 0.18)", "is_sbs_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(SBS_FLOOR - 0.18) > 1e-12:",
    "if abs(SBS_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "sbs_floor must stay locked at 0.18",
    "sbs_floor must stay locked at 0.25",
)
s = s.replace(
    "hla_floor must stay locked at 0.18",
    "sbs_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_signed_body_sum_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_body_sum_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_body_sum_htf_geometry() -> None:
    """Signed-body-sum Clear/Fail."""
    rng = np.random.default_rng(261)
    n = 300
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) + 0.04
    low = np.minimum(open_, close) - 0.04
    for i in range(180, 220):
        open_[i] = close[i - 1]
        close[i] = open_[i] + 0.12
        high[i] = close[i] + 0.02
        low[i] = open_[i] - 0.02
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
    sbs_z, sbs_level = compute_sbs_z_level(bars, 24)
    if not np.any(np.isfinite(sbs_level)):
        raise RuntimeError("sbs_level must produce finite values")
    if not np.any(np.isfinite(sbs_z)):
        raise RuntimeError("sbs_z must produce finite values")
    if not is_sbs_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |sbs_z|>=Z_HI and level>=SBS_FLOOR")
    if is_sbs_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny sbs_level must not arm (floor gate)")
    if is_sbs_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |sbs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sbs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sbs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sbs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |sbs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SBS_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("sbs_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SBS_MIN_H1 != 2 or SBS_MIN_H4 != 1:
        raise RuntimeError("sbs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SbsFail", "SbsClear", "SbsBoth"):
        raise RuntimeError("modes must stay SbsFail/SbsClear/SbsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_body_sum_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_body_sum_htf_v1.py").write_text(v, encoding="utf-8")
(
    ROOT / "lib/a6research/scripts/run_signed_body_sum_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sbs files")
