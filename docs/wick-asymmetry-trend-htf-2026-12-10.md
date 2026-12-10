# 百倍所需厚邊搜尋 — wick-asymmetry-trend-htf — 2026-12-10

整理時間：2026-12-10 21:50（香港時間 UTC+8）  
Tracker：**AC-244**（父 **AC-131**）  
誰做：本機工人 `bc-e56c99e0-3bcc-57bf-8d9b-655c0a07c6ef` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**（ND／Normal／NV／TD／DD／Spike 唔重開）；**MQ／BO-retest／FBF／LSR／OB／breaker／displacement／mss-bos／choch／eqh-eql／inducement／BPR／PB／RB／CISD／Judas／SilverBullet／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG／VWAP／POC／VAH-VAL／HVN-LVN／IB／SP／halfback／range-extension／open-drive／open-test-drive／open-rejection-reverse／open-auction／neutral-day／normal-day／normal-variation／trend-day／double-distribution／spike-day／initiative-responsive／buying-selling-tail／balance-rotation／ledge-reclaim／value-area-migration／composite-profile／profile-shape／failed-auction／vol-compression-break／return-autocorr-fade／volatility-compression／path-efficiency／close-location／body-dominance 耗盡唔重開**；**FVG／IFVG／SMT／VolumeImbalance／UnfinishedAuction／excess／one-time-framing／bracketed-auction／overnight-inventory／acceptance-rejection PASS_BELOW 唔重開**。  
※ 族名鎖定 **`wick-asymmetry-trend-htf`** — **影線不對稱**：`WA=(UW−LW)/(H−L)`；`UW=H−max(O,C)`；`LW=min(O,C)−L`；`mean_wa=SMA(WA,8)`；`|mean_wa|≥0.20` 連續 WaMin → 鎖拒絕方向（+WA→SHORT／−WA→LONG）＋BOX_N → **WaWith＝方向箱外 EXT_MIN·ATR 收盤延續**／**WaFade＝|mean_wa|≤0.08 對稱崩潰反向**／**WaBoth**（With 優先）；H1 WaMin=4 Box=12 Fade=6 RT=48；H4 WaMin=3 Box=6 Fade=3 RT=18；ext=0.20·ATR；**≠ body-dominance**（|C−O|/(H−L)）；**≠ close-location CLV**（(C−L)/(H−L)）；**≠ path-efficiency**（|ΔC|/Σ(H−L)）；**≠ Kaufman ER**；**≠ MQ**；**≠ volatility-compression**；**≠ VCB**；**≠ return-autocorr**；**≠ buying-selling-tail**；**≠** bar／session-range；**唔**用 `mitigation-block`。  
期望≠保證。

能力對齊（用戶鎖，2026-12-10）：
- 四位→五位能力亦要；五位能力要有；並可由五位→六位（機構級大腦方向）
- 無論資金幾大細，系統要似專家交易員 **24h** 運作
- 厚邊＋大腦工程對齊呢條；**未過閘唔報已成**；過閘但遠低於 0.61% 亦**唔**報達標
- 部署期望：約 $10k → $20–30 萬／VPS 三年自主（期望≠保證；未密封唔 ENABLE）

上游：
- body-dominance：`docs/body-dominance-trend-htf-2026-12-10.md`（0／24 → `FAMILY_EXHAUSTED`；近失≈0.072%/日；下一＝本族）
- close-location／path-efficiency／volatility-compression：0／24 → `FAMILY_EXHAUSTED`
- acceptance-rejection：1／24 → `PASS_BELOW_0P61`
- 閘：Wave33 IS-stable（`n_is≥100` ∧ `e_is≥0.03` ∧ `is_ratio≥0.60` ∧ `oos_keep≥0.50`）— **唔放寬**

---

## 一句

