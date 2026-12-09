---
cursor:
  subagentId: "bc-96e4a5c3-93f4-57d7-819a-fb971a3f8bce"
---

# 研究線 · 真 edge 搜尋計劃（第一性原理）— 2026-12-09

整理時間：2026-12-09 12:58（香港時間 UTC+8）  
Tracker：**AC-131**  
誰做：雲端 `bc-96e4a5c3-93f4-57d7-819a-fb971a3f8bce`（本機 worker 暫時離線；計劃可稍後本機接跑）  
根（接跑）：`C:\workspace\a6cow`  
講法：繁中人話  
性質：**RESEARCH_ONLY 藍圖／可執行實驗排隊** — **≠ 正式 G-PORT**、**≠ 生產閘**、**≠ virgin 密封 bar**、**≠ 已測得十萬**  
**生產 Portfolio MDD 8% 硬閘一字不改**；**EA／LOCKFILE／EVENTS 唔放寬**；**ENABLE=false**；**AllowSend=false**  
期望≠保證。本檔**唔交付假十萬**。

---

## 一句

**雙軌之下：產品線鎖穩態；研究線由第一性原理重開「真 edge」搜尋——過閘＝IS 穩 ∧ 密封 ∧ 抗壓同時過；上游 Wave28–34 已證穩態去油≈19k、十萬數字綁未密封油 OOS、非油／Donchian 摺入更差。本檔只鎖候選源／策略族／停損，並列出可立即喺本機真 bar 跑嘅前三實驗；未跑＝未證；`success_claim=false`。**

狀態：`TRUE_EDGE_PLAN_QUEUED_LOCAL_OFFLINE`。

---

## 0）紅線自檢

| # | 紅線 | 本檔 |
|---|---|---|
| R1 | ENABLE=false／AllowSend=false | **守** |
| R2 | 生產 8% LOCKFILE／EVENTS 不改 | **守** |
| R3 | 抗壓∧密封未同時過 → 唔升級「十萬已成」 | **守**（`upgrade_shiwan_claim=false`） |
| R4 | 期望≠保證 | **守** |
| R5 | RESEARCH_ONLY ≠ 生產規則 | **守** |
| R6 | 真 bar；唔假造槓桿／假十萬 | **守**（本檔無新測得中位） |
| R7 | 油 OOS 溢價唔入研究線主 claim | **守** |
| R8 | 本機離線唔假裝已跑 | **守**（只排程） |

---

## 1）上游結論（Wave28–34；只引用已刊）

| 波 | 狀態 | 對研究線嘅硬含義 |
|---|---|---|
| W28 robust | `DOWNGRADE_SIX_DIGIT_KEEP_W27_BEAT` | 六位數靠傾斜；成本×1.5 後中位跌穿 100k；IS≪OOS 紅旗 |
| W29 stress | `STRESS_NEIGH_HOLD_PRIMARY_GAP` | 800 包聯合×1.5≥100k＝**0**；最近差≈2k 仍未過 |
| W30 sealed | `SEALED_FAIL_IS_OIL_DECAY_KNIFE_EDGE` | 發現刊出≈100.4k 密封後刀鋒；日曆核心未過；油 IS／OOS≈0.47 |
| W31 oil-seal | `OIL_SEAL_FAIL_HARD_SIX_TRADEOFF` | 油減∧硬停合格最近≈92k；油減×VS=1 聯合＝0；非油邊 ABSENT |
| W32 nonoil | `NONOIL_FOLD_FAIL_GATES` | 非油粗切 1 線（刀鋒 IS）；摺入最佳≈86.7k（仍靠油疊）；純非油≈17–19k |
| W33 is-stable | `IS_STABLE_LINES_FOLD_FAIL` | 新閘剔幸運邊；穩態 3／5；**去油最佳 ×1.5≈18.9k**；聯合／密封＝0 |
| W34 Donchian | `STABLE_FAMILY_FOLD_FAIL` | 換族＋時框掃 84 本、過閘 3；摺入最佳≈**16.2k**（**差過** W33）；聯合／密封＝0 |

**凍結讀法（研究線起點）：**

