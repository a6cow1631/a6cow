# 百倍所需厚邊搜尋 — parkinson-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11（香港時間 UTC+8）  
Tracker：父 **AC-131**（上游 QRSARC PR#340）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ 假 24 格**。

**族 `parkinson-abs-return-crosscorr-htf`（PARKARC：Parkinson `ln(H/L)/√(4 ln 2)` × |r|）幾何 ≅ QRSARC（Q×|r|）且 ≅ ABD-abs（正尺度）→ `FAMILY_SKIPPED_ISOMORPHIC`。未開 24 格。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 下一＝`alizadeh-brandt-diebold-abs-return-crosscorr-htf`（預期同樣 SKIP≅QRSARC）。**

| 對照 | 結果 |
|---|---|
| Park vs ABD | `park = abd / √(4 ln 2)`；ρ(|r|) 差 max≈0 → **正尺度同構** |
| Park vs QRSARC（FX-like） | Pearson／Spearman／ρ 序列 ≈1 → **≅ QRSARC** |
| 24 格屏 | **未跑**（同構跳過） |

SKIP：`PARKINSON_ABS_RETURN_CROSSCORR_SKIP`  
Evidence：`research/evidence/thick_edge_parkinson_abs_return_crosscorr_htf_2026_12_11/`  
geom sha256：`cde4825ece8a317a0247daa2ca3a159ee41e9da7b1583a501389dc7db758f007`  
summary sha256：`0317fcb294bd1bfdc0754ca658ad39097ab29df5fb835de787575d7f444f8410`  
handoff sha256：`bcce61fe9ef36077fd73f0a6eb67a33da5ccfd8e5429446616be1a42b9c4405c`

PR：https://github.com/a6cow1631/a6cow/pull/341（stack on #340 QRSARC）
