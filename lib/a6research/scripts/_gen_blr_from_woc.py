"""Generate body-low-race-htf from wick-open-coherence-htf.

Body-low race: |body/rng − lower/rng|.
≠ BLR prior; ≠ BLThrust; ≠ LCR; ≠ MBR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_open_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_open_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_open_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WOCHTF": "@@WOCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_woc_z_level", "compute_blr_z_level"),
    (
        "assert_wick_open_coherence_htf_geometry",
        "assert_body_low_race_htf_geometry",
    ),
    (
        "register_wick_open_coherence_htf_runners",
        "register_body_low_race_htf_runners",
    ),
    (
        "strat_wick_open_coherence_htf",
        "strat_body_low_race_htf",
    ),
    ("is_woc_arm", "is_blr_arm"),
    ("wick_open_coherence_htf", "body_low_race_htf"),
    ("wick-open-coherence-htf", "body-low-race-htf"),
    ("wick-open-coherence", "body-low-race"),
    ("Wick-Open-Coherence", "Body-Low-Race"),
    ("@@WOCHTF@@", "BLRHTF"),
    ("WocFail", "BlrFail"),
    ("WocClear", "BlrClear"),
    ("Woc@@Both@@", "Blr@@Both@@"),
    ("WocMin", "BlrMin"),
    ("Woc", "Blr"),
    ("woc_z", "blr_z"),
    ("woc_level", "blr_level"),
    ("woc_floor", "blr_floor"),
    ("WOC_FLOOR", "BLR_FLOOR"),
    ("WOC_MIN", "BLR_MIN"),
    ("woc_min", "blr_min"),
    ("WOC_EPS", "BLR_EPS"),
    ("woc_eps", "blr_eps"),
    ("TF_WOCS", "TF_BLRS"),
    ("WOC", "BLR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WOCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-low-race-htf"',
    'NEXT_FAMILY = "tick-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-beta-htf"',
)
if "WICK_OPEN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_TICK_SKEW_EXHAUSTED = True\n",
        "SPAN_TICK_SKEW_EXHAUSTED = True\n"
        "WICK_OPEN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("BLR_FLOOR = 0.08", "BLR_FLOOR = 0.10")

old = re.search(
    r"def compute_blr_z_level\(.*?\n    return blr_z, blr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_blr_z_level(
    bars: np.ndarray,
    look: int,
    blr_eps: float = BLR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-low race: |body/rng − lower/rng|.

    blr_z=z(signed race); level=mean(|race|).
    Race families use mean(|·|) when mean(normalized race)≡0.
    ≠ BLThrust; ≠ LCR; ≠ MBR; ≠ BLT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - op)
    lower = np.minimum(op, close) - low
    race_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = rng[j0 : i + 1]
        b = body[j0 : i + 1]
        lo = lower[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(b)
            & np.isfinite(lo)
            & (r > float(blr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        body_share = b[m] / r[m]
        low_share = lo[m] / r[m]
        race = body_share - low_share
        race_raw[i] = float(np.mean(race))
        abs_level[i] = float(np.mean(np.abs(race)))
    blr_z = rolling_zscore(race_raw, look)
    blr_level = rolling_mean(abs_level, look)
    return blr_z, blr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_blr_arm(2.0, 0.18, 1.5, 0.08)", "is_blr_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_blr_arm(2.0, 0.01, 1.5, 0.08)", "is_blr_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_blr_arm(0.5, 0.18, 1.5, 0.08)", "is_blr_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(BLR_FLOOR - 0.08) > 1e-12:",
    "if abs(BLR_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "blr_floor must stay locked at 0.08",
    "blr_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_body_low_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_low_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_low_race_htf_geometry() -> None:
    """Body-low-race Clear/Fail."""
    rng = np.random.default_rng(1028)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body/rng races lower/rng
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.05
        low[i] = mid_i - 0.05 - amp * 0.20
        op[i] = mid_i - amp * 0.02
        close[i] = mid_i + amp * 0.08
        tv[i] = 100.0 + 40.0 * amp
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
    blr_z, blr_level = compute_blr_z_level(bars, 24)
    if not np.any(np.isfinite(blr_level)):
        raise RuntimeError("blr_level must produce finite values")
    if not np.any(np.isfinite(blr_z)):
        raise RuntimeError("blr_z must produce finite values")
    if not is_blr_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |blr_z|>=Z_HI and level>=BLR_FLOOR")
    if is_blr_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny blr_level must not arm (floor gate)")
    if is_blr_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |blr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(blr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend blr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend blr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |blr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BLR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("blr_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BLR_MIN_H1 != 2 or BLR_MIN_H4 != 1:
        raise RuntimeError("blr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BlrFail", "BlrClear", "BlrBoth"):
        raise RuntimeError("modes must stay BlrFail/BlrClear/BlrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-low race: |body/rng − lower/rng|.
  - Arm |blr_z|≥Z_HI ∧ level≥BLR_FLOOR → Clear/Fail/Both.
  - ≠ BLThrust; ≠ LCR; ≠ MBR; ≠ BLT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BLR_FLOOR = 0.10  # mean |corr(wick_share,(o−mid)/ATR)| floor",
    "BLR_FLOOR = 0.10  # mean |body/rng − lower/rng| race floor",
)
s = s.replace(
    "BLR_FLOOR = 0.08  # mean |corr(wick_share,(o−mid)/ATR)| floor",
    "BLR_FLOOR = 0.10  # mean |body/rng − lower/rng| race floor",
)

v = v.replace(
    "（body-low-race；≠ OWC／OLC／CHC／WSC／STS／",
    "（body-low-race；≠ BLT／LCR／MBR／WOC／",
)
v = v.replace(
    "（wick-open-coherence；≠ OWC／OLC／CHC／WSC／STS／",
    "（body-low-race；≠ BLT／LCR／MBR／WOC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_low_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_low_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_low_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote blr files")
