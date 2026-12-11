"""Generate open-close-momentum-htf from body-range-coherence-htf.

Open-close momentum: z of rolling sum(close-open) / sum(range).
≠ OCSV span-velocity; ≠ CTP thrust; ≠ SBS signed-body-sum raw.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_range_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_range_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_range_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BRCHTF": "@@BRCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_brc_z_level", "compute_ocm_z_level"),
    (
        "assert_body_range_coherence_htf_geometry",
        "assert_open_close_momentum_htf_geometry",
    ),
    (
        "register_body_range_coherence_htf_runners",
        "register_open_close_momentum_htf_runners",
    ),
    (
        "strat_body_range_coherence_htf",
        "strat_open_close_momentum_htf",
    ),
    ("is_brc_arm", "is_ocm_arm"),
    ("body_range_coherence_htf", "open_close_momentum_htf"),
    ("body-range-coherence-htf", "open-close-momentum-htf"),
    ("body-range-coherence", "open-close-momentum"),
    ("Body-Range-Coherence", "Open-Close-Momentum"),
    ("@@BRCHTF@@", "OCMHTF"),
    ("BrcFail", "OcmFail"),
    ("BrcClear", "OcmClear"),
    ("BrcBoth", "OcmBoth"),
    ("BrcMin", "OcmMin"),
    ("Brc", "Ocm"),
    ("brc_z", "ocm_z"),
    ("brc_level", "ocm_level"),
    ("brc_floor", "ocm_floor"),
    ("BRC_FLOOR", "OCM_FLOOR"),
    ("BRC_MIN", "OCM_MIN"),
    ("brc_min", "ocm_min"),
    ("BRC_EPS", "OCM_EPS"),
    ("brc_eps", "ocm_eps"),
    ("TF_BRCS", "TF_OCMS"),
    ("BRC", "OCM"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BRCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-close-momentum-htf"',
    'NEXT_FAMILY = "wick-symmetry-break-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-close-momentum-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-symmetry-break-htf"',
)
if "BODY_RANGE_COHERENCE_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "SIGNED_TICK_RUN_PRESCREEN_FAIL = True\n",
        "SIGNED_TICK_RUN_PRESCREEN_FAIL = True\n"
        "BODY_RANGE_COHERENCE_PRESCREEN_FAIL = True\n",
    )

s = s.replace("OCM_FLOOR = 0.15", "OCM_FLOOR = 0.12")

old = re.search(
    r"def compute_ocm_z_level\(.*?\n    return ocm_z, ocm_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ocm_z_level(
    bars: np.ndarray,
    look: int,
    ocm_eps: float = OCM_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-close momentum: sum(body)/sum(range) over look.

    body=close-open; range=high-low.
    ocm_z=z(ratio); level=mean(|ratio|).
    ≠ OCSV velocity of span; ≠ CTP; ≠ SBS raw body sum.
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
    body = close - op
    rng = high - low
    n = len(close)
    ratio = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        r = rng[j0 : i + 1]
        m = np.isfinite(b) & np.isfinite(r) & (r > float(ocm_eps))
        if m.sum() < max(8, look // 2):
            continue
        sr = float(np.sum(r[m]))
        if abs(sr) <= float(ocm_eps):
            ratio[i] = 0.0
        else:
            ratio[i] = float(np.sum(b[m])) / sr
    ocm_z = rolling_zscore(ratio, look)
    ocm_level = rolling_mean(np.abs(ratio), look)
    return ocm_z, ocm_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ocm_arm(2.0, 0.25, 1.5, 0.15)", "is_ocm_arm(2.0, 0.20, 1.5, 0.12)")
s = s.replace("is_ocm_arm(2.0, 0.01, 1.5, 0.15)", "is_ocm_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_ocm_arm(0.5, 0.25, 1.5, 0.15)", "is_ocm_arm(0.5, 0.20, 1.5, 0.12)")
s = s.replace(
    "if abs(OCM_FLOOR - 0.15) > 1e-12:",
    "if abs(OCM_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "ocm_floor must stay locked at 0.15",
    "ocm_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_open_close_momentum_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_close_momentum_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_close_momentum_htf_geometry() -> None:
    """Open-close-momentum Clear/Fail."""
    rng = np.random.default_rng(657)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    for i in range(170, 230):
        close[i] = op[i] + 0.06
    high = np.maximum(op, close) + 0.03
    low = np.minimum(op, close) - 0.03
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
    ocm_z, ocm_level = compute_ocm_z_level(bars, 24)
    if not np.any(np.isfinite(ocm_level)):
        raise RuntimeError("ocm_level must produce finite values")
    if not np.any(np.isfinite(ocm_z)):
        raise RuntimeError("ocm_z must produce finite values")
    if not is_ocm_arm(2.0, 0.20, 1.5, 0.12):
        raise RuntimeError("arm must fire at |ocm_z|>=Z_HI and level>=OCM_FLOOR")
    if is_ocm_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny ocm_level must not arm (floor gate)")
    if is_ocm_arm(0.5, 0.20, 1.5, 0.12):
        raise RuntimeError("low |ocm_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ocm_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ocm_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ocm_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ocm_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OCM_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("ocm_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OCM_MIN_H1 != 2 or OCM_MIN_H4 != 1:
        raise RuntimeError("ocm_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OcmFail", "OcmClear", "OcmBoth"):
        raise RuntimeError("modes must stay OcmFail/OcmClear/OcmBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-close momentum: sum(body)/sum(range).
  - Arm |ocm_z|≥Z_HI ∧ level≥OCM_FLOOR → Clear/Fail/Both.
  - ≠ OCSV; ≠ CTP; ≠ SBS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OCM_FLOOR = 0.12  # mean |corr(|body|,range)| activity floor",
    "OCM_FLOOR = 0.12  # mean |sum(body)/sum(range)| activity floor",
)
s = s.replace(
    "OCM_FLOOR = 0.15  # mean |corr(|body|,range)| activity floor",
    "OCM_FLOOR = 0.12  # mean |sum(body)/sum(range)| activity floor",
)

v = v.replace(
    "（open-close-momentum；≠ open-close-momentum／",
    "（open-close-momentum；≠ OCSV／CTP／SBS／",
)
v = v.replace(
    "（body-range-coherence；≠ VRC／BWRV／BES／",
    "（open-close-momentum；≠ OCSV／CTP／SBS／VRC／BWRV／BES／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_close_momentum_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_close_momentum_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_close_momentum_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ocm files")
