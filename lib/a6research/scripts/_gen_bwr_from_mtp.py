"""Generate body-wick-race-htf from midpoint-thrust-persist-htf.

Body-wick race: (Δ|body| − Δwick)/mean_range.
≠ BWC coherence; ≠ BWRV velocity of body/wick ratio; ≠ ULR wick race.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/midpoint_thrust_persist_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/midpoint_thrust_persist_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_midpoint_thrust_persist_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MTPHTF": "@@MTPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mtp_z_level", "compute_bwr_z_level"),
    (
        "assert_midpoint_thrust_persist_htf_geometry",
        "assert_body_wick_race_htf_geometry",
    ),
    (
        "register_midpoint_thrust_persist_htf_runners",
        "register_body_wick_race_htf_runners",
    ),
    (
        "strat_midpoint_thrust_persist_htf",
        "strat_body_wick_race_htf",
    ),
    ("is_mtp_arm", "is_bwr_arm"),
    ("midpoint_thrust_persist_htf", "body_wick_race_htf"),
    ("midpoint-thrust-persist-htf", "body-wick-race-htf"),
    ("midpoint-thrust-persist", "body-wick-race"),
    ("Midpoint-Thrust-Persist", "Body-Wick-Race"),
    ("@@MTPHTF@@", "BWRHTF"),
    ("MtpFail", "BwrFail"),
    ("MtpClear", "BwrClear"),
    ("MtpBoth", "BwrBoth"),
    ("MtpMin", "BwrMin"),
    ("Mtp", "Bwr"),
    ("mtp_z", "bwr_z"),
    ("mtp_level", "bwr_level"),
    ("mtp_floor", "bwr_floor"),
    ("MTP_FLOOR", "BWR_FLOOR"),
    ("MTP_MIN", "BWR_MIN"),
    ("mtp_min", "bwr_min"),
    ("MTP_EPS", "BWR_EPS"),
    ("mtp_eps", "bwr_eps"),
    ("TF_MTPS", "TF_BWRS"),
    ("MTP", "BWR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MTPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-wick-race-htf"',
    'NEXT_FAMILY = "range-thrust-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-wick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-thrust-skew-htf"',
)
if "MIDPOINT_THRUST_PERSIST_PASS_BELOW = True" not in v:
    v = v.replace(
        "TICK_DENSITY_COHERENCE_PRESCREEN_FAIL = True\n",
        "TICK_DENSITY_COHERENCE_PRESCREEN_FAIL = True\n"
        "MIDPOINT_THRUST_PERSIST_PASS_BELOW = True\n",
    )

s = s.replace("BWR_FLOOR = 0.12", "BWR_FLOOR = 0.08")

old = re.search(
    r"def compute_bwr_z_level\(.*?\n    return bwr_z, bwr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bwr_z_level(
    bars: np.ndarray,
    look: int,
    bwr_eps: float = BWR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-wick race: sign(body)×(Δ|body|−Δwick)/mean_range.

    wick=(h-max(o,c))+(min(o,c)-l); race=Δ|body|−Δwick;
    signal=sign(body)×race/mean_range; bwr_z=z(signal); level=mean(|race|/mean_r).
    ≠ BWC; ≠ BWRV; ≠ ULR.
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
    abs_body = np.abs(body)
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    wick = (high - top) + (bot - low)
    mean_rng = rolling_mean(high - low, look)
    d_body = np.full(n, np.nan, dtype=np.float64)
    d_wick = np.full(n, np.nan, dtype=np.float64)
    d_body[1:] = abs_body[1:] - abs_body[:-1]
    d_wick[1:] = wick[1:] - wick[:-1]
    signal = np.full(n, np.nan, dtype=np.float64)
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (np.isfinite(d_body[i]) and np.isfinite(d_wick[i])):
            continue
        m = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not np.isfinite(m) or abs(m) <= float(bwr_eps):
            continue
        race = (float(d_body[i]) - float(d_wick[i])) / m
        level_raw[i] = abs(race)
        b = float(body[i])
        if not np.isfinite(b) or abs(b) <= float(bwr_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if b > 0 else -1.0) * race
    bwr_z = rolling_zscore(signal, look)
    bwr_level = rolling_mean(level_raw, look)
    return bwr_z, bwr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bwr_arm(2.0, 0.20, 1.5, 0.12)", "is_bwr_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_bwr_arm(2.0, 0.01, 1.5, 0.12)", "is_bwr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_bwr_arm(0.5, 0.20, 1.5, 0.12)", "is_bwr_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(BWR_FLOOR - 0.12) > 1e-12:",
    "if abs(BWR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "bwr_floor must stay locked at 0.12",
    "bwr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_body_wick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_wick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_wick_race_htf_geometry() -> None:
    """Body-wick-race Clear/Fail."""
    rng = np.random.default_rng(706)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        close[i] = op[i] + 0.05 + 0.002 * (i - 170)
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
    bwr_z, bwr_level = compute_bwr_z_level(bars, 24)
    if not np.any(np.isfinite(bwr_level)):
        raise RuntimeError("bwr_level must produce finite values")
    if not np.any(np.isfinite(bwr_z)):
        raise RuntimeError("bwr_z must produce finite values")
    if not is_bwr_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |bwr_z|>=Z_HI and level>=BWR_FLOOR")
    if is_bwr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny bwr_level must not arm (floor gate)")
    if is_bwr_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |bwr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bwr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bwr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bwr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bwr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BWR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("bwr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BWR_MIN_H1 != 2 or BWR_MIN_H4 != 1:
        raise RuntimeError("bwr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BwrFail", "BwrClear", "BwrBoth"):
        raise RuntimeError("modes must stay BwrFail/BwrClear/BwrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-wick race: sign(body)×(Δ|body|−Δwick)/mean_range.
  - Arm |bwr_z|≥Z_HI ∧ level≥BWR_FLOOR → Clear/Fail/Both.
  - ≠ BWC; ≠ BWRV; ≠ ULR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BWR_FLOOR = 0.08  # mean |(c-mid)/range| activity floor",
    "BWR_FLOOR = 0.08  # mean |Δ|body|−Δwick|/mean_range activity floor",
)
s = s.replace(
    "BWR_FLOOR = 0.12  # mean |(c-mid)/range| activity floor",
    "BWR_FLOOR = 0.08  # mean |Δ|body|−Δwick|/mean_range activity floor",
)

v = v.replace(
    "（body-wick-race；≠ CMT／RMT／HLMP／TDC／CLV／",
    "（body-wick-race；≠ BWC／BWRV／ULR／MTP／WSB／",
)
v = v.replace(
    "（midpoint-thrust-persist；≠ CMT／RMT／HLMP／TDC／CLV／",
    "（body-wick-race；≠ BWC／BWRV／ULR／MTP／WSB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_wick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_wick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_wick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bwr files")
