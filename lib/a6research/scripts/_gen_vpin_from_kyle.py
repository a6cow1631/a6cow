"""One-shot generator: kyle_lambda_proxy_htf_v1.py -> vpin_toxicity_proxy_htf_v1.py"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "kyle_lambda_proxy_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "vpin_toxicity_proxy_htf_v1.py"


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    repls = [
        (
            '''"""
RESEARCH_ONLY — kyle-lambda-proxy-htf

Upstream: absorption-delta 0/24; ortho ≈0.239%/day (gap ≈2.56×). Still order-flow
family (≠ amihud). ENABLE=false; no gate relax.

Mechanism: λ=|ΔP|/|Σs| (IMPACT_WIN) climax (≥CLIMAX_MULT·rolling mean) then fade
≤FADE_FRAC → KyleFade／With／Both. ≠ absorption dual gate; ≠ VDE |s| climax;
≠ amihud |r|/V; ≠ OFI／CDD／SVP／RVOL.

Primary claim = stacked session_order OOS ≥ 0.61%/day. cost×1.5; oil_mass=0.
"""''',
            '''"""
RESEARCH_ONLY — vpin-toxicity-proxy-htf

Upstream: kyle-lambda 2/24 PASS_BELOW; solo≈0.053%/day; post-admit stack≈0.209%
(ortho base≈0.239%; negative lift). Still order-flow family (≠ amihud).
ENABLE=false; no gate relax.

Mechanism: volume-bucket toxicity τ=|Σs|/ΣV (BUCKET_BARS) climax
(≥CLIMAX_MULT·rolling mean of buckets) then fade ≤FADE_FRAC → VpinFade／With／Both.
≠ Kyle |ΔP|/|Σs|; ≠ amihud |r|/V; ≠ absorption; ≠ VDE／OFI／CDD／SVP／RVOL.

