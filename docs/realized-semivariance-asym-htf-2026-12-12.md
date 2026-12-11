# realized-semivariance-asym-htf — Track2 Q2A

整理時間：2026-12-12 02:10（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · 本機 Exness M5 密封  
Branch：`cursor/q2a-rsva-shock-htf-a730`（平行 tip；唔疊 track1）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 機制（密封前鎖死）

- `RS+ = Σ r²·1{r>0}`；`RS− = Σ r²·1{r<0}`（LOOK 窗）
- `asym = log(RS−+ε) − log(RS++ε)`；`rsva_z = z(asym)`；`rsva_level = mean(|asym|)`
- Arm：`|rsva_z|≥Z_HI ∧ rsva_level≥RSVA_FLOOR` 連續 RsvaMin → Clear／Fail／Both
- ≠ VoV Δσ；≠ return-skew；≠ path-entropy；≠ bipower；≠ HIGHER_MOMENT_JUMP 重開；≠ PTIS×ops

## 成績

| 項 | 值 |
|---|---|
| 預篩 | **4／6** hit → 升满 24 |
| 過閘／已掃／宣告 | **0／24／24** |
| 狀態 | `THICK_EDGE_RSVAHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0623%/日（XAU H1 RsvaClear；唔准入） |
| claimable_upgraded | false |
| claimable | **≈0.2782%/日** |
| ENABLE | false |

Evidence：`research/evidence/thick_edge_realized_semivariance_asym_htf_2026_12_12/`  
Run：`python lib/a6research/scripts/run_realized_semivariance_asym_htf_v1.py`

## 下一最短

下一＝`gk-parkinson-jump-ratio-htf`（注意唔好重開 `HIGHER_MOMENT_JUMP_PAUSE` 同構）。
