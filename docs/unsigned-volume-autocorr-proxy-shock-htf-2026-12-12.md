# unsigned-volume-autocorr-proxy-shock-htf — Track2 Q2CQ

整理時間：2026-12-12 05:42（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2cq-unsigned-volume-autocorr-proxy-shock-htf-a730` · PR #718  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #713 SVAC：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **2／24** |
| 狀態 | `THICK_EDGE_UVACHTF_PASS_BELOW_0P61` |
| 最佳代理 | ≈0.0687%/日（`XAUUSD-UVACHTF-H4-UvacBoth`；遠低於 0.61%/日） |
| claimable | **≈0.2782%/日**（唔升級） |

## 過閘細胞
- `XAUUSD-UVACHTF-H4-UvacFail` proxy≈0.0606%/日
- `XAUUSD-UVACHTF-H4-UvacBoth` proxy≈0.0687%/日

## 結論
有過閘但日率代理遠低於 0.61%/日；唔假槓桿；唔放寬閘。  
下一：`signed-volume-return-crosscorr-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_unsigned_volume_autocorr_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_uvac_seal_run.log`
