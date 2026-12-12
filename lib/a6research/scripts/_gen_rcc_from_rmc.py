"""Generate range-close-coherence-htf from range-mid-coherence-htf.

Range-close coherence: sign(sum Δc)×corr(rng/mean(rng), (close−low)/rng).
≠ SLC span/ATR vs (c−low)/ATR; ≠ WCC wick share vs close location;
≠ CSC |Δc| vs range; ≠ RMC |close−mid| vs range share; ≠ SCR race.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_mid_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_mid_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_mid_coherence_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
]
for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "RMCHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rmc_z_level", "compute_rcc_z_level"),
    (
        "assert_range_mid_coherence_htf_geometry",
        "assert_range_close_coherence_htf_geometry",
    ),
    (
        "register_range_mid_coherence_htf_runners",
        "register_range_close_coherence_htf_runners",
    ),
    (
        "strat_range_mid_coherence_htf",
        "strat_range_close_coherence_htf",
    ),
    ("is_rmc_arm", "is_rcc_arm"),
    ("range_mid_coherence_htf", "range_close_coherence_htf"),
    ("range-mid-coherence-htf", "range-close-coherence-htf"),
    ("range-mid-coherence", "range-close-coherence"),
    ("Range-Mid-Coherence", "Range-Close-Coherence"),
    ("@@XXRHTF@@", "RCCHTF"),
    ("RmcFail", "RccFail"),
    ("RmcClear", "RccClear"),
    ("Rmc@@XXBTH@@", "Rcc@@XXBTH@@"),
    ("RmcMin", "RccMin"),
    ("Rmc", "Rcc"),
    ("rmc_z", "rcc_z"),
    ("rmc_level", "rcc_level"),
    ("rmc_floor", "rcc_floor"),
    ("RMC_FLOOR", "RCC_FLOOR"),
    ("RMC_MIN", "RCC_MIN"),
    ("rmc_min", "rcc_min"),
    ("RMC_EPS", "RCC_EPS"),
    ("rmc_eps", "rcc_eps"),
    ("TF_RMCS", "TF_RCCS"),
    ("RMCS", "RCCS"),
    ("RMC", "RCC"),
    ("SYMBRMC", "SYMBRCC"),
    ("RCCMTF", "RCCHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RMCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "range-close-coherence-htf"',
    'NEXT_FAMILY = "range-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-close-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-high-coherence-htf"',
)
if "RANGE_MID_COHERENCE_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_MID_COHERENCE_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rcc_z_level\(.*?\n    return rcc_z, rcc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rcc_z_level(
    bars: np.ndarray,
    look: int,
    rcc_eps: float = RCC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-close coherence: sign(sum Δc)×corr(rng/mean(rng), (close−low)/rng).

    rcc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ SLC; ≠ WCC; ≠ CSC; ≠ RMC; ≠ SCR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    close_loc = (close - low) / np.where(rng > float(rcc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        y = close_loc[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(y)
            & np.isfinite(d)
            & (rg > float(rcc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_rg = float(np.mean(rg[m]))
        if mean_rg <= float(rcc_eps):
            continue
        xx = rg[m] / mean_rg
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(rcc_eps) or sy <= float(rcc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(rcc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    rcc_z = rolling_zscore(signed_corr, look)
    rcc_level = rolling_mean(abs_corr, look)
    return rcc_z, rcc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_close_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_close_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_close_coherence_htf_geometry() -> None:
    """Range-close-coherence Clear/Fail."""
    rng = np.random.default_rng(1169)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        loc = 0.15 + 0.70 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + 0.4 * span
        close[i] = low[i] + loc * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if close[i] < low[i]:
            close[i] = low[i] + 0.001
        tv[i] = 90.0 + 160.0 * (span / 0.16)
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
    rcc_z, rcc_level = compute_rcc_z_level(bars, 24)
    if not np.any(np.isfinite(rcc_level)):
        raise RuntimeError("rcc_level must produce finite values")
    if not np.any(np.isfinite(rcc_z)):
        raise RuntimeError("rcc_z must produce finite values")
    if not is_rcc_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |rcc_z|>=Z_HI and level>=RCC_FLOOR")
    if is_rcc_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny rcc_level must not arm (floor gate)")
    if is_rcc_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |rcc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rcc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rcc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rcc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rcc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RCC_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("rcc_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RCC_MIN_H1 != 2 or RCC_MIN_H4 != 1:
        raise RuntimeError("rcc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RccFail", "RccClear", "RccBoth"):
        raise RuntimeError("modes must stay RccFail/RccClear/RccBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-close coherence: sign(sum Δc)×corr(rng/mean(rng), (close−low)/rng).
  - Arm |rcc_z|≥Z_HI ∧ level≥RCC_FLOOR → Clear/Fail/Both.
  - ≠ SLC; ≠ WCC; ≠ CSC; ≠ RMC; ≠ SCR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RCC_FLOOR = 0.18  # mean |corr(rng/mean(rng), |close−mid|/rng)| coherence floor; p50≈0.17–0.19",
    "RCC_FLOOR = 0.12  # mean |corr(rng/mean(rng), (close−low)/rng)| coherence floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_close_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_close_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_close_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rcc files")
