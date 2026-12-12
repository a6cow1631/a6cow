# close-step-range-coupling-htf — Track 1 CSRCP

整理時間：2026-12-12 13:11（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-step-range-coupling-htf-3a4a`  
Open tip：`d70d91e967f326948fe1ebd8bc4cc90bbdd64214`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1112 SVCCS：PRESCREEN_FAIL 0／6；sealed `1628aa1afe866c2619a6028750203037d1b8ea88`
- Merge-base equals that #1112 seal. Git base equals that seal.
- GitHub stack position 5 sits above #1112. Stack object base is the older #1105 seal. Accept because merge-base equals the #1112 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1112 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute close steps and bar ranges
- Level is `(corr + 1) / 2`. Floor 0.89.
- `compute_csrcp_z_level` and the strategy call that series.
- Not sealed #1091 close-step-range-rank-spread. #1091 is the absolute gap between the latest close-step rank and the latest bar-range rank. This series is the window Pearson correlation of the same two size series.
- H1 unsigned level Spearman versus #1091 is ≈−0.446 on EURUSD and ≈−0.470 on XAUUSD. Levels are not identical.
- Not signed or absolute coupling of volume-change versus close-step.
- Modes：CsrcpFail／CsrcpClear／CsrcpBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_CSRCPHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0440%/日**（XAUUSD H1 CsrcpFail，n_is=105，e_is=−0.1872，e_oos=+0.1107；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Best nonpass ≈0.0440%/day. Not a seal.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_close_step_range_coupling_htf_2026_12_12/`  
local run log：`research/evidence/_csrcp_seal_run.log`
