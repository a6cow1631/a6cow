//+------------------------------------------------------------------+
//| A6PortSkel/Types.mqh — shared types for Portfolio EA skeleton    |
//| ENABLE=false · AllowSend=false · MDD 8% binding · 11–14 immutable|
//+------------------------------------------------------------------+
#ifndef A6_PORT_SKEL_TYPES_MQH
#define A6_PORT_SKEL_TYPES_MQH

#define A6_PORT_SKEL_VERSION       "0.7.1"
#define A6_PORT_SKEL_N_LINES       5
#define A6_PORT_SKEL_MDD_HARD      0.08
#define A6_PORT_SKEL_ATR_LEN_PIN   14
#define A6_PORT_SKEL_ENABLE        false
#define A6_PORT_SKEL_ALLOW_SEND    false
#define A6_PORT_SKEL_BARS_11_14    true
#define A6_PORT_SKEL_ADAPT_ENABLE  false   // market-adapt layer OFF (skeleton only)
#define A6_PORT_SKEL_RISK_SCALE_ON false   // equity-scale computes; never ENABLE trading

enum ENUM_A6_SIGNAL_SIDE
  {
   A6_SIG_NONE  = 0,
   A6_SIG_LONG  = 1,
   A6_SIG_SHORT = -1
  };

enum ENUM_A6_ARBITER_STATE
  {
   A6_ARB_OK         = 0,
   A6_ARB_WARN       = 1,
   A6_ARB_HARD_STOP  = 2,
   A6_ARB_DISABLED   = 3
  };

enum ENUM_A6_EXEC_RESULT
  {
   A6_EXEC_REJECTED_ALLOW_SEND_FALSE = 0,
   A6_EXEC_REJECTED_ENABLE_FALSE     = 1,
   A6_EXEC_REJECTED_HARD_STOP        = 2,
   A6_EXEC_REJECTED_SKELETON         = 3,
   A6_EXEC_WOULD_CLOSE_ONLY          = 4,
   A6_EXEC_SENT                      = 5,  // never reached while AllowSend=false
   A6_EXEC_REJECTED_VALIDATION       = 6,
   A6_EXEC_REJECTED_RISK             = 7,
   A6_EXEC_PAPER_FILL                = 8   // dry-run paper ledger; never broker
  };

struct A6LineKnobs
  {
   string symbol_key;
   string broker_symbol;
   string cell_id;
   string hypothesis_id;
   double k_beyond_atr;
   int    time_stop_bars;
   double stop_scale;
   double rr_take_over_stop;
   double atr_floor_frac;   // -1 = NA
   int    atr_len;          // pinned 14 (11–14 invariant)
   double weight;           // equal 0.2
   bool   line_active;
  };

struct A6SignalIntent
  {
   string             symbol_key;
   string             cell_id;
   string             leg_name;
   ENUM_A6_SIGNAL_SIDE side;
   double             weight;
   double             atr;
   double             range_hi;
   double             range_lo;
   double             close_px;
   string             reason;
   datetime           ts;
   bool               valid;
  };

struct A6OrderIntent
  {
   string              symbol_key;
   ENUM_A6_SIGNAL_SIDE side;
   double              volume;          // paper lots stub only; never OrderSend
   string              comment;
   bool                is_close;        // close-path still gated; skeleton never sends
   string              reason;
   double              risk_frac_eff;   // base_risk × scale (portfolio)
   double              risk_money;      // risk_frac_eff × equity × line_weight
   double              scale_factor;    // EquityRiskScale output
  };

enum ENUM_A6_RISK_SCALE_EVENT
  {
   A6_RISK_SCALE_NONE      = 0,
   A6_RISK_SCALE_UP        = 1,
   A6_RISK_SCALE_DOWN      = 2,
   A6_RISK_SCALE_FREEZE    = 3,
   A6_RISK_SCALE_HARD_STOP = 4
  };

struct A6RiskScaleSnapshot
  {
   double equity;
   double peak_equity;
   double seed_equity;
   double mdd_pct;
   double base_risk;
   double scale_factor;
   double target_scale;       // equity-growth target before MDD overlay
   double effective_risk;     // base_risk × scale_factor
   double risk_budget_money;  // effective_risk × equity
   double min_scale;
   double max_scale;
   bool   freeze;
   bool   hard_stop;
   bool   block_new_entries;
   ENUM_A6_RISK_SCALE_EVENT event;
   string detail;
  };

struct A6ArbiterSnapshot
  {
   ENUM_A6_ARBITER_STATE state;
   double equity;
   double peak_equity;
   double mdd_pct;
   double hard_stop_line;
   bool   block_new_from_mdd;   // true iff MDD≥8% latched (independent of ENABLE)
   bool   block_new_entries;    // MDD hard-stop OR ENABLE=false
   bool   allow_flatten_logic;  // interface only; still AllowSend=false
   string detail;
   string equity_source;        // ACCOUNT_LIVE | PAPER_INDUCE
  };

// --- Market-adapt skeleton types (paper propose; never ENABLE) ---

