# 百倍所需厚邊搜尋 — close-to-close-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：**AC-417**（父 **AC-131**）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ABD／Parkinson／QRSRC／HL／log-range**；**≠ MEIARC／MEIRC**；**≠ ROSATARC／ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ RSRC realized**；**≠ HGRC／HGARC**；**≠ HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／已暫停族／假槓桿**。

**族 close-to-close-return-crosscorr-htf（CTCRC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 22（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_close_to_close_return_crosscorr_htf_2026_12_10/`  
Run（本機）：`python lib/a6research/scripts/run_close_to_close_return_crosscorr_htf_v1.py`  
PR：https://github.com/a6cow1631/a6cow/pull/336（base on #335 ABD；GitHub stack 已滿）


---

## 本機密封真屏（2026-12-11 23:22–23:23 香港時間 UTC+8）

Worker：DESKTOP-PKSLKH3 / C:\workspace\a6cow；隊列：scripts/local_return_ctcrc_queue.ps1。  
**ENABLE=false**；AllowSend=false；閘唔放寬；禁假槓桿；success_claim*=false。

| 項 | 值 |
|---|---|
| 結果 | **FAMILY_EXHAUSTED / FAIL**（唔報成功） |
| IS-stable 過閘 | **0／已掃 22**（宣告 24） |
| 日率（ortho base 維持） | **≈0.2565%/日**（lift_vs_base_oos=0） |
| 可宣稱 | **仍 PTISRC ≈0.2782%/日**（本族**唔抬邊**） |
| 距 0.61% | ≈2.20×（相對可宣稱）／≈2.38×（相對 ortho base） |
| summary sha256 | 44a0baf18ca482af7cd6484f55b94ae80818a347513113f2dbf6ec1f4ed3cd3e |
| handoff sha256 | 6879c10abd6062171deee2a74801d7d2c1fb8268b64db6dbb7dfbf70ddfb5183 |
| Evidence | 
esearch/evidence/thick_edge_close_to_close_return_crosscorr_htf_2026_12_10/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
