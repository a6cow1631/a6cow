# gk-parkinson-jump-ratio-htf — Track2 Q2B

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2b-gkpj-shock-htf-a730`（stack on Q2A／#445）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 機制（密封前鎖死）

- `park = ln(H/L)² / (4 ln 2)`
- `gk = 0.5·ln(H/L)² − (2 ln 2 − 1)·ln(C/O)²`
- `raw = park − gk`（OC 相對 HL 偏大 → jump-ish）
- `gkpj_z = z(raw)`；`gkpj_level = mean(|raw|)`
- Arm：`|gkpj_z|≥Z_HI ∧ gkpj_level≥GKPJ_FLOOR` ×GkpjMin → Clear／Fail／Both
- ≠ Parkinson×r SKIP；≠ GK×r PAUSE；≠ RSVA；≠ VoV／skew；≠ path-entropy／bipower；≠ HIGHER_MOMENT_JUMP 重開

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格；否則 `PRESCREEN_FAIL`。

## 狀態

Scaffold＋幾何 assert 過；待本機密封。下一＝`overnight-var-share-htf`（Q2C）。
