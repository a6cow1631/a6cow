# 第四十四波 · JP225 U1 IS／OOS 穩定化 — 2026-12-09

整理時間：2026-12-09 21:15（香港時間 UTC+8）  
Tracker：AC-139 超短高頻$1000支線  
對齊：Wave43 近失 3 格；PR#32；Wave42 Demo 校準成本地板  
性質：**RESEARCH_ONLY** — ≠ ENABLE、≠ 已成 3 日爆發  
**ENABLE=false**；**AllowSend=false**；**oil_mass=0**；生產 8% 不改；唔寫 EVENTS。期望≠保證。

---

## 一句

**Wave44 只鎖 Wave43 三本 e_is≥0.03 中心做穩定化小網（43／43）。校準地板主欄線閘過 3 本（long-only／tail-trim）；fold／seal 0；success_claim=false。3 日路徑中位終值 ≈$1006–1010（非爆發）。a6×1.5 對照仍不過。閘不放寬。**

---

## 紅線

| 項 | 狀態 |
|---|---|
| ENABLE／AllowSend | **false／false** |
| e_is／is_ratio／oos_keep／n_is | ≥0.03／≥0.60／≥0.50／≥300 **不放寬** |
| oil_mass | **0** |
| 假槓桿／造假 3 日終值 | **無** |
| 事後加格／事後放寬 is_ratio | **禁** |
| force_fetch | **false**（真 M1 cache） |

---

## 中心（Wave43 抽出；開跑前鎖）

| center | Wave43 cell | e_is | is_ratio |
|---|---|---:|---:|
| Z0p8 | M20-Z0.8-TS12-RR1.2-H24 | 0.0506 | 0.327 |
| TS16 | M20-Z1.0-TS16-RR1.2-H24 | 0.0423 | 0.296 |
| RR1p5 | M20-Z1.0-TS12-RR1.5-H24 | 0.0401 | 0.224 |

## 密封小網（開跑前宣告；`declared_n=43`）

| 軸 | 預先鎖定 |
|---|---|
| session | ASIA／TOKYO_EXT |
| holding | TS ±4 |
| RR | 鄰近離散格 |
| filter | max_per_day=4；side=long／short |
| split_frac | is_frac∈{0.55,0.70,0.75} |
| split_trim | trim_head_10d／trim_tail_10d |
| 成本兩欄 | **校準 Demo 地板（主）** vs **a6cost×1.5（對照）** |

---

## 結果（主欄＝校準地板）

| 指標 | 值 |
|---|---|
| declared／scanned／線閘 pass | **43／43／3** |
| e_is≥0.03（含未過全閘） | 28 |
| is_ratio≥0.60 | 3（＝線閘 passers） |
| fold stress／seal／both | 0／0／0 |
| success_claim | **false** |
| 3 日路徑 | 已開（3 passers）；中位終值 ≈$1006–1010 |

### 線閘 3 本（calib）

| cell | e_is | is_ratio | oos_keep | a6×1.5 e_is |
|---|---:|---:|---:|---:|
| TS16 **long-only** | 0.0318 | 0.840 | 1.19 | −0.0064 |
| RR1p5 **long-only** | 0.0579 | 1.755 | 0.570 | 0.0196 |
| RR1p5 **trim_tail_10d** | 0.0523 | 1.347 | 0.743 | 0.0139 |

### $1000 × ≈3 日路徑（研究；期望≠保證）

| cell | calib final_p50 | calib mdd_p50 | a6×1.5 final_p50 |
|---|---:|---:|---:|
| TS16-FL8 | ~1009 | ~0.069 | ~995 |
| RR1p5-FL8 | ~1010 | ~0.069 | ~996 |
| RR1p5-TRtail10d | ~1006 | ~0.076 | ~996 |

→ 線閘過，但 3 日中位增值極小；**唔報已成爆發**。a6×1.5 對照終值 < 本金。

---

## 缺口（邊喺樣本內出現但跨段不穩）

- **Z0p8 族**：全軸仍 is_ratio&lt;0.60（最高約 0.425 @ is_frac=0.70）；e_is 可到 0.066 但仍 IS≪OOS。
- **both-side H24 重播**：三中心重播維持 Wave43 形——IS 有邊、跨段比值失敗。
- **穩定化奏效處**：`side_mode=long` 令 TS16／RR1p5 翻轉 IS≪OOS；`trim_tail_10d` 令 RR1p5 過線閘——屬預先宣告軸，非 peek 後加格。
- **對照欄**：三 passer 喺 a6×1.5 下 e_is 全 &lt;0.03。
- **fold／seal**：ultra_passers 與 stable3+ultra 聯合抗壓／密封皆不過 → `success_claim=false`。

---

## 旗

```
ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST = false   # 線閘已有 ≥1 過
success_claim = false                                  # fold/seal 未齊；3 日非爆發
```

閘維持；≠ ENABLE；≠ 假槓桿湊 3 日。

---

## 證據

Repo：`research/evidence/wave44_jp225_u1_ratio_stabilize_2026_12_09/`  
（`declared_scope.json`；`wave44_jp225_ratio_stabilize_summary.json`；`wave44_gap_analysis.json`；`wave44_3day_path_sims.json`；`lines/*`）

*完。*
