# quote-close-step-half-window-last-step-change-magnitude-agree-proxy-shock-htf — Track 2 Q2IE

整理時間：2026-12-12 20:59（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ie-quote-close-step-half-window-last-step-change-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 1/6. Full 24 opened. Pass 0/24. Do not merge.

## 上游
- #1195 QCSHWOEMA：local seal `THICK_EDGE_QCSHWOEMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 3/6. Best nonpass ≈0.0788%/day, e_is negative, not admitted. Seal `d31c0ada252bbb129a7dafbf62e90a8458f4e7c5`
- Accepted head `0cebd7aa11ba58e338aa38664145f25387d4bdea`.
- This tip merge-base equals that accepted head.
- #1195 stays sealed. Do not replace #1195. Do not reopen open-end magnitude agreement.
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
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from its second-last absolute close step to its last absolute close step. For the first half that magnitude is `abs(abs(close[11] − close[10]) − abs(close[10] − close[9]))`. For the last half it is `abs(abs(close[23] − close[22]) − abs(close[22] − close[21]))`.
- A window whose larger last-step change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshlscma_z_level` calls `quote_close_step_half_window_last_step_change_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1176：the static parabola scores 1 here and 0 on #1176.
- Not sealed #1195：period-8 scores 0 here and 1 on #1195.
- Not sealed #1191：period-8 scores 0 here and 1 on #1191. The static parabola scores 1 here and 0 on #1191.
- Not sealed #1193：period-8 scores 0 here and 1 on #1193. The static parabola and two equal tones score 1 here and 0 on #1193.
- Not sealed #1189：period-4, period-2, and a straight line score 0 here and 1 on #1189.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Period-8 scores 0 here and 1 on #1187. The static parabola scores 1 here and 0 on #1187.
- Not sealed #1185：period-6 and period-12 score 1 here and 0 on #1185. The static parabola and two equal tones score 1 here and 0 on #1185.
- Not sealed #1183：period-4 and period-2 score 0 here and 1 on #1183. The static parabola scores 1 here and 0 on #1183.
- Not sealed #1180：period-4, period-2, and a straight line score 0 here and 1 on #1180. Period-6 scores 1 here and 0 on #1180. The static parabola scores 1 here and 0 on #1180.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-8, period-2, and the straight line. This series scores 0 on those windows.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-8, period-2, and the straight line. This series scores 0 on those windows.
- Held last-step sign agreement scores 1 on period-4 and period-8, and 0 on period-6, period-12, and the static parabola. This series scores the opposite on those windows.
- Modes：QcshlscmaFail／QcshlscmaClear／QcshlscmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late = 0.175, std ≈0.4911. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the white clock, seed 3 and scale 0.012. Only the late bars consume the generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.2614, Spearman ≈0.5182, inversion ≈0.0702.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2919, Spearman ≈0.4610, inversion ≈0.0981.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.2944, Spearman ≈0.4216, inversion ≈0.1348.
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.2970, Spearman ≈0.4451, inversion ≈0.1099.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.2995, Spearman ≈0.4218, inversion ≈0.1313.
- Versus sealed close half-window bin agreement, mean abs ≈0.3096, Spearman ≈0.3968, inversion ≈0.1485.
- Versus sealed #1183 tercile agreement, mean abs ≈0.4036, Spearman ≈0.2828, inversion ≈0.2035.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4086, Spearman ≈0.3074, inversion ≈0.1598.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.4315, Spearman ≈0.2607, inversion ≈0.2033.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4594, Spearman ≈0.1945, inversion ≈0.2757.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5533, Spearman ≈−0.0831, inversion ≈0.5845.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.5711, Spearman ≈−0.1187, inversion ≈0.6197.
- Versus sealed close-path tortuosity, mean abs ≈0.5779, Spearman ≈0.4208, inversion ≈0.2244.
- Versus held last-step sign agreement, mean abs ≈0.4137, Spearman ≈0.2881, inversion ≈0.1833.
- 103 compared screens on the handed module, excluding the live series, including sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5182 versus sealed #1176. The inversion closest to a hold is ≈0.0702 versus sealed #1176. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This white path is tied with white period-12 amp 0.010 seed 3 for the widest nearest margin. Six other named paths also clear, all period-12. Period-4 and period-8 paths fail geometry. Period-6 paths clear geometry and stay inside the mean-abs hold, mostly versus sealed #1195. Both bins period-12 paths clear geometry and stay inside the mean-abs hold versus sealed #1193. Hash period-12 seed 17 amp 0.020 also trips the inversion hold versus sealed #1171.

## Screen
Cloud screen did not run and is not the seal. The local desk rechecked identity, geometry, and neighbors before the screen. SCREEN_OK. Identity reprint matches the handoff live scores. Period-8 scores 0 here and 1 on sealed #1195. The static parabola scores 1 here and 0 on sealed #1176, sealed #1191, and sealed #1193. Local held last-step sign agreement scores period-8 = 0 and period-12 = 1 on the same padded window. Those two windows do not separate the local held reprint. Period-4, period-6, period-2, the straight line, and the static parabola still separate this series from held last-step sign agreement. The live identity does not reprint the held series.

Geometry reprint early = 0.6625, late = 0.175, std ≈0.491102, n=394. GEOM_OK. Late stayed below 0.35. Versus sealed #1176 mean abs ≈0.261421, Spearman ≈0.518243, inversion ≈0.079232. Versus sealed #1195 mean abs ≈0.294416, Spearman ≈0.421578, inversion ≈0.139779. GEOM_HOLDS []. H1 EURUSD n=8344 and XAUUSD n=8341. Handed live series matches the handoff definition, maxdiff 0. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. Local H1 resample `min_children=4`. H4 `min_children=8`.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=89 e_is=−0.0826 e_oos=−0.1919；Clear n_is=53 e_is=−0.4707 e_oos=−0.3465；Both n_is=91 e_is=−0.0247 e_oos=−0.1479. XAUUSD H1 Fail n_is=108 e_is=−0.0715 e_oos=−0.0329；Clear n_is=58 e_is=+0.0699 e_oos=+0.1219；Both n_is=109 e_is=−0.0907 e_oos=−0.0352. XAUUSD Clear has n_is≥50 and e_is>0. Full 24 opened on the standing hit rule.

Status：`THICK_EDGE_QCSHWLSCMAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.0548%/day** on `XAGUSD-QCSHWLSCMAHTF-H4-QcshlscmaFail-L12-M1-R18-TS18`, n_is=146, e_is=−0.2960, e_oos=+0.1116, proxy 0.0005475036713561524, not admitted. No cell cleared the hard screen. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwlscma_seal_run.log`. Local recheck log `research/evidence/_qcshwlscma_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_last_step_change_magnitude_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. Second-last size-change magnitude agreement stays unopened. Early size-change magnitude stays unopened with early-size. Fifth-last through tenth-last size-change agreement, first-size, and early-size stay closed. No second class. #1195 stays sealed. #1193 stays sealed. #1191 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Local seal commit d446311c500b00649440b1dae9d130982ee9c018. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. Second-last size-change magnitude agreement stays unopened.
