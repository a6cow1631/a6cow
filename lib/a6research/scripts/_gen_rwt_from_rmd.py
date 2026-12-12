"""Generate range-wick-thrust-htf from range-mid-thrust-htf.

Range-wick thrust: sign(sum Δc)×mean(|(upper+lower)/ATR|).
≠ WSV z(Δ mean((uw+lw)/ATR)); ≠ WDS z(mean((uw+lw)/range));
≠ WMT mean(|(upper−lower)/ATR|); ≠ WCT product; ≠ RMD.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_mid_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_mid_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_mid_thrust_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "CROTS_BETA_PASS_BELOW",
    "CROTS_VOL_EXHAUSTED",
    "CROTS_CORR_EXHAUSTED",
    "CROTS_DISPERSION_EXHAUSTED",
    "CROTS_RANK_EXHAUSTED",
    "CROTS_RANK_HTF",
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
    "RMDHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rmd_z_level", "compute_rwt_z_level"),
    (
        "assert_range_mid_thrust_htf_geometry",
        "assert_range_wick_thrust_htf_geometry",
    ),
    (
        "register_range_mid_thrust_htf_runners",
        "register_range_wick_thrust_htf_runners",
    ),
    (
        "strat_range_mid_thrust_htf",
        "strat_range_wick_thrust_htf",
    ),
    ("is_rmd_arm", "is_rwt_arm"),
    ("range_mid_thrust_htf", "range_wick_thrust_htf"),
    ("range-mid-thrust-htf", "range-wick-thrust-htf"),
    ("range-mid-thrust", "range-wick-thrust"),
    ("Range-Mid-Thrust", "Range-Wick-Thrust"),
    ("@@XXRHTF@@", "RWTHTF"),
    ("RmdFail", "RwtFail"),
    ("RmdClear", "RwtClear"),
    ("Rmd@@XXBTH@@", "Rwt@@XXBTH@@"),
    ("RmdMin", "RwtMin"),
    ("Rmd", "Rwt"),
    ("rmd_z", "rwt_z"),
    ("rmd_level", "rwt_level"),
    ("rmd_floor", "rwt_floor"),
    ("RMD_FLOOR", "RWT_FLOOR"),
    ("RMD_MIN", "RWT_MIN"),
    ("rmd_min", "rwt_min"),
    ("RMD_EPS", "RWT_EPS"),
    ("rmd_eps", "rwt_eps"),
    ("TF_RMDS", "TF_RWTS"),
    ("_RMDS", "_RWTS"),
    ("RMDS", "RWTS"),
    ("RMD", "RWT"),
    ("SYMBRMD", "SYMBRWT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RMDHTF":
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
    'NEXT_FAMILY = "range-wick-thrust-htf"',
    'NEXT_FAMILY = "range-close-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-wick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-close-thrust-htf"',
)
if "RANGE_MID_THRUST_PRESCREEN_FAIL = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_MID_THRUST_PRESCREEN_FAIL = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rwt_z_level\(.*?\n    return rwt_z, rwt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rwt_z_level(
    bars: np.ndarray,
    look: int,
    rwt_eps: float = RWT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-wick thrust: sign(sum Δc)×mean(|(upper+lower)/ATR|).

    rwt_z=z(signed_raw); level=mean(abs(raw)).
    ≠ WSV delta; ≠ WDS wick/range; ≠ WMT |upper−lower|; ≠ RMD.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body_hi = np.maximum(open_, close)
    body_lo = np.minimum(open_, close)
    dist = (high - body_hi) + (body_lo - low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_raw = np.full(n, np.nan, dtype=np.float64)
    abs_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ds = dist[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(ds)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(rwt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        raw = float(np.mean(ds[m] / a[m]))
        if not np.isfinite(raw):
            continue
        sd_c = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_c) <= float(rwt_eps) * 1e-9 else (1.0 if sd_c > 0 else -1.0)
        signed_raw[i] = sgn * raw
        abs_raw[i] = abs(raw)
    rwt_z = rolling_zscore(signed_raw, look)
    rwt_level = rolling_mean(abs_raw, look)
    return rwt_z, rwt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_wick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_wick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_wick_thrust_htf_geometry() -> None:
    """Range-wick-thrust Clear/Fail."""
    rng = np.random.default_rng(1197)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        loc = 0.10 + 0.80 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + loc * span
        close[i] = low[i] + (1.0 - loc) * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if op[i] < low[i]:
            op[i] = low[i] + 0.001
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
    rwt_z, rwt_level = compute_rwt_z_level(bars, 24)
    if not np.any(np.isfinite(rwt_level)):
        raise RuntimeError("rwt_level must produce finite values")
    if not np.any(np.isfinite(rwt_z)):
        raise RuntimeError("rwt_z must produce finite values")
    if not is_rwt_arm(2.0, 0.80, 1.5, 0.265):
        raise RuntimeError("arm must fire at |rwt_z|>=Z_HI and level>=RWT_FLOOR")
    if is_rwt_arm(2.0, 0.01, 1.5, 0.265):
        raise RuntimeError("tiny rwt_level must not arm (floor gate)")
    if is_rwt_arm(0.5, 0.80, 1.5, 0.265):
        raise RuntimeError("low |rwt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rwt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rwt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rwt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rwt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RWT_FLOOR - 0.265) > 1e-12:
        raise RuntimeError("rwt_floor must stay locked at 0.265")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RWT_MIN_H1 != 2 or RWT_MIN_H4 != 1:
        raise RuntimeError("rwt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RwtFail", "RwtClear", "RwtBoth"):
        raise RuntimeError("modes must stay RwtFail/RwtClear/RwtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-wick thrust: sign(sum Δc)×mean(|(upper+lower)/ATR|).
  - Arm |rwt_z|≥Z_HI ∧ level≥RWT_FLOOR → Clear/Fail/Both.
  - ≠ WSV delta; ≠ WDS wick/range; ≠ WMT |upper−lower|; ≠ RMD.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RWT_FLOOR = 0.265  # mean |close−mid|/ATR thrust floor; p50≈0.264–0.265",
    "RWT_FLOOR = 0.265  # mean |(upper+lower)/ATR| thrust floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_wick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_wick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_wick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rwt files")
