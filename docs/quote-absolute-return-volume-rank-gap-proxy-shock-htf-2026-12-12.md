# quote-absolute-return-volume-rank-gap-proxy-shock-htf — Track2 Q2HA

整理時間：2026-12-12 12:07（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ha-quote-absolute-return-volume-rank-gap-proxy-shock-htf-a730`  
Base：`cursor/q2gz-quote-absolute-return-volume-peak-lag-proxy-shock-htf-a730`  
Seal parent：`209c5fec704b7cb3d30c71c6876138b4f5938c4e`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1079 QARVPL：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 2／6；full 24 ran；best nonpass ≈0.0484%/d 未准入；sealed `209c5fec704b7cb3d30c71c6876138b4f5938c4e`
- geom early ≈0.6152 不是密封成績。
- #1069 Q2GX 維持開、未封。
- #1067 Q2GV 維持開、未封。
- #1033 維持未封。

## 機制
- Live series：inside WIN=24, rank each absolute close step and each tick volume；mean absolute rank difference, divided by WIN−1, then divided by the reverse-order maximum
- 0 = step ranks match volume ranks；1 = step ranks reverse volume ranks
- ties keep the later bar higher
- require fully finite closes and volumes, a positive largest absolute step, and a largest tick volume above the floor
- Modes：QarvrgFail／QarvrgClear／QarvrgBoth
- Geometry assert：GEOM_OK
  - QARVRG early ≈1.0000；late ≈0.2237；std ≈0.3854
  - vs QARVPL #1079：mean abs ≈0.3516；corr ≈0.313
  - vs UVRC #754：mean abs ≈0.6090；corr ≈0.279
  - vs QHVARS #1073：mean abs ≈0.3815；corr ≈−0.620
  - vs QVPS #991：mean abs ≈0.5294；corr ≈0.003
  - vs QARTC #1068：mean abs ≈0.3765；corr ≈−0.024
  - vs QEBVS #981：mean abs ≈0.5090；corr ≈−0.088
  - vs QVCUR #1066：mean abs ≈0.3839；corr ≈−0.026
  - numpy corr warning on a flat peer；assert itself passed

## 不是
- nearest sealed series it is not：QARVPL #1079 absolute-return volume peak lag
- 不是 UVRC #754 unsigned-volume absolute-return cross-correlation
- 不是 QHVARS #1073 high-volume absolute-return share
- 不是 QVPS #991 volume-peak spacing
- 不是 QARTC #1068 absolute-return time centroid
- 不是 Q2GX #1069 absolute-return time spread，維持未封
- 不是 peak lag
- 不是 median or high-volume split of absolute-return share
- 不是 return-time centroid or spread
- 不是 close location inside or outside the prior range
- 不是 volume curvature；不是 range-expansion aftermath；不是 direction-gap
- 不是 single-bar OHLC geometry
- 不是 #920–#1079 rename

## 狀態
Opened for local seal. 本機密封前唔報成績。ENABLE=false。claimable ≈0.2782%/日。
