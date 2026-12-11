# huang-stoll-proxy-shock-htf — Track2 Q2CL（非指標・三路價差）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cl-huang-stoll-proxy-shock-htf-a730`（stack on Q2CK／#694）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #694 ITS：**PRESCREEN_FAIL 0／6**；claimable flat
- **禁**：≠已封 spread（ESP／CSP／RCV）／ETK 同構；holden-edge；LIM／#619；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠Roll／CSP／ETK／ESP／RCV）

- Huang–Stoll（1997）：`S = 2(|φ| + |θ| + |IH|)`；demean → HsFail／Clear／Both
- ≠ Roll（單一序列共變）；≠ CSP（兩 bar HL）；≠ ETK（價位聚類）；≠ ESP；≠ RCV；≠ GH λ／ψ；≠ classic HsFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`mrr-proxy-shock-htf`。
