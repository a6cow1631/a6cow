# return-autocorr-break-htf — Track2 Q2D

整理時間：2026-12-12 02:25（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2d-racb-shock-htf-a730` · PR #454  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Q2A RSVA #445：0／24 EXHAUSTED
- Q2B GKPJ #448：SKIP ≅ HIGHER_MOMENT_JUMP_PAUSE
- Q2C OVS #452：PRESCREEN_FAIL 0／6

## 機制（密封前鎖死）

- 滾動 lag-1 回報自相關 ρ；demean；`racb_z = z(dem)`；`racb_level = mean(|dem|)`
- Arm：`|racb_z|≥Z_HI ∧ racb_level≥RACB_FLOOR` ×RacbMin → Clear／Fail／Both
- ≠ MEANREV_STAT（VR／Hurst／HL／ADF／KPSS）；≠ OVS；≠ RSVA；≠ bar-pattern

## 成績
| 項 | 值 |
|---|---|
| 預篩 | **3／6** → 升满 24 |
| 狀態 | `THICK_EDGE_RACBHTF_ZERO_FAMILY_EXHAUSTED` |
| 過閘 | **0／24** |
| 近失代理 | ≈0.0840%/日（XAUUSD H1 RacbBoth；唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

Evidence：`research/evidence/thick_edge_return_autocorr_break_htf_2026_12_12/`  
下一＝`relative-volume-shock-htf`。
