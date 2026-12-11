# 無密封 bar 可宣稱抬邊地圖 — 2026-12-11

整理時間：2026-12-11 17:15（香港時間 UTC+8）  
Tracker：**AC-446**（父 **AC-131**；接 **AC-445／PR#364** tip）  
Branch：`cursor/no-bar-claimable-lift-map-0c44`（stack on PR#364）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑 24 格；禁發明 L5 運維殼當抬邊。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.611% ≈ **2.20×**；`success_claim*=false`。

Evidence：`research/evidence/no_bar_claimable_lift_map_2026_12_11/`  
狀態：`NO_BAR_CLAIMABLE_LIFT_MAP_SEALED_ZERO`

---

## 一句判決

**無——喺冇本機密封 Exness M5 100k＋wave 之下，誠實抬可宣稱日率路徑＝0。**

---

## 0）硬結論

| 項 | 值 |
|---|---|
| 雲端可執行、誠實抬可宣稱 %/日 路徑數 | **0** |
| Hub／L2–L4b 運維殼抬邊空間 | **0×**（已收口；唔再開 L5 殼當日率） |
| 下一真抬邊 | **本機密封 bar＋wave → CTCRC 隊列真屏** |
| 可宣稱 | **≈0.2782%/日**（唔郁） |
| ENABLE／AllowSend | **false** |
| success_claim* | **false** |
| 假跑／公開 CSV 頂替 | **禁止** |

---

## 1）物理原因（點解係零）

1. **可宣稱日率＝密封 OOS 微結構邊**（硬閘下），唔係風險預算、袖權重、uptime、保證金閘嘅代數結果。  
2. **Hub／運維槓桿**（ERS scale、SURV 權重、OSSO、VSHC、CMHG、heartbeat、sync…）只改 **risk$／權重／凍結／復機** → 物理上 **0×** 抬 %/日。  
3. **仍可能動針嘅非同構邊族**（CTCRC→…→MLPTIS、PXC）一律要 **密封 Exness M5 OHLC＋wave runtime** 先計 σ、先真屏 24 格。  
4. **本雲端環境**：密封 npz **0／4**；wave 探測模組缺失；**唔准** Dukascopy／公開 CSV 頂替。  
5. **PAUSE 族禁重開**；同構表親 **SKIP**；槓桿／scale／gap_x 扮日率＝**SKIP**。  

→ 無 bar 下誠實雲端可執行抬邊路徑數＝**0**。

---

## 2）候選庫存分類

分類碼：`needs_local_bars`｜`needs_other_data`｜`hub_only_0x`｜`PAUSE_forbidden`｜`isomorphic_SKIP`

### 2.1 `needs_local_bars`（唯一可能動可宣稱針；雲端全不可跑）

| 碼 | 族 | 狀態 | 資料 |
|---|---|---|---|
| CTCRC | close-to-close × r | `BLOCKED_SELF_HOSTED` | 密封 M5＋wave |
| CTCARC | ctc × \|r\| | 同上 | 同上 |
| QRSARC | quoted-relative-spread × \|r\| | 同上 | 同上 |
| OTCRC／OTCARC | open-to-close × r／\|r\| | 同上 | 同上 |
| CTORC／CTOARC | close-to-open × r／\|r\| | 同上 | 同上 |
| MLPTIS | multi-lag PTIS（lag≥2） | 同上 | 同上 |
| HHSO | holding-horizon stack-opt | 同上 | 二階成本；≪2.20×；唔 mint 0.61 |
| PXC | PTIS×CTC 特徵交互 | `FROZEN_AWAIT_CTCRC` | 要 CTC 真屏（本身要 bar） |

**雲端 `cloud_executable_now=false`；抬邊若只靠雲＝0×。**

### 2.2 `needs_other_data`（非 bar；仍 0× 日率）

| 碼 | 要咩 | 點解唔抬日率 |
|---|---|---|
| LocalAccountEquityFeed | 本機 MT5 AccountInfo | 權益 feed ≠ 微結構 σ |
| CEBT_LIVE | 真帳戶帶 | 階段過渡；唔 mint %/日 |
| VSHC_LIVE | VPS 故障注入 | uptime；0× |
| CMHG_LIVE | 券商保證金 | 凍結／節流；0× |
| MSER_LIVE | 多源對帳 | RISK_FREEZE；0× |

