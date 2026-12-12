# close-step-size-rank-htf — Track 1 CSSR

整理時間：2026-12-12 12:21（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-step-size-rank-htf-3a4a` · PR #1089  
Tip SHA：`20825fd718dd00e3a28c602249f42a1607f6adf2`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud 0/24 is not the seal. This note records the local reseal.

## 上游
- #1085 CSSD：PRESCREEN_FAIL 0／6；sealed `3803fff7635f9c2ee5da831b67e93cc4c8132b20`
- Git base and merge-base equal that seal.
- GitHub stack was not attached. That is allowed because the merge-base is the #1085 seal.
- #1088 is not an ancestor and stays unsealed. #1082, #1074, #1071, #1069, #1067, and #1033 are not ancestors.

## 機制
- Live series：sign(window close displacement) × percentile rank of the latest absolute close-to-close step among the look-window absolute close steps
- Rank is the share of look-window absolute close steps that are less than or equal to the latest step
- Floor CSSR_FLOOR = 0.52
- Modes：CssrFail／CssrClear／CssrBoth
- Implemented loop uses close steps only. It does not compute a coefficient of variation, a return autocorrelation, an absolute-return autocorrelation, or a single-bar OHLC geometry.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **4／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_CSSRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0318%/日**（XAUUSD H1 CssrClear，n_is=25，e_is=−0.2881，e_oos=+0.3625；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were EURUSD H1 CssrFail and CssrBoth, and XAUUSD H1 CssrFail and CssrBoth. Those cells later failed the admission book. No cell passed.

## Evidence
`research/evidence/thick_edge_close_step_size_rank_htf_2026_12_12/`  
local run log：`research/evidence/_cssr_seal_run.log`  
cloud screen log retained：`research/evidence/_cssr_prescreen_run.log`