**族 `wick-asymmetry-trend-htf`（mean-WA=SMA((UW−LW)/(H−L),8) |m|≥0.20 ×WaMin → 鎖 rejection-dir＋BOX → WaWith WITH／WaFade |WA|≤0.08 崩潰／WaBoth；ext=0.20·ATR；H1 WaMin=4 Box=12 Fade=6 RT=48；H4 WaMin=3 Box=6 Fade=3 RT=18；中低頻；≠ BD／CLV／path-efficiency／Kaufman／MQ／vol-compression／VCB／return-autocorr／buying-selling-tail／bar／session-range；≠ MP／ICT 耗盡系；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=24＋e_oos_nonpos=19＋e_is_nonpos=13。近失正 OOS 代理≈0.0277%/日（XAUUSD H4 WaBoth；n_is=23；is_ratio=0.098；唔准入）≪0.61%。結構最近閘＝XAUUSD H4 WaWith（n_is=12；e_is=+0.544；e_oos=+0.725；is_ratio=0.751；oos_keepOK；只差 n_is；代理≈0.0254%/日；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`open-location-trend-htf`。**

狀態：`MEANREV_STAT_PAUSE`／`OPENING_GAP_PAUSE`／`SESSION_RANGE_PAUSE`／`MP_DAYTYPE_PAUSE`／`BAR_PATTERN_PAUSE`（維持）；body-dominance／close-location／path-efficiency／volatility-compression＝`FAMILY_EXHAUSTED`；本族＝`FAMILY_EXHAUSTED`；acceptance-rejection＝`PASS_BELOW_0P61`。

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守**（油三＋USDCAD 排除） |
| R4 | cost×1.5 主報 | **守** |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守** |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守** |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守** |
| R13–R88 | 禁重開 MQ…／VCB／vol-compression／path-efficiency／close-location／body-dominance／acceptance-rejection／failed-auction 等 | **守** |
| R89 | 四位→五位→六位；24h 專家；$10k→$20–30萬路徑 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停族（本輪唔重開）

