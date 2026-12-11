# 百倍所需厚邊搜尋 — quoted-relative-spread-abs-return-crosscorr-htf — 2026-12-11

整理時間：2026-12-11 13:52（香港時間 UTC+8）  
Tracker：**AC-420**（父 **AC-131**）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ QRSRC（Q×signed r）**；**≠ Parkinson／ABD×r（已 SKIP≅QRSRC）**；**≠ ESRC／RSRC／ES−RS**；**≠ CTCRC／CTCARC**；**≠ GK／YZ／RS／Meilijson**；**≠ paused／假槓桿**。

**揀層：** 古典 OHLC-vol×{r,|r|} 已耗盡；CTC×r／×|r| scaffold 等本機；HL-range×r 已由 QRSRC 耗盡（Park／ABD SKIP）；**HL-range×|r| 係最短未暫停非同構缺口** → 本族。

**族 `quoted-relative-spread-abs-return-crosscorr-htf`（QRSARC＝Q=(H−L)/M × |r|）幾何 `NOT_ISOMORPHIC`（≠ QRSRC；≠ CTC；正尺度下 Parkinson-abs／ABD-abs 預期之後 SKIP≅本族）。雲端缺密封 Exness M5 100k ＋ wave pyc → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。**

BLOCKER：`BLOCKED_SELF_HOSTED`  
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