enum ENUM_A6_ADAPT_VERDICT
  {
   A6_ADAPT_PROPOSE = 0,       // sensed drift → propose ±1-step neighbor
   A6_ADAPT_APPLY_PAPER = 1,   // paper-only param overlay (no orders)
   A6_ADAPT_REJECT = 2         // risk veto / out-of-neighborhood
  };

struct A6MarketSenseSnap
  {
   double vol_ratio;       // ATR_now / ATR_baseline
   string session_tag;     // ASIA / LOND / NY / OFF
   double er_proxy;        // efficiency-ratio proxy |net|/path on recent bars
   double corr_drift;      // |mean pairwise ret-corr − baseline|
   bool   drift_flag;      // true when any metric crosses soft threshold
   string detail;
   datetime ts;
  };

struct A6AdaptProposal
  {
   int    line_idx;
   string symbol_key;
   string cell_id;
   string knob_name;       // k | ts | ss | rr | af  (never atr_len / mdd)
   double from_val;
   double to_val;
   int    step;            // -1 or +1 only
   string reason;
   bool   valid;
  };

struct A6PaperKnobs
  {
   string symbol_key;
   double k_beyond_atr;
   int    time_stop_bars;
   double stop_scale;
   double rr_take_over_stop;
   double atr_floor_frac;
   int    atr_len;         // MUST remain 14
   bool   applied_paper;
  };

// --- Long-calibration skeleton (propose stats / nb win-rate / apply gate) ---

enum ENUM_A6_ADAPT_APPLY_GATE
  {
   A6_ADAPT_APPLY_DENY  = 0,   // default while ADAPT_ENABLE=false
   A6_ADAPT_APPLY_HOLD  = 1,   // sample building; still no apply
   A6_ADAPT_APPLY_READY = 2    // unreachable without ADAPT_ENABLE + human phrase
  };

struct A6ProposeLogEntry
  {
   datetime ts;
   string   tag;            // ADAPT_PROPOSE | ADAPT_REJECT
   int      line_idx;
   string   symbol_key;
   string   knob_name;
   double   from_val;
   double   to_val;
   int      step;
   string   session_tag;
   double   er_proxy;
   double   vol_ratio;
   string   detail;
   bool     is_propose;
   bool     is_reject;
  };

struct A6ProposeAggSnap
  {
   int    propose_n;
   int    reject_n;
   int    ring_filled;
   int    total_seen;
   double reject_ratio;
   int    by_knob_k_p;
   int    by_knob_ts_p;
   int    by_knob_ss_p;
   int    by_knob_rr_p;
   int    by_knob_af_p;
   int    by_knob_k_r;
   int    by_knob_ts_r;
   int    by_knob_ss_r;
   int    by_knob_rr_r;
   int    by_knob_af_r;
   string detail;
  };

struct A6NbWinRateSnap
  {
   int    line_idx;
   string knob_name;
   int    step;
   int    wins;
   int    losses;
   int    samples;
   double win_rate;
   bool   enough;
   string detail;
  };

struct A6AdaptApplyGateSnap
  {
   bool   allowed;                 // always false while ADAPT_ENABLE=false
   ENUM_A6_ADAPT_APPLY_GATE verdict;
   string fail_gate;               // G0…G9
   string detail;
   int    propose_n;
   double reject_ratio;
   double nb_win_rate;
   int    nb_samples;
   bool   mdd_ok;
   bool   bars_ok;
   bool   adapt_enable;
   bool   enable;
   bool   allow_send;
   bool   human_phrase;
  };

// --- Execution dry-run outcome (paper ledger; never OrderSend) ---

struct A6DryRunOutcome
  {
   ENUM_A6_EXEC_RESULT result;
   string              stage;   // SIGNAL|RISK|SCALE|INTENT|VALIDATE|PAPER_FILL|REJECT
   string              why;
   A6OrderIntent       intent;
   A6RiskScaleSnapshot scale;
  };

// --- BrainTick sentence-progress mirror (DryRun; ENABLE stays false) ---
// Mirrors lib/a6port/trading_brain.py serving / sentence1_progress / sentence2_ready.

#define A6_BRAIN_S3_LARGE_BAND_FLOOR   350000.0
#define A6_BRAIN_S4_STABLE_500_EQUITY  591017.0
#define A6_BRAIN_S5_STABLE_1000_EQUITY 1182033.0
#define A6_BRAIN_W33_SEED              10000.0
#define A6_BRAIN_W33_SEALED_DAILY_RATE 0.000846
#define A6_BRAIN_VERSION               "v1.1_sentence_progress_2026_12_10"

struct A6BrainTick
  {
   string stage_id;
   string serving;              // compounding | stable_output | neither
   double equity;
   double expected_daily_pnl;
   double sentence1_progress;   // 0..1 toward S3 large-band floor
   bool   sentence2_ready;      // design flag only — not a success claim
   bool   core_ok;
   bool   hard_stop;
   bool   dry_run;
   bool   allow_send;
   bool   ENABLE;
   bool   success_claim_capital_scale;
   bool   capability_claim_100x_3y;  // always false until sealed measure
   string detail;
  };

#endif
//+------------------------------------------------------------------+