本環境：**上述真 feed 全部冇**；即使有，亦 **唔改可宣稱日率**。

### 2.3 `hub_only_0x`（雲端可 scaffold／煙測；日率 0×）

ERS、SURV、OSSO、DPS、EHL、PRBA、EDSG、ECWA、CEBT、SORS、KSLD、PSIA、MSER、VSHC、CMHG、hub_ops（DD／session／heartbeat／sync）。  
**已收口至 L4b；唔發明 L5 殼當抬邊。**

### 2.4 `PAUSE_forbidden`（節錄；完整見 preferences）

`EDGE_LIFT_PAUSE`、日曆／session-range／bar-pattern／meanrev／缺口／MP／OHLC 幾何／跨市殘差／高階矩／衝擊份額／量符號格／價差格／GK／YZ／RS／Meilijson／**PTIS 格已 PAUSE（可宣稱針 hold）**……  
**禁重開微變填假邊。**

### 2.5 `isomorphic_SKIP`（唔開格；唔當 0／24）

HL／log-HL／GK-oc-free ≅ QRSRC／QRSARC；PTIS lag1 改名 ≅ PTISRC／PTISARC；OSSO 軟閘改名；ERS／hub gap 扮日率；HCW／session-range 重開；heartbeat 改名……

---

## 3）雲端可用性實證（本輪）

| 探針 | 結果 |
|---|---|
| `run_local_return_ctcrc_queue_v1.py --preflight-only` | `RUNBOOK_SEALED_AWAITING_LOCAL_BARS`；gaps＝npz＋wave |
| `check_sealed_lfs_readiness_v1.py` | `GAPS_REMAIN`；bars 0／4；`tree_config_ready=true` |
| 開邊隊列 summary（CTCRC…HHSO） | 全部 `BLOCKED_SELF_HOSTED`；`screen_ran≠true` |
| MLPTIS runner | `THICK_EDGE_MLPTIS_BLOCKED_SELF_HOSTED`；唔假跑 |
| `build_no_bar_claimable_lift_map()` | `cloud_executable_claimable_lift_path_count=0`；`verdict=ZERO` |

**結論：冇「有真數據、雲端可跑、誠實抬可宣稱日率」嘅候選可 scaffold 成真屏——全部證不可用。**

---

## 4）PTISRC 袖資料契約（可宣稱針從邊嚟）

| 項 | 鎖死 |
|---|---|
| 特徵 | perm-temp-impact-share（PTIS）× 有號回報互相關 |
| 市 | EURUSD／GBPUSD／XAUUSD／XAGUSD |
| Bar | 密封 Exness M5 100k npz（sha 見返機劇本） |
| Runtime | wave `LOAD_ORDER`＋cost_screen＋is_stable |
| 成本 | Exness params ×1.5；oil_mass=0 |
| 可宣稱 OOS | **≈0.2782%/日**（`PASS_BELOW_0P61`；格已 PAUSE hold） |

產品核 W33 **0.0846%/日** ≠ 研究可宣稱；**禁相加**。

---

## 5）唯一解阻（唔係雲端再寫殼）

```powershell
cd C:\workspace\a6cow
agent worker start
powershell -ExecutionPolicy Bypass -File .\scripts\local_return_ctcrc_queue.ps1
```

核對密封 sha＋wave → **CTCRC** 真 24 格 → 隊列；閘壞即停；**永遠唔 ENABLE**。

---

## 6）紅線

- 唔 ENABLE；唔 OrderSend  
- 唔假跑 24 格；唔放寬閘  
- 唔發明 L5 運維殼當日率抬升  
- 唔重開 PAUSE；唔把 SKIP 當 0／24  
- 唔用槓桿／scale／gap_x 當日率  
- `success_claim*=false` 直至另票密封抗壓  

---

## 7）三句收束

1. **無 bar＝無誠實抬可宣稱日率路徑（0）。**  
2. 雲端再 scaffold 運維／權重殼＝**0×**；唔做 L5。  
3. 下一真抬邊只得：**本機密封 Exness M5＋wave → CTCRC 隊列**；可宣稱仍 ≈0.2782%/日。
