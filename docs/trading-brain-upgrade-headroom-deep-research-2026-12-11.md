# 交易大腦升級空間 — 第一性原理深研 — 2026-12-11

整理時間：2026-12-11 15:50（香港時間 UTC+8）  
性質：**密封深研報告**（雲端；**無 bar；唔假跑 24 格**）  
對齊：S0–S5 中樞 · B1–B5 DryRun · ERS · $1k cockroach · PTISRC gate · 正交掛鈎 · ENABLE latch  
**ENABLE=false**；AllowSend=false；OrderSend 永不實盤；期望≠保證。  
`success_claim=false`；`success_claim_capital_scale=false`；`success_claim_3y_100x=false`。

Evidence：`research/evidence/trading_brain_upgrade_headroom_2026_12_11/`  
Headroom summary sha256：`cc0842a492afb21ffe1d37567de5f61d3af6451994f3cff879a23029deaa0014`  
Hub-ops summary sha256：`604aa88e1aad116a94a5fa13fe619089d711ca25772589df5ab9563e1ac36f92`  
狀態：`TRADING_BRAIN_UPGRADE_HEADROOM_RESEARCH_COMPLETE`

---

## 1）人話判決（先講清楚）

**大腦功能空間：樂觀。**  
中樞要做嘅編排／階段／風控／存活／對賬／閂鎖，雲端已大部分收口；剩低嘅係殼補齊同本機換 feed——**唔係再發明邊**。

**邊／數學空間：悲觀（對 0.61%/日）。**  
可宣稱針仍係 **PTISRC ≈0.2782%/日**；目標平滑 **≈0.611%/日**（三年≈100×）缺口約 **2.20×**。  
**大腦單獨印唔出呢個缺口**——ERS scale、袖權重、持倉期、heartbeat 全部唔改密封／可宣稱日率。

雙軌禁混加：產品核 **W33 0.0846%/日** ≠ 研究可宣稱 **PTISRC ≈0.2782%/日**；**禁止** W33+PTISRC 相加。

---

## 2）庫存：大腦而家有咩

| 塊 | 狀態 | 證據／碼 |
|---|---|---|
| **S0–S5 階段表** | 鎖死絕對權益；服務兩句成功 | `trading_brain.CAPITAL_STAGES` |
| **pre-S0／$1k 帶** | equity＜$10k → `stage_band=pre_S0_seed`（表唔改） | `stage_band_label`；本輪補齊 |
| **BrainTick** | 凍核＋ERS＋等權＋DryRun KPI | `build_brain_tick` v1.3 |
| **B1 PaperEquityFeed** | 紙權益日循環；拒真倉 | `paper_equity_feed.py` |
| **B2 MQH mirror** | JSON 鏡像；禁 OrderSend | `BrainTickB2MqhMirror.mqh` |
| **B3 PTISRC gate** | 仍可宣稱先 emit；否則 suppress | ≈0.2782%/日鏡像 |
| **B4 正交掛鈎** | 袖權重＋HHSO；禁日率寫／加總 | ＋本輪 `SURV_RECOVERY` |
| **B5 ENABLE latch** | ENABLE／AllowSend／OrderSend 硬 false | 親簽≠開倉 |
| **ERS** | `risk_fraction×equity×scale`；產 8%／研 40% | scale≠日率 |
| **$1k cockroach** | RESEARCH_40 + seed=$1000 對稱縮放 | 契約已 assert |
| **hub_ops 殼** | DD ladder／session 日程／heartbeat／多源同步 | 本輪雲端收口 |

骨架旗：`BRAINTICK_B1B5_SKELETON_COMPLETE`（上游 B5）。

---

## 3）剩低大腦工程（唔係 vibes；具體缺口）

### 3.1 本輪已收口（無 bar 可做）

| 項 | 做咗咩 |
|---|---|
| pre-S0 標籤 | `$1k` 唔再 silently 當鎖 S0 帶；報 `pre_S0_seed` |
| DD ladder 註解 | 由 ERS 檔抽出 rung；只動 risk_budget$ |
| Cross-market schedule 殼 | 三時段槽位；`routing_enabled=false` |
| Self-heal heartbeat | stale＞300s → heal_intent；唔開倉 |
| Multi-source sync | freeze／ERS／equity 對鐘；desync 標 issues |
| SURV_RECOVERY | MDD 連續下降 N 步 → 偏穩袖權重；唔抬日率 |
| Headroom pack | 第一性原理證據界；禁 vibes % |

### 3.2 仍欠／半接（雲端可選 vs 本機）

| 項 | 狀態 |
|---|---|
| `LocalAccountEquityFeed` ← 真 AccountInfo | scaffold 有；要本機終端 |
| 特徵交互權重 PTIS×CTC | 設計鎖；**要 CTC 真屏** → `BLOCKED_SELF_HOSTED` |
| HHSO 24 格 | overlay 有；屏 `BLOCKED_SELF_HOSTED` |
| Survivability 真屏／trades 回放 | 紙路徑有；密封屏要 bar |
| 親簽後 AllowSend 路徑 | **刻意唔**喺 B5 內打開 |

---

## 4）升級空間表（證據界；分 Hub vs Edge）

### 4.1 Hub（大腦功能）

