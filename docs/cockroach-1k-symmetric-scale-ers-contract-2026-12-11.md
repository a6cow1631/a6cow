# 打唔死小強／$1000 對稱縮放 — ERS 紙上契約對齊 — 2026-12-11

整理時間：2026-12-11 15:45（香港時間 UTC+8）  
性質：**紙上契約**（雲端可跑；**無 bar、唔假跑 24 格**）  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**；期望≠保證。

## 一句

**@$1k 種子對齊 `EquityRiskScale` RESEARCH_40：升同跌用同一對 knob 對稱縮放風險預算；−40% 硬停後權益因子 0.60，紙上爬返 ≈184 交易日（≈0.73 年）——未歸零可繼續。** ERS ≠ 假槓桿抬日率；≠ 袖權重層。

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend=false | ✓ |
| 生產 MDD 8% 不改；40% 只研究檔 | ✓ |
| ERS＝`risk_fraction×equity×scale`；≠ broker 槓桿 | ✓ |
| 禁用假槓桿把 0.2782%「算成」0.61% | ✓ |
| success_claim／3y_100x=false | ✓ |
| 同 survivability reweight 正交 | ✓ |

---

## 1）對稱縮放契約（對齊模組）

實作：`lib/a6port/cockroach_1k_symmetric_scale.py` → `research_1k_profile()`＝`RESEARCH_40` + `seed_equity=$1000`。

| 方向 | 規則 |
|---|---|
| **UP** | 權益相對種子每 +25% → scale +0.25（上限 3.0） |
| **DOWN** | MDD 30%→40% 線性壓到 `min_scale=0.50`；≥40% → `HARD_STOP` |
| 日率 | 密封日率恆定；scale 只改風險預算 $ |

雲端已跑 `assert_symmetric_scale_contract()`；evidence：`research/evidence/cockroach_1k_symmetric_scale_ers_contract_2026_12_11/`。

---

## 2）@$1k 紙上數字（恆定 PTISRC）

| 項 | 值 |
|---|---|
| 期望日利 | ≈**$2.78** |
| 3y 終值 | ≈**$8.17k** |
| 日賺 $500 需權益 | ≈$180k（資本倍數 ≈180×） |
| −40% 後爬返 | ≈**183.9** 交易日（≈0.73 年） |

詳表見 `docs/equity-risk-scale-small-capital-paper-2026-12-11.md`（本契約與之對齊，唔另造日率）。

---

## 3）三層正交

| 層 | 職責 |
|---|---|
| **ERS（本契約）** | 每單風險分數 × 權益 × scale |
| **Survivability reweight** | 回撤時邊啲袖開波（袖權重） |
| **HHSO** | 持倉期／成本牆疊優（出場鐘） |

---

## 4）Run

```text
PYTHONPATH=lib python3 lib/a6research/scripts/run_cockroach_1k_symmetric_scale_contract_v1.py
PYTHONPATH=lib python3 -m unittest a6port.tests.test_cockroach_1k_symmetric_scale
```
