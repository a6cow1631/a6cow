# 路徑熵衝擊 — path-entropy-shock-htf — 2026-12-12

整理時間：2026-12-12 02:15（香港時間 UTC+8）  
對齊：AC-449；上游 VoV PASS_BELOW；跳過 return-skew（高階矩 PAUSE）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**；禁假槓桿。

**族 `path-entropy-shock-htf`（碼 PENT）幾何 `NOT_ISOMORPHIC`（≠ VoV dσ；≠ skew／kurtosis；≠ SQP；≠ CS rank）。本機密封 24 格：`FAMILY_EXHAUSTED` **0／24**。唔升級 claimable。**

STATUS：`THICK_EDGE_PENTHTF_ZERO_FAMILY_EXHAUSTED`  
Evidence：`research/evidence/thick_edge_path_entropy_shock_htf_2026_12_12/`  
Run：`python lib/a6research/scripts/run_path_entropy_shock_htf_v1.py`

---

## 機制

- r＝log close return；s＝sign(r)∈{−1,+1}
- H＝LOOK 窗內符號二元 Shannon 熵（bits）；order＝1−H
- entropy_z＝z(order)；arm：|z|≥1.50 ∧ mean(order)≥0.05
- EntClear／EntFail／EntBoth；H1／H4；4 符號 ×6＝24 格；cost×1.5；oil_mass=0

## 成績

| 項 | 值 |
|---|---|
| 過閘／已掃／宣告 | **0／24／24** |
| 預篩 | 2／6 hit → 全 24 |
| 近失代理 | ≈0.0304%/日（XAU H1 EntClear；唔准入） |
| claimable_upgraded | false |
| claimable | **≈0.2782%/日** |

## 下一最短

下一＝**path-efficiency-shock-htf**（路徑效率＝|Δclose|/Σ|r|；≠ 熵；≠ BAR_OHLC_GEOM PAUSE 單 bar 微變）。  
SKIP：return-skew／realized-kurtosis（`HIGHER_MOMENT_JUMP_PAUSE`）。
