# 百倍所需厚邊搜尋 — close-to-open-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 14:00:27（香港時間 UTC+8）  
Tracker：父 **AC-131**（上游 OTCARC PR#344）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ OTCRC／OTCARC（open-to-close）**；**≠ CTCRC／CTCARC**；**≠ ABD／Parkinson／QRSRC／QRSARC**；**≠ paused／假槓桿**。

**族 `close-to-open-return-crosscorr-htf`（CTORC：σ=`|ln(O_t/C_{t−1})|` × signed r）幾何 `NOT_ISOMORPHIC`。雲端缺密封 → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 下一最短未暫停非同構＝`close-to-open-abs-return-crosscorr-htf`（隔夜 σ × |r|）。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_close_to_open_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_close_to_open_return_crosscorr_htf_v1.py`  
geom sha256：`adb1775ef64c228360dfa7f19cc62cd03132cf80d7c8f85245200878ef2bc7f7`  
summary sha256：`27a8930bdf3575ba7ffec8022890b13a0ff813befdbdf86b002d27948f5d836c`  
handoff sha256：`203ee23bd50b3a001ea99d8b2da7a9023e40b5dab852edda5b0fcb12afdd9a93`
