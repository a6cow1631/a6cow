# 百倍所需厚邊搜尋 — close-to-open-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 14:06:39（香港時間 UTC+8）  
Tracker：父 **AC-131**（上游 CTORC PR#345）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CTORC（σ×signed r）**；**≠ OTCRC／OTCARC**；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**族 `close-to-open-abs-return-crosscorr-htf`（CTOARC：σ=`|ln(O_t/C_{t−1})|` × |r|）幾何 `NOT_ISOMORPHIC`。雲端缺密封 → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 古典 OHLC-vol×{r,|r|} 格（CTC／OTC／CTO；HL SKIP）已完；下一可行動＝本機密封 `close-to-close-return-crosscorr-htf` 24 格（PR#336），其後第一性原理揀層。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_close_to_open_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_close_to_open_abs_return_crosscorr_htf_v1.py`  
geom sha256：`14adbc8c4b83c99e38cf2fdb393a4e9c06bec8dac79d25aacc7c8135e67fd157`  
summary sha256：`7365c74a14634e2aaaca176341b9165c392bfb50071f430785d0267ad4c3a9fd`  
handoff sha256：`f06885160a75dc004cc5291349dd26d8ded4a988ae05d7d946960c07d15d1595`
