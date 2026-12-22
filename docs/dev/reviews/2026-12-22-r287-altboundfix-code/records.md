# Critic records, round altboundfix-code (r287)

## Read
- COMMON.md, subject src/opt/altnf.c (whole). Next: K197/K198, NOTES, design doc, limits.def, spec, test CLAUDE.md, sabotage headers.

## Findings

Paths are under trees/subject. Figures: dev box under load, about 6.5e9 instructions/s (subject stair 600: 10.0e9 instr, 1.31 s user + 0.28 sys). MB here = watchdog/time maxrss KiB.

### REC-1 "2 s in one compile" is not a property of the code: the bound is per call, and calls are not capped at five
CONFIRMED. severity doc (and design: it is the stated derivation of ANF_READS_PER_UNIT); effort S; src/opt/altnf.c:150-155, K198 "(at most 0.4 s a call, 2 s in a compile that runs the pass five times)". `AnfRun r` is local to pcrec_altnf, so every alternation of every attempt gets its own 1,000,000 units. Repro: `(?:drag7500)` x1 vs x3, `-e utf8 --engine=vm`, count_subject: x1 prints 1 spent line for the 4003-branch list and 1.65e9 instr; x3 prints 6 (3 alternations x 2 attempts, already over five) and 8.9e9 instr (about 1.4 s). k alternations cost k x. Fix: say "per call; a compile makes one call per alternation per attempt, uncapped", or move the counter to Ctx if a per-compile 2 s is what was wanted (then it is a behaviour change). BASE has a per-call bound too; the sentence is new. Worst case sizes: complexity critic.

### REC-2 "a sweep is linear in the list's text plus the adjacency checks" is false
CONFIRMED by reading. doc; S; src/opt/altnf.c:53-55 (COST). anf_others (:541-548) recounts the WHOLE list (m->n) each time the width in hand changes (`counted` holds one width), so a sweep with W widths that each meet a key costs W x n more. It is charged (anf_tick_reads(r, m->n)), so only the sentence is wrong. Same omission in K198 (1) "it now reads the branches of its own width". Fix: add "and one count of the whole list per width that meets a key".

### REC-3 "one per list and round was 317 MB" disagrees with every other figure for the same thing
CONFIRMED (figure not reproducible). doc; S; src/opt/altnf.c:120-121. The same case is 724 MB in K197, run_resource_tests.sh section 1g and S4856. Measured `rounds 200 -e utf8 --engine=vm`: subject 98,108 KiB; S4856 (exactly one pair per list and round) 724,528 KiB; reviewed 411,460 KiB; 317 matches none. Fix: drop the figure from the comment (coding.md 4.2), or write 724.

### REC-4 K194's entry names the wrong section and keeps a stale cell
CONFIRMED. doc; S; docs/dev/known_issues.md:94. New text says "S4793 is now seen in tests/resource section 1f"; it is section 1g (S4793 header, tests/resource/CLAUDE.md, run_resource_tests.sh:1379; 1f is the walk-state section). The same paragraph still says "MEMORY arm, n = 200 under a 192 MiB cap; sabotage S4793": this branch lowers that cap to 64 MB (run_compile_stack.sh) and moves S4793 away.

### REC-5 S4793's figure is stale
CONFIRMED. doc; S; tests/mech/sabotages/S4793_*.sh "677 MB against 222 MB". `stair 600 -e utf8 --engine=vm` on bin/S4793: 799,592 KiB (subject 220,892). Probably measured before the width tables/64-bit hashes moved. Plant is still detected (over 320 MB).