1. **穩態去油天花板 ≈19k**（W33 最佳；W34 摺入更低）。  
2. **近／過十萬嘅數字依賴未密封油 OOS 溢價**——唔准入研究線主 claim。  
3. **同一閘下再摺非油／Donchian，未抬高穩態中位。**  
4. 因此下一輪唔係再微調油 tilt／scale，而係搵**新嘅、IS 穩、可密封、可抗壓**嘅真邊。

---

## 2）第一性原理：咩叫「真 edge」

幾何（沿用爆發線公開算術；**期望≠保證**）：10k→100k ≈ 10×／~756 交易日 → 要夠高、夠穩、夠分散嘅**成本後日邊**，先有機會喺抗壓包下把中位推近六位。  
W33／W34 測得：去油穩態日邊組合大約只能支撐 ×1.5 中位一萬幾——**缺口喺邊本身**，唔喺未扭嘅 scale 掣。

因此「真 edge」必須同時滿足：

| # | 原理 | 操作化 |
|---|---|---|
| P1 | 樣本內有邊 | `n_is≥100` ∧ `e_is≥0.03`（拒刀鋒 IS） |
| P2 | 唔靠幸運窗 | `is_ratio=e_is/e_oos≥0.60` ∧ `oos_keep=e_oos/e_is≥0.50`（拒 IS≪OOS／OOS 崩） |
| P3 | 成本真實 | live a6cost；主報 **cost×1.5**；`force_fetch=false` 用本地真 bar |
| P4 | 過擬合可殺 | 日曆密封核心：alt-seed ∧ OOS-window ∧ thirds≥2／3 |
| P5 | 組合可抗壓 | 基線硬停≤24% ∧ 超 W27 ∧ p50≥100k；**cost×1.5 同**；主 claim **VS=1** |
| P6 | 唔偷換槓桿 | `oil_mass=0` 入主針；禁用爆硬停／VS&lt;1 換六位數字 |
| P7 | 搜尋可停 | 開跑前鎖範圍；搜盡寫死；唔事後加規格湊過閘 |

**成功升級條件（硬）：** P1–P2 過閘線摺入後，**P4 ∧ P5 同時過** → 先准考慮 `success_claim`；否則一律 `false`。  
「有線但摺入失敗／中位一萬幾」只記測得約束，**唔**當十萬／密封已成。

---

## 3）過閘標準（研究線單一閘條）

沿用 W33 線閘＋W30／W31 密封／抗壓精神；**唔放寬**。

### 3.1 線閘（IS 穩）

必須同時：

- `n_is≥100`
- `e_is≥0.03`
- `is_ratio=e_is/e_oos≥0.60`
- `oos_keep=e_oos/e_is≥0.50`
- 非 USOIL／UKOIL／XNGUSD（研究線主掃；油只可作對照欄，唔入主 claim）
- 成本鍵缺失 → **未掃**（唔造成本、唔當負邊、唔當過閘）

舊粗切（只 IS∧OOS>0）只留對照，**唔再作過閘**。

### 3.2 摺入閘（抗壓）

過程層凍結 W30 精神：`DEG0.33／TAP0.30／FL0.28／R5%／S0.87／VS=1`；**無**為湊 100k 嘅過程微搜抬 scale。  
必須同時：基線硬停≤24% ∧ 超 W27 ∧ p50≥100k；**cost×1.5 同條件**。

### 3.3 密封閘（日曆核心）

必須同時：alt-seed ∧ OOS-window ∧ thirds≥2／3。  
污染須披露（Wave20／G-IS 粗切 holdout 史）；**唔**假稱 virgin。

### 3.4 聯合成功旗

| 旗 | 定義 |
|---|---|
| `line_pass` | §3.1 |
| `joint_stress_pass` | §3.2 |
| `seal_core_pass` | §3.3 |
| `success_claim` | 三者同時 true **且** oil_mass=0 主針 |
| `upgrade_shiwan_claim` | 僅當 `success_claim`；否則 **false** |

---

## 4）候選數據源（本機可接；優先序）

全部假設根目錄 `C:\workspace\a6cow`；本機 worker 上線後執行。雲端本輪**唔**拉 bar、**唔**報假數。

