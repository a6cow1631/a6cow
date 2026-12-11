# impact-term-structure-proxy-shock-htf — Track2 Q2CK（非指標・短／長 π 差）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ck-impact-term-structure-proxy-shock-htf-a730`（stack on Q2CJ／#693）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #692 LIM：**ZERO_FAMILY_EXHAUSTED 0／24**
- #693 ICV：**PRESCREEN_FAIL 0／6**（近≈0.0742%/d 唔入；claimable flat）
- **禁**：≠KYL／LIM／ICV 同構；LIM／#619 LOT 變體；holden-edge≅ETK；HIGHER_MOMENT_JUMP_PAUSE；ESP；BAR_PATTERN_PAUSE

## 機制（≠KYL／LIM／ICV）

- `τ = π_S − π_L`（H1 Hs=4／Hl=12）；`intensity = |mean(τ)|`；demean → ItsFail／Clear／Both
- ≠ KYL（線性 |ΔP|/|Σs|）；≠ LIM／#619（|ΔP|/√V）；≠ ICV（π-vs-size |κ|）；≠ PTIS；≠ IAS；≠ classic ItsFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`huang-stoll-proxy-shock-htf`。
