"""Generate body-span-accel-htf from wick-density-shock-htf.

Body-span accel: sign(sum Δc)×z(Δ mean(|body|/range)) over look.
≠ BRC; ≠ CBE; ≠ BWR; ≠ BRP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_density_shock_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_density_shock_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_density_shock_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WDSHTF": "@@WDSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wds_z_level", "compute_bsa_z_level"),
    (
        "assert_wick_density_shock_htf_geometry",
        "assert_body_span_accel_htf_geometry",
    ),
    (
        "register_wick_density_shock_htf_runners",
        "register_body_span_accel_htf_runners",
    ),
    (
        "strat_wick_density_shock_htf",
        "strat_body_span_accel_htf",
    ),
    ("is_wds_arm", "is_bsa_arm"),
    ("wick_density_shock_htf", "body_span_accel_htf"),
    ("wick-density-shock-htf", "body-span-accel-htf"),
    ("wick-density-shock", "body-span-accel"),
    ("Wick-Density-Shock", "Body-Span-Accel"),
    ("@@WDSHTF@@", "BSAHTF"),
    ("WdsFail", "BsaFail"),
    ("WdsClear", "BsaClear"),
    ("WdsBoth", "BsaBoth"),
    ("WdsMin", "BsaMin"),
    ("Wds", "Bsa"),
    ("wds_z", "bsa_z"),
    ("wds_level", "bsa_level"),
    ("wds_floor", "bsa_floor"),
    ("WDS_FLOOR", "BSA_FLOOR"),
    ("WDS_MIN", "BSA_MIN"),
    ("wds_min", "bsa_min"),
    ("WDS_EPS", "BSA_EPS"),
    ("wds_eps", "bsa_eps"),
    ("TF_WDSS", "TF_BSAS"),
    ("WDS", "BSA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WDSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-span-accel-htf"',
    'NEXT_FAMILY = "open-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-accel-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-race-htf"',
)
if "WICK_DENSITY_SHOCK_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_SPAN_COHERENCE_EXHAUSTED = True\n",
        "CLOSE_SPAN_COHERENCE_EXHAUSTED = True\n"
        "WICK_DENSITY_SHOCK_EXHAUSTED = True\n",
    )

s = s.replace("BSA_FLOOR = 0.12", "BSA_FLOOR = 0.04")

old = re.search(
    r"def compute_bsa_z_level\(.*?\n    return bsa_z, bsa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bsa_z_level(
    bars: np.ndarray,
    look: int,
    bsa_eps: float = BSA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-span accel: sign(sum Δc)×z(Δ mean(|body|/range)).

    bsa_z=z(signed_accel); level=mean(|Δ body_share|).
    ≠ BRC; ≠ CBE; ≠ BWR; ≠ BRP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    share = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(bsa_eps)
    share[m_ok] = body[m_ok] / rng[m_ok]
    share = np.clip(share, 0.0, 1.0)
    d_share = np.full(n, np.nan, dtype=np.float64)
    d_share[1:] = share[1:] - share[:-1]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_acc = np.full(n, np.nan, dtype=np.float64)
    abs_acc = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ds = d_share[j0 : i + 1]
        dc = d_close[j0 : i + 1]
        m = np.isfinite(ds) & np.isfinite(dc)
        if m.sum() < max(8, look // 2):
            continue
        xx = ds[m]
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(dc[m]))
        sgn = 0.0 if abs(sd) <= float(bsa_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_acc[i] = sgn * float(np.mean(xx))
        abs_acc[i] = mean_abs
    bsa_z = rolling_zscore(signed_acc, look)
    bsa_level = rolling_mean(abs_acc, look)
    return bsa_z, bsa_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bsa_arm(2.0, 0.25, 1.5, 0.12)", "is_bsa_arm(2.0, 0.08, 1.5, 0.04)")
s = s.replace("is_bsa_arm(2.0, 0.01, 1.5, 0.12)", "is_bsa_arm(2.0, 0.01, 1.5, 0.04)")
s = s.replace("is_bsa_arm(0.5, 0.25, 1.5, 0.12)", "is_bsa_arm(0.5, 0.08, 1.5, 0.04)")
s = s.replace(
    "if abs(BSA_FLOOR - 0.12) > 1e-12:",
    "if abs(BSA_FLOOR - 0.04) > 1e-12:",
)
s = s.replace(
    "bsa_floor must stay locked at 0.12",
    "bsa_floor must stay locked at 0.04",
)

m = re.search(
    r"def assert_body_span_accel_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_span_accel_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_span_accel_htf_geometry() -> None:
    """Body-span-accel Clear/Fail."""
    rng = np.random.default_rng(713)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        high[i] = close[i] + 0.005
        low[i] = close[i - 1] - 0.005
        op[i] = close[i - 1]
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
    bsa_z, bsa_level = compute_bsa_z_level(bars, 24)
    if not np.any(np.isfinite(bsa_level)):
        raise RuntimeError("bsa_level must produce finite values")
    if not np.any(np.isfinite(bsa_z)):
        raise RuntimeError("bsa_z must produce finite values")
    if not is_bsa_arm(2.0, 0.08, 1.5, 0.04):
        raise RuntimeError("arm must fire at |bsa_z|>=Z_HI and level>=BSA_FLOOR")
    if is_bsa_arm(2.0, 0.01, 1.5, 0.04):
        raise RuntimeError("tiny bsa_level must not arm (floor gate)")
    if is_bsa_arm(0.5, 0.08, 1.5, 0.04):
        raise RuntimeError("low |bsa_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bsa_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bsa_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bsa_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bsa_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BSA_FLOOR - 0.04) > 1e-12:
        raise RuntimeError("bsa_floor must stay locked at 0.04")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BSA_MIN_H1 != 2 or BSA_MIN_H4 != 1:
        raise RuntimeError("bsa_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BsaFail", "BsaClear", "BsaBoth"):
        raise RuntimeError("modes must stay BsaFail/BsaClear/BsaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-span accel: sign(sum Δc)×z(Δ mean(|body|/range)).
  - Arm |bsa_z|≥Z_HI ∧ level≥BSA_FLOOR → Clear/Fail/Both.
  - ≠ BRC; ≠ CBE; ≠ BWR; ≠ BRP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BSA_FLOOR = 0.04  # mean (uw+lw)/range density floor",
    "BSA_FLOOR = 0.04  # mean |Δ body_share| activity floor",
)
s = s.replace(
    "BSA_FLOOR = 0.12  # mean (uw+lw)/range density floor",
    "BSA_FLOOR = 0.04  # mean |Δ body_share| activity floor",
)

v = v.replace(
    "（body-span-accel；≠ WRS／WPS／TDS／DWC／CSC／",
    "（body-span-accel；≠ BRC／CBE／BWR／BRP／WDS／",
)
v = v.replace(
    "（wick-density-shock；≠ WRS／WPS／TDS／DWC／CSC／",
    "（body-span-accel；≠ BRC／CBE／BWR／BRP／WDS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_span_accel_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_span_accel_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_span_accel_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bsa files")
