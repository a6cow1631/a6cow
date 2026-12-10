"""CLI: thick-edge Quarter Open Liquidity (QolFail / QolClear / LfxBoth) IS-stable scan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.quarter_open_liquidity_htf_v1 import main  # noqa: E402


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
                "ib_exhausted": summary.get("ib_exhausted"),
                "sp_exhausted": summary.get("sp_exhausted"),
                "halfback_exhausted": summary.get("halfback_exhausted"),
                "excess_pass_below": summary.get("excess_pass_below"),
                "range_extension_exhausted": summary.get("range_extension_exhausted"),
                "open_drive_exhausted": summary.get("open_drive_exhausted"),
                "open_test_drive_exhausted": summary.get("open_test_drive_exhausted"),
                "open_rejection_reverse_exhausted": summary.get("open_rejection_reverse_exhausted"),
                "open_auction_exhausted": summary.get("open_auction_exhausted"),
                "neutral_day_exhausted": summary.get("neutral_day_exhausted"),
                "normal_day_exhausted": summary.get("normal_day_exhausted"),
                "normal_variation_exhausted": summary.get("normal_variation_exhausted"),
                "trend_day_exhausted": summary.get("trend_day_exhausted"),
                "double_distribution_exhausted": summary.get("double_distribution_exhausted"),
                "spike_day_exhausted": summary.get("spike_day_exhausted"),
                "mp_daytype_paused": summary.get("mp_daytype_paused"),
                "initiative_responsive_exhausted": summary.get("initiative_responsive_exhausted"),
                "buying_selling_tail_exhausted": summary.get("buying_selling_tail_exhausted"),
                "one_time_framing_pass_below": summary.get("one_time_framing_pass_below"),
                "balance_rotation_exhausted": summary.get("balance_rotation_exhausted"),
                "ledge_reclaim_exhausted": summary.get("ledge_reclaim_exhausted"),
                "value_area_migration_exhausted": summary.get("value_area_migration_exhausted"),
                "composite_profile_exhausted": summary.get("composite_profile_exhausted"),
                "bracketed_auction_pass_below": summary.get("bracketed_auction_pass_below"),
                "profile_shape_exhausted": summary.get("profile_shape_exhausted"),
                "overnight_inventory_pass_below": summary.get("overnight_inventory_pass_below"),
                "failed_auction_exhausted": summary.get("failed_auction_exhausted"),
                "acceptance_rejection_pass_below": summary.get("acceptance_rejection_pass_below"),
                "volatility_compression_exhausted": summary.get("volatility_compression_exhausted"),
                "path_efficiency_exhausted": summary.get("path_efficiency_exhausted"),
                "close_location_exhausted": summary.get("close_location_exhausted"),
                "body_dominance_exhausted": summary.get("body_dominance_exhausted"),
                "wick_asymmetry_exhausted": summary.get("wick_asymmetry_exhausted"),
                "open_location_exhausted": summary.get("open_location_exhausted"),
                "signed_body_exhausted": summary.get("signed_body_exhausted"),
                "range_return_exhausted": summary.get("range_return_exhausted"),
                "bar_ohlc_geom_paused": summary.get("bar_ohlc_geom_paused"),
                "holding_cost_wall_pass_below": summary.get("holding_cost_wall_pass_below"),
                "session_overlap_exhausted": summary.get("session_overlap_exhausted"),
                "event_window_exhausted": summary.get("event_window_exhausted"),
                "rollover_exhausted": summary.get("rollover_exhausted"),
                "asia_london_handoff_exhausted": summary.get("asia_london_handoff_exhausted"),
                "london_fix_exhausted": summary.get("london_fix_exhausted"),
                "week_open_exhausted": summary.get("week_open_exhausted"),
                "month_open_exhausted": summary.get("month_open_exhausted"),
                "hvn_lvn_exhausted": summary.get("hvn_lvn_exhausted"),
                "vah_val_exhausted": summary.get("vah_val_exhausted"),
                "poc_exhausted": summary.get("poc_exhausted"),
                "vwap_exhausted": summary.get("vwap_exhausted"),
                "nyog_exhausted": summary.get("nyog_exhausted"),
                "nmog_exhausted": summary.get("nmog_exhausted"),
                "ndog_exhausted": summary.get("ndog_exhausted"),
                "opening_gap_pause": summary.get("opening_gap_pause"),
                "nwog_exhausted": summary.get("nwog_exhausted"),
                "session_range_pause": summary.get("session_range_pause"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
