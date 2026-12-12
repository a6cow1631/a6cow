# tick-volume-change-rise-run-htf — Track 1 TVCRR

整理時間：2026-12-12 13:52（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-rise-run-htf-3a4a`  
Open tip：`a37c1b76d4be5e2ac9d8c1a3ef2380d6f078e052`  
Screen commit：`d146da35920a8cc51379a5c5125f7c3178db1fd7`  
Seal SHA：`49dfb0f68cac52f3cbbb39442defed123a754467`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1122 TVDR：PRESCREEN_FAIL 0／6；accepted head `5472d24b2d1333f2c4bf19dac5a9eab62932d25d`
- Seal SHA `9f6c7a5f693501353adb88a1a90a54cf947c494a`
- Merge-base equals that #1122 head. Git base equals that head.
- GitHub stack：attached above #1122, position 5 of 5. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1122, #1121, and #1119 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive rise run of the tick-volume change series, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A rise is `Δtv[j] > Δtv[j−1]`.
- This uses the change series, not the volume level. A consecutive run of volume-level rises is sealed #1121 up-run.
- Level is the rolling mean of that change-rise-run. Floor 0.15. EURUSD local median ≈0.149. XAUUSD local median ≈0.139.
- `compute_tvcrr_z_level` builds `prev = tv[j−1]−tv[j−2]` and `cur = tv[j]−tv[j−1]` and extends the run when `cur > prev`. The strategy calls that series.
- Hold only if this is a monotonic rescale of a sealed series, a held counter, or a banned family.
- Local H1 unsigned level Spearman versus sealed #1121 up-run ≈0.1498 on EURUSD and ≈0.1913 on XAUUSD. Sampled pairwise rank inversion ≈44.7% on EURUSD and ≈43.2% on XAUUSD.
- Versus sealed #1122 down-run ≈0.0904 and ≈0.1514. Rank inversion ≈46.8% and ≈44.9%.
- Versus sealed #1119 up-share ≈−0.0599 and ≈−0.0266. Rank inversion ≈52.1% and ≈50.9%.
- Versus sealed sign-persist ≈0.287 and ≈0.269.
- Levels versus #1121, #1122, and #1119 are not identical. Not a monotonic rescale. Seal proceeds.
- Modes：TvcrrFail／TvcrrClear／TvcrrBoth

## 成績
Local rerun. Cloud 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=104 e_is=−0.0618；Clear n_is=32 e_is=−0.4262；Both n_is=112 e_is=−0.2252。XAUUSD H1 Fail n_is=78 e_is=−0.1128；Clear n_is=26 e_is=−0.0724；Both n_is=84 e_is=−0.0885。All six cells have e_is≤0. No cell has both n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCRRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0304%/日**（XAUUSD H1 TvcrrClear，n_is=26，e_is=−0.0724，e_oos=+0.3466；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-change-fall-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_change_rise_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvcrr_seal_run.log`
