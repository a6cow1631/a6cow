# 百倍所需厚邊搜尋 — open-to-close-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11（香港時間 UTC+8）  
Tracker：父 **AC-131**（上游 ABD-abs SKIP PR#342；Park-abs #341；QRSARC #340）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**揀層：** HL-abs 格經 QRSARC scaffold ＋ Parkinson-abs／ABD-abs SKIP 完；最短未暫停非同構＝開盤至收盤 σ。

**族 `open-to-close-return-crosscorr-htf`（OTCRC：σ=`|ln(C/O)|` × signed mid r）幾何 `NOT_ISOMORPHIC`（≠ CTC close-to-close；≠ HL-range）。雲端缺密封 → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 屏後下一＝`open-to-close-abs-return-crosscorr-htf`（OTC × |r|）。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_open_to_close_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_open_to_close_return_crosscorr_htf_v1.py`

geom sha256：`8c7b884b8358ca360c4b46f51c169f5f828420693ad9a7c838640617f6305dec`
summary sha256：`b8daab21053cac43249f068a1c58bda29e9ac65ff08d4b53ac7af71c3c2add5d`
handoff sha256：`bb33df6c35d46098b321d3a0f9a53d5db610f135eb6b0bd0d840f5e8690afece`

PR：https://github.com/a6cow1631/a6cow/pull/343（stack on #342 ABD-abs）
