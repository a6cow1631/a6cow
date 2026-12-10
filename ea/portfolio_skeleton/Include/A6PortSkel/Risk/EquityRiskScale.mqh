//+------------------------------------------------------------------+
//| Layer 2b — Equity growth Risk Scale (risk_fraction × equity)     |
//| NOT broker leverage. Scale multiplies per-trade risk % only.     |
//| MDD ≥6% degrade → floor; ≥8% HARD_STOP (scale→min, block new).   |
//| Drift ALERT freezes scale changes. ENABLE/AllowSend stay false.  |
//| 11–14 / g_11_14 knobs untouched. Expectation ≠ guarantee.        |
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_EQUITY_RISK_SCALE_MQH
#define A6_PORT_SKEL_EQUITY_RISK_SCALE_MQH

#include "../Types.mqh"
#include "../EventsMirror.mqh"

#define A6_RISK_MDD_DEGRADE_START  0.06
#define A6_RISK_DEFAULT_BASE       0.01
#define A6_RISK_DEFAULT_MIN_SCALE  0.50
#define A6_RISK_DEFAULT_MAX_SCALE  3.00
#define A6_RISK_DEFAULT_SEED       10000.0
#define A6_RISK_DEFAULT_STEP_PCT   0.25    // every +25% equity vs seed → +δ
#define A6_RISK_DEFAULT_DELTA      0.25

