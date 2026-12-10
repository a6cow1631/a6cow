"""One-shot: generate fht_zero_return_spread_htf_v1.py from abdi-ranaldo template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "lib" / "a6research" / "abdi_ranaldo_spread_htf_v1.py"
DST = ROOT / "lib" / "a6research" / "fht_zero_return_spread_htf_v1.py"

NEW_DOC = """
RESEARCH_ONLY — fht-zero-return-spread-htf

Upstream: abdi-ranaldo-spread 1/24 PASS_BELOW; claimable session_order≈0.2565%/day
(ortho base≈0.239%; lift +0.0176pp; better than roll 0.253%). Still microstructure.
ENABLE=false; no gate relax.

Mechanism: Fong-Holden-Trzcinka (2017) zero-return latent liquidity spread
S=2·σ·Φ⁻¹((1+z)/2) climax (>=CLIMAX_MULT*rolling mean) then fade
<=FADE_FRAC -> FHTFade/With/Both. Not AR mid-range; not CS two-bar HL;
not Roll serial-cov; not VPIN; not Kyle; not amihud.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""

NEXT_BLOCK = '''NEXT_FAMILY = "amihud-illiquidity-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after fht-zero-return-spread: "
    "amihud-illiquidity-htf — Amihud (2002) unsigned |r|/V illiquidity climax then fade "
    "(!= FHT zero-return z×σ; != Abdi-Ranaldo mid-range S; != Corwin-Schultz two-bar HL; "
    "!= Roll serial-cov; != VPIN; != Kyle |dP|/|sum_s|)"
)
'''

