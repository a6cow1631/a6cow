# 第四十三波 · JP225 U1 近閘密封鄰域 — 2026-12-09

整理時間：2026-12-09 21:00（香港時間 UTC+8）  
Tracker：AC-139 超短高頻$1000支線  
對齊：Wave42 Demo 校準；PR#31；Wave40 U1 JP225 規格  
性質：**RESEARCH_ONLY** — ≠ ENABLE、≠ 已成 3 日  
**ENABLE=false**；**AllowSend=false**；**oil_mass=0**；生產 8% 不改；唔寫 EVENTS。期望≠保證。

---

## 一句

**JP225 U1 近閘密封 14／14 掃完：校準地板主欄 0 過閘。3 格 e_is≥0.03（最高 Z0.8＝0.0506）但 is_ratio 全 <0.60。寫死：近閘密封後仍唔過；`ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST=true` 維持。`success_claim=false`。**

---

## 紅線

| 項 | 狀態 |
|---|---|
| ENABLE／AllowSend | **false／false** |
| e_is 閘 | **≥0.03 不放寬** |
| n_is／is_ratio／oos_keep | ≥300／≥0.60／≥0.50 |
| oil_mass | **0** |
| 假槓桿／造假 3 日終值 | **無** |
| 事後加格 | **禁**（forbid_post_hoc_grid_expand） |
| force_fetch | **false**（真 M1 cache） |

---

## 密封鄰域（開跑前鎖）

中心：`JP225-U1-M1-MR-M20-Z1p0-TS12-RR1p2-H24`（Wave42 校準刀口 e_is≈0.0273）  
**declared_n=14**（一因子 ±：mid／z／TS／RR／stop_atr；時段 ASIA／TOKYO_EXT／LONDON_NY）  
成本兩欄：**校準 Demo 地板（主）** vs **a6cost×1.5（對照）**

| 軸 | 值 |
|---|---|
| mid_len | 15／**20**／25 |
| z_k | 0.8／**1.0**／1.2 |
| time_stop | 8／**12**／16 |
| rr | 1.0／**1.2**／1.5 |
| stop_atr | 0.75／**1.0**／1.25 |
| session | **H24**／ASIA／TOKYO_EXT／LONDON_NY |

---

## 結果（主欄＝校準地板）

| 指標 | 值 |
|---|---|
| declared／scanned／pass | **14／14／0** |
| e_is≥0.03（仍未過全閘） | **3** |
| best e_is | **0.0506**（Z0.8；is_ratio=0.327） |
| 中心 e_is | 0.0273（同 Wave42） |
| 3 日路徑 | **未開**（0 過閘） |

### e_is≥0.03 三格（全敗於 is_ratio）

| cell | e_is | is_ratio | a6×1.5 e_is |
|---|---:|---:|---:|
| M20-Z0p8-TS12-RR1p2 | 0.0506 | 0.327 | 0.0123 |
| M20-Z1p0-TS16-RR1p2 | 0.0423 | 0.296 | 0.0040 |
| M20-Z1p0-TS12-RR1p5 | 0.0401 | 0.224 | 0.0018 |

---

## 旗

```
ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST = true
```

**近閘密封後仍唔過；3 日旗維持。** ≠ 放棄產品線；≠ ENABLE；唔事後加格放寬 e_is。

---

## 證據

`research/evidence/wave43_jp225_u1_near_miss_2026_12_09/`  
（`declared_scope.json`；`wave43_jp225_near_miss_summary.json`；`lines/*`）

Runner：`lib/a6research/wave43_jp225_near_miss_v1.py`

*完。*
