# impact-convexity-proxy-shock-htf — Track2 Q2CJ（非指標・π-vs-size |κ|）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cj-impact-convexity-proxy-shock-htf-a730`（stack on Q2CI／#692）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #691 ETK：**ZERO_FAMILY_EXHAUSTED 0／24**
- #692 LIM：**ZERO_FAMILY_EXHAUSTED 0／24**（claimable flat）
- **禁**：LIM／#619 LOT 變體；holden-edge≅ETK；HIGHER_MOMENT_JUMP_PAUSE；ESP；BAR_PATTERN_PAUSE

## 機制（≠KYL／LIM 同構）

- 永久殘餘份額 π 對衝擊規模 z 之曲率：`κ=mean(π|large)−mean(π|small)`（或 OLS β2）；`intensity=|κ|`；demean → IcvFail／Clear／Both
- ≠ KYL（線性 |ΔP|/|Σs|）；≠ LIM／#619（|ΔP|/√V）；≠ IAS；≠ PTIS；≠ PID；≠ classic IcxFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`impact-term-structure-proxy-shock-htf`。
