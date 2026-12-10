# 百倍所需厚邊搜尋 — body-dominance-trend-htf — 2026-12-10

整理時間：2026-12-10 21:45（香港時間 UTC+8）  
Tracker：**AC-243**（父 **AC-131**）  
誰做：本機工人 `bc-3dd7cf0d-8526-5491-81d6-e790378bf5b4` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**（ND／Normal／NV／TD／DD／Spike 唔重開）；**MQ／BO-retest／FBF／LSR／OB／breaker／displacement／mss-bos／choch／eqh-eql／inducement／BPR／PB／RB／CISD／Judas／SilverBullet／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG／VWAP／POC／VAH-VAL／HVN-LVN／IB／SP／halfback／range-extension／open-drive／open-test-drive／open-rejection-reverse／open-auction／neutral-day／normal-day／normal-variation／trend-day／double-distribution／spike-day／initiative-responsive／buying-selling-tail／balance-rotation／ledge-reclaim／value-area-migration／composite-profile／profile-shape／failed-auction／vol-compression-break／return-autocorr-fade／volatility-compression／path-efficiency／close-location 耗盡唔重開**；**FVG／IFVG／SMT／VolumeImbalance／UnfinishedAuction／excess／one-time-framing／bracketed-auction／overnight-inventory／acceptance-rejection PASS_BELOW 唔重開**。  
※ 族名鎖定 **`body-dominance-trend-htf`** — **實體主導**：`BD=|C−O|/(H−L)`；`mean_bd=SMA(BD,8)` ≥0.50 連續 BdMin＋同向 body_dir=sign(C−O) → 鎖方向＋BOX_N → **BdWith＝方向箱外 EXT_MIN·ATR 收盤延續**／**BdFade＝mean_bd≤0.35 崩潰反向**／**BdBoth**（With 優先）；H1 BdMin=4 Box=12 Fade=6 RT=48；H4 BdMin=3 Box=6 Fade=3 RT=18；ext=0.20·ATR；**≠ close-location CLV**（(C−L)/(H−L)）；**≠ path-efficiency**（|ΔC|/Σ(H−L)）；**≠ Kaufman ER**；**≠ MQ**；**≠ volatility-compression**；**≠ VCB**；**≠ return-autocorr**；**≠** bar／session-range；**唔**用 `mitigation-block`。  
期望≠保證。

能力對齊（用戶鎖，2026-12-10）：
- 四位→五位能力亦要；五位能力要有；並可由五位→六位（機構級大腦方向）
- 無論資金幾大細，系統要似專家交易員 **24h** 運作
- 厚邊＋大腦工程對齊呢條；**未過閘唔報已成**；過閘但遠低於 0.61% 亦**唔**報達標
- 部署期望：約 $10k → $20–30 萬／VPS 三年自主（期望≠保證；未密封唔 ENABLE）

上游：
- close-location：`docs/close-location-trend-htf-2026-12-10.md`（0／24 → `FAMILY_EXHAUSTED`；近失≈0.016%/日；下一＝本族）
- path-efficiency／volatility-compression：0／24 → `FAMILY_EXHAUSTED`
- acceptance-rejection：1／24 → `PASS_BELOW_0P61`
- 閘：Wave33 IS-stable（`n_is≥100` ∧ `e_is≥0.03` ∧ `is_ratio≥0.60` ∧ `oos_keep≥0.50`）— **唔放寬**

---

## 一句

**族 `body-dominance-trend-htf`（mean-BD=SMA(|C−O|/(H−L),8)≥0.50 ×BdMin＋同向 body → 鎖 dir＋BOX → BdWith WITH／BdFade BD≤0.35 崩潰／BdBoth；ext=0.20·ATR；H1 BdMin=4 Box=12 Fade=6 RT=48；H4 BdMin=3 Box=6 Fade=3 RT=18；中低頻；≠ CLV／path-efficiency／Kaufman／MQ／vol-compression／VCB／return-autocorr／bar／session-range；≠ MP／ICT 耗盡系；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=24＋e_oos_nonpos=18＋e_is_nonpos=17。近失正 OOS 代理≈0.0715%/日（XAGUSD H1 BdWith；n_is=48；e_is＜0；唔准入）≪0.61%。結構最近閘＝XAUUSD H1 BdWith（n_is=43；e_is=+0.177；e_oos=+0.295；oos_keepOK；只差 n_is＋is_ratio=0.599；代理≈0.0362%/日；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`wick-asymmetry-trend-htf`。**

