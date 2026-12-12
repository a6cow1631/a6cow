# quote-range-expansion-follow-through-proxy-shock-htf — Track2 Q2GS

整理時間：2026-12-12 10:49（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gs-quote-range-expansion-follow-through-proxy-shock-htf-a730` · PR #1064  
Tip SHA：`9bb54c78`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1063 QVRRED：ZERO 0／24（best nonpass ≈0.0114%/d 未准入）；sealed `9b9ee7de8d41322a1bed81302ed8cb2e5aa9b4f2`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Range-expansion bar：high − low 高過上一棒 range（SIG_FLOOR）
- Follow-through = 之後兩棒 close 的絕對位移，除以該 expansion bar 的 range
- 只用兩根後續棒仍在窗內的 expansion
- Live series = 這些 follow-through 的平均，至少 3 個完成事件，WIN=24
- Modes：QreftFail／QreftClear／QreftBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QreftFail n_is=228 e_is=+0.0100 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QreftFail n_is=228 e_is=+0.0100 e_oos=+0.0454；e_is_knife, IS≪OOS |
| 狀態 | `THICK_EDGE_QREFTHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0711%/日**（XAGUSD H1 QreftClear，n_is=47，e_is=−0.2620，e_oos=+0.4061；n_is<100, e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，range-expansion follow-through ≠QRRE/#942 ≠QVRRED/#1063；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_range_expansion_follow_through_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qreft_seal_run.log`
