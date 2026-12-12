# quote-close-step-half-window-mid-to-last-change-magnitude-agree-proxy-shock-htf — Track 2 Q2IH

整理時間：2026-12-12 21:24（香港時間 UTC+8）  
Branch：`cursor/q2ih-quote-close-step-half-window-mid-to-last-change-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk seal has not run.  
Do not merge.

## 上游
- #1201 QCSHWMSCMA：local seal `THICK_EDGE_QCSHWMSCMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 1/6. Best nonpass ≈0.1410%/day, e_is negative, below 0.611%/day, not admitted. Seal `162256521055dcbaa04be35eeeab68f820c53755`
- Accepted head `ae4fb862c411808e6ff70dab0740d1f4687b7911`.
- This tip merge-base equals that accepted head.
- #1201 stays sealed. Do not replace #1201. Do not reopen mid size-change magnitude agreement.
- #1199 stays sealed. Do not reopen second-last size-change magnitude agreement.
- #1197 stays sealed. Do not reopen last-step size-change magnitude agreement.
- #1195 stays sealed. Do not reopen open-end magnitude agreement.
- #1193 stays sealed. Do not reopen fourth-last size agreement.
- #1191 stays sealed. Do not reopen open-end size agreement.
- #1189 stays sealed. Do not reopen last-two absolute-size agreement.
- #1187 stays sealed. Do not reopen second-last size agreement.
- #1185 stays sealed. Do not reopen mid-size agreement.
- #1183 stays sealed. Do not reopen tercile agreement.
- #1180 stays sealed. Do not reopen absolute last-step size agreement.
- #1176 stays sealed. Do not reopen last-step size-change agreement.
- #1192 stays sealed. Do not reopen half-window size ratio.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- Run-length agreement and sign-run stay held. They are not this tip.
- Last-step sign agreement stays held. It is not this tip.
- Third-last size-change agreement stays held. It reprints sealed #1176.
- Fifth-last size-change agreement stays closed. It reprints sealed #1185.
- Sixth-last reprints sealed #1193. Seventh-last and ninth-last reprint sealed #1176. Eighth-last reprints sealed #1187. Tenth-last reprints sealed #1191.
- First-size reprints sealed #1191 and stays unopened. Early-size reprints sealed #1176 and stays unopened.
- Early size-change magnitude reprints sealed #1197 and stays unopened.
- First-to-mid size-change magnitude has the same identity vector as sealed #1199 and stays unopened.
- Fourth-last size-change magnitude stayed identity-distinct and still has two geometry survivors. Its widest nearest-peer margin is ≈0.2005 versus sealed #1197. Mid-to-last size-change magnitude has the wider nearest-peer margin, so fourth-last size-change magnitude stays unopened.
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from absolute close step index 5 to the last absolute close step. For the first half that magnitude is `abs(abs(close[11] − close[10]) − abs(close[6] − close[5]))`. For the last half it is `abs(abs(close[23] − close[22]) − abs(close[18] − close[17]))`.
- A window whose larger mid-to-last change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwmlcma_z_level` calls `quote_close_step_half_window_mid_to_last_change_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 0, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1197：two equal tones score 0 here and 1 on #1197. Identity distance 0.1.
- Not sealed #1201：period-6 and period-12 score 1 here and 0 on #1201. Identity distance 0.2.
- Not sealed #1195：period-8 and two equal tones score 0 here and 1 on #1195. Identity distance 0.2.
- Not sealed #1193：period-8 score 0 here and 1 on #1193. The static parabola scores 1 here and 0 on #1193. Identity distance 0.2.
- Not sealed #1176：two equal tones score 0 here and 1 on #1176. The static parabola scores 1 here and 0 on #1176. Identity distance 0.2.
- Not sealed #1191：period-8 and two equal tones score 0 here and 1 on #1191. The static parabola scores 1 here and 0 on #1191. Identity distance 0.3.
- Not sealed #1185：period-6 and period-12 score 1 here and 0 on #1185. The static parabola scores 1 here and 0 on #1185. Identity distance 0.3.
- Not sealed #1199：period-6 and period-12 score 1 here and 0 on #1199. Period-8 and two equal tones score 0 here and 1 on #1199. Identity distance 0.4.
- Not sealed #1183：period-4, period-2, and two equal tones score 0 here and 1 on #1183. The static parabola scores 1 here and 0 on #1183. Identity distance 0.4.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Period-8 and two equal tones score 0 here and 1 on #1187. The static parabola scores 1 here and 0 on #1187. Identity distance 0.5.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-6, period-8, period-12, period-2, the straight line, the static parabola, and two equal tones. This series scores 0 on period-4, period-8, period-2, the straight line, and two equal tones.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-6, period-8, period-12, period-2, the straight line, the static parabola, and two equal tones. This series scores 0 on period-4, period-8, period-2, the straight line, and two equal tones.
- Not sealed #1189：period-4, period-8, period-2, the straight line, and two equal tones score 0 here and 1 on #1189. The static parabola scores 1 here and 0 on #1189. Identity distance 0.6.
- Not sealed #1180：period-4, period-8, period-2, the straight line, and two equal tones score 0 here and 1 on #1180. Period-6 scores 1 here and 0 on #1180. The static parabola scores 1 here and 0 on #1180. Identity distance 0.7.
- Held last-step sign agreement, scored on the same padded window, is 1 on period-4, period-12, period-2, and the straight line, and 0 on period-6, period-8, and the static parabola. Identity distance versus that held series is 0.6.
- Modes：QcshwmlcmaFail／QcshwmlcmaClear／QcshwmlcmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.675, late ≈0.1583, std ≈0.4879. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the white clock, seed 17 and scale 0.012. Only the late bars consume the white generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed close half-window bin agreement, mean abs ≈0.3122, Spearman ≈0.4181, inversion ≈0.1241.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.3122, Spearman ≈0.4210, inversion ≈0.1211.
- Versus sealed close-step half-window bin agreement, mean abs ≈0.3299, Spearman ≈0.4104, inversion ≈0.1161.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3325, Spearman ≈0.2932, inversion ≈0.2219.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3883, Spearman ≈0.3188, inversion ≈0.1718.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4239, Spearman ≈0.2820, inversion ≈0.1846.
- Versus sealed #1197 last-step size-change magnitude agreement, mean abs ≈0.4518, Spearman ≈0.0557, inversion ≈0.4423.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4518, Spearman ≈0.0579, inversion ≈0.4401.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.4569, Spearman ≈0.0406, inversion ≈0.4576.
- Versus sealed #1201 mid size-change magnitude agreement, mean abs ≈0.4695, Spearman ≈0.0196, inversion ≈0.4795.
- Versus sealed #1199 second-last size-change magnitude agreement, mean abs ≈0.4873, Spearman ≈−0.0186, inversion ≈0.5195.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.5685, Spearman ≈−0.1066, inversion ≈0.6085.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5736, Spearman ≈−0.1171, inversion ≈0.6189.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5787, Spearman ≈−0.1276, inversion ≈0.6292.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.5812, Spearman ≈−0.1257, inversion ≈0.6278.
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.5838, Spearman ≈−0.1382, inversion ≈0.6393.
- Versus sealed close-path tortuosity, mean abs ≈0.5944, Spearman ≈0.4553, inversion ≈0.2107.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.6091, Spearman ≈−0.1773, inversion ≈0.6777.
- Versus held last-step sign agreement, mean abs ≈0.5787, Spearman ≈−0.1152, inversion ≈0.6180.
- 106 compared screens on the handed module, excluding the live series, including sealed #1201, sealed #1199, sealed #1197, sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No complement has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.4920 versus range-expansion follow-through. The inversion closest to a hold is ≈0.1161 versus sealed close-step half-window bin agreement. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1201, #1199, #1197, #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- Ten named paths survived. The handed path is white period-6 amp 0.020 seed 17, the widest nearest margin ≈0.3122 versus sealed close half-window bin agreement. Other survivors: white period-6 amp 0.020 seed 3 nearest ≈0.3020; white period-12 amp 0.020 seed 17 nearest ≈0.2995; white period-12 amp 0.010 seed 17 nearest ≈0.2970; hash period-12 amp 0.020 seed 17 nearest ≈0.2893; hash period-6 amp 0.010 and amp 0.020 seed 17 nearest ≈0.2868; hash period-12 amp 0.010 seed 17 nearest ≈0.2843; white period-12 amp 0.010 and amp 0.020 seed 3 nearest ≈0.2716. Period-4 and period-8 paths fail geometry. Hash period-6 seed 3 and hash period-12 seed 3 fail the late gate. White period-6 amp 0.010 stays inside the mean-abs hold versus sealed sign-change agreement. Both bins period-6 paths and both bins period-12 paths trip the inversion hold.

## Screen
Cloud screen did not run and is not the seal. Cloud modules `wave23_er_push_v1` and `wave33_is_stable_v1` are absent. Standing M5 bars are absent. Public bars were not downloaded. No hit count. Full 24 was not opened on this cloud path. The local desk seal is the screen of record.

Runner next family: `next-class-chosen-at-seal`. This tip does not name the next class. No class after mid-to-last size-change magnitude agreement is opened from this tip. Fourth-last size-change magnitude stays unopened. First-to-mid size-change magnitude reprints sealed #1199 and stays unopened. Early size-change magnitude reprints sealed #1197 and stays unopened. Fifth-last through tenth-last size-change agreement, first-size, and early-size stay closed.