狀態：`MEANREV_STAT_PAUSE`／`OPENING_GAP_PAUSE`／`SESSION_RANGE_PAUSE`／`MP_DAYTYPE_PAUSE`／`BAR_PATTERN_PAUSE`（維持）；close-location／path-efficiency／volatility-compression＝`FAMILY_EXHAUSTED`；本族＝`FAMILY_EXHAUSTED`；acceptance-rejection＝`PASS_BELOW_0P61`。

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
| R13–R87 | 禁重開 MQ…／VCB／vol-compression／path-efficiency／close-location／acceptance-rejection／failed-auction 等 | **守** |
| R88 | 四位→五位→六位；24h 專家；$10k→$20–30萬路徑 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停族（本輪唔重開）

| 族／實驗 | 狀態 |
|---|---|
| 上游至 close-location 全表 | 見 `docs/close-location-trend-htf-2026-12-10.md` §1 |
| `close-location-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `path-efficiency-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `volatility-compression-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `acceptance-rejection-htf` | **1／24 → `PASS_BELOW_0P61`** |
| `vol-compression-break-htf`（分位） | **0／24 → 耗盡**（唔重開） |
| `return-autocorr-fade-htf` | **0／24 → 耗盡** |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| **本輪** `body-dominance-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）點解揀呢族（第一性原理）

| 準則 | 本族 |
|---|---|
| 未耗盡非 paused／exhausted／PASS_BELOW 系 | ≠ CLV 收盤位置；≠ path-efficiency range-path；≠ Kaufman／MQ；≠ vol-compression；本族＝**bar 內實體佔 range 比例** |
| 厚邊敘事 | 高 BD 連串＋同向實體＝主動單邊主導 → WITH 延續；BD 塌至影線主導 → FADE |
| 中低頻過成本牆 | H1 TS=48→48h；H4 TS=18→72h |
| oil_mass=0 | EUR／GBP／XAU／XAG |
| 本機針 | 四市均有 M5 cache ∧ a6cost |

機制（跑前鎖死）：`mean_bd=SMA(|C−O|/(H−L),8)` ≥0.50 ×BdMin＋同向 `sign(C−O)` → 鎖 dir＋BOX → EXT WITH／BD≤0.35 FADE；每日最多一單；無假槓桿；**唔**事後改 knobs／放寬 n_is。  
※ 結構頻度校準：EURUSD H1 look=8 分位 p75≈0.508／p10≈0.328 → 鎖 **HI=0.50／FADE=0.35**（arms_at_min≈72；唔睇 OOS 期望）。0.55 更稀（arms≈23），唔事後換。

結構披露：多數格樣本牆（全格 n_is&lt;100）＋負邊／OOS 衰；結構最近閘只差 n_is＋極微 is_ratio（XAU H1 BdWith is_ratio=0.599）——**唔**降閘湊過。

---

## 3）宣告（跑前鎖定，事後唔加格）

| 項 | 值 |
|---|---|
| 族 | `body-dominance-trend-htf` |
| 市 | EURUSD；GBPUSD；XAUUSD；XAGUSD |
| 時框 | H1（RT=48；BdMin=4；Box=12；Fade=6；HI=0.50；FADE=0.35；look=8；ext=0.20；mode∈{BdFade,BdWith,BdBoth}）；H4（RT=18；BdMin=3；Box=6；Fade=3；同上） |
| 錨 | mean-|C−O|/(H−L) 主導＋同向 body＋BOX WITH／BD 崩潰 FADE（固定；≠ CLV；≠ path-efficiency；≠ Kaufman；≠ vol-compression） |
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
| BdFade／BdWith／BdBoth | 8／8／8 | 0／0／0 |

失敗標籤：`n_is`＝24；`e_oos_nonpos`＝18；`e_is_nonpos`＝17；`is_ratio`＝6；`oos_keep`＝5；`e_is_knife`＝1。

### 過閘格

（無）

### 近失／結構近閘（**唔准入**／遠低於目標）

| cell | n_is | e_is | e_oos | 代理%/日 | 差幾多 |
|---|---:|---:|---:|---:|---|
| XAGUSD H1 BdWith | 48 | −0.062 | +0.532 | **0.0715** | n_is＋e_is_nonpos（最佳正 OOS 代理；唔准入） |
| XAUUSD H1 BdWith | 43 | +0.177 | +0.295 | 0.0362 | **n_is＋is_ratio=0.599**（結構最近閘；唔准入） |
| XAUUSD H1 BdBoth | 48 | +0.085 | +0.238 | 0.0348 | n_is＋is_ratio（唔准入） |
| XAGUSD H1 BdBoth | 55 | −0.076 | +0.233 | 0.0380 | n_is＋e_is_nonpos（唔准入） |

