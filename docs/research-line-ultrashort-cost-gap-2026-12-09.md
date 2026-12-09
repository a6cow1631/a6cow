---
cursor:
  subagentId: "bc-ee9c6343-b12d-5b24-8cad-64115cfe95ad"
---

# 超短支線成本缺口報告 — $1000 × ≈3 交易日 — 2026-12-09

整理時間：2026-12-09 20:42（香港時間 UTC+8）  
性質：**ULTRASHORT_LINE_PAUSE** — ≠ 十萬、≠ ENABLE、≠ 已成 3 日  
藍圖：`docs/research-line-ultrashort-hft-1000-2026-12-09.md` §3 日目標

---

## 一句

**超短高頻喺 live a6cost×1.5 下仍未交出 IS 穩正邊。U1（M1 真 bar 後）384 本 e_is 全負；U4 點差天花板＋流動時段 288 本同樣 0 過閘。對齊 $1000 × ≈3 交易日：無 e_is≥0.03 就唔談 3 日終值。缺口＝每跳成本＞訊號，唔係槓桿不足。`success_claim=false`。**

---

## 成功口徑（寫死）

| 項 | 鎖 |
|---|---|
| 基數 | $1000 |
| 地平線 | ≈3 交易日（另可報 72h 鐘面） |
| 主評 | cost×1.5 後路徑／中位／MDD |
| 線閘 | n_is≥300；e_is≥0.03；is_ratio≥0.60；oos_keep≥0.50；$1000 可行性 |
| 禁 | 假槓桿／VS&lt;1／滿倉湊 3 日終值 |
| 紅線 | ENABLE=false；AllowSend=false；生產 8% 不改；oil_mass=0 |

---

## 定量缺口（Wave40）

| 族 | scanned | best e_is | median e_is | n_positive | 距地板（best→0.03） |
|---|---:|---:|---:|---:|---:|
| U1 | 384 | −0.0109 | −0.379 | 0 | ≥0.041 |
| U4 | 288 | ≤0 | −0.150 | 0 | ≥0.03 |

U4 點差天花板鎖：`spread ≤ {0.75, 1.0, 1.25} × a6cost_med`；session ∈ {london_ny, ny_overlap}。收窄窗唔夠救邊。

**3 日幾何**：固定風險％下，要由 $1000 喺 ≈3 交易日「大幅增值」，先決係成本後正邊。而家 best 仍 ≤0 ⇒ **無誠實路徑**；加槓桿只放大波動／爆倉，唔製造期望。

---

## 前序 Wave39

U1 無 M1 cache；U2 144／U3 48 成本後全負 → 暫停後開 Wave40 補 M1。

`ULTRASHORT_LINE_PAUSE=true`。證據：`research/evidence/wave40_ultrashort_*`。

*完。*