# Inject AR-admitted load into base so claimable chain continues from 0.2565%.
AR_LOAD_SNIPPET = '''
UPSTREAM_AR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_abdi_ranaldo_spread_htf_2026_12_10"
)
UPSTREAM_AR_CLAIMABLE = 0.002565  # AR handoff primary; ortho+AR admitted
'''


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    repls = [
        ("abdi-ranaldo-spread-htf", "fht-zero-return-spread-htf"),
        ("abdi_ranaldo_spread_htf", "fht_zero_return_spread_htf"),
        ("ABDI_RANALDO_SPREAD", "FHT_ZERO_RETURN_SPREAD"),
        ("ARFade", "FHTFade"),
        ("ARWith", "FHTWith"),
        ("ARBoth", "FHTBoth"),
        ("AR_PAIR", "FHT_WIN"),
        ("ar_pair", "fht_win"),
        ("H-AR-", "H-FHT-"),
        ("-ARHTF-", "-FHTHTF-"),
        ("ARHTF", "FHTHTF"),
        ("is_ar_passer", "is_fht_passer"),
        ("THICK_EDGE_AR", "THICK_EDGE_FHT"),
        ("THICK_EDGE_ABDI", "THICK_EDGE_FHT"),
        ("cand_ar-", "cand_fht-"),
        (
            "thick_edge_abdi_ranaldo_spread_htf_2026_12_10",
            "thick_edge_fht_zero_return_spread_htf_2026_12_10",
        ),
        ("sleeve_id\": f\"ar-", "sleeve_id\": f\"fht-"),
        ("f\"ar-{passer", "f\"fht-{passer"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    text = text.replace("Abdi-Ranaldo mid-range S", "FHT zero-return latent S")
    text = text.replace("Abdi–Ranaldo", "Fong–Holden–Trzcinka")
    text = text.replace("Abdi-Ranaldo", "Fong-Holden-Trzcinka")
    text = text.replace("AR mid-range-spread fade", "FHT zero-return-spread fade")
    text = text.replace("AR spread fade", "FHT spread fade")
    text = text.replace("(AR ", "(FHT ")
    # Careful: remaining bare "AR " after renames
    text = text.replace("abdi-ranaldo", "fht-zero-return")
    text = text.replace("AR S", "FHT S")

    parts = text.split('"""', 2)
    if len(parts) < 3:
        raise RuntimeError("docstring split failed")
    text = '"""' + NEW_DOC + '"""' + parts[2]

    text = re.sub(
        r"NEXT_FAMILY = \".*?\"\nNEXT_FAMILY_NOTE = \(\n(?:.*\n)*?\)\n",
        NEXT_BLOCK,
        text,
        count=1,
    )

    # Insert UPSTREAM_AR after UPSTREAM_ORTHO_OOS
    text = text.replace(
        "UPSTREAM_ORTHO_OOS = 0.002390  # ortho sleeve base; roll lift reported separately\n",
        "UPSTREAM_ORTHO_OOS = 0.002390  # ortho sleeve base\n"
        "UPSTREAM_AR_CLAIMABLE = 0.002565  # AR 1/24 admitted session_order\n"
        "UPSTREAM_AR = (\n"
        "    REPO_ROOT\n"
        "    / \"research\"\n"
        "    / \"evidence\"\n"
        "    / \"thick_edge_abdi_ranaldo_spread_htf_2026_12_10\"\n"
        ")\n",
    )

    # Add not_abdi / not_fht flags
    if '"not_abdi_ranaldo_spread"' not in text:
        text = text.replace(
            '"not_corwin_schultz_spread": True,',
            '"not_corwin_schultz_spread": True,\n'
            '            "not_abdi_ranaldo_spread": True,',
        )
        # scope-level (8 spaces)
        text = text.replace(
            '"not_corwin_schultz_spread": True,\n        "not_amihud_illiquidity": True,',
            '"not_corwin_schultz_spread": True,\n'
            '        "not_abdi_ranaldo_spread": True,\n'
            '        "not_amihud_illiquidity": True,',
        )

    text = text.replace(
        "fht_zero_return_spread_climax_then_fade",
        "fht_zero_return_spread_climax_then_fade",
    )
    text = text.replace(
        "abdi_ranaldo_spread_climax_then_fade",
        "fht_zero_return_spread_climax_then_fade",
    )

    text = text.replace(
        "A priori session for stacking (FHT zero-return-spread fade often clusters in London liquidity).",
        "A priori session for stacking (FHT zero-return-spread fade often clusters in London liquidity).",
    )
    # After AR→FHT renames the comment may still say AR mid-range
    text = text.replace(
        "A priori session for stacking (AR mid-range-spread fade often clusters in London liquidity).",
        "A priori session for stacking (FHT zero-return-spread fade often clusters in London liquidity).",
    )

    text = text.replace(
        "thick-edge candidate: fht-zero-return-spread HTF + ortho stack lift",
        "thick-edge candidate: fht-zero-return-spread HTF + ortho/AR stack lift",
    )

    # Extend load_base_ortho_sleeves to also admit AR passers into base
    old_load_end = '''    return rows


def pearson_corr'''
    new_load_end = '''    # AR admitted (upstream claimable lift) — continue stack from ≈0.2565%/day
    if UPSTREAM_AR.is_dir():
        for meta_p in sorted(UPSTREAM_AR.glob("cand_ar-*_meta.json")):
            trades_p = UPSTREAM_AR / meta_p.name.replace("_meta.json", "_trades.json")
            if not trades_p.is_file():
                continue
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            pack = meta.get("corr_pack") or {}
            if not pack.get("admitted"):
                continue
            trades = list(
                (json.loads(trades_p.read_text(encoding="utf-8")).get("trades") or [])
            )
            rows.append(
                {
                    "sleeve_id": meta.get("sleeve_id") or meta_p.stem.replace("_meta", ""),
                    "family": meta.get("family") or "abdi-ranaldo-spread-htf",
                    "cell_id": meta.get("cell_id") or "",
                    "symbol": meta["symbol"],
                    "session_assigned": meta.get("session_assigned") or DEFAULT_SESSION,
                    "priority": int(meta.get("priority") or DEFAULT_PRIORITY),
                    "n_is": int(meta.get("n_is") or 0),
                    "n_oos": int(meta.get("n_oos") or 0),
                    "e_r_is": float(meta.get("e_r_is") or 0.0),
                    "e_r_oos": float(meta.get("e_r_oos") or 0.0),
                    "day_rate_proxy_oos_1pct_risk": float(
                        meta.get("day_rate_proxy_oos_1pct_risk") or 0.0
                    ),
                    "t_cut": int(meta.get("t_cut") or 0),
                    "trades": trades,
                    "is_base": True,
                    "is_ar_admitted": True,
                }
            )
    return rows


def pearson_corr'''
    if old_load_end not in text:
        raise RuntimeError("load_base return anchor not found")
    text = text.replace(old_load_end, new_load_end, 1)

    # Fallback base_oos: prefer AR claimable if sleeves missing
    text = text.replace(
        "if base_oos <= 0:\n        base_oos = float(UPSTREAM_ORTHO_OOS)",
        "if base_oos <= 0:\n"
        "        base_oos = float(UPSTREAM_AR_CLAIMABLE)\n"
        "    if base_oos <= 0:\n"
        "        base_oos = float(UPSTREAM_ORTHO_OOS)",
    )

    text = text.replace(
        '"upstream_ortho_oos": UPSTREAM_ORTHO_OOS,',
        '"upstream_ortho_oos": UPSTREAM_ORTHO_OOS,\n'
        '        "upstream_ar_claimable": UPSTREAM_AR_CLAIMABLE,',
    )

    DST.write_text(text, encoding="utf-8")
    leaks = []
    for needle in (
        "abdi_ranaldo_spread_htf",
        "AR_PAIR",
        "ar_pair",
        "ARFade",
        "is_ar_passer",
        "ARHTF",
        "register_abdi",
    ):
        if needle in text:
            # allow mentions of upstream AR evidence paths / family names
            if needle in ("abdi_ranaldo_spread_htf",) and "thick_edge_abdi_ranaldo" in text:
                # path to upstream evidence is intentional
                if text.count("abdi_ranaldo_spread_htf") > text.count(
                    "thick_edge_abdi_ranaldo_spread_htf"
                ):
                    # count imports/refs beyond path
                    pass
            if needle in (
                "AR_PAIR",
                "ar_pair",
                "ARFade",
                "is_ar_passer",
                "ARHTF",
                "register_abdi",
            ):
                leaks.append(needle)
    print(f"wrote {DST} bytes={DST.stat().st_size}")
    if leaks:
        print("LEAKS:", leaks)
    else:
        print("no critical leaks")
    m = re.search(r'NEXT_FAMILY = "([^"]+)"', text)
    print("NEXT_FAMILY=", m.group(1) if m else None)
    assert "thick_edge_fht_zero_return_spread_htf_2026_12_10" in text
    assert "FHT_WIN" in text
    assert "register_fht_zero_return_spread_htf_runners" in text
    assert "amihud-illiquidity-htf" in text
    assert "not_abdi_ranaldo_spread" in text
    assert "UPSTREAM_AR_CLAIMABLE" in text
    assert "is_ar_admitted" in text


if __name__ == "__main__":
    main()
