# 百倍所需厚邊搜尋 — open-to-close-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11（香港時間 UTC+8）  
Tracker：父 **AC-131**（上游 OTCRC PR#343）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ OTCRC（σ×signed r）**；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**族 `open-to-close-abs-return-crosscorr-htf`（OTCARC：σ=`|ln(C/O)|` × |r|）幾何 `NOT_ISOMORPHIC`。雲端缺密封 → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 下一最短未暫停非同構＝`close-to-open-return-crosscorr-htf`（隔夜／close-to-open σ=`|ln(O_t/C_{t−1})|` × r）。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_open_to_close_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_open_to_close_abs_return_crosscorr_htf_v1.py`  
geom sha256：`17548fbd78392d409e9cdf526eebf2b0807edcc24bab5288dfcce3f30db9dbd5`  
summary sha256：`49bcfac623f870b87607be79c59f299047e00a1113cfbf2d9647d801a85901d1`  
handoff sha256：`8d2c272c084aa2fe2644f68a1fecd91d0c97fa4f06d5eb2c754d8d8af0578c58`