| 優先 | 源 | 用法 | 約束 |
|---:|---|---|---|
| 1 | 本地 MT5 **M5 cache** | 主源；重採樣 M15／H1／H4／D1 | `force_fetch=false` |
| 2 | **live a6cost**（G6 sha 針） | 每市成本地板；×1.5 壓力 | 無鍵＝未掃（如 NZDUSD） |
| 3 | 已刊 **W33 穩態三日頻** | 摺入基線對照（EUR／XAU／XAG） | 只作槽；唔再微調油 |
| 4 | 已刊 **W34 Donchian 三本** | 負對照／相關診斷 | 已證摺入更差；唔當新槓桿 |
| 5 | MT5 在線補洞（可選） | 只補 cache 缺市／缺段 | 須寫明；預設唔開 |
| 6 | 外部公開日頻（匯率／指數） | 僅當 M5 缺且成本可建模 | 次選；要另開成本審核票 |

**明確暫緩：** 無成本模型嘅市；無本地 bar 又未准拉取嘅市；任何「合成 edge／假槓桿」序列。

---

## 5）策略族搜尋隊列（開跑前鎖；搜盡停）

原則：每一族**先宣告本數／規格／市表**，跑完先准下一族；**唔**同族平行無限加格。

| 序 | 族代號 | 核心規則（一句话） | 時框 | 相對上游 | 狀態 |
|---:|---|---|---|---|---|
| — | `atr-band-meanrev` M5／session-ORB | 已廣掃 | M5 | W25–W33 | **族停**（IS 穩新線≈0；刀鋒已拒） |
| — | `donchian-trend` | 收市破先前 N 高低 | M15／H1 | W34 | **族停**（有線但摺入更差） |
| — | 油 tilt／FAILFADE 質量包 | OOS 傾斜油槽 | — | W28–W31 | **禁入主 claim** |
| **A** | `donchian-trend-htf` | 同上，換更高時框 | **H4／D1** | 未掃 | **下一輪 #1** |
| **B** | `atr-expansion-breakout` | ATR 分位擴張＋方向突破（≠純 Donchian） | M15／H1 | 未作 IS 穩主掃 | **下一輪 #2** |
| **C** | `xs-mom-fx-daily` | 跨市截面動能（頂／底籃） | D1（由 M5） | 未掃 | **下一輪 #3** |
| D | `mtf-confirm` | 高時框方向過濾＋低時框入場 | H1→M15 | 待 A–C | 排隊 |
| E | `session-orb-htf` | 開盤區間延續改 H1／H4 | H1／H4 | M5 ORB 已衰 | 排隊 |
| F | `vol-regime-gate` | 波動狀態機開／關既有穩態線 | 日 | 待有新線 | 排隊 |

油／氣（USOIL／UKOIL／XNG）：**對照欄可跑，主 claim 永久 oil_mass=0**。

---

## 6）搜盡停損（寫死；防止假十萬迭代）

### 6.1 單族停損

開跑前鎖 `declared_n`。跑完觸發任一即 `FAMILY_EXHAUSTED`：

1. 已掃／宣告完成（缺成本鍵只計未掃，唔加規格填洞）  
2. **0** 本過 §3.1  
3. 有過閘線，但摺入後 `joint_stress_pass=false` **且** 最佳 cost×1.5 p50 **≤** W33 去油針≈**18.9k**（未抬穩態地板）  
4. 密封核心全紅，且無「只差日曆、抗壓已過」嘅可複驗針  

`FAMILY_EXHAUSTED` → **禁止**事後加 N／RR／市；只准開下一族（新宣告）。

### 6.2 研究線總停損

連續 **3** 族 `FAMILY_EXHAUSTED`，且去油穩態 ×1.5 最佳中位仍 ≤≈19k → `RESEARCH_LINE_PAUSE`：

- 停搜；寫幾何缺口報告（要幾多日邊／幾條低相關穩態線先有機會抗壓過閘）  
- **唔**用油溢價／爆硬停／VS&lt;1 續命  
- 產品線繼續鎖穩態交付；研究線等用戶／協調員開新票先恢復  

