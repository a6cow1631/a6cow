# quote-close-step-half-window-open-end-magnitude-agree-proxy-shock-htf — Track 2 Q2ID

整理時間：2026-12-12 20:50（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2id-quote-close-step-half-window-open-end-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 3/6. Full 24 opened. Pass 0/24. Do not merge.

## 上游
- #1193 QCSHWFLSA：local seal `THICK_EDGE_QCSHWFLSAHTF_PASS_BELOW_0P61` 2/24 after local prescreen 4/6. Best passer ≈0.0333%/day, below 0.611%/day, not admitted. Seal `f53dec52e8bfb04f842effa89e7ae6df3892cbfe`
- Accepted head `22a7dc6e905513ef2e636537a5ea7d6ab29eec1d`.
- This tip merge-base equals that accepted head.
- #1193 stays sealed. Do not replace #1193. Do not reopen fourth-last size agreement.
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
- First-size reprints sealed #1191 and stays unopened. Early-size reprints sealed #1176 and stays unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from its first absolute close step to its last absolute close step. For the first half that magnitude is `abs(abs(close[11] − close[10]) − abs(close[1] − close[0]))`. For the last half it is `abs(abs(close[23] − close[22]) − abs(close[13] − close[12]))`.
- A window whose larger open-end change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwoema_z_level` calls `quote_close_step_half_window_open_end_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1193：the static parabola and two equal tones score 1 here and 0 on #1193.
- Not sealed #1191：the static parabola scores 1 here and 0 on #1191. Two equal tones score 1 on both, so that window does not separate them.
- Not sealed #1189：period-4, period-2, and a straight line score 0 here and 1 on #1189.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Period-8 scores 1 on both, so that window does not separate them.
- Not sealed #1185：period-6, period-8, and period-12 score 1 here and 0 on #1185.
- Not sealed #1183：period-4 and period-2 score 0 here and 1 on #1183. Period-8 scores 1 here and 0 on #1183. Period-12 scores 1 on both, so that window does not separate them.
- Not sealed #1180：period-4, period-2, and a straight line score 0 here and 1 on #1180. Period-6 scores 1 here and 0 on #1180.
- Not sealed #1176：period-8 scores 1 here and 0 on #1176.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-2, and the straight line. This series scores 0 on those windows.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-2, and the straight line. This series scores 0 on those windows.
- Modes：QcshwoemaFail／QcshwoemaClear／QcshwoemaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late ≈0.1083, std ≈0.4808. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the white clock, seed 3 and scale 0.012. Only the late bars consume the generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.2741, Spearman ≈0.5192, inversion ≈0.0537.
- Versus sealed close half-window bin agreement, mean abs ≈0.2843, Spearman ≈0.4669, inversion ≈0.0953.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.2893, Spearman ≈0.4986, inversion ≈0.0590.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2970, Spearman ≈0.4805, inversion ≈0.0702.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.2995, Spearman ≈0.4658, inversion ≈0.0833.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.3046, Spearman ≈0.4551, inversion ≈0.0897.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3909, Spearman ≈0.3512, inversion ≈0.1270.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4213, Spearman ≈0.1026, inversion ≈0.3931.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4213, Spearman ≈0.3356, inversion ≈0.1099.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.5787, Spearman ≈−0.1216, inversion ≈0.6248.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5863, Spearman ≈−0.1390, inversion ≈0.6417.
- Versus sealed close-path tortuosity, mean abs ≈0.6185, Spearman ≈0.4871, inversion ≈0.1833.
- Versus held last-step sign agreement, mean abs ≈0.5787, Spearman ≈−0.1299, inversion ≈0.6326.
- 102 compared screens on the handed module, excluding the live series, including sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5969 versus absolute-step size persistence. The inversion closest to a hold is ≈0.0537 versus sealed #1193. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This white path is the widest named open-end magnitude survivor. Five other named paths also clear. Both bins period-6 paths clear geometry and stay inside the mean-abs hold versus sealed #1176, sealed #1193, sealed #1191, and sealed #1173.

