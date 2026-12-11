# overnight-var-share-htf — Track2 Q2C

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2c-ovs-shock-htf-a730`（stack on Q2B／#448）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 機制（密封前鎖死）

- `r_on = ln(O_t/C_{t-1})`；`r_oc = ln(C_t/O_t)`
- `share = on²/(on²+oc²+ε)`；demean；`ovs_z = z(dem)`；`ovs_level = mean(|dem|)`
- Arm：`|ovs_z|≥Z_HI ∧ ovs_level≥OVS_FLOOR` ×OvsMin → Clear／Fail／Both
- ≠ OPENING_GAP 入場重開；≠ NWOG／NDOG；≠ GKPJ；≠ RSVA；≠ 日曆 PAUSE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過。下一＝`return-autocorr-break-htf`（Q2D）。
