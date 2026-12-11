//+------------------------------------------------------------------+
//| B5 ENABLE latch — hard-lock ENABLE / AllowSend / OrderSend        |
//| Aligns docs/braintick-b5-enable-latch-2026-12-11.md               |
//| Python: lib/a6port/braintick_b5_enable_latch.py                   |
//| Parent sign-off ≠ auto-open. Never OrderSend from BrainTick.      |
//| ENABLE=false · AllowSend=false · no fake 24-cell                  |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_BRAIN_TICK_B5_ENABLE_LATCH_MQH
#define A6_PORT_SKEL_BRAIN_TICK_B5_ENABLE_LATCH_MQH

#include "TradingBrainTick.mqh"

#define A6_B5_LATCH_REASON "b5_hard_latch_pre_parent_signoff"

struct A6BrainB5LatchReport
  {
   bool   ok;
   bool   ENABLE;                 // always false
   bool   allow_send;             // always false
   bool   order_send;             // always false
   bool   dry_run;                // always true
   bool   latched;                // always true
   bool   unlock_attempt_rejected;
   bool   live_trading_opened;    // always false
   bool   parent_signed;          // recorded; never auto-opens
   string reason;
   string detail;
  };

bool A6BrainB5RefuseEnable(const bool enable_req,
                           const bool allow_send_req,
                           const bool order_send_req)
  {
   return (enable_req || allow_send_req || order_send_req);
  }

A6BrainB5LatchReport A6BrainB5ApplyLatch(A6BrainTick &tick,
                                         const bool parent_signed,
                                         const bool unlock_attempt)
  {
   A6BrainB5LatchReport rep;
   rep.ok = true;
   rep.ENABLE = false;
   rep.allow_send = false;
   rep.order_send = false;
   rep.dry_run = true;
   rep.latched = true;
   rep.unlock_attempt_rejected = unlock_attempt;
   rep.live_trading_opened = false;
   rep.parent_signed = parent_signed;
   rep.reason = A6_B5_LATCH_REASON;

   // Hard force red lines on tick
   tick.ENABLE = false;
   tick.allow_send = false;
   tick.dry_run = true;
   tick.success_claim_capital_scale = false;

   rep.detail = StringFormat(
      "B5 latched ENABLE=false AllowSend=false OrderSend=false parent_signed=%s rejected=%s",
      (rep.parent_signed ? "true" : "false"),
      (rep.unlock_attempt_rejected ? "true" : "false")
   );
   return rep;
  }

#endif
//+------------------------------------------------------------------+
