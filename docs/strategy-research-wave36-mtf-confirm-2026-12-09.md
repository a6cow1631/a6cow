---
cursor:
  subagentId: "bc-7e9e155e-8b2c-51ec-ac7c-9554e99ee3d4"
---

# 第三十六波 · 族 D mtf-confirm（H1 過濾＋M15 入場）真 bar — 2026-12-09

整理時間：2026-12-09 20:20（香港時間 UTC+8）  
Tracker：**AC-136**（父 **AC-131**）  
誰做：本機 self-hosted `bc-7e9e155e-8b2c-51ec-ac7c-9554e99ee3d4`（DESKTOP-PKSLKH3；`C:\workspace\a6cow`）  
講法：繁中人話  
性質：**RESEARCH_ONLY 研究線族 D 真 bar** — **≠ 正式 G-PORT**、**≠ 生產閘**、**≠ virgin 密封 bar**  
**生產 Portfolio MDD 8% 硬閘一字不改**；**EA／LOCKFILE／EVENTS 唔放寬**；**ENABLE=false**；**AllowSend=false**  
**oil_mass=0**。期望≠保證。粗面板 ≠ 密封。

---

## 一句

**用戶 GO 解除 `RESEARCH_LINE_PAUSE` 後，族 D `mtf-confirm` 開跑前鎖 `declared_n=189`（21 市×9 規格；NZDUSD 無成本鍵＝未掃），真 bar 掃齊 189／189，IS 穩過閘＝2（皆 JP225）。摺入＋W33 穩態三、凍結 W30、cost×1.5：聯合＝0、密封＝0；最佳×1.5 p50≈14.1k（低過 W33 去油≈18.9k）。`FAMILY_EXHAUSTED=true`。`success_claim=false`。唔報十萬。下一：族 E `session-orb-htf`。**

狀態：`D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL`。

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
| R8 | 未三閘同時過唔報十萬；唔事後加格 | **守** |

---

## 0.1）本機 Demo／紙浸（短記；唔當研究成功）

| 項 | 值 |
|---|---|
| MT5 | 已連；login **277892818**；server **Exness-MT5Trial5**；demo |
| G-DEMO | `counting_active=true`；`planned_end_ts_hk=2026-12-23 01:37:33`；`g_demo_pass=false`；每線 deals≈2／closed≈1（遠低於 30） |
| ENABLE／AllowSend | **false／false**（狀態檔同本實驗） |
| 紙上浸泡 | Task `A6PaperSoakTick` 仍 Ready；evidence 目錄已唔喺位／health 最後寫喺 02:38（香港）— **只記現況，唔當研究成功** |

---

## 1）對齊上游

| 項 | 值 |
|---|---|
| 計劃 | `docs/research-line-true-edge-plan-2026-12-09.md` §5 族 D；§3 閘；§6.1 停損 |
| 幾何缺口 | `docs/research-line-geometric-gap-2026-12-09.md`（E1–E3 後暫停；本票解除） |
| E1／E2／E3 | 皆 `FAMILY_EXHAUSTED`；IS 穩＝0；禁事後加格 |
| W33 | 穩態去油 ×1.5≈**18.9k** |
| 本實驗問題 | H1 SMA 方向過濾＋M15 prior-N 突破，能否出 IS 穩線並抬高去油摺入地板 |

---

## 2）開跑前鎖定

| 項 | 鎖死值 |
|---|---|
| 族 | `mtf-confirm`：完成小時嘅 H1 close vs SMA(h1_sma) 定方向；M15 只喺同向先准 prior-N 突破入場 |
| 數據 | 本地 M5 cache → 重採樣 M15；H1 bias 由 M15 小時桶合成；`force_fetch=false`；live a6cost |
| 搜尋網格 | h1_sma∈{20,50,100}；m15_n∈{16,32,48} → **9** 規格 |
| 常數（唔搜） | ATR=14；stop=`max(2×ATR,成本地板)`；RR=2.0；time_stop=m15_n；每 UTC 日最多一單 |
| 市 | W34 非油 22 候選；有效 **21**（NZDUSD 無成本鍵→未掃）；油三排除 |
| `declared_n` | **189**（先寫 `declared_scope.json` 先跑） |
| 線閘 | n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50 |
| 摺入 | 過閘最多 3 本＋W33 穩態三；過程凍結 W30（DEG0.33／TAP0.30／FL0.28／R5%／S0.87／VS=1） |

