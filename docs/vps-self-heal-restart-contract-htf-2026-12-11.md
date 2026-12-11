# VPS 自癒重啟契約 — vps-self-heal-restart-contract-htf — 2026-12-11

整理時間：2026-12-11 17:05（香港時間 UTC+8）  
性質：**L4b 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-444；父 AC-131；先 AC-443／PR#362  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**VSHC＝DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER 完整重啟契約（uptime／ops）；唔 mint 日率、唔開 ENABLE。**

---

## 0）點解唔同構

| 對照 | 點解 ≠ |
|---|---|
| hub self_heal_heartbeat | heartbeat＝stale→heal_intent 旗；VSHC＝完整狀態機 |
| KSLD | KSLD＝severity 停機階梯；VSHC＝重啟路徑 |
| MSER | MSER＝跨源 $ 對帳 freeze；VSHC＝重啟後 reconcile 閘 |

`self-heal-heartbeat-rename-htf` 已 SKIP；唔實作改名表親。

---

## 1）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `vps-self-heal-restart-contract-htf`（碼 **VSHC**） |
| 相位 | NOMINAL→DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER |
| OrderSend／ENABLE | **永遠 false** |
| 真 VPS | 真故障注入 → `BLOCKED_SELF_HOSTED` |

## 2）紅線

ENABLE=false；唔假跑；唔把 heartbeat 改名當新機制；success_claim*=false；claimable 維持 ≈0.2782%/日。
