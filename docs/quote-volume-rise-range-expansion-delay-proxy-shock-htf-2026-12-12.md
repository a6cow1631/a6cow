# quote-volume-rise-range-expansion-delay-proxy-shock-htf — Track2 Q2GR

整理時間：2026-12-12 10:12（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gr-quote-volume-rise-range-expansion-delay-proxy-shock-htf-a730`  
Base：`cursor/q2gq-quote-post-range-peak-volume-share-proxy-shock-htf-a730` · seal `05c8bb81`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1062 QPRPVS：ZERO 0／24（best nonpass ≈0.0427%/d 未准入）；sealed `05c8bb81db76134697164a09515c2ef590a5cbe0`
- #1033 維持未封。本 tip 冇取 #1033 檔案。
- 唔再開 volume share before or after a range peak or volume peak；唔再開 direction-gap；唔 rename #920–#1062。

## 機制
- Volume-rise bar：tick volume 高過上一棒，而且兩棒 volume 都至少 VOL_FLOOR
- Range-expansion bar：high − low 高過上一棒 range
- 每個 volume-rise bar，delay 係窗內下一根 range expansion 之前的棒數
- 若窗尾前冇 expansion，delay 係到窗尾剩餘棒數
- Series = 這些 volume-rise delay 的平均，至少 4 個事件，WIN=24
- Modes：QvrredFail／QvrredClear／QvrredBoth
- Live series 唔係 QPRPVS #1062 post-range-peak volume share
- 亦唔係 QVRRC #1055 same-bar joint share、QVRS #994 rise share、QVRB #984 volume-recovery bars
- Geometry assert：GEOM_OK（numpy corr warning on a near-constant peer series；assert itself passed）
- Synthetic：early delay ≈7.89，late ≈1.56
- vs QPRPVS mean abs ≈43.67，corr ≈−0.002
- vs QVRRC corr ≈−0.726；vs QVRS corr ≈0.000；vs QVRB corr ≈−0.016；vs QCSRA corr ≈−0.656

## 成績
待本機密封。ENABLE=false。claimable 維持 ≈0.2782%/日。

## Evidence
`research/evidence/thick_edge_quote_volume_rise_range_expansion_delay_proxy_shock_htf_2026_12_12/`
