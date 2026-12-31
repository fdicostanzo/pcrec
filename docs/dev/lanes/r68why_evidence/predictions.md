## PREDICTIONS (written BEFORE any run of timing_cmd.sh; x86 = main's box, cy/B and misses/B, medians of 5 reps)
The basis is the MEASURED x86 cost fit: W ~ 6.3 cy/B + 19.5 cy per miss; unfolded H ~ 10 cy a hop + 19.5 cy per miss. The fresh-predictor model's misses
(pred.out, gshare-14, no clock) are an UPPER bound for a predictor that cannot learn the pass. The "leg" lines reproduce main's 64 KB figures
(each within 10%, else the run itself is suspect).
P1 Fold (family ii). H.040.vol and H.026.vol on near and none: H rises to 4-6 cy/B (unfolded H's 5.0), so W/H drops below 1.0
   (near about 0.6 / 0.36, none about 0.2). REFUTED if H.vol near <= 1.5 cy/B, or W/H near >= 1.0.
   Control H.009.vol: within +-5% of H.009 on all three texts. REFUTED if it moves > 10%.
P2 Walk position (009). W.009.c2walk on freq: <= 6.5 cy/B (<= H.009) and misses <= 0.15/B (its walk exits on 7% of bytes).
   REFUTED if >= 10 cy/B or misses >= 0.3.
   Two-sided: W.025.c2walk and W.043.c2walk do NOT gain; cy >= 0.9 x their W (>= 9.8 cy/B). REFUTED if <= 7 cy/B.
   Control W.009.cmp: within +-10% of W.009 on freq (16.7-20.4 cy/B), misses 0.63 +- 0.07. REFUTED if <= 14 cy/B or misses < 0.5.
P3 Memorisation at 1 MB (the same generator). "Rises": H's misses for 025 and 043 >= 0.15/B (model 0.33 / 0.37). REFUTED if < 0.05.
   W's misses for 025 and 043 rise from 0.24/0.27 to >= 0.35 (model 0.43 / 0.47). H.009's misses stay < 0.12 (model 0.08).
   W/H: 025 and 043 fall from ~2.2 into 1.0-1.5 (cost fit about 1.27). REFUTED if >= 1.8. 009 stays >= 1.8 (fit about 2.3). REFUTED if < 1.4.
P4 Memorisation at 4 KB: both arms are learnt. W's misses <= 0.05/B for all three rows; REFUTED if W.009 >= 0.15.
   W/H: 009 <= 1.15; 025 and 043 <= 1.4 (with no misses, W's 6.3 intercept against H's ~5.0 still leaves about 1.26). REFUTED if 009 >= 1.6.
P5 Runs text (half mass, runs of mean 8.06, 64 KB; stop mass 0.509, checked). Fresh model: W misses 0.39 / 0.14 / 0.15, H 0.11 / 0.24 / 0.25.
   025 and 043: W's misses <= 0.10/B and W/H <= 1.4 (from 2.2). REFUTED if W's misses >= 0.20 or W/H >= 1.8.
   009: W's misses 0.05-0.39 and W/H 1.0-2.2, below the i.i.d. 2.84. REFUTED if >= 2.6. This is the weakest prediction: 009's lookbehind test stays random inside a stop run.
Mac (directional, ns only, no counters): P1 and P2 in direction (H.vol near > W near; W.009.c2walk < W.009 on freq).
   P3 to P5 are not readable without miss counters; only the W/H direction is printed.
NOT predicted: how much of W's 6.3 cy/B intercept is the matches' call overhead, which both arms share.
