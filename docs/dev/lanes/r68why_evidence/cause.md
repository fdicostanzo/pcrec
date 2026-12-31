# r68why: the cause of R-68 (a)'s x86-gcc-O2 losses (draft 2: with main's perf columns, still before the x86 gcc asm)

Marks: READ (from the emitted C, the asm or the job's code); MEASURED (figures the job already recorded: main's x86 perf
medians in main_perf_x86gccO2.txt, and the Mac leg's cells as read by r68a_ana.py into ana_mac/; this lane timed nothing);
MODEL (a replay of the arm's control flow over the real text, sim.py, xrow.py and nat.py, with no clock); HYPOTHESIS.

## The texts (READ: u2time_bundle.made(), drv.c, r68a_prep.near_a)
- freq: drv.c expands freq.set to 64 KB. Each byte comes, i.i.d., from the WALK's stop set with probability 1/2, otherwise it is a random printable
  non-stop byte. Every timed pass repeats the SAME 64 KB.
- near: (w b) repeated. w is a stop byte that position 0 accepts. b is in no position's class and is not a stop byte.
- none: a sentence with its stop bytes replaced (040: all ' ', 026: all '\n').

## The two loops (READ)
- H, the hop, always tests position 1 first: `b = s[c+1]`. When b is not in C1 it runs `c += sh[b]`, with sh = 1 if b is in C0, else 2.
  The next address depends on two loads: c -> s[c+1] -> sh[b] -> c.
- W walks the position that the U1a fact judges rarer: 009, 025, 043, 040 and 026 walk position 0, while 013, 017 and 045 walk position 1.
  The walk is `while (!st[s[k]]) k++`. On a stop it runs the lookbehind (009 and 040), tests the other position, then does c++ and re-enters.
  The next address is k+1, with no load in the chain.
- MEASURED, the arms' costs on x86 gcc:
  - Unfolded H is load-chain bound at about 10 cycles a hop: none 5.0 cy/B at 0.5 hops/B; freq 009 6.54/0.655, 025 5.03/0.555, 043 5.04/0.555.
  - W's walk runs at 1.0 cy/B on none (one taken branch per byte).
  - W on freq fits 6.3 cy/B + 19.5 cy x misses/B across all five rows: 009 18.57 at 0.627, 025 11.03 at 0.240, 043 10.92 at 0.265,
    026 10.86 at 0.233, 040 11.43 at 0.236. The cost is the walk's mispredicts.

## Family (i): freq
(a) W pays 0.23-0.63 mispredicts a byte at about 19.5 cycles each (MEASURED). Its exit branch's outcome stream on freq is a fair i.i.d. coin, because the
    text is built from W's own stop set: run lengths P(0) 0.50, P(1) 0.25, mean 1.0 (MODEL, from the text).
(b) On x86, H pays ~0 mispredicts (MEASURED 0.0000-0.0003, except 040 at 0.20) at its fixed ~10 cy a hop. For 009 this is expected.
    H's branch tests position 1, which carries 7% of freq (m1 = 0.072, from the text), so a fresh predictor model gives H only 0.09/B against W's 0.63/B (MODEL).
    The model reproduces W's 0.627 exactly. For 025 and 043, a fresh model gives H 0.33 and 0.37/B, yet x86 measures 0.0001 and 0.0003.
    H's loop has a data-dependent exit at every match (16662 and 14516 a pass), so that exit cannot be predicted without the history of THIS text.
    HYPOTHESIS (memorisation): the x86 predictor learns the 64 KB pass, which is repeated identically. H's stream fits it: the model gives 15-24 K
    unpredictable decisions a pass. W's does not, or only partly: 28-41 K. The measured W misses for 025 and 043 are 0.24 and 0.27, BELOW the model's 0.435 and 0.474.
    So the manager's "W less predictable than modelled" is the wrong way round. H is MORE predictable than modelled; no second branch is missing.
    040 does not fit cleanly: H misses 0.20 at a modelled 16 K, but it has 3 data branch sites a hop. That is a stated weakness of the capacity reading.
- arm64 (MEASURED, the Mac leg, r68a_ana cells): 009 freq 1.94, 025 1.12, 043 1.08, 026 1.19, 040 0.91, and the freq mean 1.025 (CLEAR).
  So 009's loss is not x86-specific (it follows from the text, the model gap of 0.54/B). The 2.2x of 025 and 043 IS x86-specific, consistent with the memorisation reading.

## Main's question: how much does the loss NEED the randomness? (MODEL from the texts, nat.out; Mac MEASURED)
| row | text | stop/B | mean run | m1 | model miss/B H -> W | Mac W/H |
|---|---|---|---|---|---|---|
| 009 | freq | 0.50 | 1.0 | 0.07 | 0.09 -> 0.63 | 1.94 |
| 009 | prose/log/source/records | 0.25/0.36/0.21/0.27 | 3.0/1.8/3.8/2.8 | 0.32/0.17/0.26/0.02 | 0.27->0.33, 0.09->0.19, 0.23->0.28, 0.01->0.12 | 0.78/0.53/0.73/0.65 |
| 025 | freq | 0.50 | 1.0 | 0.76 | 0.33 -> 0.44 | 1.12 |
| 025 | natural | 0.02-0.32 | 2.2-41 | 0.47-0.64 | gap -0.04..+0.04 | 0.24-0.83 |
| 043 | freq | 0.50 | 1.0 | 0.67 | 0.37 -> 0.47 | 1.08 |
| 043 | natural | 0.01-0.21 | 3.8-107 | 0.14-0.64 | gap -0.07..-0.01 | 0.38-0.69 |
On the natural texts, both arms carry 1-86 K unpredictable decisions a pass of 256 KB (no memorisation asymmetry), and the fresh-model gap is at most +0.11/B
(009 records, where H's m1 is 0.02, the one natural cell shaped like freq). So W's freq loss NEEDS a stop mass near 1/2 with i.i.d. order, which is maximum
branch entropy for the walk. For 025 and 043 on x86 it ALSO needs the 64 KB repeat. A real text with as many candidates (009 log: 0.36 stops/B) has runs, and its loss is gone:
Mac 0.53, and main's x86 natural geomeans are 0.53-0.95. Per-row x86 natural cells were not read here; main_perf has only freq, near and none.

## Family (ii): near and none, 040 `[^ ]` and 026 `[^\n]`
(a) READ, arm64 gcc asm (the x86 gcc asm is pending): position 1's class excludes ONE byte x. On H's skip path b == x is known, so gcc folds sh[x] to the
    constant 2. The loop is `ld s[c+3]; cmp x; add c,2; cmp n`: no load chain. MEASURED x86: H 0.505/0.757 cy/B, 3.5 ins/B, 0.5 jumps/B, 0 misses.
    That is one hop a cycle. W on none: 1.0 cy/B, 6 ins/B, 1.0 jumps/B (one taken branch a byte). W on near: 3.0 / 1.8 cy/B, 10-12.5 ins/B, 1.0-1.5 jumps/B.
    It stops at every w (each 2 bytes), runs lookbehind and C1, then c++ and re-entry. No misses in either arm: this loss is WORK and TAKEN-BRANCH THROUGHPUT,
    not prediction. clang does not fold (READ: H.040.x86-clang.s loads sh[b]). The two-byte complement of 042 `[^\n\r]` is not folded by gcc either (READ). Its Mac
    near and none cells are 0.80 and 0.58.
(b) H's skip is 2 on every hop of near and none, and the step costs 1 cycle because the fold removed its 10-cycle chain. Unfolded H (009/025/043) costs 5.0 cy/B on the same texts.
- arm64 (MEASURED): 040 near 4.46, none 1.99; 026 near 4.95, none 3.94. Not x86-specific: it is gcc-specific.

## One-change checks (prepared; answer-equal on freq/near/none/dense on the Mac; NOT timed). Command: timing_cmd.sh
- Fold: `H.040.vol` and `H.026.vol` (sh[b] through a volatile pointer). They should remove the near/none loss: H goes back to ~5 cy/B and W wins.
  Control: `H.009.vol`, no change, since there was nothing to fold.
- Walk position: `W.009.c2walk` (walk position 1, 7% on freq) should remove 009's freq loss. Two-sided: `W.025.c2walk` and `W.043.c2walk` (m1 0.76 and 0.67) should
  NOT gain. Control: `W.009.cmp` (the same stop set, spelled as compares), no change.
- Memorisation: `drv_len.c` = drv.c plus ONE change, the freq length from R68WHY_FREQ_LEN. At 1 MB (same generator), H's misses on 025 and 043 should rise to ~0.3/B
  and their W/H fall to ~1.1, while 009 stays above 1.5. At 4 KB both arms should be learnt and W/H <= 1, 009 included.

## (d) Site properties (HYPOTHESIS, for a NEW rule on NEW rows; built nothing)
- (ii) |complement of C_{k-1}| == 1 and that byte is not in C0. gcc then compiles the hop's skip as a constant stride with no load chain, and the hop beats the walk on any text
  where that byte dominates. This is readable from the site; it is a gcc fact, not a clang one.
- (i) The walk's position d != k-1 (the hop's first test) is a site fact. The loss also needs a text that puts mass near 1/2 on C_d, i.i.d. Natural texts do not (above).
  So this is a property of the freq text against the site, not a site property alone. A rule could read the class sizes to predict freq's m1 (exactly computable)
  but should not treat freq's loss as a natural-text cost.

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

## RESULTS and the corrected (ii) (draft 3, final; from main's Linux run in linux/, x86 gcc 15.2 -O2, Zen 4)
Prediction outcomes (MEASURED, linux/summary.txt, medians of 5 reps):
- P1 REFUTED. H.040.vol near/none 0.524/0.522 cy/B, H.026.vol 1.005/1.010, unchanged. The constant fold was not the cause as written.
- P2 HOLDS. W.009.c2walk freq 1.757 cy/B, 0.0000 misses (W.009 18.1). W.025/043.c2walk 10.73/10.63 (no gain). W.009.cmp 16.87, 0.58 misses.
- P3 HOLDS. At 1 MB, H's misses are 025 0.327 and 043 0.387 (>= 0.15). W/H: 025 14.87/11.39 = 1.31, 043 15.15/12.69 = 1.19, 009 20.06/9.19 = 2.18.
- P4 HOLDS. At 4 KB every arm's misses are 0.0000-0.0001. W/H: 009 0.68, 025 1.07, 043 1.06.
- P5 HOLDS. With runs, W's misses are 025/043 0.0000 and W/H 0.91/0.95. 009's W misses are 0.13 [0.08..0.28] and W/H 6.63/7.16 = 0.93.
  That beat my 1.0-2.2 band; the band was too pessimistic, but the claim was not refuted.
So family (i) stands as written: W's walk exit is a coin flip on freq's i.i.d. half mass. For 025 and 043, H's ~0 misses at 64 KB are the predictor LEARNING
the repeated pass (gone at 1 MB, there for both arms at 4 KB, and with runs W's own misses go to 0 as well).

### (a) The corrected cause of (ii) (READ: linux/asm/H.{040,026}{,.vol}.s)
In all four H texts gcc puts the hop's skip test `b == x` (x = ' ' for 040, '\n' for 026, the ONE byte position 1 rejects) at the loop head. On that path
it knows b == x. Without vol it adds the constant 2 (`addq $2`). With vol it still loads the table, but at a CONSTANT address:
`movzbl 32(%r8)` / `movzbl 10(%r8)`, sh[x] with x known. So in BOTH texts the loop-carried chain is c -> add -> c, 1 cycle.
The data load s[c+1] feeds only the compare and branch, which is predicted (near/none take that path on every hop), so it is off the chain.
In the general path (`.L9`/`.L7`) the index is b itself: c -> ld s[c+1] -> ld sh[b] -> add. That is the ~10 cy a hop that unfolded H pays (MEASURED: 5.0 cy/B on near/none).
The cause is therefore CONTROL DEPENDENCE in place of DATA DEPENDENCE. When the skip path admits a single byte, gcc specialises the path on b == x, and the next
position no longer waits on the text's bytes. My volatile only forced the load, not its address dependence, so P1 tested the wrong thing.
MEASURED support: clang (cols_x86-clang-O2.txt) does not specialise (READ earlier: its skip path loads sh[b] by b), and its H on 040/026 near/none is 5.0 cy/B like
every other row. There W wins (W/H 0.50/0.40 near, 0.20 none).
The check that would have tested it (NOT built, NOT run): make the index unknown on the path, e.g. `sh[b ^ z]` with z a volatile zero read once before the loop.
Prediction: H.040/026 near/none -> ~5 cy/B.

### (b) H.026 near 1.004 here against the leg's 0.757 (HYPOTHESIS, layout; checked by READ of the assembled Linux asm)
The leg times 4 placements (`.p2align 6; .skip z`, z = 0, 16, 32 and 48) and takes the mean. This run's driver loads ONE plain .so.
I assembled linux/asm/H.026.s behind each prefix (clang -target x86_64-linux-gnu, place/):
- 026's hot loop (21 bytes; no alignment before it, the .p2align sits before .L4) spans mod-64 61..17 (z=0), 13..33 (z=16), 29..49 (z=32) and 45..1 (z=48).
  It crosses a 64-byte line at z = 0 and 48, not at 16 and 32.
- 040's hot loop is 64-byte aligned by gcc and never crosses (mod 64 0..21 or 32..53).
- MEASURED fit: 040 H near is 0.504 in the leg AND here. 026's leg mean 0.757 = (1.0 + 0.5 + 0.5 + 1.0)/4 with this run's 1.004 = one crossing layout:
  2 cycles a hop when the loop spans two 64-byte fetch lines, 1 when it fits one.
- The check (READ-only, main's box): the leg's per-placement medians, and the hot loop's address in the leg's own .so files (commands in the final message).
  Prediction: r68a_026 H near/none z = 0 and 48 about 1.0 cy/B, z = 16 and 32 about 0.5. 040 is about 0.5 at every z.
  This assumes the -S text equals the leg's -fPIC .so text; the .so check removes that assumption.
Consequence: 026's family-(ii) size is placement-dependent (W/H near 1.81/0.757 = 2.4 in the leg), but it loses at every placement (W 1.5-1.8 against H <= 1.0).

### (d) Restated (HYPOTHESIS, no new fact designed; main is reviewing the whole site)
- (ii) is a gcc code-generation fact of the site: position k-1's class rejects exactly one byte x, and x is not in C0, so sh[x] = k.
  The skip path is then a predicted branch with a constant stride. clang does not do this.
- (i) is a property of the freq text against the site. Walk position d != k-1, freq puts 1/2 i.i.d. mass on C_d, and the predictor learns H's 64 KB pass but not W's.
  It disappears with runs of mean 8, at 4 KB, and on the natural texts.
