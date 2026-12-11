# microprice-deviation-proxy-shock-htf — Track2 Q2BX

整理時間：2026-12-12 04:48（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2bx-microprice-deviation-proxy-shock-htf-a730` · PR #657  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #654 SFL：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_MPDHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0942%/日（唔准入；`XAUUSD-MPDHTF-H1-MpdFail`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；唔假槓桿；唔放寬閘。  
下一最短非指標：`absorption-ratio-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_microprice_deviation_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_mpd_seal_run.log`
