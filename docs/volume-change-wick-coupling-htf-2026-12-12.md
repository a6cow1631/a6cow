# volume-change-wick-coupling-htf — Track 1 VCWCP

整理時間：2026-12-12 13:22（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/volume-change-wick-coupling-htf-3a4a`  
Open tip：`8bd1eb911cb3aa7c6094837f7549ab9aca2735a0`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1115 SVCRC：PRESCREEN_FAIL 0／6；sealed `5b66f895f8ed51e3e824f76240738e133080e327`
- Merge-base equals that #1115 seal. Git base equals that seal.
- GitHub stack position 8 sits above #1115. Stack object base is the older #1105 seal. Accept because merge-base equals the #1115 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1115 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and wick lengths `(high-low)-|close-open|`
- Level is `(corr + 1) / 2`. Floor 0.66.
- `compute_vcwcp_z_level` and the strategy call that series.
- Hold only if this series is a monotonic rescale of sealed #1114 or #1115, or a standalone wick geometry feature.
- Local H1 unsigned level Spearman versus sealed #1114 ≈0.561 on EURUSD and ≈0.444 on XAUUSD. Sampled pairwise rank inversion ≈30.0% on EURUSD and ≈34.5% on XAUUSD.
- Local H1 unsigned level Spearman versus sealed #1115 ≈0.180 on EURUSD and ≈0.253 on XAUUSD. Sampled pairwise rank inversion ≈43.9% on EURUSD and ≈41.5% on XAUUSD.
- Local H1 unsigned level Spearman versus rolling wick-share mean ≈0.084 on EURUSD and ≈−0.071 on XAUUSD. Versus rolling wick-length mean ≈0.156 and ≈−0.028. Not a standalone wick share or wick length.
- Levels are not identical. Not a monotonic rescale.
- Modes：VcwcpFail／VcwcpClear／VcwcpBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_VCWCPHTF_PRESCREEN_FAIL` |
| 日率代理 | runner best proxy **0.0**, no admitted cell. All six scanned proxy_oos values are negative. Least-negative scanned proxy ≈ **−0.0251%/日**（XAUUSD H1 VcwcpClear，n_is=29，e_is=−0.1103，e_oos=−0.1867；未過 admission） |
| 正 e_is 但未過 count gate | EURUSD H1 VcwcpClear，n_is=30，e_is=+0.1400，e_oos=−0.6417。n_is<50，唔計 hit |
| claimable | **≈0.2782%/日**（唔升級） |

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. EURUSD Clear e_is=+0.1400 with n_is=30 is not a hit. Not a seal.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_volume_change_wick_coupling_htf_2026_12_12/`  
local run log：`research/evidence/_vcwcp_seal_run.log`
