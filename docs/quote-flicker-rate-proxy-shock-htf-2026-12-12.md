# quote-flicker-rate-proxy-shock-htf — Track2 Q2EA

整理時間：2026-12-12 07:25（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ea-quote-flicker-rate-proxy-shock-htf-a730` · PR #845  
Tip SHA：`8ccf21a0`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #843 CBA：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **1／24** |
| 狀態 | `THICK_EDGE_QFRHTF_PASS_BELOW_0P61` |
| 過閘格 | `XAUUSD-QFRHTF-H4-QfrBoth` |
| 日率代理 | ≈0.0273%/日 ≪0.6110%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
有過閘但遠低於 0.61%/日；≠CBA/#843 ≠QPI/#841 ≠QVOL/#805；唔假槓桿；唔放寬閘。  
下一：`mid-reversion-half-life-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_flicker_rate_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qfr_seal_run.log`