Primary claim = stacked session_order OOS ≥ 0.61%/day. cost×1.5; oil_mass=0.
"""''',
        ),
        (
            """from a6research.kyle_lambda_proxy_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    CLIMAX_MULT,
    FADE_FRAC,
    IMPACT_WIN,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_kyle_lambda_proxy_htf_geometry,
    register_kyle_lambda_proxy_htf_runners,
)""",
            """from a6research.vpin_toxicity_proxy_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    CLIMAX_MULT,
    FADE_FRAC,
    BUCKET_BARS,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_vpin_toxicity_proxy_htf_geometry,
    register_vpin_toxicity_proxy_htf_runners,
)""",
        ),
        ('FAMILY = "kyle-lambda-proxy-htf"', 'FAMILY = "vpin-toxicity-proxy-htf"'),
        (
            "thick_edge_kyle_lambda_proxy_htf_2026_12_10",
            "thick_edge_vpin_toxicity_proxy_htf_2026_12_10",
        ),
        ('NEXT_FAMILY = "vpin-toxicity-proxy-htf"', 'NEXT_FAMILY = "roll-effective-spread-htf"'),
        (
            """NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic order-flow family after kyle-lambda-proxy: "
    "vpin-toxicity-proxy-htf — volume-bucket informed-toxicity proxy then fade "
    "(≠ Kyle |ΔP|/|Σs|; ≠ amihud |r|/V; ≠ absorption dual gate; ≠ VDE |s| climax; ≠ OFI)"
)""",
            """NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic order-flow / microstructure family after vpin-toxicity: "
    "roll-effective-spread-htf — Roll serial-cov effective-spread proxy then fade "
    "(≠ VPIN volume-bucket τ; ≠ Kyle |ΔP|/|Σs|; ≠ amihud |r|/V; ≠ OFI／absorption／VDE)"
)""",
        ),
        (
            "# A priori session for stacking (Kyle impact fade often clusters in London liquidity).",
            "# A priori session for stacking (VPIN toxicity fade often clusters in London liquidity).",
        ),
    ]
    dst = src
    for a, b in repls:
        if a not in dst:
            raise SystemExit(f"missing block:\n{a[:160]}")
        dst = dst.replace(a, b, 1)

    bulk = [
        ("IMPACT_WIN", "BUCKET_BARS"),
        ("impact_win", "bucket_bars"),
        ("kyle_lambda_proxy_htf", "vpin_toxicity_proxy_htf"),
        ("kyle-lambda-proxy-htf", "vpin-toxicity-proxy-htf"),
        ("kyle_lambda_climax_then_fade", "vpin_toxicity_climax_then_fade"),
        ("THICK_EDGE_KYLE_LAMBDA_PROXY", "THICK_EDGE_VPIN_TOXICITY_PROXY"),
        ("THICK_EDGE_KLHTF", "THICK_EDGE_VPHTF"),
        ("THICK_EDGE_KLP", "THICK_EDGE_VTP"),
        ("assert_kyle_lambda_proxy_htf_geometry", "assert_vpin_toxicity_proxy_htf_geometry"),
        (
            "register_kyle_lambda_proxy_htf_runners",
            "register_vpin_toxicity_proxy_htf_runners",
        ),
        ("H-KLP-", "H-VTP-"),
        ("klp-", "vtp-"),
        ("is_klp_passer", "is_vtp_passer"),
        ("KLHTF", "VPHTF"),
        ("kyle-lambda-proxy", "vpin-toxicity-proxy"),
        ("kyle-lambda", "vpin-toxicity"),
        ("λ=|ΔP|/|Σs|", "τ=|Σs|/ΣV volume-bucket"),
        ("ortho_base_plus_klp_admitted", "ortho_base_plus_vtp_admitted"),
        (
            "thick-edge candidate: absorption-delta HTF + ortho stack lift",
            "thick-edge candidate: vpin-toxicity-proxy HTF + ortho stack lift",
        ),
        (
            "stacked session_order OOS day-rate (ortho base + admitted vpin-toxicity-proxy) ≥ 0.61%/day",
            "stacked session_order OOS day-rate (ortho base + admitted vpin-toxicity-proxy) ≥ 0.61%/day",
        ),
    ]
    for a, b in bulk:
        dst = dst.replace(a, b)

    dst = dst.replace(
        'f"-W{int(spec[\'bucket_bars\'])}"',
        'f"-B{int(spec[\'bucket_bars\'])}"',
    )
    # After IMPACT_WIN→BUCKET_BARS, TF_SPECS may still say "impact_win" key via dict build
    dst = dst.replace('"impact_win": int(_tf["bucket_bars"])', '"bucket_bars": int(_tf["bucket_bars"])')
    dst = dst.replace(
        '≠ amihud |r|/V; ≠ SVP',
        '≠ Kyle |ΔP|/|Σs|; ≠ amihud |r|/V; ≠ SVP',
    )
    needle = '"not_absorption_delta": True,\n            "not_amihud_illiquidity": True,'
    insert = (
        '"not_absorption_delta": True,\n'
        '            "not_kyle_lambda_proxy": True,\n'
        '            "not_amihud_illiquidity": True,'
    )
    if needle in dst:
        dst = dst.replace(needle, insert)

    # scope mechanism may still mention KyleFade after partial rename of λ only
    dst = dst.replace(
        "vpin-toxicity-proxy (τ=|Σs|/ΣV volume-bucket ≥CLIMAX_MULT·mean then fade ≤FADE_FRAC → KyleFade/With/Both); ",
        "vpin-toxicity-proxy (τ=|Σs|/ΣV volume-bucket ≥CLIMAX_MULT·mean then fade ≤FADE_FRAC → VpinFade/With/Both); ",
    )
    dst = dst.replace("→ KyleFade/With/Both", "→ VpinFade/With/Both")
    dst = dst.replace("KyleFade/With/Both", "VpinFade/With/Both")

    DST.write_text(dst, encoding="utf-8")
    print(f"wrote {DST} ({len(dst)} chars)")
    for c in (
        "IMPACT_WIN",
        "kyle_lambda",
        "KyleFade",
        "impact_win",
        "KLHTF",
        "H-KLP",
        "klp-",
        "KyleWith",
        "KyleBoth",
    ):
        if c in dst:
            print(f"WARN still has {c} count={dst.count(c)}")


if __name__ == "__main__":
    main()
