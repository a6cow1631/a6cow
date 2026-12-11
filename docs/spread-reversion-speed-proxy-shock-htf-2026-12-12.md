# spread-reversion-speed-proxy-shock-htf — Track2 Q2BM

整理時間：2026-12-12 04:21（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2bm-spread-reversion-speed-proxy-shock-htf-a730` · PR #634  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #630 LCP：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_SRSHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0067%/日（唔准入；`EURUSD-SRSHTF-H4-SrsClear`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
本族 IS-stable 0 → `FAMILY_EXHAUSTED`；唔假槓桿；唔放寬閘。  
下一最短非指標：`midquote-drift-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_spread_reversion_speed_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_srs_seal_run.log`