| 槓桿 | 而家 | 物理／數學界 | 可唔可以抬日率？ | 對可宣稱針可信抬升 |
|---|---|---|---|---|
| Regime budget | `CORE_ONLY` 殼 | 只凍核三市；禁第四市 | 否 | **0×** |
| DD ladder | 產 6→8%；研 30→40% | scale∈[0.5,3]；HARD_STOP 停新開 | 否（只改 risk$） | **0× 日率**；risk$ 最多 ×3 |
| Cross-market schedule | `SESSION_PAUSED` | routing 關 | 否 | **0×**（未解暫停） |
| Self-heal heartbeat | dry-run heal | 只復機／對賬 | 否 | **0×**（uptime） |
| Multi-source sync | 契約 | desync≠pnl | 否 | **0×** |
| Feature interaction weights | 設計 | 要 CTC 過閘 | 僅當邊過閘 | **unknown；BLOCKED** |
| Holding-horizon HHSO | B4 overlay | Tight/Base/Wide TS；≠HCW 重開入場 | 二階成本 | **≪2.20×**；無密封宣稱 |
| Survivability reweight | B4＋RECOVERY | 30→40% 縮；硬停 40% | 否（保命） | **0× mint**；保路徑 |

### 4.2 Edge（邊／數學）

| 針 | 日率 | 3y 倍數（756 交易日） | 距 0.61% |
|---|---:|---:|---:|
| 產品 W33 | **0.0846%/日** | ≈1.90× | ≈7.2× |
| 可宣稱 PTISRC | **≈0.2782%/日** | ≈8.17× | ≈**2.20×** |
| 目標 100×／3y | **≈0.611%/日** | 100× | — |

**開住、仍可能動針嘅隊列**（全部 `BLOCKED_SELF_HOSTED`；未跑 24 格；唔發明結果）：

| 碼 | 族 | 備註 |
|---|---|---|
| CTCRC | close-to-close × r | 解阻後隊列頭 |
| CTCARC | ctc × \|r\| | CTCRC 後 |
| QRSARC | quoted-relative-spread × \|r\| | ≠ QRSRC SKIP |
| OTCRC／OTCARC | open-to-close × r／\|r\| | |
| CTORC／CTOARC | close-to-open × r／\|r\| | |
| MLPTIS | multi-lag PTIS | ≠ lag-1 PTISRC |
| HHSO | holding-horizon stack-opt | 二階成本；唔當 0.61 主路徑 |

**PAUSE 已封空間（節錄；完整見 preferences）：**  
calendar／session-range／bar-pattern／meanrev-stat／opening-gap／MP daytype／bar-ohlc-geom／calendar-open-liq／cross-residual-iso／higher-moment-jump／`EDGE_LIFT_PAUSE`（封印 B）／衝擊份額幾何／報價時序／成交等待／規模矩／到達強度／量符號互相關格……——**禁重開微變填假邊**。

---

## 5）硬句：大腦單獨去唔到 0.611%/日

**Hub-only 喺而家可宣稱針下嘅最大可信日率 = PTISRC ≈0.2782%/日（唔再高）。**

- ERS `max_scale=3` 放大嘅係 **每單風險美元**，唔係日％。  
- Survivability／HHSO／heartbeat／sync **零日率 mint**。  
- 因此：`can_hub_alone_reach_0p61 = false`。  
- @$10k×PTISRC → 期望日利 ≈$27.82；日賺 $500／$1000 仍要權益 ≈$180k／$359k。  
- 三年倍數 ≈8.17× ≪ 100×——缺口仍要 **密封邊抬升**。

---

## 6）下一步建造序（雲端而家 vs 本機）

| 序 | 項 | 邊度 | 狀態 |
|---:|---|---|---|
| 1 | hub_ops＋headroom＋pre-S0＋SURV_RECOVERY（本 PR） | 雲端 | **DONE** |
| 2 | LFS 密封 Exness M5 100k＋wave runtime | 本機 | `BLOCKED_SELF_HOSTED` |
| 3 | CTCRC 真 24 格 | 本機 | `BLOCKED_SELF_HOSTED` |
| 4 | CTCARC→QRSARC→OTC／CTO | 本機 | `BLOCKED_SELF_HOSTED` |
| 5 | MLPTIS／survivability 回放／HHSO 24 格 | 本機 | `BLOCKED_SELF_HOSTED` |
| 6 | PaperEquityFeed → LocalAccountEquityFeed | 本機 | scaffold |
| 7 | 親簽後 AllowSend（B5 外路徑） | 人 | 等待 |

**唔做：** 假跑 24 格；放寬閘；混加雙軌；用 scale 扮日率；重開 PAUSE 族；BrainTick 自開 ENABLE。

---

## 7）success_claim 旗

| 旗 | 值 |
|---|---|
| `success_claim` | **false** |
| `success_claim_capital_scale` | **false** |
| `success_claim_3y_100x` | **false** |
| `capability_claim_100x_3y` | **false** |
| `ENABLE`／`AllowSend` | **false** |
| `fake_24_cell` | **false** |

---

## 8）三句收束

1. **中樞工程樂觀收口**——編排／風控／存活／閂鎖可雲端做完；唔再靠 vibes 百分比。  
2. **邊空間悲觀**——0.2782%→0.611% 仍約 2.20×；要本機密封真屏。  
3. **大腦印唔出 0.61%/日**；最大可信仍係而家可宣稱針，直至有過閘邊抬升。
