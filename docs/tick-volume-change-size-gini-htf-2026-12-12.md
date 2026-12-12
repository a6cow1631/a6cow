# tick-volume-change-size-gini-htf — Track 1 TVCSG

整理時間：2026-12-12 13:02（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-size-gini-htf-3a4a`  
Open tip：`038fda381469719580e171802f5f1c632f5a7e51`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1108 TVCSM：PRESCREEN_FAIL 0／6；sealed `59aa943e82fa55b505c5c3de569f862b50a95bf2`
- Merge-base equals that #1108 seal. Git base equals that seal.
- GitHub stack position 2 sits above #1108. Stack object base is the older #1105 seal. Accept because merge-base equals the #1108 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1108 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Gini concentration of look-window absolute tick-volume changes
- Floor 0.47.
- `compute_tvcsg_z_level` and the strategy call that series.
- Not volume-level Gini. Not max-share of the largest change. Not lag-1 size memory. Not a rank of the latest volume-change size.
- Versus sealed #1105 size dispersion on the same look-window absolute tick-volume changes：Gini is a related inequality measure, not a monotonic rescale of the coefficient of variation. Unsigned Spearman on H1 windows is ≈0.966 on EURUSD and ≈0.968 on XAUUSD. Sampled pairwise rank inversions are ≈7.6% on both symbols. Near-equal CV windows can differ in Gini by up to ≈0.109 on EURUSD. The signed live series keeps those order reversals because both series use the same close-displacement sign.
- Modes：TvcsgFail／TvcsgClear／TvcsgBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCSGHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0494%/日**（XAUUSD H1 TvcsgClear，n_is=37，e_is=−0.2895，e_oos=+0.7035；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Best nonpass ≈0.0494%/day. Not a seal.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_tick_volume_change_size_gini_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsg_seal_run.log`
