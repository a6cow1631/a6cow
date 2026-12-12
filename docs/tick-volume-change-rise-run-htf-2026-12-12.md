# tick-volume-change-rise-run-htf — Track 1 TVCRR

整理時間：2026-12-12 13:50（香港時間 UTC+8）  
Worker：cloud · Exness M5  
Branch：`cursor/tick-volume-change-rise-run-htf-3a4a`  
Screen commit：`d146da35920a8cc51379a5c5125f7c3178db1fd7`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1122 TVDR：PRESCREEN_FAIL 0／6；sealed. Seal SHA `9f6c7a5f693501353adb88a1a90a54cf947c494a`. Pushed head `5472d24b2d1333f2c4bf19dac5a9eab62932d25d`.
- Merge-base equals that #1122 head. Git base equals that head.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1122, #1121, and #1119 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive rise run of the tick-volume change series, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A rise is `Δtv[j] > Δtv[j−1]`.
- This uses the change series, not the volume level. A consecutive run of volume-level rises is sealed #1121 up-run.
- Level is the rolling mean of that change-rise-run. Floor 0.15, near the EURUSD probed median ≈0.149.
- `compute_tvcrr_z_level` and the strategy call that series. Live median matches the probe.
- Hold only if this is a monotonic rescale of sealed #1121 up-run, sealed #1122 down-run, or sealed #1119 up-share.
- H1 unsigned level Spearman versus sealed #1121 up-run ≈0.150 on EURUSD and ≈0.191 on XAUUSD. Sampled pairwise rank inversion ≈44.7% on EURUSD and ≈43.2% on XAUUSD.
- Versus sealed #1122 down-run ≈0.090 and ≈0.151. Rank inversion ≈46.8% and ≈44.9%.
- Versus sealed #1119 up-share ≈−0.060 and ≈−0.027. Rank inversion ≈52.0% and ≈50.9%.
- Versus sealed sign-persist ≈0.287 and ≈0.269.
- Not a monotonic rescale. Not #1121 volume-level up-run. Not #1122 down-run. Not #1119 up-share.
- Modes：TvcrrFail／TvcrrClear／TvcrrBoth

## 成績
Cloud screen only. Cloud PRESCREEN_FAIL is not a seal.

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
cloud run log：`research/evidence/_tvcrr_prescreen_run.log`
