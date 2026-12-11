# 下一機制雲端推進 — 2026-12-11

整理時間：2026-12-11 16:45（香港時間 UTC+8）  
Tracker：**AC-440**（父 **AC-131**）  
Branch：`cursor/next-mechanism-cloud-39c6`（stack on PR#359 headroom tip）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑 24 格；雙軌日率唔相加。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；`can_hub_alone_reach_0p61=false`。  
`success_claim*=false`。

Evidence：`research/evidence/next_mechanism_cloud_pack_2026_12_11/`  
Summary sha256：`13ff96143759039ffb02fd5e8929883515a34d2f75d82c4e01ffdf90e5685da1`  
狀態：`NEXT_MECHANISM_CLOUD_PUSH_COMPLETE`

---

## 1）人話：做咗咩

Self-hosted 離線都唔停手——喺 **OHLC 回報互相關隊列（CTCRC→…）全 BLOCKED** 之後，雲端推咗下一層機制：

1. **鎖死 L2 機制層**（唔重開 PAUSE）：**OSSO**（正交袖疊加）、**DPS**（回撤路徑存活）、**EHL**（邊半衰期監察；只鎖名）。  
2. **加深 L1**：PTISRC trades 紙上 **survivability 煙測**；**PXC** scaffold 硬凍等 CTCRC；MLPTIS／HHSO 維持 blocked 標記。  
3. **SKIP 2 個同構表親**（唔開格）：lag=1 PTIS×r／×|r| rename ≅ PTISRC／PTISARC。  
4. **收緊返機路徑**：LFS readiness 一鍵核對＋autostart 備註／cmd stub（對齊 sealed-bar checklist 缺口）。

---

## 2）下一層叫咩

| 層 | 名 | 碼 | 雲端 |
|---|---|---|---|
| L1#1 | multi-lag-ptis-return-crosscorr | MLPTIS | `BLOCKED_SELF_HOSTED` |
| L1#2 | pass-below-sleeve-reweight-survivability | SURV | trades smoke OK |
| L1#3 | feature-interaction-ptis-x-ctc | PXC | `FROZEN_AWAIT_CTCRC` |
| L1#4 | holding-horizon-cost-wall-stack-opt | HHSO | `BLOCKED_SELF_HOSTED` |
| **L2#5** | **orthogonal-sleeve-stack-optimizer** | **OSSO** | scaffold＋測 |
| **L2#6** | **drawdown-path-survivability** | **DPS** | trades smoke OK |
| **L2#7** | **edge-half-life-monitor** | **EHL** | 鎖名 only |

**主推下一刀（有 bar 後）仍係 CTCRC 隊列頭**；雲端主產物係 L2＋SKIP＋返機就緒。

---

## 3）點解唔重開 PAUSE

- preferences 內微結構／日曆／bar／衝擊份額…已 0／24 或 PASS_BELOW≪0.61。  
- 正仿射／改名／截斷同構 → **直接 SKIP**（本輪 PTIS lag1 rename），唔假跑、唔當 0／24。  
- 下一層要嘅係 **非同構機制**（多滯後、袖權重、持倉期、組合閘、路徑存活）——唔係再微變舊 σ。

---

## 4）邊啲仍等本機

| 項 | 狀態 |
|---|---|
| 密封 Exness M5 100k npz＋wave LOAD_ORDER | **缺**（readiness=`GAPS_REMAIN`） |
| Git LFS track／pack 上傳 | 要本機 |
| `agent worker start` | self-hosted OFFLINE |
| CTCRC→CTCARC→QRSARC→OTC／CTO 24 格 | `BLOCKED_SELF_HOSTED` |
| MLPTIS／HHSO／PXC 真屏 | 同上／等 CTC |
| DPS 24 情景書 | `BLOCKED_SELF_HOSTED` |

返機最短：見 `docs/local-return-to-run-autostart-2026-12-11.md`＋`check_sealed_lfs_readiness_v1.py`。

---

## 5）紅線複核

| 旗 | 值 |
|---|---|
| ENABLE／AllowSend | **false** |
| success_claim／3y_100x | **false** |
| fake_24_cell | **false** |
| day_rates_summed | **false** |
| gate_relaxed | **false** |

---

## 6）三句收束

1. 雲端已推到 **L2＝OSSO／DPS／EHL**，仲加咗 SURV trades 煙測同 PXC 凍核。  
2. **唔重開 PAUSE**；同構表親 SKIP；可宣稱針唔郁。  
3. **真抬邊仍要本機密封 bar**——就緒腳本已寫明缺口，返機先 CTCRC。
