---
cursor:
  subagentId: "bc-4c3a34ed-35a2-5a1d-8339-941daeef6de0"
---

# 百倍所需厚邊搜尋 — holding-cost-wall-htf — 2026-12-10

整理時間：2026-12-10 22:15（香港時間 UTC+8）  
Tracker：**AC-248**（父 **AC-131**）  
誰做：本機工人 `bc-4c3a34ed-35a2-5a1d-8339-941daeef6de0` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**（path／CL／BD／WA／OL／signed-body／range-return 禁再開）；上游 PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`holding-cost-wall-htf`** — **持倉成本牆**：`rtc`＝a6cost round-trip×1.5（WF `stress_cost_price`）；`wall_atr=max(rtc/ATR,0.05)`；`disp_atr=(C−C_look)/ATR`；`excess=disp_atr/wall_atr`；`|excess|≥WALL_HI=10.0`×HcwMin → 鎖 dir＋excess_ref → **HcwClear＝excess 再擴 ≥EXT_WALL=0.50**／**HcwFail＝|excess|≤WALL_FAIL=0.50 崩潰反向**／**HcwBoth**（Clear 優先）；H1 Look=12 Min=3 Fade=6 RT=48 TS=48；H4 Look=6 Min=2 Fade=3 RT=18 TS=18；**≠ 單 bar OHLC 幾何**；**≠ range-return／SB／OL／CLV／BD／WA／PE**；**≠ ICT displacement_leg**；**≠** bar／session-range／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：range-return 0／24 → `FAMILY_EXHAUSTED`（近失≈0.047%/日）＋ **BAR_OHLC_GEOM_PAUSE** → 本族（跳離單 bar OHLC）。

---

## 一句

**族 `holding-cost-wall-htf`（excess=((C−C_look)/ATR)/max(rtc×1.5/ATR,0.05)≥10.0 ×HcwMin → 鎖 dir＋excess_ref → HcwClear EXT／HcwFail FAIL／HcwBoth；H1 Look=12 Min=3 Fade=6 RT=48；H4 Look=6 Min=2 Fade=3 RT=18；中低頻；≠ bar OHLC geom／RR／SB／OL／CLV／BD／WA／PE／paused；cost×1.5；oil_mass=0）IS-stable 過閘 1／24。過閘格＝XAUUSD H1 HcwBoth（n_is=275；e_is=+0.100；e_oos=+0.080；is_ratio=1.24；oos_keep=0.805；代理≈0.0643%/日）≪0.61%。主因失敗標籤＝e_is_nonpos=19＋e_oos_nonpos=16＋n_is=10。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`（有線但遠低目標；唔加格／放寬）。※ 下一＝`session-overlap-liquidity-htf`（時段重疊流動性；≠ holding-cost-wall／bar OHLC）。**

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守**（油三＋USDCAD 排除） |
| R4 | cost×1.5 主報 | **守**（WF `stress_cost_price` 注入 rtc） |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守** |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守** |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守** |
| R13+ | **BAR_OHLC_GEOM_PAUSE**；禁重開耗盡／PASS_BELOW | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（1 過閘但代理≪0.61%；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 range-return 全表維持；**BAR_OHLC_GEOM_PAUSE** 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| acceptance-rejection 等 PASS_BELOW | **唔重開** |
| **本輪** `holding-cost-wall-htf` | **1／24 → `PASS_BELOW_0P61`**（唔加格／唔放寬） |

---

## 2）機制（跑前鎖）

`rtc`＝符號 a6cost round-trip×1.5（與 WF 同源）；`wall_atr=max(rtc/ATR,0.05)`；`disp_atr=(C−C[look])/ATR`；`excess=disp_atr/wall_atr`。  
結構校準：EURUSD H1 Look=12、rtc≈0.00036 → `|excess|` 分位近 p85–p90 → **WALL_HI=10.0**（arms_at_min≈167；非 OOS 調）。WALL_FAIL=0.50；EXT_WALL=0.50。  
※ 只用 close＋ATR＋成本；**唔**用單 bar (O,H,L) 幾何微變。

---

## 3）宣告

4 市 × {H1,H4} × {HcwFail,HcwClear,HcwBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **1／24**。失敗標籤：e_is_nonpos=19；e_oos_nonpos=16；n_is=10；is_ratio=5；oos_keep=3；e_is_knife=1。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| **XAUUSD H1 HcwBoth** | **275** | **+0.100** | **+0.080** | **0.0643** | **IS-stable 過閘**；is_ratio=1.24；oos_keep=0.805；仍 ≪0.61% |
| XAUUSD H1 HcwFail | 229 | +0.016 | +0.105 | 0.0764 | e_is_knife＋is_ratio；唔准入 |
| XAUUSD H1 HcwClear | 156 | −0.018 | +0.199 | 0.0917 | e_is≤0＋is_ratio；唔准入 |
| XAGUSD H4 HcwClear | 62 | +0.426 | +0.121 | 0.0254 | n_is＋oos_keep；唔准入 |

距目標：過閘代理相對 0.61% ≈**9.5×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **1／24** 但最佳日率代理≈**0.0643%/日 ≪ 0.61%** → **`PASS_BELOW_0P61`**。  
唔加格／放寬／改 knobs／重開 BAR_OHLC_GEOM／重開耗盡系。  
持倉成本牆有線但厚邊量級不足 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_holding_cost_wall_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_holding_cost_wall_htf_2026_12_10_run.log`
- 模組：`lib/a6research/holding_cost_wall_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_holding_cost_wall_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_holding_cost_wall_from_range_return.py`
- 探針：`lib/a6research/scripts/_probe_hcw_freq.py`
- 分支：`cursor/holding-cost-wall-htf-6de0` @ `C:\workspace\a6cow`
- 全文：`docs/holding-cost-wall-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`session-overlap-liquidity-htf`** — 時段重疊流動性（London–NY overlap 等；非單 bar OHLC；≠ holding-cost-wall／RR／SB／OL／CLV／BD／WA／PE／paused）。同層備選：事件窗口。ENABLE=false；唔問用戶。

---

## 三句

1. **1／24 過閘；`PASS_BELOW_0P61`；最佳代理≈0.0643%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；有線唔夠厚。**  
3. **下一＝`session-overlap-liquidity-htf`；ENABLE=false。**
