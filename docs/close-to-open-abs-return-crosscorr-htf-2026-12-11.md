# 百倍所需厚邊搜尋 — close-to-open-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：父 **AC-131**（上游 CTORC PR#345）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CTORC（σ×signed r）**；**≠ OTCRC／OTCARC**；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**族 close-to-open-abs-return-crosscorr-htf（CTOARC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 24（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_close_to_open_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_close_to_open_abs_return_crosscorr_htf_v1.py`  
geom sha256：`14adbc8c4b83c99e38cf2fdb393a4e9c06bec8dac79d25aacc7c8135e67fd157`  
summary sha256：`7365c74a14634e2aaaca176341b9165c392bfb50071f430785d0267ad4c3a9fd`  
handoff sha256：`f06885160a75dc004cc5291349dd26d8ded4a988ae05d7d946960c07d15d1595`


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
| summary sha256 | cbd3a8e08f66897b3d9e18bedac1a785700ff3837ec16e7310a537b8987e98fe |
| handoff sha256 | 27fc9884edb10652746055af27220da51d590706a0404ac6cfc6306c276d7810 |
| Evidence | 
esearch/evidence/thick_edge_close_to_open_abs_return_crosscorr_htf_2026_12_11/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
