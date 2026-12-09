# 研究線 · 超短／高頻／$1000 起家 — 2026-12-09

整理時間：2026-12-09 21:35（香港時間 UTC+8）  
性質：**RESEARCH_ONLY 新支線藍圖** — ≠ ENABLE、≠ 生產 8% 放寬、≠ 已測得十萬  
用戶准：研究超短線高槓桿 EA；適合任何資金／約 **$1000 起**；**24h**；高頻方向。  
追加（2026-12-09 香港）：先係 **$1000 起步、約 3 個交易日衝高**；其後用戶改口為 **24h 高頻收割、一日利潤約 $1000**（期望≠保證；未過閘唔報已成）。  
再追加：高頻要**盡量唔受市場狀態影響**——跨市況仍有邊；只喺單一 regime 有效 ≠ 可持續 24h 收割。  
Wave41–45：稀疏爆發／近閘／穩比／摺入後，3 日中位最佳約 $1031；2× 幾何遠未夠。Wave46：**G1 寫死日賺 $1000 幾何**＋U7 多市 session 接力＋U8 厚邊；旗 `ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE`。

---

## 一句

超短高頻支線：成本後正期望嘅 M1／M5 級、細資金可下、全日可跑；槓桿只係倉位工具。**成功口徑＝約 $1000 本金、24h 收割、一日利潤約 $1000**（期望≠保證）。要 **regime-robust**（跨 thirds／波動分位／session 仍 e>0）。未過閘唔報成功。

---

## 紅線

| # | 規則 |
|---|---|
| R1 | ENABLE=false；AllowSend=false；唔寫 EVENTS |
| R2 | 生產 Portfolio MDD 8% LOCKFILE **不改**；本支線研究可用約 40% MDD 爆發口徑，唔當實盤 |
| R3 | 主評 **校準 Demo 成本**；**a6×1.5 對照**；禁假造點差／漏佣金 |
| R4 | oil_mass=0 入主 claim（油只對照） |
| R5 | 高槓桿 ≠ 過閘：必須成本後日邊過閘；禁用爆槓桿／VS&lt;1／滿倉湊 **日賺 $1000** |
| R6 | 「HFT」喺零售 MT5＝高成交頻率超短（M1／M5），唔假稱交易所級微秒做市 |
| R7 | $1000 起家要過**最小手數／保證金／停止水平**現實約束 |
| R8 | **Regime-robust**：預先宣告跨 calendar thirds／ATR 波動分位／session；只喺單一 regime 過線閘 ≠ 可持續 24h 收割 |

---

## §成功口徑（用戶 · 寫死 · 2026-12-09 晚）

| 項 | 鎖 |
|---|---|
| 基數 | **$1000** |
| 主目標 | **一日利潤約 $1000**（24h 高頻收割；不斷／跨市況） |
| 對照 | 舊 3 日地平線只作歷史針；主評改**日 PnL** |
| 主評 | **校準 Demo 成本**（a6×1.5 對照）後日路徑／中位／MDD |
| 線閘（仍要） | `n_is≥300` ∧ `e_is≥0.03` ∧ `is_ratio≥0.60` ∧ `oos_keep≥0.50` ∧ `$1000` 可行性 |
| 市況穩健 | **跨 thirds／波動分位／session** 合格切片成本後 e>0（切法預先宣告）；單一 regime ≠ 可持續 |
| 槓桿 | 只作倉位工具；**唔用假槓桿湊日賺 $1000** |
| ENABLE／AllowSend | 永遠 false（本支線研究） |
| 生產 8% | **不改** |
| success_claim | 線閘 ∧ **regime_robust** ∧ 日 PnL 中位近 $1000 ∧ 抗壓／密封 **全過** 先准；期望≠保證 |

幾何含義（公開算術）：日賺 $1000＠本金 $1000 ⇒ **2×／日**。所需每筆／每日期望遠高過測得超短邊；缺口報告必須對齊呢個地平線（要幾多 `e_is`／`tpd` 先夠），唔改用假槓桿補洞。

---

## 第一性原理（超短）

1. **邊必須大過成本**：超短每跳吃 spread＋佣金；無成本後正 E[R] 就係噪音。  
2. **樣本要夠**：高頻自然 n 大；線閘用更高 `n_is` 下限，**唔放寬** `e_is`／IS／OOS 比。  
3. **細資金物理**：$1000 × 經紀槓桿 → 最大名義；要證明 0.01 手級仍有統計邊。  
4. **24h**：跨 session；淡薄時段點差擴大——無 session 閘嘅「全日」容易假過閘。  
5. **殺假槓桿**：同一條邊用更高槓桿只放大路徑波動；主 claim 用固定風險％＋校準成本中位／MDD。  
6. **Regime-robust**：要跨市況仍有邊；唔係只喺某一段牛／波動窗有效。

