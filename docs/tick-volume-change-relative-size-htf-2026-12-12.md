# tick-volume-change-relative-size-htf — Track 1 TVCRS

整理時間：2026-12-12 13:30（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-relative-size-htf-3a4a`  
Open tip：`ebe37cf1c54d31c55bf7e366036e195e06f67cc8`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1116 VCWCP：PRESCREEN_FAIL 0／6；sealed `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`
- Merge-base equals that #1116 seal. Git base equals that seal.
- GitHub stack is not attached. Accept because merge-base equals the #1116 seal.
- #1117 odd share is held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1116 stays sealed.
- #1117 and #1107 stay unsealed.

## 機制
- Live series：sign(window close displacement) × look-window mean of `|tv[j]-tv[j-1]| / max(tv[j], 1)`
- Level is the rolling mean of that relative size. Floor 0.30.
- `compute_tvcrs_z_level` and the strategy call that series.
- Hold if this is odd share, flat share, or a monotonic rescale of sealed size rank, size dispersion, or tick-volume momentum.
- Local H1 unsigned level Spearman versus sealed tick-volume momentum ≈0.503 on EURUSD and ≈0.474 on XAUUSD. Sampled pairwise rank inversion ≈32.8% on EURUSD and ≈33.5% on XAUUSD.
- Versus sealed size rank ≈−0.130 and ≈−0.102. Versus sealed size dispersion ≈0.318 and ≈0.108.
- Versus odd share ≈0.020 and ≈0.061. Versus flat share ≈−0.015 and ≈0.129.
- Levels are not identical. Not a monotonic rescale. Not odd share. Not flat share.
- Modes：TvcrsFail／TvcrsClear／TvcrsBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud ZERO_FAMILY_EXHAUSTED is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 預篩命中 | `XAUUSD-TVCRSHTF-H1-TvcrsBoth-L24-M2-R48-TS48` n_is=164, e_is=+0.0014, e_oos=−0.1150 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVCRSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0737%/日**（GBPUSD H1 TvcrsFail，n_is=106，e_is=−0.2005，e_oos=+0.3885；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## Cloud vs local
- Cloud：prescreen 1／6 then full 24 at 0／24. Best nonpass ≈0.0737%/day. Not a seal.
- Local：same prescreen hit, full 24 at 0／24. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_tick_volume_change_relative_size_htf_2026_12_12/`  
local run log：`research/evidence/_tvcrs_seal_run.log`
