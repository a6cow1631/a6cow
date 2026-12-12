# tick-volume-change-fall-run-htf — Track 1 TVCFR

整理時間：2026-12-12 13:56（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-fall-run-htf-3a4a`  
Open tip：`39e02e11eb576a83391e4bb59e8bcc93a15be04b`  
Screen commit：`5477c2bd501134a5473b708f90f1c079dbb83bd7`  
Seal SHA：`bf574954a6a4dc19aa08ce0b34d107d154437164`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1123 TVCRR：PRESCREEN_FAIL 0／6；accepted head `8a82c528f44326f4d68e4690041f75d8ed2cefe0`
- Seal SHA `49dfb0f68cac52f3cbbb39442defed123a754467`
- Merge-base equals that #1123 head. Git base equals that head.
- GitHub stack：attached above #1123, position 6 of 6. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1123, #1122, and #1121 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive fall run of the tick-volume change series, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A fall is `Δtv[j] < Δtv[j−1]`.
- This uses the change series, not the volume level. A consecutive run of volume-level falls is sealed #1122 down-run.
- Level is the rolling mean of that change-fall-run. Floor 0.11. EURUSD local median ≈0.1111. XAUUSD local median ≈0.0990.
- `compute_tvcfr_z_level` builds `prev = tv[j−1]−tv[j−2]` and `cur = tv[j]−tv[j−1]` and extends the run when `cur < prev`. The strategy calls that series.
- Hold only if this is a monotonic rescale of a sealed series, a held counter, or a banned family.
- Local H1 unsigned level Spearman versus sealed #1123 change-rise-run ≈−0.1335 on EURUSD and ≈−0.2395 on XAUUSD. Sampled pairwise rank inversion ≈54.6% on EURUSD and ≈59.5% on XAUUSD.
- Versus sealed #1121 up-run ≈0.0196 and ≈−0.0092. Rank inversion ≈49.1% and ≈49.9%.
- Versus sealed #1122 down-run ≈0.0347 and ≈0.0126. Rank inversion ≈48.9% and ≈49.6%.
- Levels versus #1123, #1121, and #1122 are not identical. Not a monotonic rescale. Seal proceeds.
- Rolling level is not nearly constant. EURUSD std ≈0.0245, IQR ≈0.0382. XAUUSD std ≈0.0237, IQR ≈0.0347.
- Modes：TvcfrFail／TvcfrClear／TvcfrBoth

## 成績
Local rerun. Cloud 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=111 e_is=−0.2611；Clear n_is=32 e_is=−0.4964；Both n_is=117 e_is=−0.2165。XAUUSD H1 Fail n_is=94 e_is=−0.0858；Clear n_is=28 e_is=+0.0747；Both n_is=101 e_is=−0.1150。Clear has e_is>0 but n_is=28 < 50. No cell has both n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCFRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0226%/日**（XAUUSD H1 TvcfrBoth，n_is=101，e_is=−0.1150，e_oos=+0.1019；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-change-flat-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_change_fall_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvcfr_seal_run.log`