| 族／實驗 | 狀態 |
|---|---|
| 上游至 body-dominance 全表 | 見 `docs/body-dominance-trend-htf-2026-12-10.md` §1 |
| `body-dominance-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `close-location-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `path-efficiency-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `volatility-compression-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `acceptance-rejection-htf` | **1／24 → `PASS_BELOW_0P61`** |
| `vol-compression-break-htf`（分位） | **0／24 → 耗盡**（唔重開） |
| `return-autocorr-fade-htf` | **0／24 → 耗盡** |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| **本輪** `wick-asymmetry-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）點解揀呢族（第一性原理）

| 準則 | 本族 |
|---|---|
| 未耗盡非 paused／exhausted／PASS_BELOW 系 | ≠ BD 實體佔比；≠ CLV 收盤位置；≠ path-efficiency range-path；≠ Kaufman／MQ；≠ vol-compression；≠ buying-selling-tail（MP）；本族＝**bar 內上下影線不對稱** |
| 厚邊敘事 | 持續上影主導＝高位拒絕 → SHORT WITH；持續下影主導＝低位拒絕 → LONG WITH；不對稱塌向 0 → FADE |
| 中低頻過成本牆 | H1 TS=48→48h；H4 TS=18→72h |
| oil_mass=0 | EUR／GBP／XAU／XAG |
| 本機針 | 四市均有 M5 cache ∧ a6cost |

機制（跑前鎖死）：`mean_wa=SMA((UW−LW)/(H−L),8)` `|m|≥0.20` ×WaMin → 鎖 rejection-dir＋BOX → EXT WITH／`|m|≤0.08` FADE；每日最多一單；無假槓桿；**唔**事後改 knobs／放寬 n_is。  
※ 結構頻度校準：EURUSD H1 look=8 分位 p90(|mean_wa|)≈0.198 → 鎖 **HI=0.20／FADE=0.08**（arms_at_min≈91；唔睇 OOS 期望）。

結構披露：全格樣本牆（n_is&lt;100）＋多數負 OOS；結構最近閘只差 n_is（XAU H4 WaWith）——**唔**降 n_is 湊過。

---

## 3）宣告（跑前鎖定，事後唔加格）

| 項 | 值 |
|---|---|
| 族 | `wick-asymmetry-trend-htf` |
| 市 | EURUSD；GBPUSD；XAUUSD；XAGUSD |
| 時框 | H1（RT=48；WaMin=4；Box=12；Fade=6；HI=0.20；FADE=0.08；look=8；ext=0.20；mode∈{WaFade,WaWith,WaBoth}）；H4（RT=18；WaMin=3；Box=6；Fade=3；同上） |
| 錨 | mean-(UW−LW)/(H−L) 不對稱＋拒絕方向＋BOX WITH／對稱崩潰 FADE（固定；≠ BD；≠ CLV；≠ path-efficiency；≠ Kaufman；≠ vol-compression） |
| 成本 | a6cost RT ×1.5；`force_fetch=false` |
| 成功（本票） | ≥1 IS-stable **且** 日率代理接近 0.61%/日 |
| 宣告格數 | 4 市 × 6 TF-mode＝**24** |

日率代理（披露、非密封）：`1% 風險／筆 × E[R] × 日成交`。

---

## 4）結果總表（cost×1.5）

IS-stable 過閘：**0／24**。

| 切片 | 已掃 | 過閘 |
|---|---:|---:|
| H1 | 12 | 0 |
| H4 | 12 | 0 |
| EUR／GBP／XAU／XAG | 6／6／6／6 | 0／0／0／0 |
| WaFade／WaWith／WaBoth | 8／8／8 | 0／0／0 |

失敗標籤：`n_is`＝24；`e_oos_nonpos`＝19；`e_is_nonpos`＝13；`oos_keep`＝7；`e_is_knife`＝2；`is_ratio`＝2。

### 過閘格

（無）

### 近失／結構近閘（**唔准入**／遠低於目標）

| cell | n_is | e_is | e_oos | 代理%/日 | 差幾多 |
|---|---:|---:|---:|---:|---|
| XAUUSD H4 WaBoth | 23 | +0.051 | +0.527 | **0.0277** | n_is＋is_ratio（最佳正 OOS 代理；唔准入） |
| XAUUSD H4 WaWith | 12 | +0.544 | +0.725 | 0.0254 | **只差 n_is**（結構最近閘；唔准入） |
| EURUSD H1 WaFade | 41 | +0.015 | +0.188 | 0.0242 | n_is＋e_is_knife＋is_ratio（唔准入） |
| XAUUSD H1 WaWith | 28 | +0.507 | +0.150 | 0.0088 | n_is＋oos_keep（唔准入） |

讀法：0 格過閘。最佳正 OOS 非准入代理≈0.0277%/日——遠低於 0.61%。結構最近＝XAU H4 WaWith 只差 n_is，但樣本遠低於 100 且代理仍≪目標。**唔**事後降閘／改 knobs 湊過。

### 對 0.61%/日 缺口

| 針 | 值 |
|---|---:|
| 目標（100×／3y；五～六位路徑對齊） | **0.6110%/日** |
| W33 密封 | 0.0846%/日 |
| 本族最佳非准入代理 | **≈0.0277%/日** |
| 距目標（相對近失代理） | **約 22.0×** |
| 距目標（相對 W33） | **仍要 ≈7.22×** |
| `success_claim_3y_100x` | **false** |
| 四位→五位→六位 | **未貢獻達標** |

---

## 5）過閘／能力判定

| 閘 | 結果 |
|---|---|
| IS-stable | **0／24** |
| 近 0.61% 宣稱 | **false** |
| `success_claim_3y_100x` | **false** |
| ENABLE | **false** |
| 狀態 | **`FAMILY_EXHAUSTED`** |

唔加格／放寬／改 knobs／重開耗盡系。

---

## 6）證據

- Repo：`research/evidence/thick_edge_wick_asymmetry_trend_htf_2026_12_10/`
- 模組：`lib/a6research/wick_asymmetry_trend_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_wick_asymmetry_trend_htf_v1.py`
- 分支：`cursor/wick-asymmetry-trend-htf-c6ef` @ `C:\workspace\a6cow`
- 全文：`docs/wick-asymmetry-trend-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`open-location-trend-htf`** — `(O−L)/(H−L)`；≠ wick-asymmetry／body-dominance／CLV／PE／Kaufman／vol-compression／paused。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0277%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標。**  
3. **下一＝`open-location-trend-htf`；ENABLE=false。**
