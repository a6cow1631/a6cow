# glosten-harris-proxy-shock-htf — Track2 Q2CN（非指標・GH λ／ψ）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cn-glosten-harris-proxy-shock-htf-a730`（stack on Q2CM／#698）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #698 MRR：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0228%/d 唔入）；claimable flat
- **SKIP** `espread-rspread-proxy-shock-htf`：≅ #620 ESP／已封 spread 棧（ES−RS＝2q(M_{t+τ}−M_t) ≈ signed markout；疊 ESP／RSP／markout／adverse-selection）

## 機制（≠ESP／ESR／MRR／KYL）

- Glosten–Harris（1988）：`r = α + λ·s + ψ·Δq`；`S = 2(|λ|·mean(|s|) + |ψ|)`；demean → GhFail／Clear／Both
- ≠ ESP（2|c−mid|/mid）；≠ ESR（ES−RS gap）；≠ MRR（unexpected-q |λ|）；≠ KYL（|ΔP|/|Σs|）；≠ HS；≠ MEANREV_STAT；≠ classic GhFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`trade-sign-autocorr-proxy-shock-htf`。
