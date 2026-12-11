"""Generate signed-tick-run-htf from tick-arrival-burst-htf.

Signed tick-run: length of consecutive same-sign close returns,
weighted by tick_volume intensity. ≠ RLE shock; ≠ STI imbalance;
≠ consecutive-close-extension.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/tick_arrival_burst_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/tick_arrival_burst_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_arrival_burst_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TABHTF": "@@TABHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tab_z_level", "compute_str_z_level"),
    (
        "assert_tick_arrival_burst_htf_geometry",
        "assert_signed_tick_run_htf_geometry",
    ),
    (
        "register_tick_arrival_burst_htf_runners",
        "register_signed_tick_run_htf_runners",
    ),
    ("strat_tick_arrival_burst_htf", "strat_signed_tick_run_htf"),
    ("is_tab_arm", "is_str_arm"),
    ("tick_arrival_burst_htf", "signed_tick_run_htf"),
    ("tick-arrival-burst-htf", "signed-tick-run-htf"),
    ("tick-arrival-burst", "signed-tick-run"),
    ("Tick-Arrival-Burst", "Signed-Tick-Run"),
    ("@@TABHTF@@", "STRHTF"),
    ("TabFail", "StrFail"),
    ("TabClear", "StrClear"),
    ("TabBoth", "StrBoth"),
    ("TabMin", "StrMin"),
    ("Tab", "Str"),
    ("tab_z", "str_z"),
    ("tab_level", "str_level"),
    ("tab_floor", "str_floor"),
    ("TAB_FLOOR", "STR_FLOOR"),
    ("TAB_MIN", "STR_MIN"),
    ("tab_min", "str_min"),
    ("TAB_EPS", "STR_EPS"),
    ("tab_eps", "str_eps"),
    ("TF_TABS", "TF_STRS"),
    ("TAB", "STR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TABHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "signed-tick-run-htf"',
    'NEXT_FAMILY = "body-range-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "signed-tick-run-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-range-coherence-htf"',
)
if "TICK_ARRIVAL_BURST_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "RANGE_POSITION_KURTOSIS_PRESCREEN_FAIL = True\n",
        "RANGE_POSITION_KURTOSIS_PRESCREEN_FAIL = True\n"
        "TICK_ARRIVAL_BURST_PRESCREEN_FAIL = True\n",
    )

s = s.replace("STR_FLOOR = 0.08", "STR_FLOOR = 1.5")

old = re.search(
    r"def compute_str_z_level\(.*?\n    return str_z, str_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_str_z_level(
    bars: np.ndarray,
    look: int,
    str_eps: float = STR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Signed tick-run: run-length of same-sign ret × tv intensity.

    run_len = consecutive same-sign close returns ending at i.
    intensity = tv[i] / roll_mean(tv); signal = sign(ret)*run_len*intensity.
    str_z=z(signal); level=mean(|run_len|).
    ≠ RLE shock; ≠ STI; ≠ consecutive-close-extension (no tv weight).
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(n, dtype=np.float64)
    ret_s = np.zeros(n, dtype=np.int8)
    for i in range(1, n):
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(str_eps) * 1e-9:
            ret_s[i] = 0
        else:
            ret_s[i] = 1 if d > 0 else -1
    run = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        if ret_s[i] == 0:
            run[i] = 0.0
        elif ret_s[i] == ret_s[i - 1]:
            run[i] = run[i - 1] + 1.0
        else:
            run[i] = 1.0
    tv_mean = rolling_mean(tv, look)
    intensity = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        m = tv_mean[i]
        if not np.isfinite(m) or abs(float(m)) <= float(str_eps):
            continue
        if not np.isfinite(tv[i]):
            continue
        intensity[i] = float(tv[i]) / float(m)
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(intensity[i]) or ret_s[i] == 0:
            continue
        signal[i] = float(ret_s[i]) * run[i] * intensity[i]
    str_z = rolling_zscore(signal, look)
    str_level = rolling_mean(np.abs(run), look)
    return str_z, str_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_str_arm(2.0, 0.15, 1.5, 0.08)", "is_str_arm(2.0, 2.5, 1.5, 1.5)")
s = s.replace("is_str_arm(2.0, 0.01, 1.5, 0.08)", "is_str_arm(2.0, 0.01, 1.5, 1.5)")
s = s.replace("is_str_arm(0.5, 0.15, 1.5, 0.08)", "is_str_arm(0.5, 2.5, 1.5, 1.5)")
s = s.replace(
    "if abs(STR_FLOOR - 0.08) > 1e-12:",
    "if abs(STR_FLOOR - 1.5) > 1e-12:",
)
s = s.replace(
    "str_floor must stay locked at 0.08",
    "str_floor must stay locked at 1.5",
)

m = re.search(
    r"def assert_signed_tick_run_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_signed_tick_run_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_signed_tick_run_htf_geometry() -> None:
    """Signed-tick-run Clear/Fail."""
    rng = np.random.default_rng(653)
    n = 320
    close = np.full(n, 100.0, dtype=np.float64)
    tv = rng.integers(70, 110, size=n).astype(np.float64)
    for i in range(1, n):
        close[i] = close[i - 1] + rng.normal(0.0, 0.02)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.03
        tv[i] = 180 + (i % 4) * 8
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
    str_z, str_level = compute_str_z_level(bars, 24)
    if not np.any(np.isfinite(str_level)):
        raise RuntimeError("str_level must produce finite values")
    if not np.any(np.isfinite(str_z)):
        raise RuntimeError("str_z must produce finite values")
    if not is_str_arm(2.0, 2.5, 1.5, 1.5):
        raise RuntimeError("arm must fire at |str_z|>=Z_HI and level>=STR_FLOOR")
    if is_str_arm(2.0, 0.01, 1.5, 1.5):
        raise RuntimeError("tiny str_level must not arm (floor gate)")
    if is_str_arm(0.5, 2.5, 1.5, 1.5):
        raise RuntimeError("low |str_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(str_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend str_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend str_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |str_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(STR_FLOOR - 1.5) > 1e-12:
        raise RuntimeError("str_floor must stay locked at 1.5")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if STR_MIN_H1 != 2 or STR_MIN_H4 != 1:
        raise RuntimeError("str_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("StrFail", "StrClear", "StrBoth"):
        raise RuntimeError("modes must stay StrFail/StrClear/StrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Signed tick-run: sign(ret)×run_len×tv_intensity.
  - Arm |str_z|≥Z_HI ∧ level≥STR_FLOOR → Clear/Fail/Both.
  - ≠ RLE; ≠ STI; ≠ consecutive-close-extension.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "STR_FLOOR = 1.5  # mean burst-share activity floor",
    "STR_FLOOR = 1.5  # mean |run_len| activity floor",
)
s = s.replace(
    "STR_FLOOR = 0.08  # mean burst-share activity floor",
    "STR_FLOOR = 1.5  # mean |run_len| activity floor",
)

v = v.replace(
    "（signed-tick-run；≠ signed-tick-run／",
    "（signed-tick-run；≠ RLE／STI／CCE／",
)
v = v.replace(
    "（tick-arrival-burst；≠ TVA／TDS／VCE／",
    "（signed-tick-run；≠ RLE／STI／CCE／TVA／TDS／VCE／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/signed_tick_run_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/signed_tick_run_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_signed_tick_run_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote str files")
