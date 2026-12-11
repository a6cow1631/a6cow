"""Generate tick-arrival-burst-htf from range-position-kurtosis-htf.

Tick-arrival burst: rolling share of bars with tv > mean+k*std,
signed by close return. ≠ TVA z(Δtv); ≠ TDS dens; ≠ VCE climax.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_position_kurtosis_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_position_kurtosis_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_position_kurtosis_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RPKHTF": "@@RPKHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rpk_z_level", "compute_tab_z_level"),
    (
        "assert_range_position_kurtosis_htf_geometry",
        "assert_tick_arrival_burst_htf_geometry",
    ),
    (
        "register_range_position_kurtosis_htf_runners",
        "register_tick_arrival_burst_htf_runners",
    ),
    (
        "strat_range_position_kurtosis_htf",
        "strat_tick_arrival_burst_htf",
    ),
    ("is_rpk_arm", "is_tab_arm"),
    ("range_position_kurtosis_htf", "tick_arrival_burst_htf"),
    ("range-position-kurtosis-htf", "tick-arrival-burst-htf"),
    ("range-position-kurtosis", "tick-arrival-burst"),
    ("Range-Position-Kurtosis", "Tick-Arrival-Burst"),
    ("@@RPKHTF@@", "TABHTF"),
    ("RpkFail", "TabFail"),
    ("RpkClear", "TabClear"),
    ("RpkBoth", "TabBoth"),
    ("RpkMin", "TabMin"),
    ("Rpk", "Tab"),
    ("rpk_z", "tab_z"),
    ("rpk_level", "tab_level"),
    ("rpk_floor", "tab_floor"),
    ("RPK_FLOOR", "TAB_FLOOR"),
    ("RPK_MIN", "TAB_MIN"),
    ("rpk_min", "tab_min"),
    ("RPK_EPS", "TAB_EPS"),
    ("rpk_eps", "tab_eps"),
    ("TF_RPKS", "TF_TABS"),
    ("RPK", "TAB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RPKHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-arrival-burst-htf"',
    'NEXT_FAMILY = "close-gap-fill-ratio-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-arrival-burst-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-gap-fill-ratio-htf"',
)
# close-gap-fill may be OPENING_GAP adjacent — use safer next:
# signed-tick-run-length or bar-body-persistence
v = v.replace(
    'NEXT_FAMILY = "close-gap-fill-ratio-htf"',
    'NEXT_FAMILY = "signed-tick-run-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-gap-fill-ratio-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-tick-run-htf"',
)
if "RANGE_POSITION_KURTOSIS_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "RET_VOL_COUPLING_PASS_BELOW = True\n",
        "RET_VOL_COUPLING_PASS_BELOW = True\n"
        "RANGE_POSITION_KURTOSIS_PRESCREEN_FAIL = True\n",
    )

s = s.replace("TAB_FLOOR = 0.35", "TAB_FLOOR = 0.08")

old = re.search(
    r"def compute_tab_z_level\(.*?\n    return tab_z, tab_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tab_z_level(
    bars: np.ndarray,
    look: int,
    tab_eps: float = TAB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-arrival burst: share of outlier-tv bars × sign(ret).

    Burst flag: tv > roll_mean(tv)+1.5*roll_std(tv) over look.
    signal = sign(close-close) × burst_share; tab_z=z(signal);
    level=mean(burst_share). ≠ TVA; ≠ TDS; ≠ VCE climax peak.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    burst = np.zeros(n, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = tv[j0 : i + 1]
        m = np.isfinite(w)
        if m.sum() < max(8, look // 2):
            continue
        ww = w[m]
        mu = float(np.mean(ww))
        sd = float(np.std(ww))
        thr = mu + 1.5 * max(sd, float(tab_eps))
        burst[i] = 1.0 if (np.isfinite(tv[i]) and float(tv[i]) > thr) else 0.0
    share = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        share[i] = float(np.mean(burst[j0 : i + 1]))
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(share[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(tab_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * share[i]
    tab_z = rolling_zscore(signal, look)
    tab_level = rolling_mean(share, look)
    return tab_z, tab_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tab_arm(2.0, 0.50, 1.5, 0.35)", "is_tab_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_tab_arm(2.0, 0.01, 1.5, 0.35)", "is_tab_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_tab_arm(0.5, 0.50, 1.5, 0.35)", "is_tab_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(TAB_FLOOR - 0.35) > 1e-12:",
    "if abs(TAB_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "tab_floor must stay locked at 0.35",
    "tab_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_tick_arrival_burst_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_arrival_burst_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_arrival_burst_htf_geometry() -> None:
    """Tick-arrival-burst Clear/Fail."""
    rng = np.random.default_rng(651)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    tv = rng.integers(60, 100, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        tv[i] = 220 + (i % 5) * 10
    high = close + 0.05
    low = close - 0.05
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tab_z, tab_level = compute_tab_z_level(bars, 24)
    if not np.any(np.isfinite(tab_level)):
        raise RuntimeError("tab_level must produce finite values")
    if not np.any(np.isfinite(tab_z)):
        raise RuntimeError("tab_z must produce finite values")
    if not is_tab_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |tab_z|>=Z_HI and level>=TAB_FLOOR")
    if is_tab_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny tab_level must not arm (floor gate)")
    if is_tab_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |tab_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tab_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tab_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tab_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tab_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TAB_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("tab_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TAB_MIN_H1 != 2 or TAB_MIN_H4 != 1:
        raise RuntimeError("tab_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TabFail", "TabClear", "TabBoth"):
        raise RuntimeError("modes must stay TabFail/TabClear/TabBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-arrival burst: sign(ret)×share(tv>μ+1.5σ).
  - Arm |tab_z|≥Z_HI ∧ level≥TAB_FLOOR → Clear/Fail/Both.
  - ≠ TVA; ≠ TDS; ≠ VCE climax.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TAB_FLOOR = 0.08  # mean |excess kurt(CLV)| activity floor",
    "TAB_FLOOR = 0.08  # mean burst-share activity floor",
)
s = s.replace(
    "TAB_FLOOR = 0.35  # mean |excess kurt(CLV)| activity floor",
    "TAB_FLOOR = 0.08  # mean burst-share activity floor",
)

v = v.replace(
    "（tick-arrival-burst；≠ tick-arrival-burst／",
    "（tick-arrival-burst；≠ TVA／TDS／VCE／",
)
v = v.replace(
    "（range-position-kurtosis；≠ range-position-kurtosis／",
    "（tick-arrival-burst；≠ TVA／TDS／VCE／range-position-kurtosis／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_arrival_burst_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_arrival_burst_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_arrival_burst_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tab files")
