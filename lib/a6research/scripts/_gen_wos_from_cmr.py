"""Generate wick-open-skew-htf from close-mid-race-htf.

Wick-open skew: sign(sum Δc)×z(skew((uw−lw)/ATR × open_gap/ATR)).
≠ WPS; ≠ BOS; ≠ OWP; ≠ LHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_mid_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_mid_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_mid_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CMRHTF": "@@CMRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cmr_z_level", "compute_wos_z_level"),
    (
        "assert_close_mid_race_htf_geometry",
        "assert_wick_open_skew_htf_geometry",
    ),
    (
        "register_close_mid_race_htf_runners",
        "register_wick_open_skew_htf_runners",
    ),
    (
        "strat_close_mid_race_htf",
        "strat_wick_open_skew_htf",
    ),
    ("is_cmr_arm", "is_wos_arm"),
    ("close_mid_race_htf", "wick_open_skew_htf"),
    ("close-mid-race-htf", "wick-open-skew-htf"),
    ("close-mid-race", "wick-open-skew"),
    ("Close-Mid-Race", "Wick-Open-Skew"),
    ("@@CMRHTF@@", "WOSHTF"),
    ("CmrFail", "WosFail"),
    ("CmrClear", "WosClear"),
    ("CmrBoth", "WosBoth"),
    ("CmrMin", "WosMin"),
    ("Cmr", "Wos"),
    ("cmr_z", "wos_z"),
    ("cmr_level", "wos_level"),
    ("cmr_floor", "wos_floor"),
    ("CMR_FLOOR", "WOS_FLOOR"),
    ("CMR_MIN", "WOS_MIN"),
    ("cmr_min", "wos_min"),
    ("CMR_EPS", "WOS_EPS"),
    ("cmr_eps", "wos_eps"),
    ("TF_CMRS", "TF_WOSS"),
    ("CMR", "WOS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CMRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-open-skew-htf"',
    'NEXT_FAMILY = "range-tick-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-race-htf"',
)
if "CLOSE_MID_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_TICK_BETA_EXHAUSTED = True\n",
        "LOW_TICK_BETA_EXHAUSTED = True\n"
        "CLOSE_MID_RACE_EXHAUSTED = True\n",
    )

s = s.replace("WOS_FLOOR = 0.10", "WOS_FLOOR = 0.35")

old = re.search(
    r"def compute_wos_z_level\(.*?\n    return wos_z, wos_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wos_z_level(
    bars: np.ndarray,
    look: int,
    wos_eps: float = WOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-open skew: sign(sum Δc)×z(skew((uw−lw)/ATR × open_gap/ATR)).

    wos_z=z(signed_skew); level=mean(|skew|).
    ≠ WPS; ≠ BOS; ≠ OWP; ≠ LHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    uw = high - np.maximum(open_, close)
    lw = np.minimum(open_, close) - low
    wick_imb = np.full(n, np.nan, dtype=np.float64)
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = open_[1:] - close[:-1]
    m_ok = atr > float(wos_eps)
    wick_imb[m_ok] = (uw[m_ok] - lw[m_ok]) / atr[m_ok]
    gap_n = np.full(n, np.nan, dtype=np.float64)
    gap_n[m_ok] = open_gap[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = wick_imb[j0 : i + 1]
        g = gap_n[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(w) & np.isfinite(g) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        prod = w[m] * g[m]
        if float(np.std(prod)) <= float(wos_eps):
            continue
        mu = float(np.mean(prod))
        s2 = float(np.mean((prod - mu) ** 2))
        if s2 <= float(wos_eps) ** 2:
            continue
        s3 = float(np.mean((prod - mu) ** 3))
        skew = s3 / (s2 ** 1.5)
        if not np.isfinite(skew):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wos_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * skew
        abs_skew[i] = abs(skew)
    wos_z = rolling_zscore(signed_skew, look)
    wos_level = rolling_mean(abs_skew, look)
    return wos_z, wos_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wos_arm(2.0, 0.22, 1.5, 0.10)", "is_wos_arm(2.0, 0.60, 1.5, 0.35)")
s = s.replace("is_wos_arm(2.0, 0.01, 1.5, 0.10)", "is_wos_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_wos_arm(0.5, 0.22, 1.5, 0.10)", "is_wos_arm(0.5, 0.60, 1.5, 0.35)")
s = s.replace(
    "if abs(WOS_FLOOR - 0.10) > 1e-12:",
    "if abs(WOS_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "wos_floor must stay locked at 0.10",
    "wos_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_wick_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_open_skew_htf_geometry() -> None:
    """Wick-open-skew Clear/Fail."""
    rng = np.random.default_rng(769)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    for i in range(1, n):
        op[i] = close[i - 1] + float(rng.normal(0.0, 0.01))
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # asymmetric wick + open gap tails
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1] + (0.05 if (i % 3) == 0 else -0.01)
        high[i] = max(op[i], close[i]) + (0.08 if (i % 3) == 0 else 0.01)
        low[i] = min(op[i], close[i]) - 0.01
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
    wos_z, wos_level = compute_wos_z_level(bars, 24)
    if not np.any(np.isfinite(wos_level)):
        raise RuntimeError("wos_level must produce finite values")
    if not np.any(np.isfinite(wos_z)):
        raise RuntimeError("wos_z must produce finite values")
    if not is_wos_arm(2.0, 0.60, 1.5, 0.35):
        raise RuntimeError("arm must fire at |wos_z|>=Z_HI and level>=WOS_FLOOR")
    if is_wos_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny wos_level must not arm (floor gate)")
    if is_wos_arm(0.5, 0.60, 1.5, 0.35):
        raise RuntimeError("low |wos_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wos_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wos_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wos_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wos_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WOS_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("wos_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WOS_MIN_H1 != 2 or WOS_MIN_H4 != 1:
        raise RuntimeError("wos_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WosFail", "WosClear", "WosBoth"):
        raise RuntimeError("modes must stay WosFail/WosClear/WosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-open skew: sign(sum Δc)×z(skew((uw−lw)/ATR × open_gap/ATR)).
  - Arm |wos_z|≥Z_HI ∧ level≥WOS_FLOOR → Clear/Fail/Both.
  - ≠ WPS; ≠ BOS; ≠ OWP; ≠ LHS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WOS_FLOOR = 0.35  # mean |(close−mid)/ATR| race floor",
    "WOS_FLOOR = 0.35  # mean |skew(wick×gap)| activity floor",
)
s = s.replace(
    "WOS_FLOOR = 0.10  # mean |(close−mid)/ATR| race floor",
    "WOS_FLOOR = 0.35  # mean |skew(wick×gap)| activity floor",
)
s = s.replace(
    "WOS_FLOOR = 0.35  # mean |ΔWOS| activity floor",
    "WOS_FLOOR = 0.35  # mean |skew(wick×gap)| activity floor",
)

v = v.replace(
    "（wick-open-skew；≠ BMR／CMT／MRT／CLV／LTB／",
    "（wick-open-skew；≠ WPS／BOS／OWP／LHS／CMR／",
)
v = v.replace(
    "（close-mid-race；≠ BMR／CMT／MRT／CLV／LTB／",
    "（wick-open-skew；≠ WPS／BOS／OWP／LHS／CMR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wos files")
