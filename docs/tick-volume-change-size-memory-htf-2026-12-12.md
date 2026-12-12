# tick-volume-change-size-memory-htf — Track 1 TVCSM

整理時間：2026-12-12 12:59（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-size-memory-htf-3a4a`  
Open tip：`a6f2d3168a6b95f627ce6988390c9bc95e51f195`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1105 TVCSD：PRESCREEN_FAIL 0／6；sealed `8e9693736d58ff920e880f6005af37061a5deb34`
- Merge-base equals that #1105 seal.
- GitHub stack is not attached. Accept only because merge-base equals the #1105 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1106 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × lag-1 Pearson correlation of look-window absolute tick-volume changes
- Level is `(corr + 1) / 2`. Floor 0.55.
- `compute_tvcsm_z_level` and the strategy call that series.
- Not sign persist of volume change. Not volume-level autocorrelation. Not size skew. Not size dispersion. Not a rank of the latest volume-change size. Not expand-share.
- Modes：TvcsmFail／TvcsmClear／TvcsmBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCSMHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0081%/日**（XAUUSD H1 TvcsmClear，n_is=31，e_is=−0.2881，e_oos=+0.1071；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Best nonpass ≈0.0081%/day. Not a seal. Cloud evidence cache paths point at `C:\Users\USER\a6cow\...`.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_tick_volume_change_size_memory_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsm_seal_run.log`
