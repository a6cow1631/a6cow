# 百倍所需厚邊搜尋 — close-to-close-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 13:46（香港時間 UTC+8）  
Tracker：**AC-419**（父 **AC-131**）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CTCRC（σ×signed r）**；**≠ ABD／Parkinson／QRSRC／HL／log-range**；**≠ MEIARC／MEIRC**；**≠ ROSATARC／ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ RSRC realized**；**≠ HGRC／HGARC**；**≠ HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／已暫停族／假槓桿**。

**族 `close-to-close-abs-return-crosscorr-htf`（CTCARC）幾何 `NOT_ISOMORPHIC`（ctc σ=|ln(C_t/C_{t−1})| × |r| ≠ CTCRC σ×r ≠ HL/log-range ≠ OHLC-vol）。雲端缺密封 Exness M5 100k ＋ wave pyc → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。※ 本機 `C:\workspace\a6cow` 上線後最短未暫停非同構隊列：① CTCRC 24 格（PR#336）→ ② 本族 CTCARC 24 格 → ③ 格完後第一性原理揀下一最短層（古典 close-to-close／OHLC-vol×{r,|r|} 格大致完；HL／Parkinson／ABD 已 SKIP）。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_close_to_close_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機，CTCRC 之後）：`python lib/a6research/scripts/run_close_to_close_abs_return_crosscorr_htf_v1.py`  
PR：https://github.com/a6cow1631/a6cow/pull/339（stack on #337 ERS；base CTCRC #336）  
geom sha256：`86270cfdb256581299b480f1376a175299702c3d052c1d0e661045893975e669`  
summary sha256：`50132044930f9251b16e54ce3ab635380828f8a0f1cac29c35e3e51bb9723b9a`  
handoff sha256：`071083d86b0729d6c4b0defb51eed4ebedda8bad79ffaa114a8d99a6742c1674`