## Screen
Cloud screen did not run and is not the seal. The local desk ran the screen.
Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Kept sealed #1193, #1191, #1189, #1187, #1185, #1183, #1180, #1176, #1171, close half-window bin agreement, and close-path tortuosity series match those sealed modules, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 0, period-6 = 1, period-8 = 1, period-12 = 1, period-2 = 0, straight line = 0, static parabola = 1, two equal tones = 1, flat = 0, mixed window = 1.
The static parabola scores 1 here and 0 on sealed #1191 and sealed #1193. Two equal tones score 1 here and 1 on sealed #1191, so that window does not separate them. Two equal tones score 1 here and 0 on sealed #1193. Period-4, period-2, and a straight line score 0 here and 1 on sealed #1189. Period-6 and period-12 score 1 here and 0 on sealed #1187. Period-6, period-8, and period-12 score 1 here and 0 on sealed #1185. Period-4 and period-2 score 0 here and 1 on sealed #1183, and period-8 scores 1 here and 0 on sealed #1183. Period-12 scores 1 here and 1 on sealed #1183, so that window does not separate them. Period-4, period-2, a straight line, and period-6 score 0 or 1 opposite sealed #1180. Period-8 and the static parabola score 1 here and 0 on sealed #1176. Period-4, period-2, and the straight line score 0 here and 1 on sealed close half-window bin agreement. The local sealed close-path tortuosity reprint is continuous: period-4 ≈0.9565, period-2 ≈0.9565, straight line = 0.16, static parabola ≈0.8627, flat = 0. Those windows still separate because this series scores 0 and the sealed tortuosity reprint does not. Period-4, period-2, a straight line, period-6, and period-8 separate this series from held last-step sign agreement. The mixed window scores 1 on this series and on the sealed binary neighbors, so that window does not separate them. The named separating windows still separate the series.

Geometry reprint on the handoff white clock path, seed 3: early = 0.6625, late ≈0.108333, std ≈0.480849, n=394. Late stayed below 0.35. Versus sealed #1193 mean abs ≈0.274112, Spearman ≈0.519231, inversion ≈0.054069. Versus sealed close half-window bin agreement ≈0.284264 / 0.466886 / 0.094612. Versus sealed #1191 ≈0.289340 / 0.498582 / 0.058408. Versus sealed #1189 ≈0.296954 / 0.480550 / 0.072339. Versus sealed #1176 ≈0.299492 / 0.465825 / 0.081556. Versus sealed #1173 ≈0.304569 / 0.455144 / 0.093639. Versus sealed #1183 ≈0.390863 / 0.351163 / 0.128955. Versus sealed #1180 ≈0.421320 / 0.102557 / 0.398232. Versus sealed #1171 ≈0.421320 / 0.335579 / 0.104803. Versus sealed #1185 ≈0.578680 / −0.121641 / 0.631089. Versus sealed #1187 ≈0.586294 / −0.139019 / 0.652202. Versus sealed close-path tortuosity ≈0.618465 / 0.487059 / 0.179649. Versus held last-step sign agreement ≈0.578680 / −0.129871 / 0.648195. Complements stayed inside the gates. GEOM_HOLDS []. Mean abs stayed at or above 0.20. The largest absolute Spearman is ≈0.595919 versus absolute-step size persistence. The inversion closest to a hold is ≈0.945931 versus the complement of sealed #1193. Both stay inside the hold cuts.

Rolling level, local H1 resample min_children=4. Seed 1195. EURUSD n=8272 median ≈0.246528 std ≈0.087013 IQR ≈0.116319 near-median ≈0.091272. XAUUSD n=8269 median ≈0.239583 std ≈0.081913 IQR ≈0.111111 near-median ≈0.089370. Nearly constant did not fire. Both IQRs stayed above 0.02.

