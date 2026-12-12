# quote-volume-curvature-proxy-shock-htf — Track2 Q2GU

整理時間：2026-12-12 11:20（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gu-quote-volume-curvature-proxy-shock-htf-a730`  
Upstream seal：`adef1d36bc0331bca0747543773218ea0dcc9ca7`（#1065 Q2GT）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。交本機密封。

## 上游
- #1065 Q2GT：PRESCREEN_FAIL 0／6，滿 24 未開；best nonpass ≈0.0057%/d 未准入；sealed `adef1d36bc0331bca0747543773218ea0dcc9ca7`
- #1033 維持未封。本 tip 冇取 #1033 檔案。
- Range-expansion aftermath 已停：唔再開 follow-through、giveback、overlap、uncovered share、horizon change、close displacement after expansion、bar-count delay、peak volume share、direction-gap，亦唔 rename #920–#1065。

## 機制
- Live series：tick-volume second difference `volume[j] − 2×volume[j−1] + volume[j−2]`
- Window mean of the absolute second difference, divided by the window mean volume
- WIN=24；volume window 必須全部有限；至少 4 個 second-difference samples
- Modes：QvcurFail／QvcurClear／QvcurBoth
- Nearest sealed series it is not：QVSK #972 volume skew（window volume third moment）
- Also not Fano burstiness, not UVAC, not QVRS #994 volume-rise share, not QREGB #1065 giveback
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）
- Synthetic：early curvature ≈0.842，late ≈0.707
- vs QVSK：mean abs ≈0.722，corr ≈−0.003
- vs Fano：corr ≈0.128
- vs UVAC：mean abs ≈1.023，corr ≈−0.522
- vs QVRS：mean abs ≈0.240；synthetic QVRS flat so corr undefined
- vs QREGB：mean abs ≈0.388，corr ≈0.082
- `_safe_sim` retained

## 成績
| 項 | 值 |
|---|---|
| 狀態 | 交本機密封；未跑預篩 |
| ENABLE | false |
| claimable | **≈0.2782%/日**（唔升級） |

## Evidence
本機密封後再寫 `research/evidence/thick_edge_quote_volume_curvature_proxy_shock_htf_2026_12_12/`。
