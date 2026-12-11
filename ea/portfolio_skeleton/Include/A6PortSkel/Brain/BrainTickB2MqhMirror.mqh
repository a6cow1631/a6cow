//+------------------------------------------------------------------+
//| B2 MQH BrainTick mirror — bind paper / account equity             |
//| Aligns docs/braintick-b2-mqh-mirror-2026-12-11.md                 |
//| Python twin: lib/a6port/braintick_mqh_mirror.py                   |
//| ENABLE=false · AllowSend=false · never OrderSend                  |
//| PaperEquityFeed (cloud) supplies equity offline; EA logs JSON.    |
//| Expectation ≠ guarantee. No thick-edge 24-cell.                   |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_BRAIN_TICK_B2_MQH_MIRROR_MQH
#define A6_PORT_SKEL_BRAIN_TICK_B2_MQH_MIRROR_MQH

#include "TradingBrainTick.mqh"
#include "BrainTickDryRunWire.mqh"

struct A6BrainB2MirrorReport
  {
   bool   b2_ok;
   bool   ENABLE;        // always false
   bool   allow_send;    // always false
   bool   order_send;    // always false
   int    paper_day;     // -1 if live/account snapshot
   string events_json;   // A6BrainTickToJson payload
   string detail;
   A6BrainTick tick;
  };

// B2 once: build tick + JSON line. Never OrderSend.
A6BrainB2MirrorReport A6BrainB2MirrorOnce(const double equity,
                                          const bool core_ok,
                                          const bool hard_stop,
                                          const int paper_day)
  {
   A6BrainB2MirrorReport rep;
   rep.ENABLE = false;
   rep.allow_send = false;
   rep.order_send = false;
   rep.paper_day = paper_day;
   rep.b2_ok = (equity > 0.0);

   rep.tick = A6BrainBuildTick(equity, hard_stop, core_ok);
   rep.tick.dry_run = true;
   rep.tick.allow_send = false;
   rep.tick.ENABLE = false;
   rep.tick.success_claim_capital_scale = false;
   rep.tick.capability_claim_100x_3y = false;

   rep.events_json = A6BrainTickToJson(rep.tick);
   rep.detail = StringFormat(
      "B2_MQH_MIRROR ok=%s day=%d | %s",
      (rep.b2_ok ? "true" : "false"),
      paper_day,
      rep.tick.detail
   );
   return rep;
  }

// Convenience: B1–B5 wire then B2 JSON emit (still DryRun).
A6BrainB2MirrorReport A6BrainB2FromDryRunWire(const double equity,
                                              const double peak_equity,
                                              const bool core_ok,
                                              const bool hard_stop,
                                              const bool ptisrc_claimable,
                                              const int paper_day)
  {
   A6BrainDryRunWireReport wire = A6BrainDryRunWireOnce(
      equity, peak_equity, core_ok, hard_stop, ptisrc_claimable);
   A6BrainB2MirrorReport rep = A6BrainB2MirrorOnce(
      equity, core_ok, hard_stop, paper_day);
   rep.b2_ok = rep.b2_ok && wire.b2_ok && wire.b5_ok;
   rep.detail = StringFormat("%s || wire:%s", rep.detail, wire.detail);
   return rep;
  }

#endif
//+------------------------------------------------------------------+
