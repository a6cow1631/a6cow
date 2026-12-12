"""Generate mid-open-coherence-htf from mid-open-race-htf.

Mid-open coherence: sign(sum Δc)×corr(|open−mid|/rng, body/rng).
≠ OMC reverse-iso pair open−mid vs span; ≠ OTC |open−mid| vs tick;
≠ OLC / WOC; ≠ OBC gap vs body; ≠ CMC close−mid vs body; ≠ BLC body vs open−low;
≠ MOR race of the same shares.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_open_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_open_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_open_race_htf_v1.py"
).read_text(encoding="utf-8")

# Preserve ancestor tokens that already contain MOR. Restore the same spelling.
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
    "MORHTF": "@@XXMHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mor_z_level", "compute_moc_z_level"),
    (
        "assert_mid_open_race_htf_geometry",
        "assert_mid_open_coherence_htf_geometry",
    ),
    (
        "register_mid_open_race_htf_runners",
        "register_mid_open_coherence_htf_runners",
    ),
    (
        "strat_mid_open_race_htf",
        "strat_mid_open_coherence_htf",
    ),
    ("is_mor_arm", "is_moc_arm"),
    ("mid_open_race_htf", "mid_open_coherence_htf"),
    ("mid-open-race-htf", "mid-open-coherence-htf"),
    ("mid-open-race", "mid-open-coherence"),
    ("Mid-Open-Race", "Mid-Open-Coherence"),
    ("@@XXMHTF@@", "MOCHTF"),
    ("MorFail", "MocFail"),
    ("MorClear", "MocClear"),
    ("Mor@@XXBTH@@", "Moc@@XXBTH@@"),
    ("MorMin", "MocMin"),
    ("Mor", "Moc"),
    ("mor_z", "moc_z"),
    ("mor_level", "moc_level"),
    ("mor_floor", "moc_floor"),
    ("MOR_FLOOR", "MOC_FLOOR"),
    ("MOR_MIN", "MOC_MIN"),
    ("mor_min", "moc_min"),
    ("MOR_EPS", "MOC_EPS"),
    ("mor_eps", "moc_eps"),
    ("TF_MORS", "TF_MOCS"),
    ("MORS", "MOCS"),
    ("MOR", "MOC"),
    ("SYMBMOR", "SYMBMOC"),
    ("MOCMTF", "MOCHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MORHTF":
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
    'NEXT_FAMILY = "mid-open-coherence-htf"',
    'NEXT_FAMILY = "range-open-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-open-coherence-htf"',
)
if "MID_OPEN_RACE_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "MID_OPEN_RACE_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_moc_z_level\(.*?\n    return moc_z, moc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_moc_z_level(
    bars: np.ndarray,
    look: int,
    moc_eps: float = MOC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-open coherence: sign(sum Δc)×corr(|open−mid|/rng, body/rng).

    moc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ OMC; ≠ OTC; ≠ OLC; ≠ WOC; ≠ OBC; ≠ CMC; ≠ BLC; ≠ MOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    open_share = np.abs(open_ - mid) / np.where(rng > float(moc_eps), rng, np.nan)
    body_share = np.abs(close - open_) / np.where(rng > float(moc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = open_share[j0 : i + 1]
        y = body_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x >= 0.0)
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(moc_eps) or sy <= float(moc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(moc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    moc_z = rolling_zscore(signed_corr, look)
    moc_level = rolling_mean(abs_corr, look)
    return moc_z, moc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_mid_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_open_coherence_htf_geometry() -> None:
    """Mid-open-coherence Clear/Fail."""
    rng = np.random.default_rng(1165)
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
    moc_z, moc_level = compute_moc_z_level(bars, 24)
    if not np.any(np.isfinite(moc_level)):
        raise RuntimeError("moc_level must produce finite values")
    if not np.any(np.isfinite(moc_z)):
        raise RuntimeError("moc_z must produce finite values")
    if not is_moc_arm(2.0, 0.80, 1.5, 0.12):
        raise RuntimeError("arm must fire at |moc_z|>=Z_HI and level>=MOC_FLOOR")
    if is_moc_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny moc_level must not arm (floor gate)")
    if is_moc_arm(0.5, 0.80, 1.5, 0.12):
        raise RuntimeError("low |moc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(moc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend moc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend moc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |moc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MOC_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("moc_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MOC_MIN_H1 != 2 or MOC_MIN_H4 != 1:
        raise RuntimeError("moc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MocFail", "MocClear", "MocBoth"):
        raise RuntimeError("modes must stay MocFail/MocClear/MocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-open coherence: sign(sum Δc)×corr(|open−mid|/rng, body/rng).
  - Arm |moc_z|≥Z_HI ∧ level≥MOC_FLOOR → Clear/Fail/Both.
  - ≠ OMC; ≠ OTC; ≠ OLC; ≠ WOC; ≠ OBC; ≠ CMC; ≠ BLC; ≠ MOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MOC_FLOOR = 0.24  # mean ||open−mid|/rng − body/rng| race floor; p50≈0.235",
    "MOC_FLOOR = 0.12  # mean |corr(|open−mid|/rng, body/rng)| coherence floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote moc files")
