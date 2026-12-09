---
cursor:
  subagentId: "bc-0c8fcafb-ac89-577d-96da-afc0d7cd3ea0"
---

# 超短支線成本缺口報告（U1／U2／U3 後）— 2026-12-09

整理時間：2026-12-09 21:12（香港時間 UTC+8）  
性質：**ULTRASHORT_LINE_PAUSE** — ≠ 十萬、≠ ENABLE  

---

## 一句

**超短高頻喺 live a6cost×1.5 下未交出 IS 穩正邊。U1 缺 M1 真 bar；U2／U3 高成交次數但仍成本後期望為負。缺口係「每跳成本 > 訊號」而非未開夠槓桿。`$1000` 可行性喺多數 FX 粗估可過，但無邊可乘。禁用滿倉／VS&lt;1／油溢價續命。**

---

## 事實表

| 族 | 結果 |
|---|---|
| U1 | `no_m1_cache_force_fetch_false` → 未掃即停（守紅線唔拉 bar） |
| U2 | 144 本；n_is 常 >1500；e_is 全負 |
| U3 | 48 本；時段閘唔救成本 |

`ULTRASHORT_LINE_PAUSE=true`。`success_claim=false`。

---

## 下一動（需用戶／協調員新票）

1. 准拉取／備齊 **M1 cache** 後重開 U1（仍 `force_fetch` 政策要明示）  
2. 或改成本模型／只掃點差極窄窗（仍要先宣告；唔放寬 e_is）  
3. 產品線繼續 W33 穩態；超短另倉另模式

紅線：ENABLE=false；AllowSend=false；8% 不改；oil_mass=0。

*完。*
