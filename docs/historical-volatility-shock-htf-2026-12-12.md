# historical-volatility-shock-htf — Track2 Q2W

整理時間：2026-12-12 02:41（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2w-historical-volatility-shock-htf-a730` · PR #495  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Tip 修補
- Wave／seal／role 殘留 `ATR_PERCENTILE` → `HISTORICAL_VOLATILITY`
- 還原 rename 誤傷：`ghv_*` → `gap_*`

## Parkinson SKIP（確認）
`parkinson-volatility-shock-htf` ≅ QRSRC／Parkinson HL–log-range → `FAMILY_SKIPPED_ISOMORPHIC`；**唔開格**。見 `docs/PARKINSON_VOLATILITY_SHOCK_SKIP`。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_HVOLHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0067%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

下一非同構：`rsi-shock-htf`（Parkinson SKIP 後）。
