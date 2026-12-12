# quote-volume-curvature-proxy-shock-htf — Track2 Q2GU

整理時間：2026-12-12 11:12（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gu-quote-volume-curvature-proxy-shock-htf-a730` · PR #1066  
Tip SHA：`9f664540`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1065 QREGB：PRESCREEN_FAIL 0／6（best nonpass ≈0.0057%/d 未准入）；sealed `adef1d36bc0331bca0747543773218ea0dcc9ca7`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Live series：tick-volume second difference `volume[j] − 2×volume[j−1] + volume[j−2]`
- Window mean of the absolute second difference, divided by the window mean volume
- WIN=24；volume window 必須全部有限且非負；second difference 用到窗前兩棒，該兩棒亦須有限；至少 4 個 second-difference samples
- Modes：QvcurFail／QvcurClear／QvcurBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QvcurClear n_is=54 e_is=+0.0645；XAUUSD H1 QvcurClear n_is=53 e_is=+0.1764 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QvcurClear n_is=53 e_is=+0.1764 e_oos=+0.1323；只差 n_is<100 |
| 狀態 | `THICK_EDGE_QVCURHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0397%/日**（EURUSD H4 QvcurClear，n_is=20，e_is=−0.0932，e_oos=+0.9261；n_is<100, e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，volume curvature ≠QVSK/#972 ≠QREGB/#1065；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_volume_curvature_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvcur_seal_run.log`
