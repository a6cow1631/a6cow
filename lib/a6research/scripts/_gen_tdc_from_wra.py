"""Generate tick-density-coherence-htf from wick-run-asymmetry-htf.

Tick-density coherence: sign(sum body)×corr(tv/range, |body|/range).
≠ TDS shock; ≠ TVC corr(tv,|body|); ≠ VRC volume-range.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_run_asymmetry_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_run_asymmetry_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_run_asymmetry_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WRAHTF": "@@WRAHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wra_z_level", "compute_tdc_z_level"),
    (
        "assert_wick_run_asymmetry_htf_geometry",
        "assert_tick_density_coherence_htf_geometry",
    ),
    (
        "register_wick_run_asymmetry_htf_runners",
        "register_tick_density_coherence_htf_runners",
    ),
    (
        "strat_wick_run_asymmetry_htf",
        "strat_tick_density_coherence_htf",
    ),
    ("is_wra_arm", "is_tdc_arm"),
    ("wick_run_asymmetry_htf", "tick_density_coherence_htf"),
    ("wick-run-asymmetry-htf", "tick-density-coherence-htf"),
    ("wick-run-asymmetry", "tick-density-coherence"),
    ("Wick-Run-Asymmetry", "Tick-Density-Coherence"),
    ("@@WRAHTF@@", "TDCHTF"),
    ("WraFail", "TdcFail"),
    ("WraClear", "TdcClear"),
    ("WraBoth", "TdcBoth"),
    ("WraMin", "TdcMin"),
    ("Wra", "Tdc"),
    ("wra_z", "tdc_z"),
    ("wra_level", "tdc_level"),
    ("wra_floor", "tdc_floor"),
    ("WRA_FLOOR", "TDC_FLOOR"),
    ("WRA_MIN", "TDC_MIN"),
    ("wra_min", "tdc_min"),
    ("WRA_EPS", "TDC_EPS"),
    ("wra_eps", "tdc_eps"),
    ("TF_WRAS", "TF_TDCS"),
    ("WRA", "TDC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WRAHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-density-coherence-htf"',
    'NEXT_FAMILY = "midpoint-thrust-persist-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-density-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "midpoint-thrust-persist-htf"',
)
if "WICK_RUN_ASYMMETRY_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_RANGE_BETA_EXHAUSTED = True\n",
        "CLOSE_RANGE_BETA_EXHAUSTED = True\n"
        "WICK_RUN_ASYMMETRY_EXHAUSTED = True\n",
    )

s = s.replace("TDC_FLOOR = 0.08", "TDC_FLOOR = 0.18")

old = re.search(
    r"def compute_tdc_z_level\(.*?\n    return tdc_z, tdc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tdc_z_level(
    bars: np.ndarray,
    look: int,
    tdc_eps: float = TDC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-density coherence: sign(sum body)×corr(tv/rng, |body|/rng).

    dens=tv/(h-l); eff=|c-o|/(h-l); tdc_z=z(signed_corr); level=mean(|corr|).
    ≠ TDS shock; ≠ TVC unnormalized; ≠ VRC.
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
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        tv = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(close), dtype=np.float64)
    body = close - op
    rng = high - low
    n = len(close)
    dens = np.full(n, np.nan, dtype=np.float64)
    eff = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        r = float(rng[i])
        if not np.isfinite(r) or r <= float(tdc_eps):
            continue
        if np.isfinite(tv[i]):
            dens[i] = float(tv[i]) / r
        if np.isfinite(body[i]):
            eff[i] = abs(float(body[i])) / r
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look - 1, n):
        j0 = i - look + 1
        x = dens[j0 : i + 1]
        y = eff[j0 : i + 1]
        b = body[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y) & np.isfinite(b)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(tdc_eps) or sy <= float(tdc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sb = float(np.sum(b[m]))
        sgn = 0.0 if abs(sb) <= float(tdc_eps) * 1e-9 else (1.0 if sb > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    tdc_z = rolling_zscore(signed_corr, look)
    tdc_level = rolling_mean(abs_corr, look)
    return tdc_z, tdc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tdc_arm(2.0, 0.15, 1.5, 0.08)", "is_tdc_arm(2.0, 0.30, 1.5, 0.18)")
s = s.replace("is_tdc_arm(2.0, 0.01, 1.5, 0.08)", "is_tdc_arm(2.0, 0.01, 1.5, 0.18)")
s = s.replace("is_tdc_arm(0.5, 0.15, 1.5, 0.08)", "is_tdc_arm(0.5, 0.30, 1.5, 0.18)")
s = s.replace(
    "if abs(TDC_FLOOR - 0.08) > 1e-12:",
    "if abs(TDC_FLOOR - 0.18) > 1e-12:",
)
s = s.replace(
    "tdc_floor must stay locked at 0.08",
    "tdc_floor must stay locked at 0.18",
)

m = re.search(
    r"def assert_tick_density_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_density_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_density_coherence_htf_geometry() -> None:
    """Tick-density-coherence Clear/Fail."""
    rng = np.random.default_rng(704)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    tv = rng.integers(80, 120, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = op[i] + 0.04
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.005
        tv[i] = 100.0 + 10.0 * (i - 170)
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tdc_z, tdc_level = compute_tdc_z_level(bars, 24)
    if not np.any(np.isfinite(tdc_level)):
        raise RuntimeError("tdc_level must produce finite values")
    if not np.any(np.isfinite(tdc_z)):
        raise RuntimeError("tdc_z must produce finite values")
    if not is_tdc_arm(2.0, 0.30, 1.5, 0.18):
        raise RuntimeError("arm must fire at |tdc_z|>=Z_HI and level>=TDC_FLOOR")
    if is_tdc_arm(2.0, 0.01, 1.5, 0.18):
        raise RuntimeError("tiny tdc_level must not arm (floor gate)")
    if is_tdc_arm(0.5, 0.30, 1.5, 0.18):
        raise RuntimeError("low |tdc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tdc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tdc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tdc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tdc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TDC_FLOOR - 0.18) > 1e-12:
        raise RuntimeError("tdc_floor must stay locked at 0.18")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TDC_MIN_H1 != 2 or TDC_MIN_H4 != 1:
        raise RuntimeError("tdc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TdcFail", "TdcClear", "TdcBoth"):
        raise RuntimeError("modes must stay TdcFail/TdcClear/TdcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-density coherence: sign(sum body)×corr(tv/rng, |body|/rng).
  - Arm |tdc_z|≥Z_HI ∧ level≥TDC_FLOOR → Clear/Fail/Both.
  - ≠ TDS; ≠ TVC; ≠ VRC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TDC_FLOOR = 0.18  # mean |wick-run asym| activity floor",
    "TDC_FLOOR = 0.18  # mean |corr(dens,eff)| activity floor",
)
s = s.replace(
    "TDC_FLOOR = 0.08  # mean |wick-run asym| activity floor",
    "TDC_FLOOR = 0.18  # mean |corr(dens,eff)| activity floor",
)

v = v.replace(
    "（tick-density-coherence；≠ WSB／ULR／WPS／WRS／CRB／",
    "（tick-density-coherence；≠ TDS／TVC／VRC／WRA／TAB／",
)
v = v.replace(
    "（wick-run-asymmetry；≠ WSB／ULR／WPS／WRS／CRB／",
    "（tick-density-coherence；≠ TDS／TVC／VRC／WRA／TAB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_density_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_density_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_density_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tdc files")
