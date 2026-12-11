//+------------------------------------------------------------------+
//| B3 PTISRC mirror gate — claimable ≈0.2782%/day                    |
//| Aligns docs/braintick-b3-ptisrc-gate-2026-12-11.md                 |
//| Python: lib/a6port/braintick_b3_ptisrc_gate.py                    |
//| Emit research PTISRC mirror only when still claimable.            |
//| Never overwrite W33 sealed product rate. Never sum rates.         |
//| ENABLE=false · AllowSend=false · never OrderSend                  |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_BRAIN_TICK_B3_PTISRC_GATE_MQH
#define A6_PORT_SKEL_BRAIN_TICK_B3_PTISRC_GATE_MQH

#include "TradingBrainTick.mqh"

#define A6_B3_PTISRC_CLAIMABLE_DAILY_RATE 0.0027822595329573497
#define A6_B3_W33_SEALED_DAILY_RATE       A6_BRAIN_W33_SEALED_DAILY_RATE

struct A6BrainB3GateReport
  {
   bool   mirror_emit;
   bool   suppressed;
   bool   product_sealed_untouched;
   bool   ENABLE;      // always false
   bool   allow_send;  // always false
   double claimable_rate;          // 0 if suppressed
   double product_sealed_rate;
   double ptisrc_expected_daily_pnl; // 0 if suppressed
   double w33_expected_daily_pnl;
   string reason;
   string detail;
  };

bool A6BrainB3DecideEmit(const bool mirror_enabled, const bool still_claimable)
  {
   return (mirror_enabled && still_claimable);
  }

A6BrainB3GateReport A6BrainB3ApplyGate(const double equity,
                                       const bool mirror_enabled,
                                       const bool still_claimable)
  {
   A6BrainB3GateReport rep;
   rep.ENABLE = false;
   rep.allow_send = false;
   rep.product_sealed_rate = A6_B3_W33_SEALED_DAILY_RATE;
   rep.product_sealed_untouched = true;
   rep.w33_expected_daily_pnl = NormalizeDouble(
      equity * A6_B3_W33_SEALED_DAILY_RATE, 4);
   rep.mirror_emit = A6BrainB3DecideEmit(mirror_enabled, still_claimable);
   rep.suppressed = !rep.mirror_emit;

   if(rep.mirror_emit)
     {
      rep.claimable_rate = A6_B3_PTISRC_CLAIMABLE_DAILY_RATE;
      rep.ptisrc_expected_daily_pnl = NormalizeDouble(
         equity * A6_B3_PTISRC_CLAIMABLE_DAILY_RATE, 4);
      rep.reason = "claimable_pass_below_0p61";
     }
   else
     {
      rep.claimable_rate = 0.0;
      rep.ptisrc_expected_daily_pnl = 0.0;
      if(!mirror_enabled)
         rep.reason = "mirror_disabled";
      else
         rep.reason = "ptisrc_no_longer_claimable";
     }

   rep.detail = StringFormat(
      "B3 emit=%s reason=%s w33_pnl=%.4f ptisrc_pnl=%.4f sealed=%.6f",
      (rep.mirror_emit ? "true" : "false"),
      rep.reason,
      rep.w33_expected_daily_pnl,
      rep.ptisrc_expected_daily_pnl,
      rep.product_sealed_rate
   );
   return rep;
  }

#endif
//+------------------------------------------------------------------+
