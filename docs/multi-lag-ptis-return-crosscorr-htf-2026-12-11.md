# 百倍所需厚邊搜尋 — multi-lag-ptis-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:29（香港時間 UTC+8）  
對齊：AC-429／PR#349；上游 CTCRC→CTOARC 佇列密封 0／24；可宣稱 PTISRC ≈0.2782%/日  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PTISRC lag-1**；**≠ PTIS climax**；**≠ PTISARC**；**≠ CTC/OTC/CTO 格**；**≠ paused／假槓桿**。

**族 `multi-lag-ptis-return-crosscorr-htf`（MLPTIS：PTIS×r forward lag=2）幾何 `NOT_ISOMORPHIC`。本機密封 Exness M5 真屏：`FAMILY_EXHAUSTED` 0／24；lift=0；唔抬邊。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。**

STATUS：`THICK_EDGE_MLPTISHTF_FAMILY_EXHAUSTED`  
Evidence：`research/evidence/thick_edge_multi_lag_ptis_return_crosscorr_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_multi_lag_ptis_return_crosscorr_htf_v1.py`

---

## 一句人話

全屏已接線並真跑 24 格：**0 過閘、唔抬邊**；唔報成功；可宣稱仍 0.2782%/日。

---

## 成績（嚴格閘）

| 項 | 值 |
|---|---|
| 過閘／已掃／宣告 | **0／24／24** |
| ortho base | ≈0.2565%/日 |
| lift_vs_base | **0** |
| primary_oos（stack） | ≈0.2565%/日（無 passer 可疊） |
| claimable | **PTISRC ≈0.2782%/日（唔郁）** |
| screen_ran | true |
| scaffold_unwired | false |
| ENABLE／AllowSend | false |

---

## 設計（第一性原理）

| 項 | 鎖死 |
|---|---|
| 特徵 | 既有 PTIS（PTIS_WIN=24；PERM_H H1=12／H4=6） |
| 互相關 | 滾動窗內 PTIS[t] ↔ r[t+k]，**k=PRIMARY_LAG=2** |
| 點解 ≠ PTISRC | PTISRC＝同指數窗 pearson；本族＝**前瞻 lag≥2** 衰減結構 |
| 24 格 | 4 市 × H1／H4 × Fade／With／Both；lag 固定＝2 |
| Follow-on | lag∈{3,4,6,8,12} 另票；唔塞入第一格；本輪唔再開 |
| 閘 | 同 IS-stable；cost×1.5；oil_mass=0；唔放寬 |

## 紅線

ENABLE=false；禁假跑；禁重開 PTIS climax／PTISARC PAUSE；禁把 follow-on lag 當本輪抬邊；可宣稱維持 ≈0.2782%/日。

## 下一最短

1. 可宣稱仍 ≈0.2782%/日（唔郁）。  
2. 本族耗盡 → 跟住密封 **HHSO**（持倉期／成本牆疊優）。  
3. 兩族密封後按第一性原理開下一非同構厚邊機制層（禁再開 PAUSE 族；禁 CTC/OTC/CTO OHLC 微變）。
