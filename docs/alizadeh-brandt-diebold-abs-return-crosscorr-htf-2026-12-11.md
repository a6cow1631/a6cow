# 百倍所需厚邊搜尋 — alizadeh-brandt-diebold-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11（香港時間 UTC+8）  
Tracker：父 **AC-131**（上游 Parkinson-abs SKIP PR#341；QRSARC PR#340）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ 假 24 格**。

**族 `alizadeh-brandt-diebold-abs-return-crosscorr-htf`（ABDARC：ABD `ln(H/L)` × |r|）幾何 ≅ Parkinson-abs ≅ QRSARC → `FAMILY_SKIPPED_ISOMORPHIC`。未開 24 格。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 下一最短未暫停非同構＝`open-to-close-return-crosscorr-htf`（開盤至收盤 σ=`|ln(C/O)|` × r）。**

| 對照 | 結果 |
|---|---|
| ABD vs Parkinson | `park = abd / √(4 ln 2)`；ρ(|r|) 差 max≈0 → **正尺度同構** |
| ABD vs QRSARC（FX-like） | Pearson／Spearman／ρ 序列 ≈1 → **≅ QRSARC** |
| 24 格屏 | **未跑**（同構跳過） |

SKIP：`ALIZADEH_BRANDT_DIEBOLD_ABS_RETURN_CROSSCORR_SKIP`  
Evidence：`research/evidence/thick_edge_alizadeh_brandt_diebold_abs_return_crosscorr_htf_2026_12_11/`  
geom sha256：`8a87ccd46efd5e36f90f5416b19c74dff94e6fe1f99a2a3958e5783d999a2314`

PR：https://github.com/a6cow1631/a6cow/pull/342（stack on #341 Parkinson-abs）
