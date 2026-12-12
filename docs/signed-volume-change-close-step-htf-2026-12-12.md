# signed-volume-change-close-step-htf — Track 1 SVCCS

整理時間：2026-12-12 13:08（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/signed-volume-change-close-step-htf-3a4a`  
Open tip：`73d81100bcae1b71fa3d096a84a823d4fa9a819b`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1111 TVCCSC：ZERO_FAMILY_EXHAUSTED 0／24；sealed `c020d6d303cd826ae907f3533fa7364f345597f8`
- Merge-base equals that #1111 seal. Git base equals that seal.
- GitHub stack position 4 sits above #1111. Stack object base is the older #1105 seal. Accept because merge-base equals the #1111 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1111 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Pearson correlation of contemporaneous look-window signed tick-volume changes and signed close steps
- Level is `(corr + 1) / 2`. Floor 0.51.
- `compute_svccs_z_level` and the strategy call that series.
- Not sealed #1095 rise-fall. Rise-fall is the share of consecutive pairs where tick volume rises and the absolute close step falls.
- Not sealed #1111 absolute coupling. #1111 correlates absolute tick-volume changes with absolute close steps. H1 unsigned level Spearman versus that series is ≈0.111 on EURUSD and ≈−0.101 on XAUUSD. Levels are not identical.
- Not sign persist. Sign persist is the share of consecutive tick-volume changes that keep the same nonzero sign.
- Not a sign-agreement share. Close-volume step agreement is the fraction of bars where sign(Δclose) equals sign(Δtick_volume). H1 level Spearman versus that share is ≈0.439 on EURUSD and ≈0.577 on XAUUSD.
- Modes：SvccsFail／SvccsClear／SvccsBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_SVCCSHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0129%/日**（XAUUSD H1 SvccsClear，n_is=27，e_is=−0.2205，e_oos=+0.1106；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Best nonpass ≈0.0129%/day. Not a seal.
- Local：prescreen fail 0／6. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_signed_volume_change_close_step_htf_2026_12_12/`  
local run log：`research/evidence/_svccs_seal_run.log`
