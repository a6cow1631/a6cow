# 百倍所需厚邊搜尋 — close-to-close-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：**AC-419**（父 **AC-131**）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CTCRC（σ×signed r）**；**≠ ABD／Parkinson／QRSRC／HL／log-range**；**≠ MEIARC／MEIRC**；**≠ ROSATARC／ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ RSRC realized**；**≠ HGRC／HGARC**；**≠ HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／已暫停族／假槓桿**。

**族 close-to-close-abs-return-crosscorr-htf（CTCARC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 24（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_close_to_close_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機，CTCRC 之後）：`python lib/a6research/scripts/run_close_to_close_abs_return_crosscorr_htf_v1.py`  
PR：https://github.com/a6cow1631/a6cow/pull/339（stack on #337 ERS；base CTCRC #336）  
geom sha256：`86270cfdb256581299b480f1376a175299702c3d052c1d0e661045893975e669`  
summary sha256：`50132044930f9251b16e54ce3ab635380828f8a0f1cac29c35e3e51bb9723b9a`  
handoff sha256：`071083d86b0729d6c4b0defb51eed4ebedda8bad79ffaa114a8d99a6742c1674`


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
| summary sha256 | eaba2ad0c0bea97f6e16554b01facfc1323a1b53b2481bef7159a21155d17541 |
| handoff sha256 | 35b0e8fe477df8b5ea0887f182a0b67ccf305216d6e3492d95721365ef24efe8 |
| Evidence | 
esearch/evidence/thick_edge_close_to_close_abs_return_crosscorr_htf_2026_12_11/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
