# tick-volume-up-share-htf — Track 1 TVUS

整理時間：2026-12-12 13:35（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-up-share-htf-3a4a`  
Open tip：`36c405ff970f2ee92c8dc34f9735cd366ddf4468`  
Seal SHA：`af50a7debefe8ff6cf10d38ce94bc55cf7007f35`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1118 TVCRS：ZERO_FAMILY_EXHAUSTED 0／24；sealed `ee48ef490c931bbe1bca304dc56d1b2c3d54fb0b`
- Merge-base equals that #1118 seal. Git base equals that seal.
- GitHub stack：attached above #1118, position 2 of 2. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1118 stays sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × fraction of consecutive look-window pairs where tick volume rises
- Level is the rolling mean of that up-share. Floor 0.45, near the EURUSD local median ≈0.449.
- `compute_tvus_z_level` counts look-window pairs with `tv[j] > tv[j-1]` and signs by window close displacement. The strategy calls that series.
- Hold if this is a rename or monotonic rescale of sealed #1095 rise-fall or another sealed volume rise share.
- Local H1 unsigned level Spearman versus sealed #1095 rise-fall ≈0.4295 on EURUSD and ≈0.4939 on XAUUSD. Sampled pairwise rank inversion ≈35.1% on EURUSD and ≈32.5% on XAUUSD.
- Versus sealed quote volume rise share ≈−0.033 and ≈0.086. Versus sealed tick-volume momentum ≈−0.093 and ≈−0.008. Versus sealed relative size ≈0.079 and ≈0.023.
- Levels versus #1095 are not identical (max abs diff ≈0.455 / 0.447). Not a monotonic rescale. Seal proceeds.
- Modes：TvusFail／TvusClear／TvusBoth

## 成績
Local rerun. Cloud 2/6 then 0/24 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩命中 | `XAUUSD-TVUSHTF-H1-TvusFail-L24-M2-R48-TS48` n_is=133, e_is=+0.0242；`XAUUSD-TVUSHTF-H1-TvusBoth-L24-M2-R48-TS48` n_is=141, e_is=+0.0717 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVUSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0571%/日**（EURUSD H1 TvusFail，n_is=112，e_is=−0.0366，e_oos=+0.1792；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-up-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_up_share_htf_2026_12_12/`  
local run log：`research/evidence/_tvus_seal_run.log`
