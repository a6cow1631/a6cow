# range-autocorr-proxy-shock-htf — Track2 Q2CZ（非指標・相對區間自相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cz-range-autocorr-proxy-shock-htf-a730`（stack on Q2CY／#754）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #754 UVARC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0167%/d 唔入）；claimable flat
- **禁**：≠RAC／ARAC／UVARC／return-autocorr；MEANREV_STAT；≠RACB；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RAC／ARAC／UVARC）

- lag-1 中心化自相關：`R=(H−L)/mid`；`ρ = mean((R−μ)(R_lag−μ)) / var(R)`；demean → RngacFail／Clear／Both
- ≠ RAC（signed r AC）；≠ ARAC（|r| AC）；≠ UVARC（V×|r_lag|）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**（M5／H1→24）。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`mid-range-crosscorr-proxy-shock-htf`。
