# quote-close-step-half-window-half-size-turn-count-agree-proxy-shock-htf — Track 2 Q2IL

整理時間：2026-12-12 22:33（香港時間 UTC+8）  
Branch：`cursor/q2il-quote-close-step-half-window-half-size-turn-count-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal is not run.  
Do not merge.

## 上游
- #1210 QCSHWSSMA：local seal `THICK_EDGE_QCSHWSSMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Local prescreen 2/6. Best nonpass ≈0.1236%/day, not admitted. Seal `2c9cab67b892276e4d88b29eec81149572494df1`
- Accepted head `cd6552a5ca1586305ff8bad1f608b8be7989f3bd`.
- This tip merge-base equals that accepted head.
- #1210 stays accepted. Do not replace #1210. Do not reopen second-step magnitude agreement.
- #1207 stays sealed. Do not reopen third-last size-change magnitude agreement.
- #1205 stays sealed. #1203 stays sealed. #1201 stays sealed. #1199 stays sealed. #1197 stays sealed. #1195 stays sealed. #1193 stays sealed. #1191 stays sealed. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- Half size-rise count agreement stays held. Size-fall count, equal-size count, and rise-count agreement within one count stay closed.
- Half-share swaps and half-dispersion swaps stay closed.
- Sixth-last size-change magnitude, larger open-end step magnitude, half path-length magnitude, half median-step magnitude, seventh-last through tenth-last, fifth-last, last-step sign, run-length, sign-run, and half-window absolute-step size persistence stay closed.
- Pop stays held. Floor-isolation and order stay held.
- #1211 is a separate desk seal and is not this tip.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps and 10 consecutive size changes. Drop size changes of at most 1e-12. A size turn is a sign change among the remaining size-change signs. A half with fewer than two nonzero size changes has turn count 0. The live series is 1 when the two halves have the same size-turn count, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwstca_z_level` calls `quote_close_step_half_window_half_size_turn_count_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 1, two equal tones = 1, zero-variance = 1. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1. Turn counts：period-4 0 and 0, period-6 6 and 6, period-8 4 and 4, period-12 3 and 3, period-2 0 and 0, line 0 and 0, parabola 0 and 0, flat 0 and 0, two equal tones 4 and 4, mixed 8 and 8.
- No listed sealed peer reprinted that vector. Nearest listed identity distance is 0.1, against sealed #1166, sealed close half-window bin agreement, and sealed close-path tortuosity. The identity match is not a hold.
- Synthetic maxdiff versus sealed #1210 is 1, 160 of 474 bars. Versus sealed #1166, maxdiff is 1, 151 of 474. Versus held half size-rise count agreement, maxdiff is 1, 160 of 474. Live H1 maxdiff is unmeasured. The wave32 caches are absent. Public bars were not downloaded. Unmeasured live maxdiff is neither a pass nor a hold.
- Not sealed #1210：period-6 and the static parabola score 1 here and 0 on #1210. Identity distance 0.3.
- Not held half size-rise count agreement：the static parabola scores 1 here and 0 there. Identity distance 0.1.
- Modes：QcshwstcaFail／QcshwstcaClear／QcshwstcaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 1.0, late ≈0.2667, std ≈0.4874. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the white clock, seed 17 and scale 0.012. The white clock consumes the generator only on late bars. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed close half-window bin agreement, mean abs ≈0.2081, Spearman ≈0.5737, inversion ≈0.0647.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2081, Spearman ≈0.5721, inversion ≈0.0656.
- Versus sealed #1183 tercile agreement, mean abs ≈0.2538, Spearman ≈0.4554, inversion ≈0.1138.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2741, Spearman ≈0.4040, inversion ≈0.1324.
- Versus sealed absolute-step change-size reversal share, mean abs ≈0.2926, Spearman ≈0.7128, inversion ≈0.0869.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.3274.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.3528.
- Versus sealed #1210 second-step magnitude agreement, mean abs ≈0.3807, Spearman ≈0.2858, inversion ≈0.2197.
- Versus sealed close-path tortuosity, mean abs ≈0.3801.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3909.
- Versus sealed absolute-step change-size rise share, mean abs ≈0.5286.
- Versus held last-step sign agreement, mean abs ≈0.4391. Complement mean abs ≈0.5609.
- Versus held half size-rise count agreement, mean abs ≈0.2030. That held class stays held. The margin stays at or above 0.20.
- Versus held half-window absolute-step size persistence, mean abs ≈0.6371.
- 110 compared screens. No compared screen has mean abs below 0.20. No complement of a compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.7128 versus sealed absolute-step change-size reversal share. The inversion closest to a hold is ≈0.0561 versus sealed cross-symbol range dominance. Both stay inside the hold cuts.
- The handed sealed #1210, #1207, #1166, close half-window bin agreement, close-path tortuosity, and #1189 series match those sealed modules on a 500-bar synthetic path, maxdiff 0, n=474. The handed live series matches the handoff definition on the geometry path, maxdiff 0, n=394.
- Forty named paths cleared geometry. Two survived the neighbor holds. The handed path is the wider survivor, white period-6 amp 0.020 seed 17, scale 0.012. Nearest mean abs ≈0.20812182741116753 versus sealed close half-window bin agreement. The other survivor is white period-6 amp 0.010 seed 17, nearest mean abs ≈0.2056 versus the same peer.

## Screen
Cloud screen did not run and is not the seal. `wave23_er_push_v1` and `wave33_is_stable_v1` are absent. The local desk seal was not run. Public bars were not downloaded. No hit count.

Status：handed for the local desk seal. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1210 stays accepted. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Do not merge. Cloud screen did not run.
