# quote-close-step-half-window-fourth-last-change-magnitude-agree-proxy-shock-htf — Track 2 Q2II

整理時間：2026-12-12 21:34（香港時間 UTC+8）  
Branch：`cursor/q2ii-quote-close-step-half-window-fourth-last-change-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk seal has not run.  
Do not merge.

## 上游
- #1203 QCSHWMLCMA：local seal `THICK_EDGE_QCSHWMLCMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 3/6. Best nonpass ≈0.1161%/day, e_is negative, below 0.611%/day, not admitted. Seal `fb48283c722bef30702cb814648e961d80194510`
- Accepted head `a7ba9af2246a15e33abbf45b7dfc6829b92a36e6`.
- This tip merge-base equals that accepted head.
- #1203 stays sealed. Do not replace #1203. Do not reopen mid-to-last size-change magnitude agreement.
- #1201 stays sealed. Do not reopen mid size-change magnitude agreement.
- #1199 stays sealed. Do not reopen second-last size-change magnitude agreement.
- #1197 stays sealed. Do not reopen last-step size-change magnitude agreement.
- #1195 stays sealed. Do not reopen open-end magnitude agreement.
- #1193 stays sealed. Do not reopen fourth-last size agreement. This tip is fourth-last size-change magnitude agreement, not that size agreement.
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
- The fourth-last step-magnitude reprint matches sealed #1180 and stays closed. That reprint is the size class, not this change-magnitude class.
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from absolute close step index 6 to absolute close step index 7. For the first half that magnitude is `abs(abs(close[8] − close[7]) − abs(close[7] − close[6]))`. For the last half it is `abs(abs(close[20] − close[19]) − abs(close[19] − close[18]))`.
- A window whose larger fourth-last change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwflscma_z_level` calls `quote_close_step_half_window_fourth_last_change_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 0, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1193 fourth-last size agreement：the static parabola scores 1 here and 0 on #1193. Identity distance 0.1. This is the change of the fourth-last absolute step, not the fourth-last absolute step itself.
- Not sealed #1203：period-8 scores 1 here and 0 on #1203. Identity distance 0.1.
- Not sealed #1195：two equal tones score 0 here and 1 on #1195. Identity distance 0.1.
- Not sealed #1197：two equal tones score 0 here and 1 on #1197. Identity distance 0.2.
- Not sealed #1191：the static parabola scores 1 here and 0 on #1191. Two equal tones score 0 here and 1 on #1191. Identity distance 0.2.
- Not sealed #1201：period-6 and period-8 score 1 here and 0 on #1201. Identity distance 0.3.
- Not sealed #1199：period-6 score 1 here and 0 on #1199. Period-12 score 1 here and 0 on #1199. Two equal tones score 0 here and 1 on #1199. Identity distance 0.3.
- Not sealed #1176：the static parabola scores 1 here and 0 on #1176. Two equal tones score 0 here and 1 on #1176. Identity distance 0.3.
- Not sealed #1185：period-6, period-8, and period-12 score 1 here and 0 on #1185. The static parabola scores 1 here and 0 on #1185. Identity distance 0.4.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Two equal tones score 0 here and 1 on #1187. The static parabola scores 1 here and 0 on #1187. Identity distance 0.4.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-6, period-8, period-12, period-2, the straight line, the static parabola, and two equal tones. This series scores 0 on period-4, period-2, the straight line, and two equal tones. Identity distance 0.4.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-6, period-8, period-12, period-2, the straight line, the static parabola, and two equal tones. This series scores 0 on period-4, period-2, the straight line, and two equal tones. Identity distance 0.4.
- Not sealed #1189：period-4, period-2, the straight line, and two equal tones score 0 here and 1 on #1189. The static parabola scores 1 here and 0 on #1189. Identity distance 0.5.
- Not sealed #1183：period-4, period-2, and two equal tones score 0 here and 1 on #1183. The static parabola scores 1 here and 0 on #1183. Identity distance 0.5.
- Not sealed #1180：period-4, period-2, the straight line, and two equal tones score 0 here and 1 on #1180. Period-6 and period-8 score 1 here and 0 on #1180. The static parabola scores 1 here and 0 on #1180. Identity distance 0.6.
- Held last-step sign agreement, scored on the same padded window, is 1 on period-4, period-12, period-2, and the straight line, and 0 on period-6, period-8, and the static parabola. Identity distance versus that held series is 0.7.
- Modes：QcshwflscmaFail／QcshwflscmaClear／QcshwflscmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late = 0.175, std ≈0.4891. Early closes follow a period-6 sine, amplitude 0.010. Late closes follow the hash clock, seed 3 and scale 0.008. The hash clock does not consume a generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1197 last-step size-change magnitude agreement, mean abs ≈0.2005, Spearman ≈0.5804, inversion ≈0.0633.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.2284, Spearman ≈0.5312, inversion ≈0.0826.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.2310, Spearman ≈0.5252, inversion ≈0.0852.
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.2335, Spearman ≈0.5221, inversion ≈0.0863.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.2513, Spearman ≈0.4879, inversion ≈0.1021.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2792, Spearman ≈0.4742, inversion ≈0.0959.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3096, Spearman ≈0.4600, inversion ≈0.0799.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.3452, Spearman ≈0.4136, inversion ≈0.0939.
- Versus sealed close-step half-window bin agreement, mean abs ≈0.3883, Spearman ≈0.3045, inversion ≈0.1906.
- Versus sealed #1183 tercile agreement, mean abs ≈0.4162, Spearman ≈0.3039, inversion ≈0.1582.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4264, Spearman ≈0.0831, inversion ≈0.4114.
- Versus sealed #1203 mid-to-last size-change magnitude agreement, mean abs ≈0.4289, Spearman ≈0.1497, inversion ≈0.3501.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.4670, Spearman ≈0.0408, inversion ≈0.4581.
- Versus sealed close half-window bin agreement, mean abs ≈0.4898, Spearman ≈0.1991, inversion ≈0.2302.
- Versus sealed #1201 mid size-change magnitude agreement, mean abs ≈0.4924, Spearman ≈−0.0294, inversion ≈0.5307.
- Versus sealed #1199 second-last size-change magnitude agreement, mean abs ≈0.4924, Spearman ≈−0.0316, inversion ≈0.5332.
- Versus sealed #1166 sign-change agreement, mean abs = 0.5, Spearman ≈−0.0395, inversion ≈0.5412.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5279, Spearman ≈−0.0871, inversion ≈0.5896.
- Versus sealed close-path tortuosity, mean abs ≈0.5923, Spearman ≈0.3292, inversion ≈0.2741.
- Versus held last-step sign agreement, mean abs ≈0.5863, Spearman ≈−0.1079, inversion ≈0.6147.
- 107 compared screens on the handed module, excluding the live series, including sealed #1203, sealed #1201, sealed #1199, sealed #1197, sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No complement has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5804 versus sealed #1197. The inversion closest to a hold is ≈0.0633 versus sealed #1197. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1203, #1201, #1199, #1197, #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- Two named paths survived. Both have nearest mean abs ≈0.2005 versus sealed #1197. The handed path is hash period-6 amp 0.010 seed 3. Its next margin versus sealed #1176 is ≈0.2284. The other survivor is hash period-12 amp 0.010 seed 17. That path has the same nearest margin, next margin versus sealed #1176 ≈0.2234, and displacement-sign inversion ≈0.0107, just above the 0.01 hold.

## Screen
Cloud screen did not run and is not the seal. The local desk seal has not run. No hit count. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No class after fourth-last size-change magnitude agreement is opened from this tip. Fifth-last through tenth-last size-change agreement, first-size, early-size, first-to-mid size-change, early size-change, last-step sign, run-length, and sign-run stay closed. No second class. #1203 stays sealed. #1201 stays sealed. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Do not merge. Cloud screen did not run. The next class stays unopened.
