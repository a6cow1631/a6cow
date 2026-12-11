# return-autocorr-break-htf — Track2 Q2D

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2d-racb-shock-htf-a730`（stack on Q2C／#452）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 機制（密封前鎖死）

- 滾動 lag-1 回報自相關 ρ；demean；`racb_z = z(dem)`；`racb_level = mean(|dem|)`
- Arm：`|racb_z|≥Z_HI ∧ racb_level≥RACB_FLOOR` ×RacbMin → Clear／Fail／Both
- ≠ MEANREV_STAT（VR／Hurst／HL／ADF／KPSS）；≠ OVS；≠ RSVA；≠ bar-pattern

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過。等 Q2C 密封後先跑。下一＝`relative-volume-shock-htf`。
