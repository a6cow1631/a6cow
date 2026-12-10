# TradingBrain capital path — stage ladder

North star: 細本→大本 + 大本穩出金（期望≠保證；未達標 claim）
generated_at_hk: 2026-12-10 14:15:10 HKT
recommendation: YES_MINIMAL_ORCHESTRATOR
status: CAPITAL_SCALE_DESIGN_COMPLETE
ENABLE: false | success_claim_capital_scale: false | EDGE_LIFT_PAUSE: true

| stage | serving | equity | expected_daily | gap→500 | s1 | s2_ready | scale |
|---|---|---:|---:|---:|---:|:---:|---:|
| S0 | compounding | 10,000 | 8.46 | 491.54 | 0.000 | False | 1.00 |
| S1 | compounding | 50,000 | 42.30 | 457.70 | 0.118 | False | 3.00 |
| S2 | compounding | 100,000 | 84.60 | 415.40 | 0.265 | False | 3.00 |
| S3 | compounding | 350,000 | 296.10 | 203.90 | 1.000 | False | 3.00 |
| S4 | stable_output | 591,017 | 500.00 | -0.00 | 1.000 | True | 3.00 |
| S5 | stable_output | 1,182,033 | 1000.00 | -500.00 | 1.000 | True | 3.00 |

No fake leverage. Sealed W33 day-rate only. Expectation ≠ guarantee.
