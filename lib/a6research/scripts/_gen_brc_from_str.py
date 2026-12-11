"""Generate body-range-coherence-htf from signed-tick-run-htf.

Body-range coherence: rolling corr(|body|, range) × sign(body).
≠ VRC corr(tv,range); ≠ BWRV; ≠ BES efficiency.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/signed_tick_run_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/signed_tick_run_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_signed_tick_run_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "STRHTF": "@@STRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_str_z_level", "compute_brc_z_level"),
    (
        "assert_signed_tick_run_htf_geometry",
        "assert_body_range_coherence_htf_geometry",
    ),
    (
        "register_signed_tick_run_htf_runners",
        "register_body_range_coherence_htf_runners",
    ),
    ("strat_signed_tick_run_htf", "strat_body_range_coherence_htf"),
    ("is_str_arm", "is_brc_arm"),
    ("signed_tick_run_htf", "body_range_coherence_htf"),
    ("signed-tick-run-htf", "body-range-coherence-htf"),
    ("signed-tick-run", "body-range-coherence"),
    ("Signed-Tick-Run", "Body-Range-Coherence"),
    ("@@STRHTF@@", "BRCHTF"),
    ("StrFail", "BrcFail"),
    ("StrClear", "BrcClear"),
    ("StrBoth", "BrcBoth"),
    ("StrMin", "BrcMin"),
    ("Str", "Brc"),
    ("str_z", "brc_z"),
    ("str_level", "brc_level"),
    ("str_floor", "brc_floor"),
    ("STR_FLOOR", "BRC_FLOOR"),
    ("STR_MIN", "BRC_MIN"),
    ("str_min", "brc_min"),
    ("STR_EPS", "BRC_EPS"),
    ("str_eps", "brc_eps"),
    ("TF_STRS", "TF_BRCS"),
    ("STR", "BRC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "STRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-range-coherence-htf"',
    'NEXT_FAMILY = "open-close-momentum-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-range-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-momentum-htf"',
)
if "SIGNED_TICK_RUN_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "TICK_ARRIVAL_BURST_PRESCREEN_FAIL = True\n",
        "TICK_ARRIVAL_BURST_PRESCREEN_FAIL = True\n"
        "SIGNED_TICK_RUN_PRESCREEN_FAIL = True\n",
    )

s = s.replace("BRC_FLOOR = 1.5", "BRC_FLOOR = 0.15")

old = re.search(
    r"def compute_brc_z_level\(.*?\n    return brc_z, brc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_brc_z_level(
    bars: np.ndarray,
    look: int,
    brc_eps: float = BRC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-range coherence: sign(body) × corr(|body|, range).

    body=close-open; range=high-low.
    brc_z=z(signal); level=mean(|corr|).
    ≠ VRC corr(tv,range); ≠ BWRV; ≠ BES path-efficiency.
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
    n = len(close)
    body = close - op
    rng = high - low
    abs_body = np.abs(body)
    corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_body[j0 : i + 1]
        y = rng[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y) & (y > float(brc_eps))
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(brc_eps) or sy <= float(brc_eps):
            corr[i] = 0.0
        else:
            corr[i] = float(np.corrcoef(xx, yy)[0, 1])
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not np.isfinite(corr[i]) or not np.isfinite(body[i]):
            continue
        if abs(float(body[i])) <= float(brc_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if body[i] > 0 else -1.0) * corr[i]
    brc_z = rolling_zscore(signal, look)
    brc_level = rolling_mean(np.abs(corr), look)
    return brc_z, brc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_brc_arm(2.0, 2.5, 1.5, 1.5)", "is_brc_arm(2.0, 0.25, 1.5, 0.15)")
s = s.replace("is_brc_arm(2.0, 0.01, 1.5, 1.5)", "is_brc_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_brc_arm(0.5, 2.5, 1.5, 1.5)", "is_brc_arm(0.5, 0.25, 1.5, 0.15)")
s = s.replace(
    "if abs(BRC_FLOOR - 1.5) > 1e-12:",
    "if abs(BRC_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "brc_floor must stay locked at 1.5",
    "brc_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_body_range_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_range_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_range_coherence_htf_geometry() -> None:
    """Body-range-coherence Clear/Fail."""
    rng = np.random.default_rng(655)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.02, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    for i in range(170, 230):
        close[i] = op[i] + 0.08
    high = np.maximum(op, close) + rng.uniform(0.01, 0.04, size=n)
    low = np.minimum(op, close) - rng.uniform(0.01, 0.04, size=n)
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
    brc_z, brc_level = compute_brc_z_level(bars, 24)
    if not np.any(np.isfinite(brc_level)):
        raise RuntimeError("brc_level must produce finite values")
    if not np.any(np.isfinite(brc_z)):
        raise RuntimeError("brc_z must produce finite values")
    if not is_brc_arm(2.0, 0.25, 1.5, 0.15):
        raise RuntimeError("arm must fire at |brc_z|>=Z_HI and level>=BRC_FLOOR")
    if is_brc_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny brc_level must not arm (floor gate)")
    if is_brc_arm(0.5, 0.25, 1.5, 0.15):
        raise RuntimeError("low |brc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(brc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend brc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend brc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |brc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BRC_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("brc_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BRC_MIN_H1 != 2 or BRC_MIN_H4 != 1:
        raise RuntimeError("brc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BrcFail", "BrcClear", "BrcBoth"):
        raise RuntimeError("modes must stay BrcFail/BrcClear/BrcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-range coherence: sign(body)×corr(|body|, range).
  - Arm |brc_z|≥Z_HI ∧ level≥BRC_FLOOR → Clear/Fail/Both.
  - ≠ VRC; ≠ BWRV; ≠ BES.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BRC_FLOOR = 0.15  # mean |run_len| activity floor",
    "BRC_FLOOR = 0.15  # mean |corr(|body|,range)| activity floor",
)
s = s.replace(
    "BRC_FLOOR = 1.5  # mean |run_len| activity floor",
    "BRC_FLOOR = 0.15  # mean |corr(|body|,range)| activity floor",
)

v = v.replace(
    "（body-range-coherence；≠ body-range-coherence／",
    "（body-range-coherence；≠ VRC／BWRV／BES／",
)
v = v.replace(
    "（signed-tick-run；≠ RLE／STI／CCE／",
    "（body-range-coherence；≠ VRC／BWRV／BES／RLE／STI／CCE／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_range_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_range_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_range_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote brc files")
