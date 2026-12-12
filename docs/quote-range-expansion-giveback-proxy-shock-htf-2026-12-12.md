# quote-range-expansion-giveback-proxy-shock-htf — Track2 Q2GT

整理時間：2026-12-12 10:55（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gt-quote-range-expansion-giveback-proxy-shock-htf-a730` · PR #1065  
Tip SHA：`a54b2dfd`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1064 QREFT：ZERO 0／24（best nonpass ≈0.0711%/d 未准入）；sealed `0448801ed50a029f00b1ee209c2534190441e4f7`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Range-expansion bar：high − low 高過上一棒 range（SIG_FLOOR）
- Giveback = 1 − 該 expansion range 與下一棒 range 的重疊，除以 expansion range
- 只用下一棒仍在窗內的 expansion
- Live series = 這些 giveback 的平均，至少 3 個完成事件，WIN=24
- Modes：QregbFail／QregbClear／QregbBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩最近 | EURUSD H1 QregbClear n_is=49 e_is=+0.1954；n_is<50，未過預篩門檻 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_QREGBHTF_PRQREGBEEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0057%/日**（XAUUSD H1 QregbFail，n_is=234，e_is=−0.0461，e_oos=+0.0081；e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 0／6，range-expansion giveback ≠OVD/#646 ≠QREFT/#1064；唔假槓桿；唔放寬閘。其餘 18 格未掃。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_range_expansion_giveback_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qregb_seal_run.log`
