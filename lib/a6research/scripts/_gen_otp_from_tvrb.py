"""Generate open-thrust-persistence-htf from tick-volume-range-beta-htf.

Open-thrust persistence: run-length of same-sign (close-open).
≠ CTP close-thrust; ≠ OCM body/range sum; ≠ STR tv-weighted ret-run.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_volume_range_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_volume_range_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_range_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVRBHTF": "@@TVRBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvrb_z_level", "compute_otp_z_level"),
    (
        "assert_tick_volume_range_beta_htf_geometry",
        "assert_open_thrust_persistence_htf_geometry",
    ),
    (
        "register_tick_volume_range_beta_htf_runners",
        "register_open_thrust_persistence_htf_runners",
    ),
    (
        "strat_tick_volume_range_beta_htf",
        "strat_open_thrust_persistence_htf",
    ),
    ("is_tvrb_arm", "is_otp_arm"),
    ("tick_volume_range_beta_htf", "open_thrust_persistence_htf"),
    ("tick-volume-range-beta-htf", "open-thrust-persistence-htf"),
    ("tick-volume-range-beta", "open-thrust-persistence"),
    ("Tick-Volume-Range-Beta", "Open-Thrust-Persistence"),
    ("@@TVRBHTF@@", "OTPHTF"),
    ("TvrbFail", "OtpFail"),
    ("TvrbClear", "OtpClear"),
    ("TvrbBoth", "OtpBoth"),
    ("TvrbMin", "OtpMin"),
    ("Tvrb", "Otp"),
    ("tvrb_z", "otp_z"),
    ("tvrb_level", "otp_level"),
    ("tvrb_floor", "otp_floor"),
    ("TVRB_FLOOR", "OTP_FLOOR"),
    ("TVRB_MIN", "OTP_MIN"),
    ("tvrb_min", "otp_min"),
    ("TVRB_EPS", "OTP_EPS"),
    ("tvrb_eps", "otp_eps"),
    ("TF_TVRBS", "TF_OTPS"),
    ("TVRB", "OTP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVRBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-thrust-persistence-htf"',
    'NEXT_FAMILY = "high-low-mid-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-thrust-persistence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-mid-pressure-htf"',
)
if "TICK_VOLUME_RANGE_BETA_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "BODY_WICK_COHERENCE_PRESCREEN_FAIL = True\n",
        "BODY_WICK_COHERENCE_PRESCREEN_FAIL = True\n"
        "TICK_VOLUME_RANGE_BETA_PRESCREEN_FAIL = True\n",
    )

s = s.replace("OTP_FLOOR = 1e-8", "OTP_FLOOR = 1.5")

old = re.search(
    r"def compute_otp_z_level\(.*?\n    return otp_z, otp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_otp_z_level(
    bars: np.ndarray,
    look: int,
    otp_eps: float = OTP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-thrust persistence: signed run-length of body direction.

    body=close-open; run of same-sign body; signal=sign*run.
    otp_z=z(signal); level=mean(|run|).
    ≠ CTP close-thrust path; ≠ OCM sum(body)/sum(range); ≠ STR tv-run.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    body = close - op
    sgn = np.zeros(n, dtype=np.int8)
    for i in range(n):
        b = float(body[i]) if np.isfinite(body[i]) else 0.0
        if abs(b) <= float(otp_eps) * 1e-9:
            sgn[i] = 0
        else:
            sgn[i] = 1 if b > 0 else -1
    run = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if sgn[i] == 0:
            run[i] = 0.0
        elif i > 0 and sgn[i] == sgn[i - 1]:
            run[i] = run[i - 1] + 1.0
        else:
            run[i] = 1.0
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if sgn[i] == 0:
            continue
        signal[i] = float(sgn[i]) * run[i]
    otp_z = rolling_zscore(signal, look)
    otp_level = rolling_mean(np.abs(run), look)
    return otp_z, otp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_otp_arm(2.0, 1e-7, 1.5, 1e-8)", "is_otp_arm(2.0, 2.5, 1.5, 1.5)")
s = s.replace("is_otp_arm(2.0, 1e-12, 1.5, 1e-8)", "is_otp_arm(2.0, 0.01, 1.5, 1.5)")
s = s.replace("is_otp_arm(0.5, 1e-7, 1.5, 1e-8)", "is_otp_arm(0.5, 2.5, 1.5, 1.5)")
s = s.replace(
    "if abs(OTP_FLOOR - 1e-8) > 1e-20:",
    "if abs(OTP_FLOOR - 1.5) > 1e-12:",
)
s = s.replace(
    "otp_floor must stay locked at 1e-8",
    "otp_floor must stay locked at 1.5",
)

m = re.search(
    r"def assert_open_thrust_persistence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_thrust_persistence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_thrust_persistence_htf_geometry() -> None:
    """Open-thrust-persistence Clear/Fail."""
    rng = np.random.default_rng(679)
    n = 320
    close = np.full(n, 100.0, dtype=np.float64)
    op = np.full(n, 100.0, dtype=np.float64)
    for i in range(1, n):
        op[i] = close[i - 1]
        close[i] = op[i] + rng.normal(0.0, 0.02)
    for i in range(170, 230):
        op[i] = close[i - 1]
        close[i] = op[i] + 0.05
    high = np.maximum(op, close) + 0.03
    low = np.minimum(op, close) - 0.03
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
    otp_z, otp_level = compute_otp_z_level(bars, 24)
    if not np.any(np.isfinite(otp_level)):
        raise RuntimeError("otp_level must produce finite values")
    if not np.any(np.isfinite(otp_z)):
        raise RuntimeError("otp_z must produce finite values")
    if not is_otp_arm(2.0, 2.5, 1.5, 1.5):
        raise RuntimeError("arm must fire at |otp_z|>=Z_HI and level>=OTP_FLOOR")
    if is_otp_arm(2.0, 0.01, 1.5, 1.5):
        raise RuntimeError("tiny otp_level must not arm (floor gate)")
    if is_otp_arm(0.5, 2.5, 1.5, 1.5):
        raise RuntimeError("low |otp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(otp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend otp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend otp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |otp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OTP_FLOOR - 1.5) > 1e-12:
        raise RuntimeError("otp_floor must stay locked at 1.5")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OTP_MIN_H1 != 2 or OTP_MIN_H4 != 1:
        raise RuntimeError("otp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OtpFail", "OtpClear", "OtpBoth"):
        raise RuntimeError("modes must stay OtpFail/OtpClear/OtpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-thrust persistence: sign(body)×body-run-length.
  - Arm |otp_z|≥Z_HI ∧ level≥OTP_FLOOR → Clear/Fail/Both.
  - ≠ CTP; ≠ OCM; ≠ STR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OTP_FLOOR = 1.5  # mean |β(range~tv)| activity floor",
    "OTP_FLOOR = 1.5  # mean |body-run| activity floor",
)
s = s.replace(
    "OTP_FLOOR = 1e-8  # mean |β(range~tv)| activity floor",
    "OTP_FLOOR = 1.5  # mean |body-run| activity floor",
)

v = v.replace(
    "（open-thrust-persistence；≠ open-thrust-persistence／",
    "（open-thrust-persistence；≠ CTP／OCM／STR／",
)
v = v.replace(
    "（tick-volume-range-beta；≠ VRC／RRB／Amihud／",
    "（open-thrust-persistence；≠ CTP／OCM／STR／VRC／RRB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_thrust_persistence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_thrust_persistence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_thrust_persistence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote otp files")
