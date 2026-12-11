# 百倍所需厚邊搜尋 — open-to-close-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：父 **AC-131**（上游 OTCRC PR#343）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ OTCRC（σ×signed r）**；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**族 open-to-close-abs-return-crosscorr-htf（OTCARC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 24（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_open_to_close_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_open_to_close_abs_return_crosscorr_htf_v1.py`  
geom sha256：`17548fbd78392d409e9cdf526eebf2b0807edcc24bab5288dfcce3f30db9dbd5`  
summary sha256：`49bcfac623f870b87607be79c59f299047e00a1113cfbf2d9647d801a85901d1`  
handoff sha256：`8d2c272c084aa2fe2644f68a1fecd91d0c97fa4f06d5eb2c754d8d8af0578c58`


---

## 本機密封真屏（2026-12-11 23:22–23:23 香港時間 UTC+8）

Worker：DESKTOP-PKSLKH3 / C:\workspace\a6cow；隊列：scripts/local_return_ctcrc_queue.ps1。  
**ENABLE=false**；AllowSend=false；閘唔放寬；禁假槓桿；success_claim*=false。

| 項 | 值 |
|---|---|
| 結果 | **FAMILY_EXHAUSTED / FAIL**（唔報成功） |
| IS-stable 過閘 | **0／已掃 24**（宣告 24） |
| 日率（ortho base 維持） | **≈0.2565%/日**（lift_vs_base_oos=0） |
| 可宣稱 | **仍 PTISRC ≈0.2782%/日**（本族**唔抬邊**） |
| 距 0.61% | ≈2.20×（相對可宣稱）／≈2.38×（相對 ortho base） |
| summary sha256 | a00cc8234ec57efb34fb7602e0f1260a30738269adf1b2698fc86f2be5837056 |
| handoff sha256 | d872390753c0abcf02a883ba183e438f4f24c4aef77ed90260d7e1f6fcb1e63c |
| Evidence | 
esearch/evidence/thick_edge_open_to_close_abs_return_crosscorr_htf_2026_12_11/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