### 6.3 永不當作過閘嘅捷徑

| 禁 | 原因 |
|---|---|
| 抬 max_scale 換基線硬停爆笠 | W29／W31 已證假過閘 |
| 油 OOS 傾斜湊 ×1.5≥100k | W30／W33 密封／IS 穩已殺 |
| 刀鋒 IS（&lt;0.03）或 IS≪OOS | W32／W33 閘拒 |
| 未宣告加格／事後剔相關市 | 選擇偏差 |
| 雲端無 bar 卻填中位 | 假數 |

---

## 7）可立即本機真 bar 執行嘅前三實驗

> 本機 worker 暫時離線。以下係**接跑劇本**：上線後按序跑；每實驗開跑前把宣告 JSON 寫入 `research/evidence/…`；跑完先寫手遞再開下一項。  
> **本檔不含任何新測得 p50／E_R。**

### 實驗 1 — `E1_donchian_htf`（族 A）

| 項 | 鎖死值 |
|---|---|
| 目的 | 測「邊嘅缺口係咪低時框噪聲」：H4／D1 Donchian 能否出 IS 穩線並抬高去油摺入地板 |
| 數據 | 本地 M5 cache → 重採樣 H4／D1；`force_fetch=false` |
| 市 | 同 W34 非油 22 市；**排除**油三；NZDUSD 無成本鍵 → 未掃 |
| 規格（每市） | H4：N=20／TS=14；N=55／TS=20。D1：N=20／TS=10；N=55／TS=20；N=100／TS=40。RR=**2.0**；止損 `max(2×ATR, 成本地板)` |
| 宣告本數 | 市有效數 × 5（開跑前用有 cache∧有成本鍵之市數算定 `declared_n`） |
| 線閘 | §3.1 |
| 摺入 | 過閘者按 `min(e_is,e_oos)` 再 `n_is`，最多 3 本；＋W33 穩態三；過程凍結 W30；oil_mass=0 |
| 成功 | §3.4；否則 `success_claim=false` |
| 停損 | §6.1 |
| 建議 runner | `lib/a6research/scripts/run_wave35_donchian_htf_v1.py`（本機實作；雲端只預訂名） |
| 最短接跑（本機） | 見 §8 |

### 實驗 2 — `E2_atr_expansion`（族 B）

| 項 | 鎖死值 |
|---|---|
| 目的 | 同突破類但機制唔同：要波動**擴張**先准突破，降偽突破；睇能否過 IS 穩且摺入優於≈19k |
| 數據 | M5 → M15／H1；成本×1.5 |
| 規則 | ATR(n) 處於近 K 根分位 ≥q **且** 收市破先前 N 高低；每 UTC 日最多一單；兩邊 |
| 規格網格（開跑前鎖） | 時框∈{M15,H1}；N∈{48,96}（M15）／{24,55}（H1）；ATR n∈{14,28}；q∈{0.7,0.8}；RR=2.0 |
| 市 | 非油；優先指數＋金銀＋G10（有 cache∧成本） |
| 宣告 | 開跑前寫死 `declared_n`；跑完不加格 |
| 閘／摺入／停損 | 同 §3、§6 |
| 建議 runner | `lib/a6research/scripts/run_wave35_atr_expansion_v1.py` |

### 實驗 3 — `E3_xs_mom_fx`（族 C）

| 項 | 鎖死值 |
|---|---|
| 目的 | 換「單市序列」為「截面排序」：睇低相關籃子能否提供穩態日邊 |
| 數據 | M5 → D1 收市；G10 有成本鍵子集（預設：EURUSD、GBPUSD、AUDUSD、USDCHF、USDCAD、EURJPY、EURGBP、AUDJPY；開跑前以 cache∩a6cost 實核） |
| 規則 | 每 UTC 日：按過去 L 日收益排序；做多 top-k、做空 bottom-k；等風險權重；持有 1 日；成本按腿計 ×1.5 |
| 規格 | L∈{5,10,20}；k∈{1,2} → 宣告 **6** 本（唔事後加） |
| 會計 | 組合日 R → 再拆 IS／OOS 窗；線閘用組合交易樣本對齊 §3.1（`n_is`＝IS 日數≥100） |
| 摺入 | 若過閘，以測得日邊＋W33 穩態三等權／預先鎖死傾斜（oil=0）做抗壓＋密封 |
| 停損 | 6 本跑完 0 過閘，或摺入未抬過≈18.9k → `FAMILY_EXHAUSTED` |
| 建議 runner | `lib/a6research/scripts/run_wave35_xs_mom_fx_v1.py` |

