//+------------------------------------------------------------------+
//| B4 orthogonal hooks — survivability reweight + HHSO horizon       |
//| Aligns docs/braintick-b4-orthogonal-hooks-2026-12-11.md           |
//| Python: lib/a6port/braintick_b4_orthogonal_hooks.py               |
//| Sleeve weights / time_stop only. NEVER write or sum day-rates.    |
//| ENABLE=false · AllowSend=false · never OrderSend                  |
//| ≠ HCW entry reopen · ≠ ERS risk_budget · no fake 24-cell          |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_BRAIN_TICK_B4_ORTHOGONAL_HOOKS_MQH
#define A6_PORT_SKEL_BRAIN_TICK_B4_ORTHOGONAL_HOOKS_MQH

#include "TradingBrainTick.mqh"

#define A6_B4_SURV_DEGRADE_START 0.30
#define A6_B4_SURV_HARD          0.40
#define A6_B4_SURV_MIN_SCALE     0.50
#define A6_B4_HHSO_BASE_TS_H1    48

struct A6BrainB4HooksReport
  {
   bool   ok;
   bool   day_rate_touched;   // always false
   bool   day_rate_summed;    // always false
   bool   ENABLE;             // always false
   bool   allow_send;         // always false
   bool   block_new_entries;
   double mdd;
   double surv_scale;
   int    hhso_time_stop_bars;
   string surv_event;
   string hhso_mode;
   string detail;
  };

double A6BrainB4Mdd(const double equity, const double peak_equity)
  {
   double peak = MathMax(peak_equity, MathMax(equity, 1e-12));
   return MathMax(0.0, 1.0 - equity / peak);
  }

void A6BrainB4SurvScale(const double mdd,
                        double &scale,
                        string &event,
                        bool &block_new)
  {
   if(mdd >= A6_B4_SURV_HARD)
     {
      scale = 0.0;
      event = "SURV_HARD_STOP";
      block_new = true;
      return;
     }
   if(mdd < A6_B4_SURV_DEGRADE_START)
     {
      scale = 1.0;
      event = "SURV_NOMINAL";
      block_new = false;
      return;
     }
   double span = A6_B4_SURV_HARD - A6_B4_SURV_DEGRADE_START;
   double t = (span > 0.0 ? (mdd - A6_B4_SURV_DEGRADE_START) / span : 1.0);
   scale = 1.0 + t * (A6_B4_SURV_MIN_SCALE - 1.0);
   event = "SURV_SCALE_DOWN";
   block_new = false;
  }

int A6BrainB4HhsoBars(const string mode)
  {
   if(mode == "HhsoTight")
      return MathMax(1, (int)MathRound(A6_B4_HHSO_BASE_TS_H1 * 0.50));
   if(mode == "HhsoWide")
      return MathMax(1, (int)MathRound(A6_B4_HHSO_BASE_TS_H1 * 1.50));
   return A6_B4_HHSO_BASE_TS_H1;
  }

A6BrainB4HooksReport A6BrainB4ApplyHooks(const double equity,
                                         const double peak_equity,
                                         const string hhso_mode)
  {
   A6BrainB4HooksReport rep;
   rep.ok = true;
   rep.day_rate_touched = false;
   rep.day_rate_summed = false;
   rep.ENABLE = false;
   rep.allow_send = false;
   rep.mdd = A6BrainB4Mdd(equity, peak_equity);
   A6BrainB4SurvScale(rep.mdd, rep.surv_scale, rep.surv_event, rep.block_new_entries);
   rep.hhso_mode = hhso_mode;
   rep.hhso_time_stop_bars = A6BrainB4HhsoBars(hhso_mode);
   rep.detail = StringFormat(
      "B4 surv=%s scale=%.4f mdd=%.4f hhso=%s ts=%d day_rate=untouched",
      rep.surv_event,
      rep.surv_scale,
      rep.mdd,
      rep.hhso_mode,
      rep.hhso_time_stop_bars
   );
   return rep;
  }

#endif
//+------------------------------------------------------------------+
