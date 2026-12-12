# tick-volume-change-close-step-coupling-htf — Track 1 TVCCSC

整理時間：2026-12-12 13:05（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-close-step-coupling-htf-3a4a`  
Open tip：`199c0b6924fc7ddc46475594654e6d765f63254d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1109 TVCSG：PRESCREEN_FAIL 0／6；sealed `18c7932dc23c3335267dd9dc131e5822f9eb2ef2`
- Merge-base equals that #1109 seal. Git base equals that seal.
- GitHub stack position 3 sits above #1109. Stack object base is the older #1105 seal. Accept because merge-base equals the #1109 seal.
- #1107 change-size skew is held unsealed. Head `49ab8a9911ebd24dcd267afb9a68658b4a6277bc`. Not an ancestor.
- #1104, #1096, and #1094 are not ancestors.
- #1109 stays sealed.
- #1107 stays unsealed.

## 機制
- Live series：sign(window close displacement) × Pearson correlation of contemporaneous look-window absolute tick-volume changes and absolute close steps
- Level is `(corr + 1) / 2`. Floor 0.64.
- `compute_tvccsc_z_level` and the strategy call that series.
- Not sealed #1095 rise-fall. Rise-fall is the share of consecutive pairs where tick volume rises and the absolute close step falls. This series correlates contemporaneous absolute volume changes with absolute close steps.
- Not sign persist. Sign persist is the share of consecutive tick-volume changes that keep the same nonzero sign.
- Not a concentration statistic of one series. The correlation uses both the volume-change sizes and the close-step sizes.
- Modes：TvccscFail／TvccscClear／TvccscBoth

## 成績
Local DESKTOP-PKSLKH3 reseal. Cloud ZERO_FAMILY_EXHAUSTED is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVCCSCHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.1112%/日**（XAUUSD H1 TvccscFail，n_is=110，e_is=−0.2222，e_oos=+0.3019；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

The local prescreen hit is EURUSD H1 TvccscBoth：n_is=118，e_is=+0.0443. That cell fails admission on e_oos≤0.

## Cloud vs local
- Cloud：prescreen 1／6, then full 24 at 0／24, `ZERO_FAMILY_EXHAUSTED`. Best nonpass ≈0.1112%/day. Not a seal.
- Local：prescreen 1／6, full 24 run, `ZERO_FAMILY_EXHAUSTED` 0／24. This is the seal. Local evidence cache paths point at `C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`.

## Evidence
`research/evidence/thick_edge_tick_volume_change_close_step_coupling_htf_2026_12_12/`  
local run log：`research/evidence/_tvccsc_seal_run.log`
