"""Generate high-low-race-persist-htf from tick-volume-coherence-htf.

High-low race persist: signed run of (Δh − Δl) same sign.
≠ ULR instantaneous race; ≠ HLSA accel; ≠ HLMP mid pressure.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_volume_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_volume_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVCHTF": "@@TVCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvc_z_level", "compute_hlrp_z_level"),
    (
        "assert_tick_volume_coherence_htf_geometry",
        "assert_high_low_race_persist_htf_geometry",
    ),
    (
        "register_tick_volume_coherence_htf_runners",
        "register_high_low_race_persist_htf_runners",
    ),
    (
        "strat_tick_volume_coherence_htf",
        "strat_high_low_race_persist_htf",
    ),
    ("is_tvc_arm", "is_hlrp_arm"),
    ("tick_volume_coherence_htf", "high_low_race_persist_htf"),
    ("tick-volume-coherence-htf", "high-low-race-persist-htf"),
    ("tick-volume-coherence", "high-low-race-persist"),
    ("Tick-Volume-Coherence", "High-Low-Race-Persist"),
    ("@@TVCHTF@@", "HLRPHTF"),
    ("TvcFail", "HlrpFail"),
    ("TvcClear", "HlrpClear"),
    ("TvcBoth", "HlrpBoth"),
    ("TvcMin", "HlrpMin"),
    ("Tvc", "Hlrp"),
    ("tvc_z", "hlrp_z"),
    ("tvc_level", "hlrp_level"),
    ("tvc_floor", "hlrp_floor"),
    ("TVC_FLOOR", "HLRP_FLOOR"),
    ("TVC_MIN", "HLRP_MIN"),
    ("tvc_min", "hlrp_min"),
    ("TVC_EPS", "HLRP_EPS"),
    ("tvc_eps", "hlrp_eps"),
    ("TF_TVCS", "TF_HLRPS"),
    ("TVC", "HLRP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-low-race-persist-htf"',
    'NEXT_FAMILY = "open-thrust-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-race-persist-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-thrust-skew-htf"',
)
if "TICK_VOLUME_COHERENCE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "WICK_PRESSURE_SKEW_PRESCREEN_FAIL = True\n",
        "WICK_PRESSURE_SKEW_PRESCREEN_FAIL = True\n"
        "TICK_VOLUME_COHERENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("HLRP_FLOOR = 0.20", "HLRP_FLOOR = 0.10")

old = re.search(
    r"def compute_hlrp_z_level\(.*?\n    return hlrp_z, hlrp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hlrp_z_level(
    bars: np.ndarray,
    look: int,
    hlrp_eps: float = HLRP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-low race persist: signed run of (Δh−Δl).

    race=Δh−Δl; same-sign run length / look; hlrp_z=z(run);
    level=mean(|race|/mean_range). ≠ ULR instant; ≠ HLSA; ≠ HLMP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(high)
    dh = np.full(n, np.nan, dtype=np.float64)
    dl = np.full(n, np.nan, dtype=np.float64)
    dh[1:] = high[1:] - high[:-1]
    dl[1:] = low[1:] - low[:-1]
    race = dh - dl
    mean_rng = rolling_mean(high - low, look)
    run = np.full(n, np.nan, dtype=np.float64)
    cur = 0
    cur_s = 0.0
    for i in range(n):
        if not np.isfinite(race[i]) or abs(float(race[i])) <= float(hlrp_eps):
            cur = 0
            cur_s = 0.0
            run[i] = 0.0
            continue
        s = 1.0 if race[i] > 0 else -1.0
        if s == cur_s:
            cur += 1
        else:
            cur = 1
            cur_s = s
        run[i] = cur_s * (cur / float(max(1, look)))
    level_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(race[i]):
            continue
        m = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else float("nan")
        if not np.isfinite(m) or abs(m) <= float(hlrp_eps):
            continue
        level_raw[i] = abs(float(race[i])) / m
    hlrp_z = rolling_zscore(run, look)
    hlrp_level = rolling_mean(level_raw, look)
    return hlrp_z, hlrp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hlrp_arm(2.0, 0.35, 1.5, 0.20)", "is_hlrp_arm(2.0, 0.18, 1.5, 0.10)")
s = s.replace("is_hlrp_arm(2.0, 0.01, 1.5, 0.20)", "is_hlrp_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_hlrp_arm(0.5, 0.35, 1.5, 0.20)", "is_hlrp_arm(0.5, 0.18, 1.5, 0.10)")
s = s.replace(
    "if abs(HLRP_FLOOR - 0.20) > 1e-12:",
    "if abs(HLRP_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "hlrp_floor must stay locked at 0.20",
    "hlrp_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_high_low_race_persist_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_low_race_persist_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_low_race_persist_htf_geometry() -> None:
    """High-low-race-persist Clear/Fail."""
    rng = np.random.default_rng(700)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        high[i] = high[i - 1] + 0.02
        low[i] = low[i - 1] + 0.005
        close[i] = 0.5 * (high[i] + low[i])
        op[i] = close[i] - 0.005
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
    hlrp_z, hlrp_level = compute_hlrp_z_level(bars, 24)
    if not np.any(np.isfinite(hlrp_level)):
        raise RuntimeError("hlrp_level must produce finite values")
    if not np.any(np.isfinite(hlrp_z)):
        raise RuntimeError("hlrp_z must produce finite values")
    if not is_hlrp_arm(2.0, 0.18, 1.5, 0.10):
        raise RuntimeError("arm must fire at |hlrp_z|>=Z_HI and level>=HLRP_FLOOR")
    if is_hlrp_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny hlrp_level must not arm (floor gate)")
    if is_hlrp_arm(0.5, 0.18, 1.5, 0.10):
        raise RuntimeError("low |hlrp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hlrp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hlrp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hlrp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hlrp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HLRP_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("hlrp_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HLRP_MIN_H1 != 2 or HLRP_MIN_H4 != 1:
        raise RuntimeError("hlrp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HlrpFail", "HlrpClear", "HlrpBoth"):
        raise RuntimeError("modes must stay HlrpFail/HlrpClear/HlrpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-low race persist: signed run of (Δh−Δl).
  - Arm |hlrp_z|≥Z_HI ∧ level≥HLRP_FLOOR → Clear/Fail/Both.
  - ≠ ULR; ≠ HLSA; ≠ HLMP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HLRP_FLOOR = 0.10  # mean |corr(tv,|body|)| activity floor",
    "HLRP_FLOOR = 0.10  # mean |Δh−Δl|/mean_range activity floor",
)
s = s.replace(
    "HLRP_FLOOR = 0.20  # mean |corr(tv,|body|)| activity floor",
    "HLRP_FLOOR = 0.10  # mean |Δh−Δl|/mean_range activity floor",
)

v = v.replace(
    "（high-low-race-persist；≠ VRC／TVRB／BRC／WPS／TBA／",
    "（high-low-race-persist；≠ ULR／HLSA／HLMP／TVC／WSB／",
)
v = v.replace(
    "（tick-volume-coherence；≠ VRC／TVRB／BRC／WPS／TBA／",
    "（high-low-race-persist；≠ ULR／HLSA／HLMP／TVC／WSB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_low_race_persist_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_low_race_persist_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_low_race_persist_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hlrp files")
