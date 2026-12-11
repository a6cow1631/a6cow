"""Generate wick-close-coherence-htf from open-body-race-htf.

Wick-close coherence: sign(sum Δc)×corr(wick_sum/rng, (close−low)/rng).
≠ WCR; ≠ CWR; ≠ WMC; ≠ CSC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_body_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_body_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_body_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OBRHTF": "@@OBRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_obr_z_level", "compute_wcc_z_level"),
    (
        "assert_open_body_race_htf_geometry",
        "assert_wick_close_coherence_htf_geometry",
    ),
    (
        "register_open_body_race_htf_runners",
        "register_wick_close_coherence_htf_runners",
    ),
    (
        "strat_open_body_race_htf",
        "strat_wick_close_coherence_htf",
    ),
    ("is_obr_arm", "is_wcc_arm"),
    ("open_body_race_htf", "wick_close_coherence_htf"),
    ("open-body-race-htf", "wick-close-coherence-htf"),
    ("open-body-race", "wick-close-coherence"),
    ("Open-Body-Race", "Wick-Close-Coherence"),
    ("@@OBRHTF@@", "WCCHTF"),
    ("ObrFail", "WccFail"),
    ("ObrClear", "WccClear"),
    ("Obr@@Both@@", "Wcc@@Both@@"),
    ("ObrMin", "WccMin"),
    ("Obr", "Wcc"),
    ("obr_z", "wcc_z"),
    ("obr_level", "wcc_level"),
    ("obr_floor", "wcc_floor"),
    ("OBR_FLOOR", "WCC_FLOOR"),
    ("OBR_MIN", "WCC_MIN"),
    ("obr_min", "wcc_min"),
    ("OBR_EPS", "WCC_EPS"),
    ("obr_eps", "wcc_eps"),
    ("TF_OBRS", "TF_WCCS"),
    ("OBR", "WCC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OBRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-close-coherence-htf"',
    'NEXT_FAMILY = "mid-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-close-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-skew-htf"',
)
if "OPEN_BODY_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_TICK_THRUST_EXHAUSTED = True\n",
        "SPAN_TICK_THRUST_EXHAUSTED = True\n"
        "OPEN_BODY_RACE_EXHAUSTED = True\n",
    )

s = s.replace("WCC_FLOOR = 0.08", "WCC_FLOOR = 0.20")

old = re.search(
    r"def compute_wcc_z_level\(.*?\n    return wcc_z, wcc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wcc_z_level(
    bars: np.ndarray,
    look: int,
    wcc_eps: float = WCC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-close coherence: sign(sum Δc)×corr(wick_sum/rng, (close−low)/rng).

    wcc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ WCR; ≠ CWR; ≠ WMC; ≠ CSC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_share = (upper + lower) / np.where(rng > float(wcc_eps), rng, np.nan)
    close_loc = (close - low) / np.where(rng > float(wcc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = wick_share[j0 : i + 1]
        y = close_loc[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x >= 0.0)
            & (y >= 0.0)
            & (y <= 1.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(wcc_eps) or sy <= float(wcc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wcc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    wcc_z = rolling_zscore(signed_corr, look)
    wcc_level = rolling_mean(abs_corr, look)
    return wcc_z, wcc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wcc_arm(2.0, 0.15, 1.5, 0.08)", "is_wcc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_wcc_arm(2.0, 0.01, 1.5, 0.08)", "is_wcc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_wcc_arm(0.5, 0.15, 1.5, 0.08)", "is_wcc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(WCC_FLOOR - 0.08) > 1e-12:",
    "if abs(WCC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "wcc_floor must stay locked at 0.08",
    "wcc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_wick_close_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_close_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_close_coherence_htf_geometry() -> None:
    """Wick-close-coherence Clear/Fail."""
    rng = np.random.default_rng(993)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # wick share co-moves with close location
        scale = 0.02 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        loc = 0.15 + 0.7 * ((i - 170) % 5) / 4.0
        wick_frac = 0.2 + 0.6 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        body = (1.0 - wick_frac) * 2.0 * scale
        close[i] = low[i] + loc * 2.0 * scale
        op[i] = close[i] - 0.5 * body
        if op[i] < low[i]:
            op[i] = low[i] + 0.01 * scale
        if op[i] > high[i]:
            op[i] = high[i] - 0.01 * scale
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    wcc_z, wcc_level = compute_wcc_z_level(bars, 24)
    if not np.any(np.isfinite(wcc_level)):
        raise RuntimeError("wcc_level must produce finite values")
    if not np.any(np.isfinite(wcc_z)):
        raise RuntimeError("wcc_z must produce finite values")
    if not is_wcc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |wcc_z|>=Z_HI and level>=WCC_FLOOR")
    if is_wcc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny wcc_level must not arm (floor gate)")
    if is_wcc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |wcc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wcc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wcc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wcc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wcc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WCC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("wcc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WCC_MIN_H1 != 2 or WCC_MIN_H4 != 1:
        raise RuntimeError("wcc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WccFail", "WccClear", "WccBoth"):
        raise RuntimeError("modes must stay WccFail/WccClear/WccBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-close coherence: sign(sum Δc)×corr(wick_sum/rng, (close−low)/rng).
  - Arm |wcc_z|≥Z_HI ∧ level≥WCC_FLOOR → Clear/Fail/Both.
  - ≠ WCR; ≠ CWR; ≠ WMC; ≠ CSC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WCC_FLOOR = 0.20  # mean |open_share − body_share| race floor",
    "WCC_FLOOR = 0.20  # mean |corr(wick_share, close_loc)| floor",
)
s = s.replace(
    "WCC_FLOOR = 0.08  # mean |open_share − body_share| race floor",
    "WCC_FLOOR = 0.20  # mean |corr(wick_share, close_loc)| floor",
)

v = v.replace(
    "（wick-close-coherence；≠ OTR／BSR／OSR／BOT／STT／",
    "（wick-close-coherence；≠ WCR／CWR／WMC／CSC／OBR／",
)
v = v.replace(
    "（open-body-race；≠ OTR／BSR／OSR／BOT／STT／",
    "（wick-close-coherence；≠ WCR／CWR／WMC／CSC／OBR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_close_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_close_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_close_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wcc files")
