# tick-volume-acceleration-htf — Track2 Q2E

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2e-tva-shock-htf-a730`（stack on Q2D／#454）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 上游

- Q2C OVS #452：PRESCREEN_FAIL 0／6
- Q2D RACB #454：**0／24** FAMILY_EXHAUSTED（近失≈0.0840%/日）
- `relative-volume-shock-htf`：**SKIP** ≅ `relative-volume-thrust-htf`（PASS_BELOW；唔開格）

## 機制（密封前鎖死）

- `dv = Δ tick_volume`；`accel = Δ dv`
- `tva_z = z(accel)`；`tva_level = mean(|accel|)`
- Arm：`|tva_z|≥Z_HI ∧ tva_level≥TVA_FLOOR` ×TvaMin → Clear／Fail／Both
- ≠ RVOL=V／mean(V) thrust；≠ volume-arrival-intensity PAUSE；≠ track1 GK／YZ vol-shock

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`session-overlap-intensity-htf`。
