# volume-change-range-coupling-htf — Track 1 VRCP

整理時間：2026-12-12 13:15（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/volume-change-range-coupling-htf-3a4a`  
Open tip：`076a29fb4d535af37367a82e827af7cfdbb349de`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1113 CSRCP：PRESCREEN_FAIL 0／6；sealed `83f22e623179a7f20a986adb6206cc7cd906b49a`
- Merge-base equals that #1113 seal. Git base equals that seal.
- GitHub stack position 6 sits above #1113. Stack object base is the older #1105 seal. Accept because merge-base equals the #1113 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1113 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and bar ranges
- Level is `(corr + 1) / 2`. Floor 0.72.
- `compute_vcrcp_z_level` and the strategy call that series.
- Hold only if this series is a monotonic rescale of sealed #1111 or #1113.
- Local H1 unsigned level Spearman versus sealed #1111 ≈0.805 on EURUSD and ≈0.780 on XAUUSD. Sampled pairwise rank inversion ≈19.3% on EURUSD and ≈20.6% on XAUUSD. Levels are not identical.
- Local H1 unsigned level Spearman versus sealed #1113 ≈0.291 on EURUSD and ≈0.301 on XAUUSD. Sampled pairwise rank inversion ≈40.3% on EURUSD and ≈39.8% on XAUUSD.
- Spearman near 0.80 versus #1111 is not a hold by itself. This is not a monotonic rescale.
- Modes：VrcpfFail／VrcpfClear／VrcpfBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_VRCPHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0099%/日**（XAUUSD H1 VrcpfClear，n_is=30，e_is=−0.1865，e_oos=+0.0844；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Best nonpass ≈0.0099%/day. Not a seal.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_volume_change_range_coupling_htf_2026_12_12/`  
local run log：`research/evidence/_vcrcp_seal_run.log`
