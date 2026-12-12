# close-step-range-rank-spread-htf — Track 1 CSRRS

整理時間：2026-12-12 12:27（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-step-range-rank-spread-htf-3a4a` · PR #1091  
Tip SHA：`9d875e3c2b35cb3ae470dfa250771f1f7888b1c1`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud 0/24 is not the seal. This note records the local reseal.

## 上游
- #1089 CSSR：ZERO_FAMILY_EXHAUSTED 0／24；sealed `f7e6bc14df6d99f22c84fb13f203d6d8b8492153`
- Git base and merge-base equal that seal.
- GitHub stack object base is the older #1085 seal `3803fff7635f9c2ee5da831b67e93cc4c8132b20`. The required git check is the #1089 seal.
- #1088, #1090, #1082, #1074, #1071, #1069, #1067, and #1033 are not ancestors.

## 機制
- Live series：sign(window close displacement) × absolute gap between the latest absolute close-step rank and the latest bar-range rank inside the look window
- Step rank is the share of look-window absolute close steps that are less than or equal to the latest step. Range rank is the share of look-window bar ranges that are less than or equal to the latest range. Spread is the absolute gap between those two ranks.
- Floor CSRRS_FLOOR = 0.18
- Modes：CsrrsFail／CsrrsClear／CsrrsBoth
- Implemented in `compute_csrrs_z_level`. Strategy calls that function.
- Not close-step size rank #1089 alone, not close-step size dispersion, not close-range sign agreement #1046, not close-range beta, not return autocorrelation, and not a single-bar close location inside the bar.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **4／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_CSRRSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0270%/日**（XAUUSD H4 CsrrsFail，n_is=103，e_is=+0.0316，e_oos=+0.0961；IS ratio 0.329 未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were EURUSD H1 CsrrsFail, CsrrsClear, and CsrrsBoth, and XAUUSD H1 CsrrsBoth. Those cells later failed the admission book. No cell passed.

## Evidence
`research/evidence/thick_edge_close_step_range_rank_spread_htf_2026_12_12/`  
local run log：`research/evidence/_csrrs_seal_run.log`  
cloud screen log retained：`research/evidence/_csrrs_prescreen_run.log`
