# tick-volume-acceleration-htf — Track2 Q2E

整理時間：2026-12-12 02:20（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2e-tva-shock-htf-a730` · PR #460  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Q2C OVS #452：PRESCREEN_FAIL 0／6
- Q2D RACB #454：0／24 FAMILY_EXHAUSTED
- `relative-volume-shock-htf`：**SKIP** ≅ `relative-volume-thrust-htf`

## 機制（密封前鎖死）

- `dv = Δ tick_volume`；`accel = Δ dv`
- `tva_z = z(accel)`；`tva_level = mean(|accel|)`
- Arm：`|tva_z|≥Z_HI ∧ tva_level≥TVA_FLOOR` ×TvaMin → Clear／Fail／Both
- ≠ RVOL=V／mean(V) thrust；≠ volume-arrival-intensity PAUSE；≠ track1 GK／YZ vol-shock

## 成績
| 項 | 值 |
|---|---|
| 預篩 | **2／6** → 升满 24 |
| 狀態 | `THICK_EDGE_TVAHTF_ZERO_FAMILY_EXHAUSTED` |
| 過閘 | **0／24** |
| 近失代理 | ≈0.0246%/日（GBPUSD H1 TvaClear；唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

Evidence：`research/evidence/thick_edge_tick_volume_acceleration_htf_2026_12_12/`  
下一＝`session-overlap-intensity-htf`。
