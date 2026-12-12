# signed-volume-change-range-coupling-htf — Track 1 SVCRC

整理時間：2026-12-12 13:18（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/signed-volume-change-range-coupling-htf-3a4a`  
Open tip：`e3c5cd58e61cf40b9bd3ccc19843a08c953a7a7f`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1114 VRCP：PRESCREEN_FAIL 0／6；sealed `b74085046dfa00558521605dab54ff3fe75a9d62`
- Merge-base equals that #1114 seal. Git base equals that seal.
- GitHub stack position 7 sits above #1114. Stack object base is the older #1105 seal. Accept because merge-base equals the #1114 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1114 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Pearson correlation of contemporaneous look-window signed tick-volume changes and bar ranges
- Level is `(corr + 1) / 2`. Floor 0.71.
- `compute_svcrc_z_level` and the strategy call that series.
- Hold only if this series is a monotonic rescale of sealed #1114 or #1112.
- Local H1 unsigned level Spearman versus sealed #1114 ≈0.480 on EURUSD and ≈0.394 on XAUUSD. Sampled pairwise rank inversion ≈33.5% on EURUSD and ≈36.6% on XAUUSD.
- Local H1 unsigned level Spearman versus sealed #1112 ≈0.126 on EURUSD and ≈−0.006 on XAUUSD. Sampled pairwise rank inversion ≈45.6% on EURUSD and ≈50.2% on XAUUSD.
- Levels are not identical. Not a monotonic rescale.
- Modes：SvcrcFail／SvcrcClear／SvcrcBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_SVCRCHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0243%/日**（XAUUSD H1 SvcrcClear，n_is=34，e_is=−0.1547，e_oos=+0.2075；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Best nonpass ≈0.0243%/day. Not a seal.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_signed_volume_change_range_coupling_htf_2026_12_12/`  
local run log：`research/evidence/_svcrc_seal_run.log`
