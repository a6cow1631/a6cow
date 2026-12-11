# 百倍所需厚邊搜尋 — close-to-open-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：父 **AC-131**（上游 OTCARC PR#344）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ OTCRC／OTCARC（open-to-close）**；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**族 close-to-open-return-crosscorr-htf（CTORC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 24（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_close_to_open_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_close_to_open_return_crosscorr_htf_v1.py`  
geom sha256：`adb1775ef64c228360dfa7f19cc62cd03132cf80d7c8f85245200878ef2bc7f7`  
summary sha256：`27a8930bdf3575ba7ffec8022890b13a0ff813befdbdf86b002d27948f5d836c`  
handoff sha256：`203ee23bd50b3a001ea99d8b2da7a9023e40b5dab852edda5b0fcb12afdd9a93`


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
| summary sha256 | 597874a18dda167aba682fc4b0966283d0a1393a281b53209aff16c91c27becf |
| handoff sha256 | b8e8579aae4453b6f5788578c07085bda7ef49c067673ecad47140088a23d6c3 |
| Evidence | 
esearch/evidence/thick_edge_close_to_open_return_crosscorr_htf_2026_12_11/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