---

## 3）閘結果（真 bar）

| 本 | n_is | e_is | e_oos | is_ratio | oos_keep | 過閘 |
|---|---:|---:|---:|---:|---:|---|
| JP225-MTFCONF-H1S20-M15N48-RR2p0 | 259 | 0.0702 | 0.0408 | ≥0.60 | ≥0.50 | **是** |
| JP225-MTFCONF-H1S50-M15N48-RR2p0 | 249 | 0.0670 | 0.0371 | ≥0.60 | ≥0.50 | **是** |
| 其餘 187 本 | — | — | — | — | — | **否** |
| 合計 | — | — | — | — | — | **2／189** |

失敗標籤計次（一本可多標）：`e_is_nonpos` 170；`e_oos_nonpos` 174；`e_is_knife` 8；`oos_keep` 13；`is_ratio` 12。

最近差（未准入）：JP225 H1S100-M15N48（is_ratio≈0.597，差 0.003）；其餘刀鋒／IS≪OOS。

讀法：有 IS 穩線，但**全部係日經**；未抬跨市分散。

---

## 4）摺入／密封／抗壓

| 項 | 結果 |
|---|---|
| 摺入執行 | **是**（2 passer＋W33 穩態三；凍結 W30；oil_mass=0） |
| 最佳摺入 | `stable3_plus_mtf_confirm_eq2` |
| 基線 p50 | ≈23.5k |
| cost×1.5 p50 | ≈**14.1k** |
| `joint_stress_pass` | **false**（0） |
| `seal_core_pass` | **false**（0） |
| 對照 W33 去油≈18.9k | **未抬**（14.1k < 18.9k） |

---

## 5）族停損（§6.1）

| 旗 | 值 |
|---|---|
| `FAMILY_EXHAUSTED` | **true** |
| 原因 | `declared_scope_complete` ∧ `joint_stress_fail_and_best_x15_not_above_w33_deoil(14087.9<=18900)` |
| 禁 | 事後加 h1／m15／市；禁改 E1／E2／E3 |
| 下一 | **族 E `session-orb-htf`**（同票續跑） |
| `success_claim` | **false** |
| `upgrade_shiwan_claim` | **false** |

---

## 6）證據路徑

| 產物 | 路徑 |
|---|---|
| 宣告 | `C:\workspace\a6cow\research\evidence\wave36_mtf_confirm_2026_12_09\declared_scope.json` |
| 摘要 | `…\wave36_mtf_confirm_summary.json` |
| 手遞 | `…\wave36_mtf_confirm_handoff.json` |
| 線證據 | `…\lines\*_evidence.json` |
| runner | `lib/a6research/scripts/run_wave35_mtf_confirm_v1.py` |

---

## 7）閘旗總表

| 閘 | 結果 |
|---|---|
| 開跑前宣告寫死 | **過**（189） |
| 真 bar 掃完宣告 | **過**（189／189） |
| `line_pass`（IS 穩） | **過**（2） |
| `joint_stress_pass` | **唔過** |
| `seal_core_pass` | **唔過** |
| oil_mass=0 | **守** |
| `success_claim` | **false** |

---

**RESEARCH_ONLY。族 D：宣告 189、掃 189、IS 穩 2、摺入×1.5≈14.1k＜W33 18.9k → FAMILY_EXHAUSTED；success_claim=false；唔報十萬。oil_mass=0。唔改生產 8%。ENABLE=false。AllowSend=false。期望≠保證。下一：session-orb-htf。**

*完。*
