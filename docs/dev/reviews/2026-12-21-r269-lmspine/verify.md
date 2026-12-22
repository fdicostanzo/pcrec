# verify: lmspine (coordinator, inline; every item a one-call repro)
- COMPLEX-1 HOLDS: `ubgd_subj one 0 0 0 all 0` on `z(?:(?:(?:(?:a{65535}){65535}){65535}){65535}){0}qqx`: overflow at lmwalk.c:101:27, rc 0; ubgd_base silent.
- COMPLEX-2 HOLDS: `--doubling --doubling-only spine/uni`, 3 serial runs: 4000 -> 8000 = x3.33, x3.20, x3.07, one REPORT line each. Box load about 12.
- COMPLEX-3 HOLDS: `[0-9]*[a-z]` x 1000/2000/4000 = 0.185 / 0.698 / 2.584 s. That the cost belongs to kn_step/pcrec_cover rests on the critic's 3 gdb samples (not re-run).
- COMPLEX-4: the removed terms are in the diff (lc_g1's two lm_has_kind calls, lc_rarity's lm_maxw(st->p)). HOLDS by reading.
- GENFORM-1 HOLDS: 50/100/200 alternatives = 31 / 312 / 3,515 MB, BASE and SUBJECT equal, rc 0. The massif attribution to anf_heads_init was not re-run.
- GENFORM-3 HOLDS: checkers.md:316.
- CHECKS-1 PARTLY: the script has no platform guard and heapcap.h:10-12 says macOS does not enforce RLIMIT_DATA. No Mac run was made.
- CHECKS-2 HOLDS: `subj/build/pcrec --list-limits` prints the K148 exception (limits.def:178).
- CHECKS-3 HOLDS, one correction: under the 192 MB cap the pointer-array copy passes (157 MB) and a tenth of the prefix is refused; the variant
  the critic calls at/25 is at/40 in its source (141 MB, passes).
- CHECKS-4 not run: arithmetic on measured high-water marks.
- CHECKS-5 PARTLY: the two variants are as described; their suite results were not re-run. EQUIV independently measured the same thing for
  `erased`: 0 of 330 emitted-C differences, because revend_build_one re-tests ML's own `erased`.
- CHECKS-6 HOLDS: trace decision is `exclusion` at 4,000 and `anchored-A` at 7,743; plant S4757 at 7,743 compiles at 286 MB; plant S4756 there passes 5 GB.
