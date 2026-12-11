# session-overlap-intensity-htf — Track2 Q2F

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2f-soi-shock-htf-cafb`（stack on Q2E／#460）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 上游

- Q2E TVA #460：**0／24** FAMILY_EXHAUSTED
- RVOL shock：**SKIP** ≅ thrust
- 唔開 MEANREV_STAT／已 PAUSE 族（含 session-overlap-liquidity）

## 機制（密封前鎖死）

- London–NY overlap hours UTC ∈ {12,13,14,15}
- `act = log1p(tick_volume)·range`；overlap 內用 act，否則 0
- `soi_z = z(demean(intensity))`；`soi_level = mean(|dem|)`
- Arm：`|soi_z|≥Z_HI ∧ soi_level≥SOI_FLOOR` ×SoiMin → Clear／Fail／Both
- ≠ session-overlap-liquidity；≠ TVA Δ²V；≠ RVOL thrust；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`intraday-volume-shape-htf`。