### REC-6 K198's "With the VM forced" figures do not reproduce as scoped
SUSPECTED (the lane's witness generator is not spelled; to confirm, run its exact patterns). doc; S; docs/dev/known_issues.md K198 (1). Claimed, VM forced: 20,000 words + 400 widths 2.5 s; 48,000 + 680 widths 8.7 s, 247 MB. Measured subject, four-letter words az[i%26].. beside `z` runs: 20k/400 `--engine=vm` 145.8e9 instr (11.5 s), default 69.5e9 (4.4 s); yz-alternating runs `--engine=vm` 200e9; 48k/680 `--engine=vm` 8.9e9 instr (1.2 s, 248,104 KiB, refused), default 239e9 (13.4 s, 247,256 KiB). So the pair of figures looks like DEFAULT-option figures under a "VM forced" lead-in. The 30,000/700 claim holds (w30k vm: 1.7e9 instr). "Merge is 0.02 / 0.08 s": unchecked. Fix: state the option and witness per figure.

### REC-7 tuning.md sends the reader to limits.md for the limit; limits.md has no such row, and no spec text moved with the new charge
CONFIRMED (`grep -rn ALTNF docs/spec`: one hit, tuning.md:242, in BASE and SUBJECT). doc; S; pre-existing cite. The change makes some lists give up earlier (K198 "GIVES UP EARLIER"), which a caller sees as less folding/factoring, at both callers. tuning.md speaks only of the merge, but a spent call also starts no new P or S run (anf_list gates them on anf_tick), so ALTCLS_FACTORED can drop too. Fix: one sentence in tuning.md §2.6 (what is counted; P and S stop as well) and drop or satisfy the limits.md cite (D80).

### REC-8 limits.def row and header comment list the charges incompletely
CONFIRMED by reading. doc; S. limits.def:413 lists adjacency tests, interval comparisons, accidental-key comparisons, 1 per 64 branches read. Also charged: ANF_PASS_READS per pass, chain steps and prefix counts (reads), n per P and per S round (anf_list), 1 per node in anf_node_same, 1 per element in anf_prefix. The header COST paragraph likewise omits the P/S charges. The row's "3200 branches 935,681 units, 6400 4.56M" and "corpus+bench peak 831,549" predate the read charge; my seed-1 random lists move by under 0.2% (793,731 vs 792,745 units; 6400 spent on both), so stale in form only; bench peak unchecked.

### REC-9 K197/K198 carry no sibling grep or count (D203)
CONFIRMED. doc; S. Both entries say "Siblings: K160, K194" or "family of K154 and K194" with no grep. Base K198 asked "ask every other PCREC_MAX_*_WORK limit"; the FIXED entry dropped the question without answering. Answers found: (K198) `grep -o 'PCREC_MAX_[A-Z_]*WORK' limits.def` = 1 row, PCREC_MAX_ALTNF_WORK (limits.def:413); 45 rows carry tier "compile budget", the others bound sizes/counts/depths; `grep -rn 'work +=|->work' src` finds one counter with a price (altnf.c:137-163; ir/dfa.c:2106 is a tally, not a bound), so no second mechanism. (K197) spine builders: pcrec_spine_build is called 7 times (altnf.c:373,744; altcls.c:88,104; lower_enc.c:393; emit_vm.c:4186; gen/lmwalk.c:411); K150 (lmwalk, fixed: spine built once) is the closest sibling and is not named.

### REC-10 The width tables are a one-off reuse beside 9 per-round allocations and beside the tree's scope mechanism
SUSPECTED as a cost (tested: bounded), CONFIRMED as form. maintenance; M; src/opt/altnf.c:117-121, 620-627. Only `widths` is kept across rounds; `b` (:669), `other`, bucket/prev/key, mem, ws, rest, head, node are still taken from the compile arena per list and round. I tried to make those quadratic (rounds 200 + 2,000 / 20,000 inert `a+|b+` branches): 126 / 113 MB against 98, because P and S charge n per round, so rounds x n <= about 500k. So no defect today. General form: one scratch struct in AnfRun, grown and reused (or a pcrec_scope_* per anf_list, coding.md 1.6), replacing `widths`/`widthcap`. Trigger: any change that lets a round run without charging n. BASE allocates the same per round.

### REC-11 Unlock of the new AnfSeq: cache the head (and description) on the sequence
design, sibling of K160; S; src/opt/altnf.c:108-110, 438-443, 669-670. AnfSeq now persists across rounds; `hd`/`hd_set`, `merge`, `sum` live on AnfBr, which is rebuilt every anf_merge_list, so a non-mergeable branch's head is recomputed (and arena-allocated) every round it is passed. Putting hd on AnfSeq (cleared by the in-place fold, as `node` already is) computes it once. Trigger: K160 work, or a measured multi-round compile dominated by anf_head. Not measured here. The windowed element array itself would serve altcls.c:96-104 (flatten then rebuild) when a second consumer needs rests without copies; no trigger today.

### REC-12 House rules: history in comments, small duplications
maintenance; S. (a) coding.md 4.2: review ids, dates, figures and a report path in code comments: altnf.c:74-75 (6 KB per byte; measured stair 2,566,908 KiB / 359,998 bytes is about 7 KB), :81-84, :119-121 (r283 F4), :150-155 (date, ns figures, docs/dev/lanes/altboundfix_report.md, which the export lacks by design: existence unchecked), :433-435 (r283 F3). State the invariant, move the numbers to K197/K198. (b) The chain insert `t->key[j]=k; t->prev[j]=*slot; *slot=j;` plus the step count appears in anf_drop_dups and anf_merge_pass (one anf_heads_push); the table-size loop is spelled in both anf_heads_init and anf_heads_clear. (c) anf_merge now does two jobs (bucket the list by width; sweep to a fixpoint): a trigger under §4, extract the bucketing if touched again. ANF_READS_PER_UNIT/ANF_PASS_READS DO have a home (limits_check.sh NONLIMIT_ALLOWLIST with reason, coding.md 1.8): held, not a finding. Side effects in predicates (anf_key_confirm, anf_passes, anf_node_same charge work) are named at their definitions: held.

### REC-13 Goals
design; no action beyond saying it. Gate "no answer moves": identity critic. Gate "no existing regex gets slower": K198 states lists now give up earlier (cascade from 10,365; lists within about 5% of the limit), whose matcher then folds less; it names none in corpus or bench (unchecked). That is a weighed deviation and should be said as one. Goal 1 (decision in one unit): the give-up decision is held in one unit (anf_tick/anf_spent), its value in limits.def, its price in altnf.c with the allowlist pointing there: acceptable. No new seam, no kit crossing.

## PROBED-AND-HELD

- K197 memory figures: default options s150 subject 34,948 KiB (34 MB claim; base 135,208); stair 600 `-e utf8 --engine=vm` base 2,566,908 KiB (2,506 MB claim), subject 220,892 (216 claim); K194 shape n=400 base 557,340 -> subject 63,304 KiB (544 -> 62 claim); m6 subject 18,744, S4813 119,292 (19 / 113 claim).
- mstair 600 subject 221,196 KiB, 0.97 s CPU (222 MB / 0.5 s claim: memory held, time within box load); w30k subject 0.23+0.13 s, base 31+3 s; rounds 200 subject 98,108 KiB (97 claim).
- STAMP stair 200 `--engine=vm`: RX_ALTCLS_FACTORED 65 on base and subject.
- "ELEVEN sections" (0,1,1b,1c,1d,1f,1e,1g,2,2b,3); altcls "pcre2-only but for the last three blocks" (25 of 28); NOTES.md and design-doc hunks; resource CLAUDE sabotage list; limits_check allowlist entry.
- anf_others currency argument (counts asked before any fold of that width) holds by argument-evaluation order.
- Unchecked: S4815 "25 s", S4817 "5 s a call / 0.2 s", K198 base REPRO times and 1,726 MB, cascade sizes and 2 s worst cases (complexity), corpus/bench "none gives up".

## End
CRITIC COMPLETE
