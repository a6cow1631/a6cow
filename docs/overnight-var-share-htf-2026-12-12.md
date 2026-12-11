# overnight-var-share-htf — Track2 Q2C

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2c-ovs-shock-htf-a730`（stack on Q2B SKIP／#448）  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；禁假槓桿。  
可宣稱維持 **PTISRC ≈0.2782%/日**；達標先報。

## 上游

- Q2A RSVA #445：**0／24** FAMILY_EXHAUSTED（近失≈0.0623%/日）
- Q2B GKPJ #448：**SKIP** ≅ HIGHER_MOMENT_JUMP_PAUSE（唔開格）

## 機制（密封前鎖死）

- `r_on = ln(O_t/C_{t-1})`；`r_oc = ln(C_t/O_t)`
- `share = on²/(on²+oc²+ε)`；demean；`ovs_z = z(dem)`；`ovs_level = mean(|dem|)`
- Arm：`|ovs_z|≥Z_HI ∧ ovs_level≥OVS_FLOOR` ×OvsMin → Clear／Fail／Both
- ≠ OPENING_GAP 入場重開；≠ NWOG／NDOG；≠ jump-intensity；≠ GKPJ；≠ RSVA；≠ 日曆 PAUSE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格；否則 PRESCREEN_FAIL。

## 狀態

Scaffold＋幾何 assert 過；待本機密封。下一＝`return-autocorr-break-htf`（Q2D）。
