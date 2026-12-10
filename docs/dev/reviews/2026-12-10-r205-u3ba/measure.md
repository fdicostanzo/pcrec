# CRITIC measure: u3ba (r205)

## Findings

### MEASURE-1 (CONFIRMED, doc/measure): the claimed "grow-nlb-x300 large x0.52" is NOT REPRODUCIBLE; measured x0.88
Command: copies of u3slow's drv.c + run shape (taskset -c 7, nice 19, perf stat instructions:u,cycles:u), cell `(?<!x{300})c+`, findall 1 iter over lookflip/throughput/*.bin (batch.sh's "LT"), same argv per arm (`-p rx -fcomments --warn-emit-bytes=1 --features all`), artifacts in $RD/measure/art. Cycles, 3 repeats: TWIN 6.99M/6.81M/6.78M, LEVER-SUBJECT 6.02M/5.93M/5.99M => x0.88 (range 0.86-0.88); LEVER-BASE 135.9M => x19.9. Instructions (deterministic, 3 repeats identical +-5): 22.60M twin, 15.43M lever-subject => x0.68, base 149.9M. The design's own recomputed figure (12.2 line 1425, "grow-nlb-x300 large x20.07 -> x0.87") and u3slow's perf_patched.tsv (`both_grow-nlb-x300 findall 1`: 5.98M cycles vs twin 6.82M = x0.88) agree with mine; no ratio of any arm pair gives 0.52 (levsub/twin cyc 0.88, instr 0.68). The owner.md record (15:30 12-09) therefore overstates the large-nlb win by a wide margin (0.52 vs 0.88); it is either a mis-transcription or a different iteration count/subject set (findall 1 iter is only ~7M cycles, so startup/file load is a visible fraction; I could not vary iters inside the 60-run cap). Severity doc (owner-facing record); effort trivial (correct the figure to x0.88). Blast radius: the record the owner reads.

### MEASURE-2 (CONFIRMED, minor, doc): a300 short is x1.16, claim x1.13; alnum36 short x1.15, claim x1.16
a300 short cycles twin 403.1/405.6/414.6M, lever-subject 465.4/471.2/473.9M => median x1.16 (pairwise x1.12-x1.17: twin is noisy on a shared box); claim x1.13 sits inside the noise band: HOLDS within noise but not exact. Instructions x0.77 (1379.3M vs 1796.1M). The design's predicted a300 short x1.10 (patched A alone) is lower than both the claim and mine; with the lever BASE at x1.90 (design x1.85) the gain base->subject is 770M->471M cycles. Not a defect, a note: the "x1.13" figure is not pinned to a repeat count.

### MEASURE-3 (CONFIRMED, informational): alnum36 short regression is the predicted one, cause confirmed; size x1.15 vs predicted x1.14
alnum36 short cycles: twin 47.3/47.8/48.0M; LEVER-BASE 50.6/49.7/51.0M (x1.06; design: x1.03); LEVER-SUBJECT 54.9/55.7/53.9M => median x1.149 (claim x1.16, design x1.14 recomputed x1.145): HOLDS. Instructions: base 191.71M -> subject 204.13M (+6.5%), equal to u3slow's hand patch `sync_grow-lb-alnum36` (204.07M instr, 54.77M cycles). Cause: the emitted rx_prime_fwd (line 208-218 of art/levsub_grow-lb-alnum36.c) runs `while (position > low && !rx_prime_fwd_sync[subject[position-1]]) position--;` then the same forward walk; the sync table has 36 zero entries (the 0-9a-z alphabet), so over a true-match window of 36 non-sync bytes the scan finds none and adds up to 36 independent loads before today's walk: the predicted mechanism (backward scan over a non-synchronizing window). Answers identical on every cell/arm. (Note the base lever, already faster than twin in instructions x0.87, so the "regression" is against the lever base, +6.5% instr / +8.5% cycles, but still x1.15 over twin in cycles.)

### MEASURE-4 (CONFIRMED, informational): unclaimed cells; alnum36 large lever is x2.85 slower than twin, unchanged by 3d-A
alnum36 findall 20 (LT): twin 3.55M cycles, LEVER-BASE 10.35M, LEVER-SUBJECT 10.14M (x2.85 twin, 1 repeat); instr 5.50M vs 25.2M/25.2M. 3d-A does not move it (the design's "grow-lb-alnum36 large x0.69" needs 3d-B). Not claimed by the lane; listed so nobody reads "alnum36" as covered by the x1.16 short figure alone. ab64 short (1 repeat): twin 608M, base 527M (x0.87), subject 486M (x0.80), instr 1633M/1211M/1155M: a win, unclaimed.

### Short/large definition
HOLDS: the claim's short = batch.sh "LS" (lookflip/subjects/*.bin, search from 0, 20000 iters), large = "LT" (lookflip/throughput/*.bin, find-all loop; iters 3 reach-dense/a300/ab64, 1 nlb, 20 alnum36). Same as the design's (u3slow batch.sh); I used exactly those. The claim itself does not state iteration counts; MEASURE-1 may be an iteration-count artefact.

## PROBED-AND-HELD

reach-dense short (cycles, 3 repeats): twin 194.5/175.7/175.9M, LEVER-SUBJECT 158.2/156.6/156.3M => x0.89 (claim x0.89 HOLDS; design x0.89); LEVER-BASE 297.5/292.3/292.1M => x1.66 (design x1.64). Instr: 856.25M twin, 913.3M base, 643.0M subject.
reach-dense large (findall 3, LT): twin 115.5/114.0/113.6M, subject 26.7/24.3/24.2M => x0.21-0.23 (median 0.213; claim x0.20 DIFFERS by +0.01-0.03, design x0.21: HOLDS within noise); base x1.83. Instr 638.0M / 575.1M / 118.2M.
grow-nlb-x300 short: twin 94.7/94.9/94.8M, subject 254.6/253.5/252.9M => x2.67 (claim x2.63 HOLDS, design x2.60); base 510M => x5.38 (design x5.25).
Answers (counts/first match, first repeat of every one of the 16 cell/mode/arm artifacts vs twin): 16/16 identical for both lever arms. Compile argv identical across the 3 arms (only binary and --harness=product differ), 15 compiles. Pins: perf runs 60/60 used (3 repeats on the six claimed cell/modes; 1 repeat for ab64 short and alnum36 large); compiles 15/40. Instruction counts are deterministic to +-10 across repeats; cycles are indicative only (twin reach-dense r1 outlier 194M).
The comparison is apples to apples: TWIN = SUBJECT default build/pcrec, LEVER arms differ only in tree (BASE vs SUBJECT harness) with the same flags. One caveat: the twin is the SUBJECT's default build; BASE default is byte-identical per the coordinator's default sweep, so no second twin was needed. Minimum witness length not applicable (no witness pools).

## End
CRITIC COMPLETE