**執行序：** E1 →（族停或手遞）→ E2 → → E3。**禁止**未寫 E1 手遞就開 E2 加格。

---

## 8）本機接跑手冊（worker 上線後）

### 8.1 環境

```powershell
cd C:\workspace\a6cow
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
# 確認：ENABLE / AllowSend 唔寫入；研究腳本唔觸發下單路徑
```

### 8.2 每實驗固定工序

1. 開 branch：`cursor/wave35-<experiment>-****`  
2. 寫 `research/evidence/wave35_<exp>_2026_12_09/declared_scope.json`（市表、規格、`declared_n`、閘、停損）  
3. 實作 strat＋runner（對齊 W33／W34 模組風格）  
4. 跑真 bar；寫 `lines/*_evidence.json`＋`summary`／`handoff`  
5. 若有過閘線 → 摺入抗壓＋密封（凍結 W30 過程；oil_mass=0）  
6. Store 人話報告：`docs/strategy-research-wave35-…md`  
7. `success_claim`／`upgrade_shiwan_claim` 嚴格跟 §3.4  
8. 觸發 §6 停損則標 `FAMILY_EXHAUSTED`，開下一實驗  

### 8.3 雲端本輪已備

| 產物 | 路徑 |
|---|---|
| 本計劃（store） | `docs/research-line-true-edge-plan-2026-12-09.md` |
| 本計劃（repo PR） | 同相對路徑 |
| 接跑占位目錄 | `research/evidence/research_line_true_edge_plan_2026_12_09/` |

---

## 9）與產品線邊界（雙軌）

| 線 | 做 | 唔做 |
|---|---|---|
| **產品線** | 鎖 W33 穩態可交付（EUR／XAU／XAG 等）；Demo／紙上；8% 對照 | 唔為十萬改生產閘；唔 ENABLE |
| **研究線**（本檔） | 按 §5–§7 搵真 edge；密封證據先升級 | 唔把油假槓桿併入產品交付；唔中途報十萬已成 |

兩線共享紅線：`ENABLE=false`；`AllowSend=false`；期望≠保證。

---

## 10）明確未做／禁做

| 項 | 狀態 |
|---|---|
| 本輪本機真 bar 實跑 E1–E3 | **未**（worker 離線） |
| 任何新 p50／E_R 數字 | **無**（唔造假） |
| 升級「十萬已成」 | **否** |
| 改生產 8%／ENABLE／AllowSend | **禁** |
| 用油 OOS 溢價做研究線主 claim | **禁** |
| 正式 G-PORT／virgin 密封 bar／G-11-14 重裁 | **未** |
| 過程微搜 scale 湊 100k | **禁**（除非抗壓∧密封已過後嘅另票） |

---

## 11）閘旗（本檔）

| 閘 | 結果 |
|---|---|
| 上游 W28–34 對齊 | **過**（書面） |
| 真 edge 閘條鎖死 | **過**（§3） |
| 候選源／族／停損鎖死 | **過**（§4–§6） |
| 前三本機實驗可接跑 | **過**（§7–§8；待執行） |
| 聯合抗壓／密封實測 | **未跑** |
| `success_claim` | **false** |
| `upgrade_shiwan_claim` | **false** |

---

**RESEARCH_ONLY。研究線真 edge 計劃已鎖：過閘＝IS 穩∧密封∧抗壓；搜盡停損已寫死；前三實驗待本機真 bar。上游穩態去油≈19k；十萬靠未密封油 OOS——唔作主 claim。唔改生產 8%。ENABLE=false。AllowSend=false。期望≠保證。**

*完。*
