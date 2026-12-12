# quote-range-expansion-follow-through-proxy-shock-htf — Track2 Q2GS

整理時間：2026-12-12 10:47（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gs-quote-range-expansion-follow-through-proxy-shock-htf-a730`  
Upstream seal：`9b9ee7de8d41322a1bed81302ed8cb2e5aa9b4f2`（#1063 Q2GR）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1063 QVRRED：ZERO 0／24（best nonpass ≈0.0114%/d 未准入）；sealed `9b9ee7de8d41322a1bed81302ed8cb2e5aa9b4f2`
- #1033 維持未封。本 tip 冇取 #1033 檔案。
- 唔取代已封嘅 #1063。

## 機制
- Range-expansion bar：high − low 高過上一棒 range（SIG_FLOOR）
- Follow-through = 之後兩棒 close 的絕對位移，除以該 expansion bar 的 range
- 只用兩根後續棒仍在窗內的 expansion
- Live series = 這些 follow-through 的平均，至少 3 個完成事件，WIN=24
- Modes：QreftFail／QreftClear／QreftBoth
- 唔係 bar-count delay，唔係 peak volume share，唔係 direction-gap，亦唔係 #920–#1063 改名
- Geometry assert：GEOM_OK（opening synthetic 有 numpy corr warning；assert 本身通過）
- Synthetic early ≈0.750，late ≈0.100
- vs QVRRED #1063：mean abs ≈3.313，corr ≈−0.0005
- vs QRRE #942 range reentry：mean abs ≈0.348，corr ≈0.213
- vs QPRPVS #1062：mean abs ≈84.877，corr ≈0.004
- vs QRSR #1005：mean abs ≈0.686；synthetic range-step ratio 冇變，corr 無定義

最近且唔同嘅 sealed series：QRRE #942 range reentry。QRRE 係 close 離開 prior range 之後再返回嘅比率。QREFT 係 expansion 之後兩棒 close 位移相對該棒 range 的幅度。

## 成績
未密封。交本機密封。

## 結論
ENABLE=false。claimable 維持 ≈0.2782%/日。唔升級。
