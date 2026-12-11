# L4 機制層雲端 scaffold — 2026-12-11

整理時間：2026-12-11 16:55（香港時間 UTC+8）  
Tracker：**AC-443**（父 **AC-131**；先 **AC-441／PR#361**）  
Branch：`cursor/l4-mechanism-cloud-6615`（stack on PR#361 tip）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑 24 格；雙軌日率唔相加。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；`can_hub_alone_reach_0p61=false`。  
`success_claim*=false`。

Evidence：`research/evidence/l4_mechanism_cloud_pack_2026_12_11/`  
Summary sha256：`bb87ac6c62b1d18928b6836392f7765a29514e4325e0a66581e4f9ccee8eecbc`  
狀態：`L4_MECHANISM_CLOUD_SCAFFOLD_COMPLETE`

---

## 1）人話：做咗咩

Self-hosted 離線都唔停——喺 L3（PRBA／EDSG／ECWA／CEBT）之後，雲端推 **L4 非同構機制層**（組合／運維／風險路徑；唔 mint 日率）：

1. **SORS** Session 順序風險編排（≠ SESSION_RANGE_PAUSE 入場）  
2. **KSLD** Kill-switch 階梯 dry-run（≠ ERS／hub DD ladder）  
3. **PSIA** 紙上浸泡完整審計（≠ DPS／SURV）  
4. **MSER** 多源權益對帳→RISK_FREEZE（≠ hub sync 改名）  
5. **SKIP 5 個同構表親**（唔開格）：session-range reopen／ORB rename≅SESSION_RANGE_PAUSE、ERS-DD-as-kill、heartbeat rename、hub-headroom→日率假槓桿  
6. **鎖名下一刀 L4b**：**VSHC**（VPS 自癒重啟契約）、**CMHG**（容量／保證金 headroom 閘）

全部 24 格標 **`BLOCKED_SELF_HOSTED`**；唔假抬邊。

---

## 2）L4 表

| 層 | 名 | 碼 | 雲端 |
|---|---|---|---|
| L4#12 | session-order-risk-sequencer | SORS | scaffold＋測 |
| L4#13 | kill-switch-ladder-dryrun | KSLD | dry-run 煙測 |
| L4#14 | paper-soak-integrity-auditor | PSIA | smoke＋測 |
| L4#15 | multi-source-equity-reconcile-freeze | MSER | smoke＋測 |
| L4b#16 | vps-self-heal-restart-contract | VSHC | → AC-444 scaffold |
| L4b#17 | capacity-margin-headroom-gate | CMHG | → AC-444 scaffold |

主推下一刀（有 bar 後）仍係 **CTCRC 隊列頭**；雲端主產物係 L4＋SKIP。

---

## 3）點解唔重開 PAUSE／唔撞 L1–L3

- session-range／ORB 入場變體 → **SKIP**（唔實作）  
- ERS DD 當 kill → **SKIP≅hub DD ladder**  
- heartbeat 改名 → **SKIP**；完整 VSHC 留 L4b  
- SORS／KSLD／PSIA／MSER＝組合／運維／風險路徑，唔產新微結構 σ  

---

## 4）邊啲仍等本機

| 項 | 狀態 |
|---|---|
| 密封 Exness M5 100k＋CTCRC→… | `BLOCKED_SELF_HOSTED` |
| SORS 密封多時段風險書 | 同上 |
| KSLD 真運維 severity | 同上 |
| PSIA 真紙上浸泡帶 | 同上 |
| MSER 真 broker／paper／ledger | 同上 |
| VSHC／CMHG scaffold | L4b 鎖名 |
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
PYTHONPATH=lib python3 -m unittest a6port.tests.test_l4_mechanism_cloud
PYTHONPATH=lib python3 lib/a6research/scripts/run_l4_mechanism_cloud_pack_v1.py
```

---

## 7）三句收束

1. 雲端已推到 **L4＝SORS／KSLD／PSIA／MSER**，另 SKIP 5 個同構表親；VSHC／CMHG 鎖名。  
2. **唔重開 PAUSE**；可宣稱針唔郁（≈0.2782%/日）。  
3. **真抬邊仍要本機密封 bar**——先 CTCRC。
