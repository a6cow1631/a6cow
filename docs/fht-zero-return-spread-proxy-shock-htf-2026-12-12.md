# fht-zero-return-spread-proxy-shock-htf — Track2 Q2CE（非指標・FHT S demean-z）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ce-fht-zero-return-spread-proxy-shock-htf-a730`（stack on Q2CD／#674）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #670 KYL：**ZERO_FAMILY_EXHAUSTED 0／24**
- #674 RQT：**PRESCREEN_FAIL 0／6**（全格 n_is=0；claimable flat）
- **禁**：HIGHER_MOMENT_JUMP_PAUSE（唔再開高階矩／跳躍變體）；edge-spread（≅ESP）；BAR_PATTERN_PAUSE

## 機制

- FHT（2017）`S = 2·σ·Φ⁻¹((1+z)/2)`（FHT_WIN=12）；demean → FzsFail／Clear／Both
- ≠ classic `fht-zero-return-spread-htf`（FHTFade／With／Both climax→fade）
- ≠ RQT；≠ HistVol；≠ HIGHER_MOMENT_JUMP；≠ KYL；≠ LDU；≠ CSP；≠ RCV；≠ ESP

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`amihud-illiquidity-proxy-shock-htf`。
