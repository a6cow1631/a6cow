//+------------------------------------------------------------------+
//| BrainTick B1–B5 DryRun wire scaffold                              |
//| Aligns docs/braintick-b1b5-dryrun-wire-2026-12-11.md              |
//| ENABLE=false · AllowSend=false · never OrderSend                  |
//| Local-with-bars: feed equity into A6BrainDryRunWireOnce.          |
//| Expectation ≠ guarantee. No sealed 24-cell.                       |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_BRAIN_TICK_DRYRUN_WIRE_MQH
#define A6_PORT_SKEL_BRAIN_TICK_DRYRUN_WIRE_MQH

#include "TradingBrainTick.mqh"
#include "BrainTickB3PtisrcGate.mqh"
#include "BrainTickB4OrthogonalHooks.mqh"
#include "BrainTickB5EnableLatch.mqh"

struct A6BrainDryRunWireReport
  {
   bool   b1_ok;
   bool   b2_ok;
   bool   b3_mirror_emit;
   bool   b4_ok;
   bool   b5_ok;
   bool   ENABLE;       // always false
   bool   allow_send;   // always false
   bool   order_send;   // always false
   string detail;
   A6BrainTick tick;
  };

// B5 latch: refuse any path that would set ENABLE/AllowSend.
bool A6BrainWireRefuseEnable(const bool enable_req, const bool allow_send_req)
  {
   return (enable_req || allow_send_req);
  }

// B1–B5 once. equity/peak from paper or local AccountInfo (caller).
// ptisrc_claimable: B3 gate; does not change W33 sealed product rate in tick.
A6BrainDryRunWireReport A6BrainDryRunWireOnce(const double equity,
                                              const double peak_equity,
                                              const bool core_ok,
                                              const bool hard_stop,
                                              const bool ptisrc_claimable)
  {
   A6BrainDryRunWireReport rep;
   rep.ENABLE = false;
   rep.allow_send = false;
   rep.order_send = false;
   rep.b1_ok = (equity > 0.0);
   rep.b2_ok = true;   // this header + TradingBrainTick.mqh present
   A6BrainB3GateReport b3 = A6BrainB3ApplyGate(equity, true, ptisrc_claimable);
   rep.b3_mirror_emit = b3.mirror_emit;
   double peak = (peak_equity > 0.0 ? peak_equity : equity);
   A6BrainB4HooksReport b4 = A6BrainB4ApplyHooks(equity, peak, "HhsoBase");
   rep.b4_ok = (b4.ok && !b4.day_rate_touched && !b4.day_rate_summed);

   rep.tick = A6BrainBuildTick(equity, hard_stop, core_ok);
   // B5 hard latch (never OrderSend; parent_signed≠auto-open)
   A6BrainB5LatchReport b5 = A6BrainB5ApplyLatch(rep.tick, false, false);
   rep.b5_ok = (b5.ok && !b5.ENABLE && !b5.allow_send && !b5.order_send
               && !A6BrainB5RefuseEnable(false, false, false));

   rep.detail = StringFormat(
      "B1=%s B2=%s B3_mirror=%s (%s) B4=%s (%s) B5=%s (%s) | %s",
      (rep.b1_ok ? "ok" : "fail"),
      (rep.b2_ok ? "ok" : "fail"),
      (rep.b3_mirror_emit ? "emit" : "suppress"),
      b3.reason,
      (rep.b4_ok ? "ok" : "fail"),
      b4.surv_event,
      (rep.b5_ok ? "ok" : "fail"),
      b5.reason,
      rep.tick.detail
   );
   return rep;
  }

#endif
//+------------------------------------------------------------------+
