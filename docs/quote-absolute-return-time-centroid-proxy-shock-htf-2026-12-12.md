# quote-absolute-return-time-centroid-proxy-shock-htf — Track2 Q2GW

整理時間：2026-12-12 11:45（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gw-quote-absolute-return-time-centroid-proxy-shock-htf-a730` · PR #1068  
Base：`cursor/q2gu-quote-volume-curvature-proxy-shock-htf-a730`  
Seal parent：`05a8bf03228b2a9e5a5634a2cd8f38b61089a9b2`  
GitHub stack_on #1066 was refused because #1067 already sits above #1066. This PR is not stacked on unsealed #1067.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1066 QVCUR：ZERO_FAMILY_EXHAUSTED 0／24；best nonpass ≈0.0397%/d 未准入；sealed `05a8bf03228b2a9e5a5634a2cd8f38b61089a9b2`
- #1067 Q2GV 維持開、未封。本 tip 冇取 #1067 檔案。
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Live series：absolute close-to-close step mass centroid inside WIN=24, divided by WIN−1
- 0 = absolute-return mass on the oldest bar；1 = absolute-return mass on the newest bar
- require fully finite closes, at least 4 positive absolute steps, and a positive step sum
- Modes：QartcFail／QartcClear／QartcBoth
- Geometry assert：GEOM_OK
  - QARTC early ≈0.7063；late ≈0.2790；std ≈0.2027
  - vs QVTC #1024：mean abs ≈0.2062；corr ≈0.080；QVTC early ≈0.4995；late ≈0.5016
  - vs QVCUR #1066：mean abs ≈0.2705；corr ≈−0.039
  - numpy corr warning on a flat peer；assert itself passed

## 不是
- nearest sealed series it is not：QVTC #1024 volume-time centroid, which weights tick volume rather than absolute close steps
- 亦不是 close／open／high／low location inside or outside the prior range or prior body
- 不是 QRRE #942 range reentry；不是 QCIPB #1010 close inside the prior body
- 不是 Q2GV #1067 close-outside-prior-range share
- 不是 volume curvature；不是 range-expansion aftermath；不是 direction-gap
- 不是 #920–#1067 rename

## 狀態
Opened for local seal. 本機密封前唔報成績。ENABLE=false。claimable ≈0.2782%/日。
