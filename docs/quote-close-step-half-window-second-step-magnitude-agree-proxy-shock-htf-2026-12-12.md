# quote-close-step-half-window-second-step-magnitude-agree-proxy-shock-htf — Track 2 Q2IK

整理時間：2026-12-12 22:12（香港時間 UTC+8）  
Branch：`cursor/q2ik-quote-close-step-half-window-second-step-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal is not run.  
Do not merge.

## 上游
- #1207 QCSHWTLSCMA：local seal `THICK_EDGE_QCSHWTLSCMAHTF_PRQCSHWTLSCMASEEN_FAIL` 0/6. Best nonpass ≈0.0334%/day, not admitted. Seal `4db0443560ae97ced72a5eb2da603184c718b127`
- Accepted head `976e5099870481c68761d038a9556e10b32994a8`.
- This tip merge-base equals that accepted head.
- #1207 stays accepted. Do not replace #1207. Do not reopen third-last size-change magnitude agreement.
- #1205 stays sealed. Do not reopen fourth-last size-change magnitude agreement.
- #1203 stays sealed. Do not reopen mid-to-last size-change magnitude agreement.
- #1201 stays sealed. Do not reopen mid size-change magnitude agreement.
- #1199 stays sealed. Do not reopen second-last size-change magnitude agreement.
- #1197 stays sealed. Do not reopen last-step size-change magnitude agreement.
- #1195 stays sealed. Do not reopen open-end magnitude agreement.
- #1193 stays sealed. Do not reopen fourth-last size agreement.
- #1191 stays sealed. Do not reopen open-end size agreement.
- #1189 stays sealed. Do not reopen last-two absolute-size agreement.
- #1187 stays sealed. Do not reopen second-last size agreement.
- #1185 stays sealed. Do not reopen mid-size agreement.
- #1183 stays sealed. Do not reopen tercile agreement.
- #1180 stays sealed. Do not reopen absolute last-step size agreement. This tip is second absolute-step magnitude agreement, not that last-step size.
- #1176 stays sealed. Do not reopen last-step size-change agreement.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- Sixth-last size-change magnitude, larger open-end step magnitude, half path-length magnitude, and half median-step magnitude stay held.
- Seventh-last through tenth-last stay closed. Fifth-last stays closed as the #1201 reprint.
- Run-length agreement and sign-run stay held. They are not this tip.
- Last-step sign agreement stays held. It is not this tip.
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures its second absolute close step. For the first half that size is `abs(close[2] − close[1])`. For the last half it is `abs(close[14] − close[13])`.
- A window whose larger second-step size is at most 1e-12 scores 0. Otherwise the live series is 1 when the two sizes differ by at most one quarter of the larger size, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwssma_z_level` calls `quote_close_step_half_window_second_step_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 0, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The identity vector matches sealed #1180. That match is not a hold. Synthetic maxdiff versus sealed #1180 is 1 on 474 scored bars, 138 disagreeing bars. Live H1 maxdiff is unmeasured. The wave32 caches are absent. Public bars were not downloaded. Unmeasured live maxdiff is neither a pass nor a hold.
- Not sealed #1189：period-6 scores 0 here and 1 on #1189. Identity distance 0.1.
- Not held last-step sign agreement：period-8 scores 1 here and 0 on that held series. Identity distance 0.1.
- Not sealed close half-window bin agreement and not sealed close-path tortuosity：period-6, the straight line, and the static parabola differ. Identity distance 0.2 versus each.
- Not sealed #1183：period-6, period-8, and the straight line differ. Identity distance 0.3.
- Not sealed #1191：identity distance 0.4.
- Not sealed #1207：identity distance 0.6.
- Modes：QcshwssmaFail／QcshwssmaClear／QcshwssmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 1.0, late ≈0.2333, std ≈0.4925. Early closes follow a period-4 sine, amplitude 0.010. Late closes follow the white clock, seed 17 and scale 0.012. The white clock consumes the generator only on late bars. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed close half-window bin agreement, mean abs ≈0.2005, Spearman ≈0.5917, inversion ≈0.0599.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2107, Spearman ≈0.5670, inversion ≈0.0692.
- Versus sealed close dominant harmonic share, mean abs ≈0.2137, Spearman ≈0.6904, inversion ≈0.1131.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.2183, Spearman ≈0.5538, inversion ≈0.0744.
- Versus sealed close-step half-window bin agreement, mean abs ≈0.2234, Spearman ≈0.5356, inversion ≈0.0801.
- Versus sealed #1183 tercile agreement, mean abs ≈0.2462, Spearman ≈0.4848, inversion ≈0.0981.
- Versus sealed close-step half-window centroid-bin agreement, mean abs ≈0.2563.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.2665.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2843.
- Versus sealed close-path tortuosity, mean abs ≈0.4028.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.4239.
- Versus held last-step sign agreement, mean abs ≈0.3147, Spearman ≈0.3340, inversion ≈0.1628.
- Versus sealed #1199 mean abs ≈0.6142. Versus sealed #1207 mean abs ≈0.6244. Versus sealed #1195 mean abs ≈0.6371. Versus sealed #1201 mean abs ≈0.6371. Versus sealed #1205 mean abs ≈0.6447. Versus sealed #1203 mean abs ≈0.6472. Versus sealed #1197 mean abs ≈0.6650. Versus sealed #1191 mean abs ≈0.7081. Versus sealed #1176 mean abs ≈0.7284. Versus sealed #1187 mean abs ≈0.7386. Versus sealed #1193 mean abs ≈0.7386. Versus sealed #1185 mean abs ≈0.7538.
- 109 compared screens on the handed module, excluding the live series, including sealed #1207, sealed #1205, sealed #1203, sealed #1201, sealed #1199, sealed #1197, sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No complement has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.7652 versus sealed wick-asymmetry entropy. The inversion closest to a hold is ≈0.0507 versus sealed cross-symbol range dominance. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1207, #1205, #1203, #1201, #1199, #1197, #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- Forty named paths cleared geometry. One survived the neighbor holds. The handed path is white period-4 amp 0.010 seed 17, scale 0.012. Nearest mean abs ≈0.20050761421319796 versus sealed close half-window bin agreement. That margin is a thin clear of the 0.20 hold.

## Screen
Cloud screen did not run and is not the seal. Wrapper import fails because `wave23_er_push_v1` is absent. Wave32 M5 caches are absent. Public bars were not downloaded. No hit count. The local desk screen is the screen of record. Live H1 maxdiff is unmeasured.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No class after second-step magnitude agreement is opened from this tip. Sixth-last size-change magnitude, larger open-end step magnitude, half path-length magnitude, half median-step magnitude, seventh-last through tenth-last, fifth-last, last-step sign, run-length, and sign-run stay closed. No second class. #1207 stays accepted. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Do not merge. Cloud screen did not run. The next class stays unopened.
