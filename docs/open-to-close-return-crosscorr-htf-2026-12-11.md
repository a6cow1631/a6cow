# 百倍所需厚邊搜尋 — open-to-close-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：父 **AC-131**（上游 ABD-abs SKIP PR#342；Park-abs #341；QRSARC #340）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**揀層：** HL-abs 格經 QRSARC scaffold ＋ Parkinson-abs／ABD-abs SKIP 完；最短未暫停非同構＝開盤至收盤 σ。

**族 open-to-close-return-crosscorr-htf（OTCRC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 24（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_open_to_close_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_open_to_close_return_crosscorr_htf_v1.py`

geom sha256：`8c7b884b8358ca360c4b46f51c169f5f828420693ad9a7c838640617f6305dec`
summary sha256：`b8daab21053cac43249f068a1c58bda29e9ac65ff08d4b53ac7af71c3c2add5d`
handoff sha256：`bb33df6c35d46098b321d3a0f9a53d5db610f135eb6b0bd0d840f5e8690afece`

PR：https://github.com/a6cow1631/a6cow/pull/343（stack on #342 ABD-abs）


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
| summary sha256 | 79d6fee2057cd42599a5ace7ed5e92433be81e1e6295e5c5f95e5b755ae5923b |
| handoff sha256 | 4b6fb87128b90f05b141deecdbfc606f3f2bf8f9e3767145e0ebef58c064f70c |
| Evidence | 
esearch/evidence/thick_edge_open_to_close_return_crosscorr_htf_2026_12_11/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
