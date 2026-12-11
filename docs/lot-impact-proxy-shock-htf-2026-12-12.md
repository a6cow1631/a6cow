# lot-impact-proxy-shock-htf — Track2 Q2CI（非指標・√V lot impact）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ci-lot-impact-proxy-shock-htf-a730`（stack on Q2CH／#691）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #686 PSL：**PRESCREEN_FAIL 0／6**
- #691 ETK：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.1964%/d 唔入；claimable flat）
- **禁**：holden-edge-proxy（≅ETK Holden 同構）；trade-arrival／quote-life／pin-risk 已封；HIGHER_MOMENT_JUMP_PAUSE；edge-spread≅ESP；BAR_PATTERN_PAUSE

## 機制

- `li = |Δclose| / √max(tick_volume, 1)`；demean → LimFail／Clear／Both
- ≠ KYL（|ΔP|/|Σs|）；≠ AIL／LDU（線性 |r|/V）；≠ ETK／holden-edge；≠ IAS；≠ PID；≠ ICX；≠ TSD

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`impact-convexity-proxy-shock-htf`。
