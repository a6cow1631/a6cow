# range-vol-crosscorr-proxy-shock-htf — Track2 Q2DD

整理時間：2026-12-12 06:15（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2dd-range-vol-crosscorr-proxy-shock-htf-a730` · PR #771  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #768 URARC：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **2／24** |
| 狀態 | `THICK_EDGE_RVOLCHTF_PASS_BELOW_0P61` |
| Passers | `XAUUSD-RVOLCHTF-H4-RvolcFail` ≈0.0309%/日；`XAUUSD-RVOLCHTF-H4-RvolcBoth` ≈0.0462%/日 |
| 最佳日率代理 | ≈0.0462%/日 ≪0.6110%/日 |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
有過閘但日率代理遠低於 0.61%/日；≠RAC/#741 ≠ARAC/#744 ≠RNGAC/#758 ≠MRC/#761 ≠SRRC/#764 ≠URARC/#768；唔假槓桿；唔放寬閘。  
下一：`wick-vol-crosscorr-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_range_vol_crosscorr_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_rvc_seal_run.log`
