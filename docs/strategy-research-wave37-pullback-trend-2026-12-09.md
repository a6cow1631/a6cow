---
cursor:
  subagentId: "bc-f1507d02-c16f-5c25-bc5d-8f90fb182ed7"
---

# 第三十七波 · 族 G pullback-trend（HTF 趨勢＋LTF 回撤入場）真 bar — 2026-12-09

整理時間：2026-12-09 20:25（香港時間 UTC+8）  
Tracker：**AC-137**（父 **AC-131**）  
誰做：本機 self-hosted `bc-f1507d02-c16f-5c25-bc5d-8f90fb182ed7`（`C:\workspace\a6cow`）  
講法：繁中人話  
性質：**RESEARCH_ONLY 研究線族 G 真 bar** — **≠ 正式 G-PORT**、**≠ 生產閘**  
**生產 Portfolio MDD 8% 硬閘一字不改**；**EA／LOCKFILE／EVENTS 唔放寬**；**ENABLE=false**；**AllowSend=false**  
**oil_mass=0**。期望≠保證。

---

## 一句

**Wave37 解除 DEF 暫停後，族 G `pullback-trend` 開跑前鎖 `declared_n=252`（21 市×12 規格；NZDUSD 無成本鍵＝未掃），真 bar 掃齊 252／252，IS 穩過閘＝0。冇摺入。`FAMILY_EXHAUSTED=true`。`success_claim=false`。唔報十萬。下一：族 H `range-meanrev-htf`。**

狀態：`G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO`。

---

## 0）紅線自檢

| # | 紅線 | 本實驗 |
|---|---|---|
| R1 | ENABLE=false／AllowSend=false | **守** |
| R2 | 生產 8% LOCKFILE／EVENTS 不改 | **守** |
| R3 | 抗壓∧密封未同時過 → 唔升級「十萬已成」 | **守** |
| R4 | 期望≠保證 | **守** |
| R5 | RESEARCH_ONLY ≠ 生產規則 | **守** |
| R6 | 真 bar；`force_fetch=false`；唔假造槓桿 | **守** |
| R7 | 主針 oil_mass=0；油三排除 | **守** |
| R8 | 未三閘同時過唔報十萬；唔事後加格；唔重跑 D／E／F | **守** |

---

## 1）對齊上游

| 項 | 值 |
|---|---|
| 計劃 | `docs/research-line-true-edge-plan-2026-12-09.md` §3 閘／§6 停損 |
| 幾何缺口 | `docs/research-line-geometric-gap-update-def-2026-12-09.md`（D／E／F 後再暫停；本票解除） |
| D／E／F | 皆 `FAMILY_EXHAUSTED`；禁事後加格／禁重跑 |
| 機制差異 | **唔同** mtf-confirm：唔係高時框過濾即 prior-N 突破，而係等回撤至均線／ATR 帶再順勢 reclaim |

---

## 2）開跑前鎖定

| 項 | 鎖死值 |
|---|---|
| 族 | `pullback-trend`：完成 HTF close vs SMA 定勢；LTF 回撤入 MA±pb·ATR 後 reclaim 入場 |
| 數據 | 本地 M5 → 重採樣 M15／H1；`force_fetch=false`；live a6cost |
| 時框組合 | H1→M15；H4→H1；H4→M15（3） |
| 搜尋網格 | ma∈{20,50}；pb_atr∈{0.5,1.0} → **12** 規格 |
| 常數（唔搜） | ATR=14；stop=`max(2×ATR,成本地板)`；RR=2.0；每 UTC 日最多一單 |
| 市 | 非油 22 候選；有效 **21**（NZDUSD 無成本鍵→未掃） |
| `declared_n` | **252**（先寫 `declared_scope.json`） |
| 線閘 | n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50 |

---

## 3）閘結果（真 bar）

| 量 | 值 |
|---|---:|
| 宣告 | 252 |
| 已掃 | 252 |
| 跑時跳過 | 0 |
| IS 穩過閘 | **0** |
| 摺入聯合 | 0（無 passer） |
| 密封核心 | 0 |
| 最佳×1.5 | 無 |

`FAMILY_EXHAUSTED=true`（§6.1：宣告完成 ∧ 零過閘）。

---

## 4）旗

| 旗 | 值 |
|---|---|
| line_pass | false |
| joint_stress_pass | false |
| seal_core_pass | false |
| success_claim | **false** |
| upgrade_shiwan_claim | false |
| oil_mass | 0 |

---

## 5）證據

- `C:\workspace\a6cow\research\evidence\wave37_pullback_trend_2026_12_09\`
- 手遞：`wave37_pullback_trend_handoff.json`
- 日誌：`wave37_pullback_trend_2026_12_09_run.log`

*完。*
