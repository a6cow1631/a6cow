# quote-absolute-return-time-spread-proxy-shock-htf — Track2 Q2GX

整理時間：2026-12-12 11:50（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gx-quote-absolute-return-time-spread-proxy-shock-htf-a730`  
Base：`cursor/q2gw-quote-absolute-return-time-centroid-proxy-shock-htf-a730`  
Seal parent：`43422c35eda87f045ff277b0a442c312fd01f335`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1068 QARTC：PRESCREEN_FAIL 0／6；full 24 skipped；best nonpass ≈0.0772%/d 未准入；sealed `43422c35eda87f045ff277b0a442c312fd01f335`
- #1067 Q2GV 維持開、未封。本 tip 冇取 #1067 檔案。
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Live series：absolute close-to-close step mass spread inside WIN=24, divided by (WIN−1)/2
- 0 = absolute-return mass on one bar；1 = absolute-return mass split across the two ends of the window
- require fully finite closes, at least 4 positive absolute steps, and a positive step sum
- Modes：QartsFail／QartsClear／QartsBoth
- Geometry assert：GEOM_OK
  - QARTS early ≈0.5941；late ≈0.2758；std ≈0.2425
  - vs QARTC #1068：mean abs ≈0.2608；corr ≈−0.003
  - vs QVTC #1024：mean abs ≈0.2506；corr ≈−0.199
  - vs QCSC #951：mean abs ≈0.3427；corr ≈−0.587
  - vs QVCUR #1066：mean abs ≈0.3425
  - vs QREGB #1065：mean abs ≈0.2310；corr ≈0.357
  - numpy corr warning on a flat peer；assert itself passed

## 不是
- nearest sealed series it is not：QARTC #1068 absolute-return time centroid, which locates the same step mass rather than its spread
- 亦不是 volume-time centroid；不是 close location inside or outside the prior range
- 不是 QCSC #951 close-step concentration，該系列唔用 bar index
- 不是 QRRE #942；不是 QCIPB #1010；不是 Q2GV #1067
- 不是 volume curvature；不是 range-expansion aftermath；不是 direction-gap
- 不是 #920–#1068 rename

## 狀態
Opened for local seal. 本機密封前唔報成績。ENABLE=false。claimable ≈0.2782%/日。
