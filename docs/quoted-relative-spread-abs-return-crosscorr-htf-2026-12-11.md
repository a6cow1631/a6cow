# 百倍所需厚邊搜尋 — quoted-relative-spread-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
Tracker：**AC-420**（父 **AC-131**）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ QRSRC（Q×signed r）**；**≠ Parkinson／ABD×r（已 SKIP≅QRSRC）**；**≠ ESRC／RSRC／ES−RS**；**≠ CTCRC／CTCARC**；**≠ GK／YZ／RS／Meilijson**；**≠ paused／假槓桿**。

**揀層：** 古典 OHLC-vol×{r,|r|} 已耗盡；CTC×r／×|r| scaffold 等本機；HL-range×r 已由 QRSRC 耗盡（Park／ABD SKIP）；**HL-range×|r| 係最短未暫停非同構缺口** → 本族。

**族 quoted-relative-spread-abs-return-crosscorr-htf（QRSARC）本機密封 Exness M5 100k 真屏完：IS-stable 過閘 0／已掃 24（宣告 24）→ FAMILY_EXHAUSTED。ortho base≈0.2565%/日維持（lift=0）；**唔抬邊**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈2.20×。ENABLE=false；success_claim*=false。※ 唔報成功。**

BLOCKER：無（本機密封已跑；結果＝FAIL 0 過閘）
Evidence：`research/evidence/thick_edge_quoted_relative_spread_abs_return_crosscorr_htf_2026_12_11/`  
Run（本機）：`python lib/a6research/scripts/run_quoted_relative_spread_abs_return_crosscorr_htf_v1.py`  
PR：https://github.com/a6cow1631/a6cow/pull/340（stack on #339 CTCARC）  
geom sha256：`701ca9ac6d7eec57255e214463ab1798d6b3ecaa7536faaa65e9d554be486970`  
summary sha256：`9645451c67840328f77733b41373cd2b013ad343c3fee5a344668d64b87e8d20`  
handoff sha256：`1a2edc959a9262a80c98b53e126f2a5f2ef29c377c6c963ceb94e85a946dbb18`

## 本機上線最短未暫停非同構隊列

1. CTCRC 24 格（PR#336）— 等本機  
2. CTCARC 24 格（PR#339）— 等本機  
3. QRSARC 24 格（本 PR）  
4. Parkinson-abs／ABD-abs — 預期 `FAMILY_SKIPPED_ISOMORPHIC`（≅QRSARC）  
5. 第一性原理下一層（例：open-to-close σ×r）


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
| summary sha256 | 28d5e0ec6ee54a033c095b3834df613762713767058eccbe24bfc5b797d3844f |
| handoff sha256 | a331760b2a01a74b754d4e5c62e8d99e0e5eafc225b2060bfe93a7aacf281bbb |
| Evidence | 
esearch/evidence/thick_edge_quoted_relative_spread_abs_return_crosscorr_htf_2026_12_11/ |
| 隊列總證 | 
esearch/evidence/local_return_ctcrc_unblock_2026_12_11/ |
