# L3 機制層雲端 scaffold — 2026-12-11

整理時間：2026-12-11 16:55（香港時間 UTC+8）  
Tracker：**AC-441**（父 **AC-131**；先 **AC-440／PR#360**）  
Branch：`cursor/l3-mechanism-cloud-d44d`（stack on PR#360 tip）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑 24 格；雙軌日率唔相加。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；`can_hub_alone_reach_0p61=false`。  
`success_claim*=false`。

Evidence：`research/evidence/l3_mechanism_cloud_pack_2026_12_11/`  
Summary sha256：`7c2abe068fe312dac8d25697b4078ba349c06263db4c4b357f49c1c1701bfe2d`  
狀態：`L3_MECHANISM_CLOUD_SCAFFOLD_COMPLETE`

---

## 1）人話：做咗咩

Self-hosted 離線都唔停——喺 L2（OSSO／DPS／EHL）之後，雲端推 **L3 非同構機制層**：

1. **PRBA** 組合風險預算分配（濃度硬頂／多樣性軟底；≠ ERS／RVB／OSSO）  
2. **EDSG** 邊衰減陳舊閘（≠ 日曆 PAUSE；EHL 可行動閘）  
3. **ECWA** 執行成本牆自適應（≠ HCW 入場；≠ HHSO 持倉期）  
4. **CEBT** 小強權益帶 S0↔S1 滯後 dry-run（≠ 1k ERS 階梯）  
5. **SKIP 5 個同構表親**（唔開格）：MSCT≅OSSO、OSSO soft rename、日曆閘≅THICK_EDGE_CALENDAR_PAUSE、HCW 入場重開、ERS→日率假槓桿  

全部 24 格標 **`BLOCKED_SELF_HOSTED`**；唔假抬邊。

---

## 2）L3 表

| 層 | 名 | 碼 | 雲端 |
|---|---|---|---|
| L3#8 | portfolio-risk-budget-allocator | PRBA | scaffold＋測 |
| L3#9 | edge-decay-staleness-gate | EDSG | scaffold＋測 |
| L3#10 | execution-cost-wall-adaptive | ECWA | scaffold＋測 |
| L3#11 | cockroach-equity-band-transition-s0-s1 | CEBT | dry-run 煙測 |

主推下一刀（有 bar 後）仍係 **CTCRC 隊列頭**；雲端主產物係 L3＋SKIP。

---

## 3）點解唔重開 PAUSE／唔撞 L1／L2

- 日曆入場變體 → **SKIP**（唔實作 EDCG）  
- MSCT／OSSO soft → **SKIP≅OSSO**（唔再開 corr 表親）  
- HCW 入場重開 → **SKIP**；改 ECWA post-entry  
- PRBA／CEBT＝組合／階段協議，唔產新微結構 σ  

---

## 4）邊啲仍等本機

| 項 | 狀態 |
|---|---|
| 密封 Exness M5 100k＋CTCRC→… | `BLOCKED_SELF_HOSTED` |
| PRBA 多 passer 密封書 | 同上 |
| EDSG 密封 OOS 半衰期 | 同上 |
| ECWA 密封成交帶 | 同上 |
| CEBT LocalAccountEquityFeed | scaffold／等本機 |
| agent worker start | self-hosted OFFLINE |

---

## 5）紅線複核

| 旗 | 值 |
|---|---|
| ENABLE／AllowSend | **false** |
| success_claim／3y_100x | **false** |
| fake_24_cell | **false** |
| day_rates_summed | **false** |
| gate_relaxed | **false** |
| claimable | **≈0.2782%/日** |

---

## 6）測試

```bash
PYTHONPATH=lib python3 -m unittest a6port.tests.test_l3_mechanism_cloud
PYTHONPATH=lib python3 lib/a6research/scripts/run_l3_mechanism_cloud_pack_v1.py
```

---

## 7）三句收束

1. 雲端已推到 **L3＝PRBA／EDSG／ECWA／CEBT**，另 SKIP 5 個同構表親。  
2. **唔重開 PAUSE**；可宣稱針唔郁（≈0.2782%/日）。  
3. **真抬邊仍要本機密封 bar**——先 CTCRC。