class CA6EquityRiskScale
  {
private:
   double m_seed;
   double m_base_risk;
   double m_min_scale;
   double m_max_scale;
   double m_step_pct;
   double m_delta;
   double m_scale;
   double m_growth_target;       // last equity-growth target (freeze holds this)
   double m_last_emitted_scale;
   bool   m_freeze;
   bool   m_hard_latched;
   ENUM_A6_RISK_SCALE_EVENT m_last_event;
   string m_last_detail;
   CA6EventsMirror *m_events;
   int    m_up_n;
   int    m_down_n;
   int    m_freeze_n;
   int    m_hard_n;

   double Clamp(const double v, const double lo, const double hi) const
     {
      if(v < lo) return lo;
      if(v > hi) return hi;
      return v;
     }

   double EquityTargetScale(const double equity) const
     {
      if(m_seed <= 0.0 || equity <= 0.0 || m_step_pct <= 0.0)
         return 1.0;
      double growth = (equity / m_seed) - 1.0;
      if(growth < 0.0)
         growth = 0.0;
      int steps = (int)MathFloor(growth / m_step_pct + 1.0e-12);
      double target = 1.0 + (double)steps * m_delta;
      return Clamp(target, m_min_scale, m_max_scale);
     }

   double MddOverlayScale(const double target, const double mdd_pct) const
     {
      if(mdd_pct >= A6_PORT_SKEL_MDD_HARD)
         return m_min_scale;
      if(mdd_pct < A6_RISK_MDD_DEGRADE_START)
         return target;
      // Linear degrade from target → min between 6% and 8%
      double span = A6_PORT_SKEL_MDD_HARD - A6_RISK_MDD_DEGRADE_START;
      if(span <= 0.0)
         return m_min_scale;
      double t = (mdd_pct - A6_RISK_MDD_DEGRADE_START) / span;
      if(t < 0.0) t = 0.0;
      if(t > 1.0) t = 1.0;
      return target + (m_min_scale - target) * t;
     }

   void EmitIfChanged(const A6RiskScaleSnapshot &snap)
     {
      bool changed = false;
      if(snap.event != A6_RISK_SCALE_NONE && snap.event != m_last_event)
         changed = true;
      if(MathAbs(snap.scale_factor - m_last_emitted_scale) > 1.0e-9)
         changed = true;
      if(!changed)
         return;

      m_last_event = snap.event;
      m_last_emitted_scale = snap.scale_factor;

      string tag = "RISK_SCALE_NONE";
      if(snap.event == A6_RISK_SCALE_UP)        tag = "RISK_SCALE_UP";
      else if(snap.event == A6_RISK_SCALE_DOWN) tag = "RISK_SCALE_DOWN";
      else if(snap.event == A6_RISK_SCALE_FREEZE) tag = "RISK_SCALE_FREEZE";
      else if(snap.event == A6_RISK_SCALE_HARD_STOP) tag = "RISK_SCALE_HARD_STOP";

      if(m_events == NULL)
         return;

      string payload = StringFormat(
         "{\"equity\":%.4f,\"peak\":%.4f,\"seed\":%.4f,\"mdd_pct\":%.6f,"
         "\"base_risk\":%.6f,\"target_scale\":%.6f,\"scale\":%.6f,"
         "\"effective_risk\":%.6f,\"risk_budget\":%.4f,"
         "\"min_scale\":%.4f,\"max_scale\":%.4f,"
         "\"step_pct\":%.4f,\"delta\":%.4f,"
         "\"freeze\":%s,\"hard_stop\":%s,\"block_new\":%s,"
         "\"detail\":\"%s\","
         "\"model\":\"risk_fraction_x_equity_NOT_broker_leverage\","
         "\"expectation_not_guarantee\":true,"
         "\"ENABLE\":false,\"AllowSend\":false,"
         "\"mdd_8pct_binding\":0.08,\"bars_11_14_immutable\":true,"
         "\"g_11_14_knobs_relaxed\":false}",
         snap.equity, snap.peak_equity, snap.seed_equity, snap.mdd_pct,
         snap.base_risk, snap.target_scale, snap.scale_factor,
         snap.effective_risk, snap.risk_budget_money,
         snap.min_scale, snap.max_scale,
         m_step_pct, m_delta,
         (snap.freeze ? "true" : "false"),
         (snap.hard_stop ? "true" : "false"),
         (snap.block_new_entries ? "true" : "false"),
         snap.detail
      );
      m_events.Append(tag, tag, "HOLD", payload);
     }

public:
   CA6EquityRiskScale()
     : m_seed(A6_RISK_DEFAULT_SEED),
       m_base_risk(A6_RISK_DEFAULT_BASE),
       m_min_scale(A6_RISK_DEFAULT_MIN_SCALE),
       m_max_scale(A6_RISK_DEFAULT_MAX_SCALE),
       m_step_pct(A6_RISK_DEFAULT_STEP_PCT),
       m_delta(A6_RISK_DEFAULT_DELTA),
       m_scale(1.0),
       m_growth_target(1.0),
       m_last_emitted_scale(1.0),
       m_freeze(false),
       m_hard_latched(false),
       m_last_event(A6_RISK_SCALE_NONE),
       m_last_detail("init"),
       m_events(NULL),
       m_up_n(0),
       m_down_n(0),
       m_freeze_n(0),
       m_hard_n(0)
     {
     }

   void BindEvents(CA6EventsMirror &ev) { m_events = GetPointer(ev); }

   void Configure(const double seed_equity,
                  const double base_risk,
                  const double min_scale,
                  const double max_scale,
                  const double step_pct,
                  const double delta_scale)
     {
      m_seed = (seed_equity > 0.0 ? seed_equity : A6_RISK_DEFAULT_SEED);
      m_base_risk = (base_risk > 0.0 ? base_risk : A6_RISK_DEFAULT_BASE);
      m_min_scale = (min_scale > 0.0 ? min_scale : A6_RISK_DEFAULT_MIN_SCALE);
      m_max_scale = (max_scale >= m_min_scale ? max_scale : m_min_scale);
      m_step_pct = (step_pct > 0.0 ? step_pct : A6_RISK_DEFAULT_STEP_PCT);
      m_delta = (delta_scale > 0.0 ? delta_scale : A6_RISK_DEFAULT_DELTA);
      m_scale = Clamp(1.0, m_min_scale, m_max_scale);
      m_growth_target = m_scale;
      m_last_emitted_scale = m_scale;
      m_freeze = false;
      m_hard_latched = false;
      m_last_event = A6_RISK_SCALE_NONE;
      m_last_detail = "configured";
     }

   void Reset(const double seed_equity)
     {
      if(seed_equity > 0.0)
         m_seed = seed_equity;
      m_scale = Clamp(1.0, m_min_scale, m_max_scale);
      m_growth_target = m_scale;
      m_last_emitted_scale = m_scale;
      m_freeze = false;
      m_hard_latched = false;
      m_last_event = A6_RISK_SCALE_NONE;
      m_last_detail = "reset";
      m_up_n = m_down_n = m_freeze_n = m_hard_n = 0;
     }

   A6RiskScaleSnapshot Evaluate(const double equity,
                                const double peak_equity,
                                const double mdd_pct,
                                const bool drift_alert)
     {
      A6RiskScaleSnapshot snap;
      snap.equity = equity;
      snap.peak_equity = peak_equity;
      snap.seed_equity = m_seed;
      snap.mdd_pct = (mdd_pct < 0.0 ? 0.0 : mdd_pct);
      snap.base_risk = m_base_risk;
      snap.min_scale = m_min_scale;
      snap.max_scale = m_max_scale;
      snap.freeze = false;
      snap.hard_stop = false;
      snap.block_new_entries = false;
      snap.event = A6_RISK_SCALE_NONE;
      snap.detail = "OK";

      double raw_growth = EquityTargetScale(equity);
      bool froze_growth = false;

      // Drift ALERT freezes equity-growth up/down only.
      // MDD 6% degrade + 8% hard stop still apply (risk red lines).
      if(drift_alert && !m_hard_latched && snap.mdd_pct < A6_PORT_SKEL_MDD_HARD)
        {
         if(MathAbs(raw_growth - m_growth_target) > 1.0e-12)
            froze_growth = true;
         m_freeze = true;
         snap.freeze = true;
        }
      else
        {
         m_freeze = false;
         m_growth_target = raw_growth;
        }

      snap.target_scale = m_growth_target;
      double desired = MddOverlayScale(m_growth_target, snap.mdd_pct);
      desired = Clamp(desired, m_min_scale, m_max_scale);

      if(m_hard_latched || snap.mdd_pct >= A6_PORT_SKEL_MDD_HARD)
        {
         m_hard_latched = true;
         desired = m_min_scale;
         snap.hard_stop = true;
         snap.block_new_entries = true;
         snap.event = A6_RISK_SCALE_HARD_STOP;
         snap.detail = "HARD_STOP_MDD_8PCT_SCALE_FLOOR";
        }
      else if(froze_growth)
        {
         snap.event = A6_RISK_SCALE_FREEZE;
         snap.detail = "FREEZE_DRIFT_ALERT";
        }
      else if(desired > m_scale + 1.0e-12)
        {
         snap.event = A6_RISK_SCALE_UP;
         snap.detail = "SCALE_UP_EQUITY_GROWTH";
        }
      else if(desired < m_scale - 1.0e-12)
        {
         snap.event = A6_RISK_SCALE_DOWN;
         if(snap.mdd_pct >= A6_RISK_MDD_DEGRADE_START)
            snap.detail = "SCALE_DOWN_MDD_DEGRADE";
         else
            snap.detail = "SCALE_DOWN";
        }
      else
        {
         snap.event = A6_RISK_SCALE_NONE;
         if(snap.mdd_pct >= A6_RISK_MDD_DEGRADE_START)
            snap.detail = "HOLD_MDD_DEGRADE_BAND";
         else if(snap.freeze)
            snap.detail = "HOLD_FROZEN";
         else
            snap.detail = "HOLD";
        }

      ENUM_A6_RISK_SCALE_EVENT prev_ev = m_last_event;
      m_scale = desired;
      snap.scale_factor = m_scale;
      snap.effective_risk = m_base_risk * m_scale;
      snap.risk_budget_money = snap.effective_risk * equity;
      if(!A6_PORT_SKEL_ENABLE)
         snap.block_new_entries = true;
      m_last_detail = snap.detail;

      bool will_emit = (snap.event != A6_RISK_SCALE_NONE && snap.event != prev_ev) ||
                       (MathAbs(snap.scale_factor - m_last_emitted_scale) > 1.0e-9);
      if(will_emit)
        {
         if(snap.event == A6_RISK_SCALE_UP) m_up_n++;
         else if(snap.event == A6_RISK_SCALE_DOWN) m_down_n++;
         else if(snap.event == A6_RISK_SCALE_FREEZE) m_freeze_n++;
         else if(snap.event == A6_RISK_SCALE_HARD_STOP) m_hard_n++;
        }

      EmitIfChanged(snap);
      return snap;
     }

   double Scale() const { return m_scale; }
   double BaseRisk() const { return m_base_risk; }
   double EffectiveRisk() const { return m_base_risk * m_scale; }
   string LastDetail() const { return m_last_detail; }
   int UpCount() const { return m_up_n; }
   int DownCount() const { return m_down_n; }
   int FreezeCount() const { return m_freeze_n; }
   int HardCount() const { return m_hard_n; }
   bool HardLatched() const { return m_hard_latched; }
  };

#endif
//+------------------------------------------------------------------+
