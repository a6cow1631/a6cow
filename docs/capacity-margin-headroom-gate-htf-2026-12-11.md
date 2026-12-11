# 容量／保證金 headroom 閘 — capacity-margin-headroom-gate-htf — 2026-12-11

整理時間：2026-12-11 17:05（香港時間 UTC+8）  
性質：**L4b 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-444；父 AC-131；先 AC-443／PR#362  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**CMHG＝free-margin／capacity headroom 閘；風險↑前 ALLOW／THROTTLE／FREEZE_NEW；唔 mint 日率、唔把 gap_x 當日％。**

---

## 0）點解唔同構

| 對照 | 點解 ≠ |
|---|---|
| hub A／B upgrade headroom | A／B＝claimable→0.61% 缺口會計；CMHG＝保證金容量閘 |
| ERS | ERS＝權益 DD 改 risk_budget$；CMHG＝margin ratio 閘 |
| SORS | SORS＝時段 risk$ 順序；CMHG＝保證金／容量 |
| MSER | MSER＝跨源對帳 freeze；CMHG＝margin／capacity |

`hub-headroom-gap-as-day-rate-htf` 已 SKIP；唔實作假槓桿表親。

---

## 1）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `capacity-margin-headroom-gate-htf`（碼 **CMHG**） |
| min_free_margin_ratio | 0.35 → FREEZE_NEW |
| throttle 帶 | free＜0.50 或 capacity＜0.35 → THROTTLE（scale 0.5） |
| OrderSend／ENABLE | **永遠 false** |
| 真帳戶 | 真 broker free-margin → `BLOCKED_SELF_HOSTED` |

## 2）紅線

ENABLE=false；唔假跑；gap_x≠日率；success_claim*=false；claimable 維持 ≈0.2782%/日。
