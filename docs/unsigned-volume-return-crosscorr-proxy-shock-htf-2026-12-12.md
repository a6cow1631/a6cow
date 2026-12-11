# unsigned-volume-return-crosscorr-proxy-shock-htf — Track2 Q2CU

整理時間：2026-12-12 05:53（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2cu-unsigned-volume-return-crosscorr-proxy-shock-htf-a730` · PR #737  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #734 TSARC：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_UVRCHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0350%/日（唔准入；`XAGUSD-UVRCHTF-H1-UvrcFail`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；≠TSARC／SVRC／UVAC；唔假槓桿；唔放寬閘。  
下一：`return-autocorr-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_unsigned_volume_return_crosscorr_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_uvrc_seal_run.log`
