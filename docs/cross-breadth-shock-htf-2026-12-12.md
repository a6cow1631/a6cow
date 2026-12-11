# cross-breadth-shock-htf — Track2 Q2AK（非指標首格）

整理時間：2026-12-12 03:10（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ak-cross-breadth-shock-htf-a730` · PR #513  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Tip 修補（密封前）
- `cell_id` 殘留 `-REF{ref}` → 刪
- `run_book` 殘留 `ref_bars`／`ref_info` → peer_m5
- 補回 `ENABLE`／`CLAIMABLE`／prescreen 閘（docstring 已寫）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_CBSHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0654%/日（XAUUSD H4 CbFail；唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

下一非指標：`holding-horizon-regime-shock-htf`。
