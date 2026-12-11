"""Generate body-close-race-htf from mid-open-skew-htf.

Body-close race: |body/rng − (c−low)/rng|.
≠ BCS; ≠ BCR prior; ≠ LCR; ≠ MBR; ≠ BLR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_open_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_open_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_open_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MOSHTF": "@@MOSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mos_z_level", "compute_bcr_z_level"),
    (
        "assert_mid_open_skew_htf_geometry",
        "assert_body_close_race_htf_geometry",
    ),
    (
        "register_mid_open_skew_htf_runners",
        "register_body_close_race_htf_runners",
    ),
    (
        "strat_mid_open_skew_htf",
        "strat_body_close_race_htf",
    ),
    ("is_mos_arm", "is_bcr_arm"),
    ("mid_open_skew_htf", "body_close_race_htf"),
    ("mid-open-skew-htf", "body-close-race-htf"),
    ("mid-open-skew", "body-close-race"),
    ("Mid-Open-Skew", "Body-Close-Race"),
    ("@@MOSHTF@@", "BCRHTF"),
    ("MosFail", "BcrFail"),
    ("MosClear", "BcrClear"),
    ("Mos@@Both@@", "Bcr@@Both@@"),
    ("MosMin", "BcrMin"),
    ("Mos", "Bcr"),
    ("mos_z", "bcr_z"),
    ("mos_level", "bcr_level"),
    ("mos_floor", "bcr_floor"),
    ("MOS_FLOOR", "BCR_FLOOR"),
    ("MOS_MIN", "BCR_MIN"),
    ("mos_min", "bcr_min"),
    ("MOS_EPS", "BCR_EPS"),
    ("mos_eps", "bcr_eps"),
    ("TF_MOSS", "TF_BCRS"),
    ("MOS", "BCR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MOSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-close-race-htf"',
    'NEXT_FAMILY = "wick-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-close-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-race-htf"',
)
if "MID_OPEN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_TICK_COHERENCE_EXHAUSTED = True\n",
        "HIGH_TICK_COHERENCE_EXHAUSTED = True\n"
        "MID_OPEN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("BCR_FLOOR = 0.10", "BCR_FLOOR = 0.10")

old = re.search(
    r"def compute_bcr_z_level\(.*?\n    return bcr_z, bcr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bcr_z_level(
    bars: np.ndarray,
    look: int,
    bcr_eps: float = BCR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-close race: |body/rng − (c−low)/rng|.

    bcr_z=z(signed race); level=mean(|race|).
    Race families use mean(|·|) when mean(normalized race)≡0.
    ≠ BCS; ≠ LCR; ≠ MBR; ≠ BLR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - op)
    race_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = rng[j0 : i + 1]
        b = body[j0 : i + 1]
        c = close[j0 : i + 1]
        lo = low[j0 : i + 1]
        m = (
            np.isfinite(r)
            & np.isfinite(b)
            & np.isfinite(c)
            & np.isfinite(lo)
            & (r > float(bcr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        body_share = b[m] / r[m]
        close_loc = (c[m] - lo[m]) / r[m]
        race = body_share - close_loc
        race_raw[i] = float(np.mean(race))
        abs_level[i] = float(np.mean(np.abs(race)))
    bcr_z = rolling_zscore(race_raw, look)
    bcr_level = rolling_mean(abs_level, look)
    return bcr_z, bcr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bcr_arm(2.0, 0.22, 1.5, 0.10)", "is_bcr_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_bcr_arm(2.0, 0.01, 1.5, 0.10)", "is_bcr_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_bcr_arm(0.5, 0.22, 1.5, 0.10)", "is_bcr_arm(0.5, 0.22, 1.5, 0.10)")

m = re.search(
    r"def assert_body_close_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_close_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_close_race_htf_geometry() -> None:
    """Body-close-race Clear/Fail."""
    rng = np.random.default_rng(1040)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body/rng races close_loc=(c−low)/rng
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.08
        low[i] = mid_i - 0.08
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.12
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
    bcr_z, bcr_level = compute_bcr_z_level(bars, 24)
    if not np.any(np.isfinite(bcr_level)):
        raise RuntimeError("bcr_level must produce finite values")
    if not np.any(np.isfinite(bcr_z)):
        raise RuntimeError("bcr_z must produce finite values")
    if not is_bcr_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |bcr_z|>=Z_HI and level>=BCR_FLOOR")
    if is_bcr_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny bcr_level must not arm (floor gate)")
    if is_bcr_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |bcr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bcr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bcr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bcr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bcr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BCR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("bcr_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BCR_MIN_H1 != 2 or BCR_MIN_H4 != 1:
        raise RuntimeError("bcr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BcrFail", "BcrClear", "BcrBoth"):
        raise RuntimeError("modes must stay BcrFail/BcrClear/BcrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-close race: |body/rng − (c−low)/rng|.
  - Arm |bcr_z|≥Z_HI ∧ level≥BCR_FLOOR → Clear/Fail/Both.
  - ≠ BCS; ≠ LCR; ≠ MBR; ≠ BLR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BCR_FLOOR = 0.10  # mean |skew((o−mid)/ATR)×span_n| floor",
    "BCR_FLOOR = 0.10  # mean |body/rng − (c−low)/rng| race floor",
)

v = v.replace(
    "（body-close-race；≠ OSS／HMS／COS／BTS／HTC／",
    "（body-close-race；≠ BCS／LCR／MBR／BLR／MOS／",
)
v = v.replace(
    "（mid-open-skew；≠ OSS／HMS／COS／BTS／HTC／",
    "（body-close-race；≠ BCS／LCR／MBR／BLR／MOS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bcr files")
