# close-step-size-dispersion-htf — Track 1 CSSD

整理時間：2026-12-12 12:12（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-step-size-dispersion-htf-3a4a` · PR #1085  
Tip SHA：`38dda40fffed3edb4cfdcf9f75f5d78825ba21f0`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not the seal. This note records the local reseal.

## 上游
- #1084 CVSA：PRESCREEN_FAIL 0／6；sealed `bb1ef06c07ec9fe837bf38012e27cabfea47e919`
- Git base and merge-base equal that seal.
- #1082, #1074, #1071, #1069, #1067, and #1033 are not ancestors. #1082 stays unsealed.

## 機制
- Live series：sign(window close displacement) × coefficient of variation of absolute close-to-close steps inside the look window
- Floor CSSD_FLOOR = 0.90
- Modes：CssdFail／CssdClear／CssdBoth
- Implemented loop collects absolute close steps, then uses sample standard deviation divided by the mean. It does not compare neighboring step sizes, use tick volume, or read bar high/low/open.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_CSSDHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0114%/日**（XAUUSD H1 CssdClear，n_is=35，e_is=−0.1546，e_oos=+0.1493；e_is≤0 so not a prescreen hit）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is≤0.

## Evidence
`research/evidence/thick_edge_close_step_size_dispersion_htf_2026_12_12/`  
local run log：`research/evidence/_cssd_seal_run.log`  
cloud screen log retained：`research/evidence/_cssd_prescreen_run.log`
