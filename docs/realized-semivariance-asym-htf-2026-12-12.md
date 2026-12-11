# realized-semivariance-asym-htf — Track2 Q2A

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2a-rsva-shock-htf-a730`（平行 tip；唔疊 track1 path-entropy）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 機制（密封前鎖死）

- `RS+ = Σ r²·1{r>0}`；`RS− = Σ r²·1{r<0}`（LOOK 窗）
- `asym = log(RS−+ε) − log(RS++ε)`；`rsva_z = z(asym)`；`rsva_level = mean(|asym|)`
- Arm：`|rsva_z|≥Z_HI ∧ rsva_level≥RSVA_FLOOR` 連續 RsvaMin → Clear／Fail／Both
- ≠ VoV Δσ；≠ return-skew；≠ path-entropy；≠ bipower；≠ HIGHER_MOMENT_JUMP 重開；≠ PTIS×ops

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格；否則 `PRESCREEN_FAIL`。

## 狀態

待本機密封 bar＋wave 真跑。結果寫 `research/evidence/thick_edge_realized_semivariance_asym_htf_2026_12_12/`。
