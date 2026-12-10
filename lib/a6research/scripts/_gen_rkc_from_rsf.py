"""One-shot: derive realized_kurtosis_crush_htf_v1.py from skew-fade template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "realized_skew_fade_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "realized_kurtosis_crush_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("realized-skew-fade-htf", "realized-kurtosis-crush-htf"),
    ("realized_skew_fade_htf", "realized_kurtosis_crush_htf"),
    ("REALIZED_SKEW_FADE", "REALIZED_KURTOSIS_CRUSH"),
    ("thick_edge_realized_skew_fade_htf", "thick_edge_realized_kurtosis_crush_htf"),
    ("THICK_EDGE_RSFHTF", "THICK_EDGE_RKCHTF"),
    ("THICK_EDGE_RSF", "THICK_EDGE_RKC"),
    ("H-RSF-", "H-RKC-"),
    ("rsf-", "rkc-"),
    ("is_rsf_passer", "is_rkc_passer"),
    ("RSFHTF", "RKCHTF"),
    ("assert_realized_skew_fade_htf_geometry", "assert_realized_kurtosis_crush_htf_geometry"),
    ("register_realized_skew_fade_htf_runners", "register_realized_kurtosis_crush_htf_runners"),
    ("skew_look", "kurt_look"),
    ("skew_hi", "kurt_hi"),
    ("SKEW_HI", "KURT_HI"),
    ("SkewFade", "KurtCrush"),
    ("SkewWith", "KurtWith"),
    ("SkewBoth", "KurtBoth"),
    (
        "fade_or_with_realized_return_skew_extreme",
        "crush_or_with_realized_excess_kurtosis_extreme",
    ),
    (
        "fade extreme sample skew of log-returns",
        "crush fat-tail excess kurtosis of log-returns",
    ),
    (
        "rolling sample skew of log-returns; |skew|≥0.80 → KurtCrush/With/Both; ",
        "rolling excess kurtosis of log-returns; kurt≥2.00 → KurtCrush/With/Both; ",
    ),
    # after Skew*→Kurt* the line may still have |skew|
    (
        "rolling sample skew of log-returns; |skew|≥0.80 → SkewFade/With/Both; ",
        "rolling excess kurtosis of log-returns; kurt≥2.00 → KurtCrush/With/Both; ",
    ),
    (
        "≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr; ≠ pair-z; ≠ HCW",
        "≠ skew; ≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr; ≠ pair-z; ≠ HCW",
    ),
    (
        "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; then |ρ|≤0.45 admit to ortho stack",
        "≠ skew fade; ≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; then |ρ|≤0.45 admit to ortho stack",
    ),
    (
        '"not_return_autocorr_fade": True,\n            "not_pair_spread_zscore": True,',
        '"not_return_autocorr_fade": True,\n            "not_realized_skew_fade": True,\n            "not_pair_spread_zscore": True,',
    ),
    (
        "thick-edge candidate: realized-skew-fade HTF + ortho stack lift",
        "thick-edge candidate: realized-kurtosis-crush HTF + ortho stack lift",
    ),
    (
        "session_order_token_ortho_base_plus_rsf_admitted",
        "session_order_token_ortho_base_plus_rkc_admitted",
    ),
    (
        "Upstream: orthogonal-edge-sleeve-htf claimable best OOS ≈0.239%/day (gap ≈2.56× to 0.61%).\n"
        "CROSS_RESIDUAL_ISO_PAUSE honored; MEANREV_STAT_PAUSE honored (≠ ADF/Hurst/VR/KPSS/HL);\n"
        "no paused-family reopen; no fake leverage; no gate relax; ENABLE=false.\n\n"
        "Mechanism (≠ cross-residual iso; ≠ paused meanrev-stat / calendar / bar / session-range /\n"
        "opening-gap / MP / BAR_OHLC / CALENDAR_OPEN_LIQ; ≠ ultrashort):\n"
        "  Screen single-book rolling realized return-skew extreme → fade/with/both under\n"
        "  IS-stable gates (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50).\n"
        "  Then admit passers with |ρ|≤CORR_MAX vs ortho session_order daily R and restack\n"
        "  session_order (base = sleeve-stack 9 + ortho-admitted FVG + pair-spread).\n\n"
        "Primary claim = stacked session_order OOS day-rate ≥ 0.61%/day.\n"
        "cost×1.5; oil_mass=0; ENABLE=false.",
        "Upstream: realized-skew-fade-htf 0/24; ortho stack claimable best OOS ≈0.239%/day "
        "(gap ≈2.56× to 0.61%).\n"
        "CROSS_RESIDUAL_ISO_PAUSE honored; MEANREV_STAT_PAUSE honored (≠ ADF/Hurst/VR/KPSS/HL);\n"
        "≠ realized-skew-fade; no paused-family reopen; no fake leverage; no gate relax; ENABLE=false.\n\n"
        "Mechanism (≠ skew; ≠ cross-residual iso; ≠ paused meanrev-stat / calendar / bar / session-range /\n"
        "opening-gap / MP / BAR_OHLC / CALENDAR_OPEN_LIQ; ≠ ultrashort):\n"
        "  Screen single-book rolling realized excess-kurtosis extreme → crush/with/both under\n"
        "  IS-stable gates (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50).\n"
        "  Then admit passers with |ρ|≤CORR_MAX vs ortho session_order daily R and restack\n"
        "  session_order (base = sleeve-stack 9 + ortho-admitted FVG + pair-spread).\n\n"
        "Primary claim = stacked session_order OOS day-rate ≥ 0.61%/day.\n"
        "cost×1.5; oil_mass=0; ENABLE=false.",
    ),
]

for a, b in reps:
    text = text.replace(a, b)

# RSF leftover tokens (after RSFHTF already swapped)
text = text.replace("RSF", "RKC")
text = text.replace(
    "session_order_token_ortho_base_plus_RKC_admitted",
    "session_order_token_ortho_base_plus_rkc_admitted",
)

# Fix NEXT_FAMILY (became self after mass family rename)
text = text.replace(
    'NEXT_FAMILY = "realized-kurtosis-crush-htf"',
    'NEXT_FAMILY = "jump-intensity-decay-htf"',
    1,
)

text = re.sub(
    r"NEXT_FAMILY_NOTE = \(.*?\)\n",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next shortest non-isomorphic after realized-kurtosis-crush: "\n'
        '    "jump-intensity-decay-htf — extreme realized jump intensity then decay/"\n'
        '    "normalize (≠ kurtosis crush; ≠ skew fade; ≠ ADF/Hurst/VR/KPSS; ≠ cross-residual "\n'
        '    "iso; ≠ paused; ≠ fake leverage; ≠ gate relax)"\n'
        ")\n"
    ),
    text,
    count=1,
    flags=re.S,
)

# Mechanism line may still say sample skew if first replace missed post-Kurt rename
text = text.replace(
    "rolling sample skew of log-returns; |skew|≥0.80 → KurtCrush/With/Both; ",
    "rolling excess kurtosis of log-returns; kurt≥2.00 → KurtCrush/With/Both; ",
)
text = text.replace(
    "rolling sample skew of log-returns; |skew|≥0.80 → KurtCrush/With/Both;",
    "rolling excess kurtosis of log-returns; kurt≥2.00 → KurtCrush/With/Both;",
)

# Upstream docstring may have been partially rewritten by family rename
text = text.replace(
    "Upstream: orthogonal-edge-sleeve-htf claimable best OOS ≈0.239%/day (gap ≈2.56× to 0.61%).",
    "Upstream: realized-skew-fade-htf 0/24; ortho stack claimable best OOS ≈0.239%/day (gap ≈2.56× to 0.61%).",
)
text = text.replace(
    "Screen single-book rolling realized return-skew extreme → fade/with/both under",
    "Screen single-book rolling realized excess-kurtosis extreme → crush/with/both under",
)
text = text.replace(
    "Mechanism (≠ cross-residual iso;",
    "Mechanism (≠ skew; ≠ cross-residual iso;",
)
if "≠ realized-skew-fade; no paused-family" not in text:
    text = text.replace(
        "no paused-family reopen; no fake leverage; no gate relax; ENABLE=false.",
        "≠ realized-skew-fade; no paused-family reopen; no fake leverage; no gate relax; ENABLE=false.",
        1,
    )

dst.write_text(text, encoding="utf-8")
print("wrote", dst)

# sanity leftovers
needles = [
    "skew_look",
    "skew_hi",
    "SKEW",
    "SkewFade",
    "realized_skew_fade",
    "realized-skew-fade-htf",
    "rsf-",
    "H-RSF",
    "THICK_EDGE_RSF",
]
for n in needles:
    hits = [i for i, ln in enumerate(text.splitlines(), 1) if n in ln]
    # allow intentional ≠ skew mentions
    if n in ("realized-skew-fade-htf",) and hits:
        # expected in upstream mention
        continue
    bad = []
    for i in hits:
        line = text.splitlines()[i - 1]
        if "≠ skew" in line or "not_realized_skew" in line or "skew fade" in line.lower():
            continue
        if "realized-skew-fade-htf 0/24" in line or "≠ realized-skew-fade" in line:
            continue
        bad.append((i, line.strip()[:140]))
    if bad:
        print("LEFTOVER", n, bad[:8])
print("done")
