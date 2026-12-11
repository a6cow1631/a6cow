# mrr-proxy-shock-htf — Track2 Q2CM（非指標・未預期成交 λ）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cm-mrr-proxy-shock-htf-a730`（stack on Q2CL／#695）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #695 HS：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0683%/d 唔入）；claimable flat
- **禁**：MEANREV_STAT 統計均值回歸同構；已封 spread／ETK／CSP／RCV；holden-edge；LIM／#619；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠MEANREV_STAT／HS）

- Madhavan–Richardson–Roomans（1997）：`λ = (β1+β2)/(1−ρ)`；`Λ = |λ|`；demean → MrrFail／Clear／Both
- ≠ MEANREV_STAT（OU／統計均值回歸）；≠ HS 三路 φ／θ／IH；≠ GH λ／ψ；≠ Roll／CSP／ETK／ESP；≠ classic MrrFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`espread-rspread-proxy-shock-htf`。
