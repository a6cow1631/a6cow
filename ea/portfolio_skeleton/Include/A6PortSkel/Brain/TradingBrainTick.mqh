//+------------------------------------------------------------------+
//| BrainTick sentence-progress DryRun mirror                         |
//| Mirrors lib/a6port/trading_brain.py                               |
//| serving / sentence1_progress / sentence2_ready                    |
//| ENABLE=false · AllowSend=false · never OrderSend · no day-rate lift|
//| EDGE_LIFT_PAUSE: CORE_ONLY / SESSION_PAUSED shell only.           |
//| Expectation ≠ guarantee. success_claim_capital_scale stays false. |
//| capability_claim_100x_3y stays false (W33 ≪ 100× / 3y).           |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_TRADING_BRAIN_TICK_MQH
#define A6_PORT_SKEL_TRADING_BRAIN_TICK_MQH

#include "../Types.mqh"

string A6BrainClassifyStageId(const double equity)
  {
   if(equity + 1.0e-9 >= A6_BRAIN_S5_STABLE_1000_EQUITY) return "S5";
   if(equity + 1.0e-9 >= A6_BRAIN_S4_STABLE_500_EQUITY)  return "S4";
   if(equity + 1.0e-9 >= A6_BRAIN_S3_LARGE_BAND_FLOOR)   return "S3";
   if(equity + 1.0e-9 >= 100000.0)                       return "S2";
   if(equity + 1.0e-9 >= 50000.0)                        return "S1";
   return "S0";
  }

string A6BrainServingMode(const string stage_id, const bool hard_stop)
  {
   if(hard_stop)
      return "neither";
   if(stage_id == "S4" || stage_id == "S5")
      return "stable_output";
   return "compounding";
  }

double A6BrainSentence1Progress(const double equity)
  {
   double span = A6_BRAIN_S3_LARGE_BAND_FLOOR - A6_BRAIN_W33_SEED;
   if(span <= 0.0)
      return 0.0;
   double raw = (equity - A6_BRAIN_W33_SEED) / span;
   if(raw < 0.0) return 0.0;
   if(raw > 1.0) return 1.0;
   return NormalizeDouble(raw, 6);
  }

bool A6BrainSentence2Ready(const double equity,
                           const double expected_daily,
                           const bool core_ok,
                           const bool hard_stop)
  {
   // Design flag only — not a success claim / ENABLE gate.
   return (core_ok &&
           !hard_stop &&
           equity + 1.0e-9 >= A6_BRAIN_S4_STABLE_500_EQUITY &&
           expected_daily + 1.0e-9 >= 500.0);
  }

A6BrainTick A6BrainBuildTick(const double equity,
                             const bool hard_stop,
                             const bool core_ok)
  {
   A6BrainTick tick;
   tick.equity = equity;
   tick.hard_stop = hard_stop;
   tick.core_ok = core_ok;
   tick.stage_id = A6BrainClassifyStageId(equity);
   tick.serving = A6BrainServingMode(tick.stage_id, hard_stop);
   tick.expected_daily_pnl = NormalizeDouble(equity * A6_BRAIN_W33_SEALED_DAILY_RATE, 4);
   tick.sentence1_progress = A6BrainSentence1Progress(equity);
   tick.sentence2_ready = A6BrainSentence2Ready(
      equity, tick.expected_daily_pnl, core_ok, hard_stop);
   tick.dry_run = true;
   tick.allow_send = false;
   tick.ENABLE = false;
   tick.success_claim_capital_scale = false;
   tick.capability_claim_100x_3y = false;
   tick.detail = StringFormat(
      "%s/%s; s1=%.3f; s2_ready=%s; core_ok=%s; DryRun",
      tick.stage_id,
      tick.serving,
      tick.sentence1_progress,
      (tick.sentence2_ready ? "true" : "false"),
      (core_ok ? "true" : "false")
   );
   return tick;
  }

string A6BrainTickToJson(const A6BrainTick &tick)
  {
   // Compact mirror payload for paper EVENTS / DryRun logs only.
   return StringFormat(
      "{\"brain_version\":\"%s\",\"stage_id\":\"%s\",\"serving\":\"%s\","
      "\"equity\":%.4f,\"expected_daily_pnl\":%.4f,"
      "\"sentence1_progress\":%.6f,\"sentence2_ready\":%s,"
      "\"core_ok\":%s,\"hard_stop\":%s,"
      "\"dry_run\":true,\"allow_send\":false,\"ENABLE\":false,"
      "\"success_claim_capital_scale\":false,"
      "\"capability_claim_100x_3y\":false,"
      "\"sealed_daily_rate\":%.6f,\"fake_leverage_used\":false,"
      "\"expectation_not_guarantee\":true,\"detail\":\"%s\"}",
      A6_BRAIN_VERSION,
      tick.stage_id,
      tick.serving,
      tick.equity,
      tick.expected_daily_pnl,
      tick.sentence1_progress,
      (tick.sentence2_ready ? "true" : "false"),
      (tick.core_ok ? "true" : "false"),
      (tick.hard_stop ? "true" : "false"),
      A6_BRAIN_W33_SEALED_DAILY_RATE,
      tick.detail
   );
  }

#endif
//+------------------------------------------------------------------+
