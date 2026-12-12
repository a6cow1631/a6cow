"""CLI: thick-edge QCSHWH4SSLA-Shock (Qcshwh4sslaFail / Qcshwh4sslaClear / Qcshwh4sslaBoth) IS-stable scan.

Close-step half-window half fourth-smallest-step location agreement. ENABLE=false.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.quote_close_step_half_window_half_fourth_smallest_step_location_agree_proxy_shock_htf_v1 import main  # noqa: E402


if __name__ == "__main__":
    summary = main()
    print(
        json.dumps(
            {
                "ok": True,
                "status": summary.get("status"),
                "n_pass": summary.get("headline", {}).get("n_pass"),
                "n_scanned": summary.get("headline", {}).get("n_scanned"),
                "near_0p61_claim": summary.get("near_0p61_claim"),
                "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
                "ENABLE": summary.get("ENABLE"),
                "capability_gap": summary.get("capability_gap"),
                "distance_zh": summary.get("distance_zh"),
                "next_shortest_step": summary.get("next_shortest_step"),
                "next_family": summary.get("next_family"),
                "calendar_open_liq_pause": summary.get("calendar_open_liq_pause"),
                "leadlag_paused": summary.get("leadlag_paused"),
                "smt_pass_below": summary.get("smt_pass_below"),
                "xasset_basis_exhausted": summary.get("xasset_basis_exhausted"),
                "risk_on_off_exhausted": summary.get("risk_on_off_exhausted"),
                "cross_beta_pass_below": summary.get("cross_beta_pass_below"),
                "cross_vol_exhausted": summary.get("cross_vol_exhausted"),
                "cross_corr_exhausted": summary.get("cross_corr_exhausted"),
                "cross_dispersion_exhausted": summary.get("cross_dispersion_exhausted"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