Raw live series and rolling level were rechecked against sealed #1193, #1191, #1189, #1187, #1185, #1183, #1180, #1176, #1171, close half-window bin agreement, close-path tortuosity, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus sealed #1193 Spearman ≈0.006202 inversion ≈0.490944. Versus #1191 ≈−0.021221 / 0.529389. Versus #1189 ≈0.050728 / 0.400362. Versus #1187 ≈−0.014729 / 0.520623. Versus #1185 ≈−0.010596 / 0.521893. Versus #1183 ≈−0.004365 / 0.509630. Versus #1180 ≈0.043923 / 0.419378. Versus #1176 ≈0.008116 / 0.494544. Versus #1171 ≈−0.002762 / 0.506212. Versus close half-window bin ≈−0.007768 / 0.501442. Versus close-path tortuosity ≈0.018045 / 0.478083. Versus held last-step ≈0.007888 / 0.487616.
- Raw XAUUSD versus sealed #1193 ≈−0.006612 / 0.521969. Versus #1191 ≈0.000232 / 0.507205. Versus #1189 ≈0.028261 / 0.443188. Versus #1187 ≈−0.004468 / 0.523889. Versus #1185 ≈0.017928 / 0.482305. Versus #1183 ≈0.003291 / 0.518579. Versus #1180 ≈0.062738 / 0.378694. Versus #1176 ≈−0.016056 / 0.520425. Versus #1171 ≈−0.016312 / 0.518791. Versus close half-window bin ≈0.005848 / 0.499356. Versus close-path tortuosity ≈0.016044 / 0.488244. Versus held last-step ≈0.017934 / 0.471217.
- Rolling level EURUSD versus #1193 ≈−0.021072 / 0.506805. Versus #1191 ≈−0.004749 / 0.507677. Versus #1189 ≈0.149816 / 0.447220. Versus #1187 ≈−0.017094 / 0.503914. Versus #1185 ≈−0.023363 / 0.504355. Versus #1183 ≈−0.060618 / 0.518795. Versus #1180 ≈0.093118 / 0.464475. Versus #1176 ≈−0.014740 / 0.504762. Versus #1171 ≈−0.008799 / 0.501239. Versus close half-window bin ≈0.049879 / 0.477824. Versus close-path tortuosity ≈−0.018395 / 0.505948.
- Rolling level XAUUSD versus #1193 ≈−0.015309 / 0.502456. Versus #1191 ≈−0.025821 / 0.512777. Versus #1189 ≈0.183000 / 0.441892. Versus #1187 ≈−0.008454 / 0.499617. Versus #1185 ≈−0.017505 / 0.504639. Versus #1183 ≈−0.076091 / 0.530235. Versus #1180 ≈0.198941 / 0.436920. Versus #1176 ≈−0.004412 / 0.501562. Versus #1171 ≈−0.045389 / 0.515624. Versus close half-window bin ≈0.053543 / 0.479178. Versus close-path tortuosity ≈−0.022907 / 0.507329.
- Rolling-level mean abs is recorded and is not the local Spearman gate. The largest rolling-level |Spearman| on these books is ≈0.198941 versus sealed #1180 on XAUUSD. Raw live-series mean abs versus the named sealed neighbors stayed above 0.20 on both books.

Local prescreen hits **3／6**. EURUSD H1 Fail n_is=93 e_is=+0.0255 e_oos=+0.1011；Clear n_is=44 e_is=−0.4164 e_oos=−0.3476；Both n_is=95 e_is=+0.0489 e_oos=+0.1067. XAUUSD H1 Fail n_is=99 e_is=−0.1513 e_oos=−0.0143；Clear n_is=57 e_is=+0.0694 e_oos=−0.3254；Both n_is=100 e_is=−0.0463 e_oos=−0.0513. EURUSD Fail, EURUSD Both, and XAUUSD Clear have n_is≥50 and e_is>0. Full 24 opened on the standing hit rule.

Status：`THICK_EDGE_QCSHWOEMAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.0788%/day** on `XAUUSD-QCSHWOEMAHTF-H4-QcshwoemaFail-L12-M1-R18-TS18`, n_is=135, e_is=−0.0972, e_oos=+0.1952, proxy 0.0007876754724364738, not admitted. No cell cleared the hard screen. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwoema_seal_run.log`. Local recheck log `research/evidence/_qcshwoema_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_open_end_magnitude_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. Fifth-last size-change agreement identity reprints sealed #1185 and stays closed. Sixth-last size-change agreement identity reprints sealed #1193 and stays closed. Seventh-last and ninth-last size-change agreement identity reprint sealed #1176 and stay closed. Eighth-last size-change agreement identity reprints sealed #1187 and stays closed. Tenth-last size-change agreement identity reprints sealed #1191 and stays closed. First-size and early-size stay unopened. No second class. #1193 stays sealed. #1191 stays sealed. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Last-step sign, run-length, and sign-run stay held.

Local seal commit d31c0ada252bbb129a7dafbf62e90a8458f4e7c5. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. Fifth-last, first-size, and early-size stay unopened.
