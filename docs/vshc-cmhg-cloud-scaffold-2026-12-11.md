# L4b VSHC／CMHG 雲端 scaffold — 2026-12-11

整理時間：2026-12-11 17:05（香港時間 UTC+8）  
Tracker：**AC-444**（父 **AC-131**；先 **AC-443／PR#362**）  
Branch：`cursor/vshc-cmhg-cloud-2efe`（stack on PR#362 tip）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑 24 格；雙軌日率唔相加。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；`can_hub_alone_reach_0p61=false`。  
`success_claim*=false`。

Evidence：`research/evidence/l4b_vshc_cmhg_cloud_pack_2026_12_11/`  
Summary sha256：`2ef57fa0a9cef820121448d1e3fb2dad653f41df320a2c94fed1ea5cdc4479e0`  
狀態：`L4B_VSHC_CMHG_CLOUD_SCAFFOLD_COMPLETE`

---

## 1）人話：做咗咩

接 L4（SORS／KSLD／PSIA／MSER）鎖名之後，雲端落實 **L4b 兩支非同構運維／風險閘**（唔 mint 日率）：

1. **VSHC** VPS 自癒重啟契約：DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER（≠ heartbeat 改名）  
2. **CMHG** 容量／保證金 headroom 閘：ALLOW／THROTTLE／FREEZE_NEW（≠ hub A／B gap_x 當日率）

**SKIP 同構表親唔重開**（heartbeat rename／hub-headroom→日率／session-range reopen）。  
全部真屏標 **`BLOCKED_SELF_HOSTED`**；唔假抬邊。

---

## 2）L4b 表

| 層 | 名 | 碼 | 雲端 |
|---|---|---|---|
| L4b#16 | vps-self-heal-restart-contract | VSHC | scaffold＋dry-run 煙測 |
| L4b#17 | capacity-margin-headroom-gate | CMHG | scaffold＋單元／煙測 |

主推下一刀（有 bar 後）仍係 **CTCRC 隊列頭**。

---

## 3）點解唔 mint 日率／唔重開 PAUSE

- VSHC＝uptime／restart ops；唔產 σ、唔抬 claimable  
- CMHG＝margin／capacity freeze／throttle；gap_x≠日％  
- 唔重開任何 `*_PAUSE`；唔實作 isomorphic cousins  

---

## 4）邊啲仍等本機

| 項 | 狀態 |
|---|---|
| 密封 Exness M5 100k＋CTCRC→… | `BLOCKED_SELF_HOSTED` |
| VSHC 真 VPS 故障注入 | 同上 |
| CMHG 真 broker free-margin | 同上 |
| agent worker start | self-hosted OFFLINE |

---

## 5）紅線複核

| 旗 | 值 |
|---|---|
| ENABLE／AllowSend | **false** |
| success_claim／3y_100x | **false** |
| fake_24_cell | **false** |
| day_rates_summed／minted | **false** |
| gate_relaxed | **false** |
| claimable | **≈0.2782%/日** |

---

## 6）測試

```bash
PYTHONPATH=lib python3 -m unittest a6port.tests.test_l4b_vshc_cmhg_cloud
PYTHONPATH=lib python3 lib/a6research/scripts/run_l4b_vshc_cmhg_cloud_pack_v1.py
```

---

## 7）三句收束

1. 雲端已落實 **L4b＝VSHC／CMHG** scaffold＋煙測；唔重開 PAUSE／SKIP 表親。  
2. **唔 mint 日率**；可宣稱針唔郁（≈0.2782%/日）。  
3. **真抬邊仍要本機密封 bar**——先 CTCRC。
