# 權益風險倍數重校（PTISRC 可宣稱＋W33 凍核）— 2026-12-11

整理時間：2026-12-11 13:30（香港時間 UTC+8）  
性質：**紙倉／本金幾何重校**（≠ 日賺已成、≠ ENABLE、≠ 放寬閘、≠ CTC 假跑）  
**ENABLE=false**；禁假槓桿；期望≠保證；CTC 本機密封 **FAIL 0／22**（#336／證 #366；lift=0）。  
PR：https://github.com/a6cow1631/a6cow/pull/337（stacked on #336）· branch `cursor/equity-risk-scale-ptisrc-recalib-37fa`

---

## 一句

**凍核 W33 仍係 0.0846%/日 → @$10k ≈$8.46／日；可宣稱袖疊 PTISRC ≈0.2782%/日 → @$10k ≈$27.82／日。日賺 500／1000 喺 PTISRC 要權益 ≈$180k／$359k（W33 仍要 ≈$591k／$1.18M）。三年倍數：W33≈1.90×、PTISRC≈8.17×；距 100×／200× 仍差 ≈2.20×／2.53×——加本唔補倍數缺口。**

---

## 0）紅線

| 紅線 | 本輪 |
|---|---|
| ENABLE／AllowSend=false | 守 |
| 生產 8% MDD 不改 | 守（40% 只研究檔） |
| 禁假槓桿湊本金／湊日％ | 守（會計用密封／可宣稱權益日率） |
| CTC 唔雲端假跑／唔放寬閘 | 守 |
| 期望≠保證；success_claim=false | 守 |

---

## 1）兩條針

| 針 | 日率 | 來源 | 角色 |
|---|---:|---|---|
| **W33 凍核** | **0.0846%/日** | 產品核 EUR／XAU／XAG M5；cost×1.5 | 唯一可交付核 |
| **PTISRC 可宣稱** | **≈0.2782%/日** | perm-temp-impact-share×r 袖疊 session_order OOS | 研究可宣稱；PASS_BELOW 0.61% |

EquityRiskScale 只放大 `risk_fraction` 預算（seed=$10k；步進＋25% 權益 → δ=+0.25；產檔 8%／研檔 40%）；**唔**把日率「算高」。

---

## 2）@$10k 期望日利

| 針 | @$10k 期望日利 | 距日賺 $500 | 距日賺 $1000 |
|---|---:|---:|---:|
| W33 | **$8.46** | $491.54 | $991.54 |
| PTISRC | **$27.82** | $472.18 | $972.18 |

---

## 3）日賺 500／1000 所需權益

| 目標日利 | W33 需權益 | PTISRC 需權益 | W33／PTISRC |
|---:|---:|---:|---:|
| $500 | **$591,017** | **$179,710** | ≈3.29× |
| $1000 | **$1,182,033** | **$359,420** | ≈3.29× |

@$10k 恆定日率複利到「日利=$500 所需權益」：

| 針 | →$500 權益約交易日 | ≈年（÷252） | →$1000 |
|---|---:|---:|---|
| W33 | 4,824 | 19.1 | 5,644 日／22.4 年 |
| PTISRC | 1,038 | **4.1** | 1,210 日／**4.8** 年 |

**讀法：** PTISRC 把日薪舞台由約 $59萬／$118萬 拉近到約 **$18萬／$36萬**；$10k 仍只係種子。加本唔等於三年百倍。

---

## 4）三年 100×／200× 缺口（756 交易日）

| 針 | 3y 倍數（恆定日率） | vs 100×（需≈0.61%/日） | vs 200×（需≈0.70%/日） |
|---|---:|---:|---:|
| W33 0.0846% | ≈**1.90×** | 缺口 ≈**7.22×** | ≈**8.31×** |
| PTISRC 0.2782% | ≈**8.17×** | 缺口 ≈**2.20×** | ≈**2.53×** |

`success_claim_3y_100x=false`；`success_claim_3y_200x=false`。

---

## 5）本機下一層隊列（2026-12-11 23:22 HKT 更新）

1. **`close-to-close-return-crosscorr-htf`（CTC σ×r）** — **本機密封真屏完成**：FAIL **0／22**（宣告 24；runtime skip 2）；ortho base≈0.2565%/日；lift=0；**唔抬邊**；證／成績見 [PR #366](https://github.com/a6cow1631/a6cow/pull/366) · `docs/local-return-ctcrc-queue-sealed-results-2026-12-11.md`；scaffold 仍 #336  
2. **下一：`close-to-close-abs-return-crosscorr-htf`（ctc × |r|）** — CTC 屏後本機最短未暫停非同構  
3. **其後** — 第一性原理揀下一最短未暫停非同構層（古典 OHLC-vol×r 格大致完；HL／Parkinson／ABD 已 SKIP）；禁重開暫停族；禁假槓桿  

可宣稱仍 **PTISRC ≈0.2782%/日**（本紙倉重校不變）。ENABLE=false。

---

## 6）Evidence

- `research/evidence/equity_risk_scale_ptisrc_recalib_2026_12_11/`
- Runner：`lib/a6research/scripts/run_equity_risk_scale_ptisrc_recalib_v1.py`
- 單元測：`lib/a6port/tests/test_equity_risk_scale.py`（10／10）
