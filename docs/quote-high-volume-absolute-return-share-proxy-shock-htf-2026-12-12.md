# quote-high-volume-absolute-return-share-proxy-shock-htf — Track2 Q2GY

整理時間：2026-12-12 11:52（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gy-quote-high-volume-absolute-return-share-proxy-shock-htf-a730`  
Base：`cursor/q2gw-quote-absolute-return-time-centroid-proxy-shock-htf-a730`  
Seal parent：`43422c35eda87f045ff277b0a442c312fd01f335`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1068 QARTC：PRESCREEN_FAIL 0／6；full 24 skipped；best nonpass ≈0.0772%/d 未准入；sealed `43422c35eda87f045ff277b0a442c312fd01f335`
- #1069 Q2GX 維持開、未封。本 tip 冇取 #1069 檔案。
- #1067 Q2GV 維持開、未封。
- #1033 維持未封。

## 機制
- Live series：absolute close-step mass on bars with tick volume strictly above the WIN=24 median tick volume, divided by total absolute close-step mass
- 0 = absolute-return mass on bars at or below median volume；1 = absolute-return mass on bars strictly above median volume
- require fully finite closes and volumes, at least 4 positive absolute steps, a positive step sum, and at least one bar strictly above the median volume
- Modes：QhvarsFail／QhvarsClear／QhvarsBoth
- Geometry assert：GEOM_OK
  - QHVARS early ≈0.8499；late ≈0.1742；std ≈0.3427
  - vs QPVCR #1039：corr ≈−0.199；QPVCR is a signed basis-point split, so mean abs is not on the same scale
  - vs QEBVS #981：mean abs ≈0.3283；corr ≈−0.074
  - vs UVRC #754：mean abs ≈0.5318；corr ≈−0.172
  - vs QARTC #1068：mean abs ≈0.3362；corr ≈0.028
  - numpy corr warning on a flat peer；assert itself passed

## 不是
- nearest sealed series it is not：QPVCR #1039 peer-volume median split of signed traded return
- 亦不是 QEBVS #981 extreme-bar volume share；不是 UVRC #754 unsigned-volume absolute-return cross-correlation
- 不是 QARTC #1068 absolute-return time centroid；不是 Q2GX #1069 absolute-return time spread
- 不是 centroid、spread、skew、或 concentration of absolute close steps or tick volume in time
- 不是 close location inside or outside the prior range
- 不是 volume curvature；不是 range-expansion aftermath；不是 direction-gap
- 不是 #920–#1069 rename

## 狀態
Opened for local seal. 本機密封前唔報成績。ENABLE=false。claimable ≈0.2782%/日。
