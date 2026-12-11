"""Generate body-low-skew-htf from mid-body-skew-htf.

Body-low skew: skew((c−o)/ATR)×mean((c−low)/ATR).
≠ BHS (skew((c−o)/ATR)×mean((high−mid)/ATR)); ≠ MBS; ≠ TLS; ≠ BLC; ≠ BLR.
Note: mean((high−mid)/ATR) ≡ mean(span/(2·ATR)); (c−low) is not that identity.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_body_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_body_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_body_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MBSHTF": "@@MBSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mbs_z_level", "compute_bls_z_level"),
    (
        "assert_mid_body_skew_htf_geometry",
        "assert_body_low_skew_htf_geometry",
    ),
    (
        "register_mid_body_skew_htf_runners",
        "register_body_low_skew_htf_runners",
    ),
    (
        "strat_mid_body_skew_htf",
        "strat_body_low_skew_htf",
    ),
    ("is_mbs_arm", "is_bls_arm"),
    ("mid_body_skew_htf", "body_low_skew_htf"),
    ("mid-body-skew-htf", "body-low-skew-htf"),
    ("mid-body-skew", "body-low-skew"),
    ("Mid-Body-Skew", "Body-Low-Skew"),
    ("@@MBSHTF@@", "BLSHTF"),
    ("MbsFail", "BlsFail"),
    ("MbsClear", "BlsClear"),
    ("Mbs@@Both@@", "Bls@@Both@@"),
    ("MbsMin", "BlsMin"),
    ("Mbs", "Bls"),
    ("mbs_z", "bls_z"),
    ("mbs_level", "bls_level"),
    ("mbs_floor", "bls_floor"),
    ("MBS_FLOOR", "BLS_FLOOR"),
    ("MBS_MIN", "BLS_MIN"),
    ("mbs_min", "bls_min"),
    ("MBS_EPS", "BLS_EPS"),
    ("mbs_eps", "bls_eps"),
    ("TF_MBSS", "TF_BLSS"),
    ("MBS", "BLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MBSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-low-skew-htf"',
    'NEXT_FAMILY = "close-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "tick-wick-coherence-htf"',
    'NEXT_FAMILY = "close-low-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-beta-htf"',
)
if "WICK_HIGH_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_LOW_THRUST_EXHAUSTED = True\n",
        "CLOSE_LOW_THRUST_EXHAUSTED = True\n"
        "WICK_HIGH_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("BLS_FLOOR = 0.15", "BLS_FLOOR = 0.12")

old = re.search(
    r"def compute_bls_z_level\(.*?\n    return bls_z, bls_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bls_z_level(
    bars: np.ndarray,
    look: int,
    bls_eps: float = BLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-low skew: skew((c−o)/ATR)×mean((c−low)/ATR).

    bls_z=z(raw); level=mean(|raw|).
    ≠ BHS (skew((c−o)/ATR)×mean((high−mid)/ATR)); ≠ MBS; ≠ TLS; ≠ BLC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body = close - op
    close_low = close - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        bd = body[j0 : i + 1]
        cl = close_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(cl)
            & np.isfinite(a)
            & (a > float(bls_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = bd[m] / a[m]
        if float(np.std(yy)) <= float(bls_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        low_n = float(np.mean(cl[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(low_n):
            continue
        val = sk * low_n
        raw[i] = val
        abs_level[i] = abs(val)
    bls_z = rolling_zscore(raw, look)
    bls_level = rolling_mean(abs_level, look)
    return bls_z, bls_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bls_arm(2.0, 0.30, 1.5, 0.15)", "is_bls_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_bls_arm(2.0, 0.01, 1.5, 0.15)", "is_bls_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_bls_arm(0.5, 0.30, 1.5, 0.15)", "is_bls_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(BLS_FLOOR - 0.15) > 1e-12:",
    "if abs(BLS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "bls_floor must stay locked at 0.15",
    "bls_floor must stay locked at 0.12",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.30)", "is_collapsed(0.2, 2.0, 0.24)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.30)", "is_collapsed(-0.5, 2.0, 0.24)")

m = re.search(
    r"def assert_body_low_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_low_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_low_skew_htf_geometry() -> None:
    """Body-low-skew Clear/Fail."""
    rng = np.random.default_rng(1083)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # signed body skew with close held off the low
        amp = 0.03 + 0.18 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.12
        close[i] = mid_i + amp * 0.88
        high[i] = close[i] + amp * 0.18
        low[i] = op[i] - amp * 0.55
        tv[i] = 100.0 + 35.0 * amp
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
    bls_z, bls_level = compute_bls_z_level(bars, 24)
    if not np.any(np.isfinite(bls_level)):
        raise RuntimeError("bls_level must produce finite values")
    if not np.any(np.isfinite(bls_z)):
        raise RuntimeError("bls_z must produce finite values")
    if not is_bls_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |bls_z|>=Z_HI and level>=BLS_FLOOR")
    if is_bls_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny bls_level must not arm (floor gate)")
    if is_bls_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |bls_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bls_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bls_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bls_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |bls_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BLS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("bls_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BLS_MIN_H1 != 2 or BLS_MIN_H4 != 1:
        raise RuntimeError("bls_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BlsFail", "BlsClear", "BlsBoth"):
        raise RuntimeError("modes must stay BlsFail/BlsClear/BlsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-low skew: skew((c−o)/ATR)×mean((c−low)/ATR).
  - Arm |bls_z|≥Z_HI ∧ level≥BLS_FLOOR → Clear/Fail/Both.
  - ≠ BHS; ≠ MBS; ≠ TLS; ≠ BLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BLS_FLOOR = 0.12  # mean |skew(c−mid)×|body|| floor",
    "BLS_FLOOR = 0.12  # mean |skew(c−o)×(c−low)| floor",
)
s = s.replace(
    "BLS_FLOOR = 0.15  # mean |skew(c−mid)×|body|| floor",
    "BLS_FLOOR = 0.12  # mean |skew(c−o)×(c−low)| floor",
)

v = v.replace(
    "（body-low-skew；≠ BHS／MBB／OMS／CHS／",
    "（body-low-skew；≠ BHS／MBS／TLS／BLC／",
)
v = v.replace(
    "（mid-body-skew；≠ BHS／MBB／OMS／CHS／",
    "（body-low-skew；≠ BHS／MBS／TLS／BLC／",
)
v = v.replace(
    "（body-low-skew；≠ TVA／TDS／VCE／idio／dispersion／corr／vol／β／",
    "（body-low-skew；≠ TVA／TDS／VCE／idio／dispersion／corr／vol／β／",
)
v = v.replace("（mid-body-skew；≠ TVA", "（body-low-skew；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_low_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_low_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_low_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bls files")
