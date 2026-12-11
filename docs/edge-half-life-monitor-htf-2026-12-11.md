# 邊半衰期監察 — edge-half-life-monitor-htf — 2026-12-11

整理時間：2026-12-11 16:40（香港時間 UTC+8）  
性質：**L2 鎖名（設計 only）**  
碼：**EHL**  
**ENABLE=false**；**唔 mint 日率**。

## 一句

**監察可宣稱邊喺 OOS／滾動窗衰減有幾快——診斷層，唔係新入場 σ。**

前置：多 passer／CTCRC 真屏後先實作 runner。而家只鎖名，避免空轉重開 PAUSE。

紅線：success_claim*=false；禁把半衰期「優化」成假邊。
