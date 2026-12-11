# 邊衰減陳舊閘 — edge-decay-staleness-gate-htf — 2026-12-11

整理時間：2026-12-11 16:50（香港時間 UTC+8）  
性質：**L3 設計＋scaffold**（雲端；**≠ 日曆入場**）  
對齊：AC-441；EHL 鎖名後續  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**EDSG＝邊半衰期過門檻就 WARN／SUPPRESS 發射；診斷＋閘，唔係新 σ，亦唔重開日曆厚邊。**

---

## 小心：唔重開 THICK_EDGE_CALENDAR_PAUSE

| 候選 | 判決 |
|---|---|
| `edge-decay-calendar-gate-htf`（月／星期／假日入場） | **SKIP** ≅ THICK_EDGE_CALENDAR_PAUSE |
| `edge-decay-staleness-gate-htf`（滾動半衰期陳舊） | **KEEP**；正交 EHL |

標記：`docs/EDGE_DECAY_CALENDAR_GATE_SKIP`

---

## 契約

| 項 | 值 |
|---|---|
| warn | half_life ≥ 21 日 |
| suppress | half_life ≥ 42 日 |
| 密封 OOS | `BLOCKED_SELF_HOSTED` |

碼：`lib/a6port/edge_decay_staleness_gate.py`
