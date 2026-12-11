# 百倍所需厚邊搜尋 — close-to-close-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:50（香港時間 UTC+8）  
Tracker：**AC-417**（父 **AC-131**）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ABD／Parkinson／QRSRC／HL／log-range**；**≠ MEIARC／MEIRC**；**≠ ROSATARC／ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ RSRC realized**；**≠ HGRC／HGARC**；**≠ HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／已暫停族／假槓桿**。

**族 `close-to-close-return-crosscorr-htf`（CTCRC）幾何 `NOT_ISOMORPHIC`（ctc σ=|ln(C_t/C_{t−1})| ≠ HL/log-range ≠ OHLC-vol）。雲端缺密封 Exness M5 100k ＋ wave pyc → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 本機 `C:\workspace\a6cow` 上線後跑真屏；下一最短層（屏後）＝`close-to-close-abs-return-crosscorr-htf`（ctc σ × |r|）。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_close_to_close_return_crosscorr_htf_2026_12_10/`  
Run（本機）：`python lib/a6research/scripts/run_close_to_close_return_crosscorr_htf_v1.py`  
PR：https://github.com/a6cow1631/a6cow/pull/336（base on #335 ABD；GitHub stack 已滿）
