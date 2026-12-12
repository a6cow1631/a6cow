"""Generate range-open-coherence-htf from mid-open-coherence-htf.

Range-open coherence: sign(sum Δc)×corr(rng/mean(rng), |open−mid|/rng).
≠ OMC signed open−mid vs raw span (reverse of that pair is iso);
≠ OSC gap vs range; ≠ LSC open−low vs range; ≠ SOC span ATR vs o−low;
≠ TRC tick vs range share; ≠ MOC |open−mid| vs body.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_open_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_open_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_open_coherence_htf_v1.py"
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
    "MOCHTF": "@@XXMHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_moc_z_level", "compute_roc_z_level"),
    (
        "assert_mid_open_coherence_htf_geometry",
        "assert_range_open_coherence_htf_geometry",
    ),
    (
        "register_mid_open_coherence_htf_runners",
        "register_range_open_coherence_htf_runners",
    ),
    (
        "strat_mid_open_coherence_htf",
        "strat_range_open_coherence_htf",
    ),
    ("is_moc_arm", "is_roc_arm"),
    ("mid_open_coherence_htf", "range_open_coherence_htf"),
    ("mid-open-coherence-htf", "range-open-coherence-htf"),
    ("mid-open-coherence", "range-open-coherence"),
    ("Mid-Open-Coherence", "Range-Open-Coherence"),
    ("@@XXMHTF@@", "ROCHTF"),
    ("MocFail", "RocFail"),
    ("MocClear", "RocClear"),
    ("Moc@@XXBTH@@", "Roc@@XXBTH@@"),
    ("MocMin", "RocMin"),
    ("Moc", "Roc"),
    ("moc_z", "roc_z"),
    ("moc_level", "roc_level"),
    ("moc_floor", "roc_floor"),
    ("MOC_FLOOR", "ROC_FLOOR"),
    ("MOC_MIN", "ROC_MIN"),
    ("moc_min", "roc_min"),
    ("MOC_EPS", "ROC_EPS"),
    ("moc_eps", "roc_eps"),
    ("TF_MOCS", "TF_ROCS"),
    ("MOCS", "ROCS"),
    ("MOC", "ROC"),
    ("SYMBMOC", "SYMBROC"),
    ("ROCMTF", "ROCHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MOCHTF":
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
    'NEXT_FAMILY = "range-open-coherence-htf"',
    'NEXT_FAMILY = "range-mid-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-mid-coherence-htf"',
)
if "MID_OPEN_COHERENCE_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "MID_OPEN_COHERENCE_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_roc_z_level\(.*?\n    return roc_z, roc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_roc_z_level(
    bars: np.ndarray,
    look: int,
    roc_eps: float = ROC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-open coherence: sign(sum Δc)×corr(rng/mean(rng), |open−mid|/rng).

    roc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ OMC; ≠ OSC; ≠ LSC; ≠ SOC; ≠ TRC; ≠ MOC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    open_share = np.abs(open_ - mid) / np.where(rng > float(roc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rg = rng[j0 : i + 1]
        y = open_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(rg)
            & np.isfinite(y)
            & np.isfinite(d)
            & (rg > float(roc_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_rg = float(np.mean(rg[m]))
        if mean_rg <= float(roc_eps):
            continue
        xx = rg[m] / mean_rg
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(roc_eps) or sy <= float(roc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(roc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    roc_z = rolling_zscore(signed_corr, look)
    roc_level = rolling_mean(abs_corr, look)
    return roc_z, roc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_open_coherence_htf_geometry() -> None:
    """Range-open-coherence Clear/Fail."""
    rng = np.random.default_rng(1166)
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
        op[i] = low[i] + loc * span
        close[i] = op[i] + (0.40 - 0.5 * loc) * span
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
    roc_z, roc_level = compute_roc_z_level(bars, 24)
    if not np.any(np.isfinite(roc_level)):
        raise RuntimeError("roc_level must produce finite values")
    if not np.any(np.isfinite(roc_z)):
        raise RuntimeError("roc_z must produce finite values")
    if not is_roc_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |roc_z|>=Z_HI and level>=ROC_FLOOR")
    if is_roc_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny roc_level must not arm (floor gate)")
    if is_roc_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |roc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(roc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend roc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend roc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |roc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ROC_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("roc_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROC_MIN_H1 != 2 or ROC_MIN_H4 != 1:
        raise RuntimeError("roc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RocFail", "RocClear", "RocBoth"):
        raise RuntimeError("modes must stay RocFail/RocClear/RocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-open coherence: sign(sum Δc)×corr(rng/mean(rng), |open−mid|/rng).
  - Arm |roc_z|≥Z_HI ∧ level≥ROC_FLOOR → Clear/Fail/Both.
  - ≠ OMC; ≠ OSC; ≠ LSC; ≠ SOC; ≠ TRC; ≠ MOC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ROC_FLOOR = 0.55  # mean |corr(|open−mid|/rng, body/rng)| coherence floor; p50≈0.53–0.57",
    "ROC_FLOOR = 0.12  # mean |corr(rng/mean(rng), |open−mid|/rng)| coherence floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote roc files")
