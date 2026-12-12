# quote-absolute-return-volume-peak-lag-proxy-shock-htf — Track2 Q2GZ

整理時間：2026-12-12 12:01（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gz-quote-absolute-return-volume-peak-lag-proxy-shock-htf-a730`  
Base：`cursor/q2gy-quote-high-volume-absolute-return-share-proxy-shock-htf-a730`  
Seal parent：`df3b2189fc6afd4ef6f60332b6ebeae2aa12d932`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1073 QHVARS：ZERO_FAMILY_EXHAUSTED 0／24；best nonpass ≈0.0468%/d 未准入；sealed `df3b2189fc6afd4ef6f60332b6ebeae2aa12d932`
- #1069 Q2GX 維持開、未封。
- #1067 Q2GV 維持開、未封。
- #1033 維持未封。

## 機制
- Live series：absolute bar distance between the most recent largest absolute close step and the most recent largest tick volume inside WIN=24, divided by WIN−1
- 0 = the two peaks fall on the same bar；1 = the peaks sit at opposite ends of the window
- require fully finite closes and volumes, a positive largest absolute step, and a positive largest tick volume
- Modes：QarvplFail／QarvplClear／QarvplBoth
- Geometry assert：GEOM_OK
  - QARVPL early ≈0.6152；late ≈0.1536；std ≈0.3177
  - vs UVRC #754：mean abs ≈0.4389；corr ≈−0.582
  - vs QHVARS #1073：mean abs ≈0.6767；corr ≈−0.496
  - vs QVPS #991：mean abs ≈0.2742；corr ≈−0.008
  - vs QARTC #1068：mean abs ≈0.3775；corr ≈0.030
  - vs QEBVS #981：mean abs ≈0.3026；corr ≈−0.210
  - numpy corr warning on a flat peer；assert itself passed

## 不是
- nearest sealed series it is not：UVRC #754 unsigned-volume absolute-return cross-correlation
- 亦不是 QHVARS #1073 median high-volume split of absolute-return share
- 不是 QVPS #991 volume-peak spacing；不是 QARTC #1068 absolute-return time centroid
- 不是 Q2GX #1069 absolute-return time spread，維持未封
- 不是 median or high-volume split of absolute-return share
- 不是 return-time centroid or spread
- 不是 close location inside or outside the prior range
- 不是 volume curvature；不是 range-expansion aftermath；不是 direction-gap
- 不是 #920–#1073 rename

## 狀態
Opened for local seal. 本機密封前唔報成績。ENABLE=false。claimable ≈0.2782%/日。