讀法：0 格過閘。最佳正 OOS 非准入代理≈0.0715%/日（n_is=48、e_is 負）——遠低於 0.61%。結構最近＝XAU BdWith 只差 n_is＋極微 is_ratio（0.599 vs 0.60），但代理仍≪目標。**唔**事後降閘／改 knobs 湊過。

### 對 0.61%/日 缺口

| 針 | 值 |
|---|---:|
| 目標（100×／3y；五～六位路徑對齊） | **0.6110%/日** |
| W33 密封 | 0.0846%/日 |
| 本族最佳非准入代理 | **≈0.0715%/日** |
| 距目標（相對近失代理） | **約 8.55×** |
| 距目標（相對 W33） | **仍要 ≈7.22×** |
| `success_claim_3y_100x` | **false** |
| 四位→五位→六位 | **未貢獻達標** |

---

## 5）過閘／能力判定

| 閘 | 結果 |
|---|---|
| IS-stable | **0／24** |
| 接近 0.61%/日 | **否** |
| `success_claim_3y_100x` | **false** |
| ENABLE／AllowSend | **false／false** |
| 假槓桿 | **無** |
| 暫停／耗盡系 | **全部維持**；本族→`FAMILY_EXHAUSTED`；close-location／path-efficiency／vol-compression→耗盡維持；acceptance-rejection→`PASS_BELOW` |
| 四→五→六位／24h 專家／$10k→$20–30萬 | **方向對齊；本族未抬至目標日率** |

讀法：mean-BD 實體主導趨勢喺宣告網下 **0** 格過閘 → **`FAMILY_EXHAUSTED`**。**唔**加格／放寬閘／改 knobs／重開暫停／耗盡／PASS_BELOW／close-location／path-efficiency／Kaufman／vol-compression。

---

## 6）證據路徑（repo）

- `research/evidence/thick_edge_body_dominance_trend_htf_2026_12_10/`
  - `thick_edge_body_dominance_trend_htf_summary.json`
  - `thick_edge_body_dominance_trend_htf_handoff.json`
  - `thick_edge_body_dominance_trend_htf_scope.json`
  - `thick_edge_body_dominance_trend_htf_index.json`
  - `lines/*_evidence.json`（24 格）
- 模組：`lib/a6research/body_dominance_trend_htf_v1.py`
- 策略：`lib/a6research/body_dominance_trend_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_body_dominance_trend_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_body_dominance_from_close_location.py`
- 分支：`cursor/body-dominance-trend-htf-f5b4`
- 本機：`C:\workspace\a6cow`

---

## 7）下一族（唔問用戶）

1. **本族結論**：`FAMILY_EXHAUSTED`；0 格 IS-stable；近失代理≈0.0715%/日 ≪0.61%。  
2. **暫停／耗盡系**：全部維持；acceptance-rejection／bracketed／excess／OTF… PASS_BELOW 維持；close-location／path-efficiency／vol-compression／VCB／return-autocorr／MQ 耗盡唔重開。本族耗盡 **唔重開**。  
3. **下一最短非上述系厚邊族**：`wick-asymmetry-trend-htf` — 影線不對稱 `(UW−LW)/(H−L)` 延續（≠ body-dominance |C−O|/(H−L)；≠ close-location CLV；≠ path-efficiency；≠ Kaufman／MQ；≠ volatility-compression；≠ VCB；≠ return-autocorr；≠ bar／session-range；oil_mass=0）。※ 仍**唔**用 `mitigation-block`。  
4. 繼續禁：超短、假槓桿、放寬閘、油溢價、再開暫停／耗盡／PASS_BELOW／body-dominance／close-location／path-efficiency／vol-compression／acceptance-rejection／Kaufman／MQ／MP 日型系、事後降閘湊日率。  
5. 能力鎖維持：四位→五位亦要；五位→六位；無論資金大小似專家 24h；厚邊＋大腦對齊；$10k→$20–30萬／VPS三年；未達 0.61% 唔報已成。

---

## 三句結論

1. **`body-dominance-trend-htf` 過閘 0／24；`FAMILY_EXHAUSTED`；近失≈0.0715%/日 ≪0.61%。**  
2. **`success_claim_3y_100x=false`；四→五→六位／24h 專家／$10k→$20–30萬方向對齊但本族未抬邊；全部暫停／耗盡／PASS_BELOW 維持。**  
3. **下一非 body-dominance＝`wick-asymmetry-trend-htf`；ENABLE=false。**

---

*完。MEANREV_STAT_PAUSE／OPENING_GAP_PAUSE／SESSION_RANGE_PAUSE／MP_DAYTYPE_PAUSE／BAR_PATTERN_PAUSE 維持。期望≠保證。*
