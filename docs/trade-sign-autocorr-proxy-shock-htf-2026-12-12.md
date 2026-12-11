# trade-sign-autocorr-proxy-shock-htf — Track2 Q2CO（非指標・符號滯後 1 自相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2co-trade-sign-autocorr-proxy-shock-htf-a730`（stack on Q2CN／#704）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #704 GH：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0204%/d 唔入）；claimable flat
- **禁**：≠#654 SFL same-sign persistence 同構；MEANREV_STAT；ESP／ESR／CSP／RCV；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠#654 SFL）

- Lillo–Farmer：`ρ = mean(σ·σ_lag) / mean(σ²)`；demean → TsaFail／Clear／Both
- ≠ SFL（mean(same-sign rate)）；≠ SVP（run_len gate）；≠ return-autocorr；≠ GH／MRR／HS；≠ classic TsaFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`signed-volume-autocorr-proxy-shock-htf`。
