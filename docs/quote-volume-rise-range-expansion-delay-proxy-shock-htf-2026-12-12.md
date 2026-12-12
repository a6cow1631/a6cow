# quote-volume-rise-range-expansion-delay-proxy-shock-htf — Track2 Q2GR

整理時間：2026-12-12 10:14（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gr-quote-volume-rise-range-expansion-delay-proxy-shock-htf-a730` · PR #1063  
Tip SHA：`4710ce0d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1062 QPRPVS：ZERO 0／24（best nonpass ≈0.0427%/d 未准入）；sealed `05c8bb81db76134697164a09515c2ef590a5cbe0`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Volume-rise bar：tick volume 高過上一棒，而且兩棒 volume 都至少 VOL_FLOOR
- Range-expansion bar：high − low 高過上一棒 range（SIG_FLOOR）
- Live series 對窗內、當前棒之前的每個 volume-rise bar，delay 係到窗內下一根 range expansion 的棒數；若當前棒前冇 expansion，delay 係到當前棒剩餘棒數
- Series = 這些 delay 的平均，至少 4 個事件，WIN=24
- Modes：QvrredFail／QvrredClear／QvrredBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvrredFail n_is=233 e_is=+0.0071 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QvrredFail n_is=233 e_is=+0.0071 e_oos=−0.1017；e_is_knife, e_oos≤0, OOS_decay |
| 狀態 | `THICK_EDGE_QVRREDHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0114%/日**（XAUUSD H1 QvrredClear，n_is=53，e_is=−0.3262，e_oos=+0.0698；n_is<100, e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，volume-rise-range-expansion delay ≠QPRPVS/#1062 ≠QVRRC/#1055 ≠QVRS/#994 ≠QVRB/#984；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_volume_rise_range_expansion_delay_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvrred_seal_run.log`
