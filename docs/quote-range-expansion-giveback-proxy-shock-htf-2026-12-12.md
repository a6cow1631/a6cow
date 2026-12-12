# quote-range-expansion-giveback-proxy-shock-htf — Track2 Q2GT

整理時間：2026-12-12 10:53（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gt-quote-range-expansion-giveback-proxy-shock-htf-a730`  
Upstream seal：`0448801ed50a029f00b1ee209c2534190441e4f7`（#1064 Q2GS）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1064 QREFT：ZERO 0／24（best nonpass ≈0.0711%/d 未准入）；sealed `0448801ed50a029f00b1ee209c2534190441e4f7`
- #1033 維持未封。本 tip 冇取 #1033 檔案。
- 唔取代已封嘅 #1064。

## 機制
- Range-expansion bar：high − low 高過上一棒 range（SIG_FLOOR）
- Giveback = 1 − 該 expansion range 與下一棒 range 的重疊，除以 expansion range
- 只用下一棒仍在窗內的 expansion
- Live series = 這些 giveback 的平均，至少 3 個完成事件，WIN=24
- Modes：QregbFail／QregbClear／QregbBoth
- 唔係 expansion 之後的 close displacement，唔係 bar-count delay，唔係 peak volume share，唔係 direction-gap，亦唔係 #920–#1064 改名
- Geometry assert：GEOM_OK（opening synthetic 有 numpy corr warning；assert 本身通過）
- Synthetic early ≈0.819，late ≈0.672
- vs QREFT #1064：mean abs ≈0.585；synthetic follow-through 持平，corr 無定義
- vs OVD #646 overlap density：mean abs ≈0.405，corr ≈−0.450
- vs QRRE #942：mean abs ≈0.695，corr ≈−0.059
- vs QVRRED #1063：mean abs ≈2.956，corr ≈0.002
- vs QPRPVS #1062：mean abs ≈84.670，corr ≈0.006

最近且唔同嘅 sealed series：OVD #646 overlap density。OVD 係全部相鄰棒 overlap 的平均。QREGB 只量 range expansion 之後下一棒未覆蓋該 expansion range 的比例。

## 成績
未密封。交本機密封。

## 結論
ENABLE=false。claimable 維持 ≈0.2782%/日。唔升級。
