# tick-volume-change-rise-share-htf — Track 1 TVCRUS

整理時間：2026-12-12 14:04（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-rise-share-htf-3a4a`  
Open tip：`0814bb4c681ed713a1805291c459e38b31522bb2`  
Screen commit：`3c8fa2e8f6c1b73725444a05b1efd4fc4a6da6e3`  
Seal SHA：`4eb58b47d76ff47480645418999b079bf421ef49`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1124 TVCFR：PRESCREEN_FAIL 0／6；accepted head `33bc30cafcdd2dac0666a92414b11db3dfba6f28`
- Seal SHA `bf574954a6a4dc19aa08ce0b34d107d154437164`
- Merge-base equals that #1124 head. Git base equals that head.
- GitHub stack：attached above #1124, position 7 of 7. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- Change-flat-run was held before screen because the rolling level is nearly constant. Not reopened.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1124, #1123, #1122, and #1121 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × fraction of pairs where the tick-volume change series rises.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A rise is `Δtv[j] > Δtv[j−1]`.
- This uses the change series, not the volume level. A volume-level rise share is sealed #1119 up-share. A longest consecutive change-series rise run is sealed #1123.
- Level is the rolling mean of that change-rise-share. Floor 0.56. EURUSD local median ≈0.5568. XAUUSD local median ≈0.5644.
- `compute_tvcrus_z_level` builds `prev = tv[j−1]−tv[j−2]` and `cur = tv[j]−tv[j−1]` and counts a rise when `cur > prev`. The strategy calls that series.
- Hold if this is a monotonic rescale of a sealed series, pair inversion versus #1123 is near zero, the level is nearly constant, a held counter, or a banned family.
- Rolling level is not nearly constant. EURUSD std ≈0.0521, IQR ≈0.0720, near-median share ≈0.148. XAUUSD std ≈0.0522, IQR ≈0.0682, near-median share ≈0.154.
- Local H1 unsigned level Spearman versus sealed #1121 up-run ≈0.1323 on EURUSD and ≈0.0976 on XAUUSD. Rank inversion ≈45.4% and ≈46.6%.
- Versus sealed #1122 down-run ≈0.0963 and ≈0.0994. Rank inversion ≈46.7% and ≈46.6%.
- Versus sealed #1123 change-rise-run ≈0.6332 and ≈0.5998. Rank inversion ≈26.7% and ≈27.7%. Inversion is not near zero.
- Versus sealed #1124 change-fall-run ≈−0.5593 and ≈−0.6200. Rank inversion ≈70.6% and ≈74.5%.
- Versus sealed #1119 up-share ≈−0.0294 and ≈−0.0483. Rank inversion ≈51.0% and ≈51.7%. Not a rename of sealed up-share.
- Levels versus the sealed run series are not identical. Not a monotonic rescale. Seal proceeds.
- Modes：TvcrusFail／TvcrusClear／TvcrusBoth

## 成績
Local rerun. Cloud 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=114 e_is=−0.1503；Clear n_is=25 e_is=−0.4400；Both n_is=119 e_is=−0.2479。XAUUSD H1 Fail n_is=104 e_is=−0.4152；Clear n_is=24 e_is=−0.1828；Both n_is=111 e_is=−0.4631。No cell has both n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCRUSHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0536%/日**（XAUUSD H1 TvcrusFail，n_is=104，e_is=−0.4152，e_oos=+0.1367；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-change-sign-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_change_rise_share_htf_2026_12_12/`  
local run log：`research/evidence/_tvcrus_seal_run.log`
