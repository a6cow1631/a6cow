# 本機 PXC 密封結果 — 2026-12-11

整理時間：2026-12-12 00:05（香港時間 UTC+8）  
Tracker：AC-448；父 AC-131  
Branch：`cursor/pxc-feature-interaction-screen-b52c`  
**ENABLE=false**；AllowSend=false；禁假槓桿；`success_claim*=false`。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；本輪**唔抬可宣稱邊**。

---

## 一句人話

PXC（PTIS×CTC 雙特徵）密封真屏 **0／24** `FAMILY_EXHAUSTED`——**唔升級 claimable**。下一真邊＝**PXF**（PTIS×FVG）。

---

## 成績板

| # | 碼 | 過閘／已掃 | 日率／備註 | 抬可宣稱邊 | 結果 |
|---:|---|---|---|---|---|
| 1 | PXC | **0／24** | best OOS＝0；n_is 全 ≪100 | 否 | `THICK_EDGE_PXCHTF_FAMILY_EXHAUSTED` |

證據：`research/evidence/thick_edge_feature_interaction_ptis_x_ctc_htf_2026_12_11/`

---

## 下一最短（真邊；非 ops 殼）

1. 可宣稱仍 ≈0.2782%/日。  
2. 下一＝**PXF**（`feature-interaction-ptis-x-fvg-htf`）— PTIS×FVG 交互；≠ PXC／CTC；FVG 曾 PASS_BELOW。  
3. 禁：PAUSE；ops 殼微變；假槓桿；日率相加。
