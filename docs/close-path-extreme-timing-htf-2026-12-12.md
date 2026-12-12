# close-path-extreme-timing-htf — Track 1

整理時間：2026-12-12 11:54（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-path-extreme-timing-htf-3a4a` · PR #1072  
Tip SHA：`3ca15f67`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Git base 係 #1057 tick-volume-gini branch `cursor/tick-volume-gini-htf-3a4a` @ `802de902b73750ea56b3a9236bec0aa5693a07fa`
- merge-base of tip with that gini head equals `802de902`
- #1071 close-mid-occupancy remains open and unsealed. #1071 head `a857421b` is not an ancestor of this tip. Tip tree has no close-mid-occupancy files.
- #1069, #1067, and #1033 stay unsealed.
- Cloud screen on the open tip is not the seal. This note is the local reseal.

## 機制
- Live series：sign(window close displacement) × fraction of the look window elapsed before the close reaches its extreme in that direction
- Close-path timing only. Not a close, open, high, or low location inside a bar or against the prior bar.
- Modes：CpetFail／CpetClear／CpetBoth. LOOK_H1=24. CPET_FLOOR=0.75.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | 六格 e_is 全部 ≤0；冇一格同時 n_is≥50 同 e_is>0 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_CPETHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0137%/日**（XAUUSD H1 CpetFail，n_is=108，e_is=−0.0819，e_oos=+0.0397）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
本地預篩 0／6。唔假槓桿；唔放寬閘。其餘 18 格未掃。  
下一：`close-path-giveback-htf`。

## Evidence
`research/evidence/thick_edge_close_path_extreme_timing_htf_2026_12_12/`  
run log：`research/evidence/_cpet_seal_run.log`
