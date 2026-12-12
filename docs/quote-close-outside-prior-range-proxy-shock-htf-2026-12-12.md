# quote-close-outside-prior-range-proxy-shock-htf — Track2 Q2GV

整理時間：2026-12-12 11:41（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gv-quote-close-outside-prior-range-proxy-shock-htf-a730` · PR #1067  
Upstream seal：`05a8bf03228b2a9e5a5634a2cd8f38b61089a9b2`（#1066 Q2GU）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。交本機密封。

## 上游
- #1066 Q2GU：ZERO_FAMILY_EXHAUSTED 0／24；best nonpass ≈0.0397%/d 未准入；sealed `05a8bf03228b2a9e5a5634a2cd8f38b61089a9b2`
- #1033 維持未封。本 tip 冇取 #1033 檔案。
- Volume second difference／curvature、range-expansion aftermath、direction-gap 已停。唔 rename #920–#1066。

## 機制
- Live series：收市嚴格高過上一棒 high，或嚴格低過上一棒 low，計為 outside
- Window share of outside closes over WIN=24
- OHLC window 必須全部有限，且上一棒 range 為正
- Modes：QcosFail／QcosClear／QcosBoth
- Nearest sealed series it is not：QRRE #942 range reentry（exit 之後再 close 返入離開咗嘅 range）
- Also not QPCC #964 prior-close containment, not QCIPB #1010 close-in-prior-body, not QVCUR #1066 volume curvature
- Geometry assert：GEOM_OK（numpy corr warning on a flat peer；assert itself passed）
- Synthetic：early outside-close share ≈1.000，late ≈0.000
- vs QRRE：mean abs ≈0.346；synthetic QRRE flat so corr undefined
- vs QPCC：mean abs ≈0.412；synthetic QPCC flat so corr undefined
- vs QCIPB：mean abs ≈0.346；synthetic QCIPB flat so corr undefined
- vs QVCUR：mean abs ≈0.349，corr ≈−0.034
- vs QBCT：mean abs ≈0.536，corr ≈−0.026
- vs QREFT：mean abs ≈0.868，corr ≈0.062
- vs QREGB：mean abs ≈0.554，corr ≈0.027
- vs close-location drift：mean abs ≈0.379，corr ≈−0.698
- vs OVD：mean abs ≈0.466，corr ≈0.043
- `_safe_sim` retained

## 成績
| 項 | 值 |
|---|---|
| 狀態 | 交本機密封；未跑預篩 |
| ENABLE | false |
| claimable | **≈0.2782%/日**（唔升級） |

## Evidence
本機密封後再寫 `research/evidence/thick_edge_quote_close_outside_prior_range_proxy_shock_htf_2026_12_12/`。
