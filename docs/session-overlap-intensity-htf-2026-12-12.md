# session-overlap-intensity-htf — Track2 Q2F

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2f-soi-shock-htf-a730`（stack on Q2E／#460）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 上游

- Q2E TVA #460：**0／24** FAMILY_EXHAUSTED（預篩 2／6；近失≈0.0246%/日）
- RVOL shock SKIP 已確認

## 機制（密封前鎖死）

- Overlap＝UTC hour ∈ [13, 17)
- `ratio = mean(V_overlap) / mean(V_off)`（LOOK 窗）
- demean；`soi_z = z(dem)`；`soi_level = mean(|dem|)`
- Arm：`|soi_z|≥Z_HI ∧ soi_level≥SOI_FLOOR` ×SoiMin → Clear／Fail／Both
- ≠ SESSION_RANGE 突破入場；≠ MEANREV_STAT；≠ RVOL thrust；≠ 日曆開盤流動性；≠ track1 Hurst

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`tod-relative-volume-anomaly-htf`。
