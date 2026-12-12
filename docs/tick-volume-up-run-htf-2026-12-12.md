# tick-volume-up-run-htf — Track 1 TVUR

整理時間：2026-12-12 13:41（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-up-run-htf-3a4a`  
Open tip：`1ecf4009835fcf1d3163ebc9198235ade0f9fec3`  
Seal SHA：`634119e98e04fca71221d2ae5ad63c56cefc19c3`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1119 TVUS：ZERO_FAMILY_EXHAUSTED 0／24；accepted head `a2e203eecf29e4a00a8718487624db4a45e48f06`
- Seal SHA `af50a7debefe8ff6cf10d38ce94bc55cf7007f35`
- Merge-base equals that #1119 head. Git base equals that head.
- GitHub stack：attached above #1119, position 3 of 3. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1119 stays sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive tick-volume rise run, divided by look length
- Level is the rolling mean of that up-run. Floor 0.16, near the EURUSD local median ≈0.156.
- `compute_tvur_z_level` tracks the longest consecutive run of `tv[j] > tv[j-1]` and signs by window close displacement. The strategy calls that series.
- Hold only if this is a monotonic rescale of sealed #1119 up-share, a held counter, or a banned family.
- Local H1 unsigned level Spearman versus sealed #1119 up-share ≈0.5896 on EURUSD and ≈0.5228 on XAUUSD. Sampled pairwise rank inversion ≈28.2% on EURUSD and ≈31.3% on XAUUSD.
- Versus sealed quiet-run #1081 ≈0.122 and ≈0.105. Versus sealed #1095 rise-fall ≈0.290 and ≈0.252. Versus sealed tick-volume momentum ≈−0.142 and ≈−0.118.
- Levels versus #1119 are not identical (max abs diff ≈0.419 / 0.450). Not a monotonic rescale. Seal proceeds.
- Modes：TvurFail／TvurClear／TvurBoth

## 成績
Local rerun. Cloud 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=85 e_is=−0.2651；Clear n_is=27 e_is=−0.2952；Both n_is=92 e_is=−0.3894。XAUUSD H1 Fail n_is=45 e_is=+0.1463；Clear n_is=10 e_is=−0.2460；Both n_is=48 e_is=+0.2119。No cell has both n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVURHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0560%/日**（XAUUSD H1 TvurBoth，n_is=48，e_is=+0.2119，e_oos=+0.3423；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-down-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_up_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvur_seal_run.log`
