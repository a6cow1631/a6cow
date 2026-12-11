# chaikin-volatility-shock-htf — Track2 Q2V

整理時間：2026-12-12 02:40（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2v-chaikin-volatility-shock-htf-a730` · PR #494  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Tip 修補
- Wave／seal／role 殘留 `ATR_PERCENTILE` → `CHAIKIN_VOLATILITY`
- 還原 `ap`→`cv` 誤傷：`gcv_*` → `gap_*`

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_CVOLHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0172%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

下一非同構：`historical-volatility-shock-htf`。
