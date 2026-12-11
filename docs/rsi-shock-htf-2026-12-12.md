# rsi-shock-htf — Track2 Q2X

整理時間：2026-12-12 02:42（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2x-rsi-shock-htf-a730` · PR #496  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #494 Chaikin-vol：ZERO 0／24
- #495 HistVol：ZERO 0／24
- Parkinson ≅ QRSRC → **SKIP**（唔開格）

## Tip 修補
- Wave／seal／role 殘留 `ATR_PERCENTILE` → `RSI`
- 還原 rename 誤傷：`grsi_*` → `gap_*`

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_RSIHTF_PRESCREEN_FAIL` |
| 近失代理 | ≈0.0990%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

下一非同構：`macd-hist-shock-htf`。
