# 百倍所需厚邊搜尋 — multi-lag-ptis-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
對齊：非 bar 雲端續工（AC-427 follow-on）；上游 PTISRC ≈0.2782%/日  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PTISRC（同窗 lag 對齊）**；**≠ PTIS climax**；**≠ PTISARC**；**≠ CTC**；**≠ paused／假槓桿**。

**族 `multi-lag-ptis-return-crosscorr-htf`（MLPTIS：PTIS×r **forward lag=2**）幾何 `NOT_ISOMORPHIC`。雲端已跑 geom；缺密封 → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 屏後 follow-on lags＝{3,4,6,8,12}；真屏要密封 bar＋wave。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_multi_lag_ptis_return_crosscorr_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_multi_lag_ptis_return_crosscorr_htf_v1.py`

---

## 設計（第一性原理）

| 項 | 鎖死 |
|---|---|
| 特徵 | 既有 PTIS（PTIS_WIN=24；PERM_H H1=12／H4=6） |
| 互相關 | 滾動窗內 PTIS[t] ↔ r[t+k]，**k=PRIMARY_LAG=2** |
| 點解 ≠ PTISRC | PTISRC＝同指數窗 pearson；本族＝**前瞻 lag≥2** 衰減結構 |
| 24 格 | 4 市 × H1／H4 × Fade／With／Both；lag 固定＝2 |
| Follow-on | lag∈{3,4,6,8,12} 另票；唔塞入第一格 |
| 閘 | 同 IS-stable；cost×1.5；oil_mass=0；唔放寬 |

## 紅線

ENABLE=false；禁假跑；禁重開 PTIS climax／PTISARC PAUSE；可宣稱維持 ≈0.2782%/日。


---

## 本機就緒核對（2026-12-11 香港時間 UTC+8）

Worker：DESKTOP-PKSLKH3。密封 bar＋wave **就緒**，但全屏 runner **未接線** → SCREEN_NOT_WIRED（WIRE_FAIL；唔假跑 24 格）。  
可宣稱維持 PTISRC ≈0.2782%/日；ENABLE=false。隊列喺 MLPTIS 硬停（HHSO 同樣未接線）。