---

## 過閘（本支線；唔鬆過研究線 §3.1 精神）

### 線閘（超短）

必須同時：

- `n_is≥300`（高頻；高過中線 100）
- `e_is≥0.03`（成本後）
- `is_ratio≥0.60`；`oos_keep≥0.50`
- 非油主掃；無成本鍵＝未掃
- **$1000 可行性旗**

### Regime 穩健（Wave46 起硬約束）

預先宣告切法（禁事後改）：

- **Calendar thirds**：bar 序列等分三段  
- **Vol terciles**：ATR14 低／中／高  
- **Sessions**：Asia／London／NY（UTC hour）

達 `min_n` 嘅切片全部成本後 e>0 → `regime_robust`。  
線閘過但唔 robust → **唔算可持續 24h 收割**。

### 摺入／密封／聯合

抗壓 cost×1.5；密封核心；日 PnL 中位近 $1000；`success_claim` 全過先准。  
舊 3 日／10k→100k 只作對照，唔偷換基數。

---

## 實驗族

| 序 | 族 | 核心 | 時框 | 狀態 |
|---:|---|---|---|---|
| U1 | `m1-micro-meanrev` | M1 極短均值回歸＋點差／時段閘 | M1 | Wave40 耗盡（e_is 全負） |
| U2 | `m5-break-scalp` | M5 突破後快速止盈／時間止 | M5 | Wave39 耗盡（e_is 全負） |
| U3 | `session-spread-gate` | 只喺點差／成交量合格窗開超短 | M1／M5 | Wave39 耗盡 |
| U4 | `spread-aware-scalp` | 點差≦倍數×a6cost 中位＋流動時段入場 | M1／M5 | Wave40 耗盡 |
| G0 | `geometry-floor` | 3 日 2×／5×／10× 公開算術地板 | — | Wave41；**唔當過閘** |
| U5 | `m1-impulse-burst` | M1 ATR／range 分位躍遷後順勢短持 | M1 | Wave41 **耗盡**（best e_is −0.080） |
| U6 | `m5-range-expansion-fade` | M5 急擴後衰竭回歸（≠常駐 mean-rev） | M5 | Wave41 **耗盡**（best e_is −0.044） |
| W42 | `demo-cost-calib` | Exness Demo 真成交／點差校準成本地板 | — | **完成**：測得≪a6×1.5；重評仍無 e_is≥0.03 |
| W43 | `jp225-u1-near-miss` | JP225 U1 近閘密封鄰域（declared_n=14） | M1 | 0 過閘；3 格 e_is≥0.03 敗 is_ratio |
| W44 | `jp225-ratio-stabilize` | 只穩 W43 三中心（declared_n=43） | M1 | **網掃完**：線閘 3 過；fold／seal 0；3 日中位≈$1006–1010；`success_claim=false` |
| W45 | `jp225-3day-fold-amp` | W44 三線摺入診斷＋超短過程凍結＋誠實放大（declared_n=29） | M1 | **診斷＋網掃完**：fold both0；放大線閘 10／29；最佳 3 日≈$1031；2× 幾何不可能；`success_claim=false` |
| G1 | `geometry-1k-per-day` | 日賺 $1000＠$1000 公開算術 | — | Wave46；**唔當過閘**；測得世界≈$10／日 |
| U7 | `multi-symbol-24h-harvest` | 亞／倫／紐 session 接力；提高合格 tpd；唔假槓桿 | M1 | Wave46 **掃完** 0／27 線閘；0 regime 可持續 |
| U8 | `thick-edge-asymmetric` | 高 RR／稀疏／厚 e；JP225＋高 ATR | M1 | Wave46 **掃完** 0／32 線閘；0 regime 可持續 |

停損：每族 § 搜盡；禁事後加格改舊族。Wave46 幾何鎖死 → 旗 `ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE`。

---

## 交付

- `research/evidence/wave46_1k_per_day_2026_12_09/`  
- `docs/strategy-research-wave46-1k-per-day-2026-12-09.md`  
- 缺口：`docs/research-line-ultrashort-cost-gap-wave46-2026-12-09.md`  
- 前序：Wave45 摺入／放大；Wave44 穩定化；Wave42 校準  
- **達標或本輪掃完先報**；中途唔報成功

---

## 與產品線關係

產品線繼續鎖 W33 穩態（EUR／XAU／XAG）。超短支線成功先考慮**另倉／另模式**接入，唔默默替換生產 8% 組合。
