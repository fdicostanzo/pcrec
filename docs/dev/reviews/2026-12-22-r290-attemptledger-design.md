# r290 attemptledger (design, one critic): memory spent before a size refusal (K196)

Subject: docs/dev/lanes/attemptledger_report.md at 0d5dd230c (lane/attemptledger) with its scratch prototype; critic opus, blind to the lane's message, 2026-12-22. **Verdict: ready to build, with the fixes ruled below.**

## Findings (the critic's text)

- F1 SUSPECTED (answer/size): design text says a stopped default's nodes/code/total "become lower bounds" and "invented sizes" are deleted, but the prototype keeps SIZE_MAX/100. size_term_choose compares nodes[i] < nodes[0] and total*100 <= total[0]*bar, so partial figures can change K. To test.
- F1 CONFIRMED (size, medium). `tri.py tr,pr,lb 250 1 --engine=vm`; lb = prototype with the stopped default's own nodes/bytes instead of SIZE_MAX/100, as the design text asks. BASE and the prototype agree on all 82 shipped compiles whose bytes could move (0 moved); lb moves 8 (7 to another K: 1 -> 2 or 3, WHY "size-model" -> "cap-rescue"). Cause: a stop before emission has ~0 nodes, so no K has fewer. Fix: a stopped default is not a candidate; say so, keep the exclusion.
- held: walked vs multiplied vs emitted slot counts, 0 mismatches so far (see cnt.py, cnt2.log).
- F2 CONFIRMED (check/doc, low): readers the design's lists miss, found by grep: tests/codegen/run_fallback_table.sh:241-254 (the `rerun` record and the `||` in its expected sequences), docs/spec/tuning.md 2.17 ("N and cap are emitted bytes", two places), limits.md 3.3.2, 8.4 par 1 and match_api.md section 6.3.5 if the node cap is quoted there, tests/memfn/stamp_mover_census.py:82 and tests/compound/landing_census.py:49 (regexes that need `at least` admitted).
- held: random differential tr vs pr (tri2.log): 0 newly refused, 0 bytes moved in 12 flag cells (shipped, lowered caps, --tune=-2, --max-emit-*, --unroll, -fprefilter, --size-cap=refuse).
- F3 (pre-existing, not this class): ring of 1,600 calls, 16.5 KB, takes 17 s before its refusal on BASE and prototype alike; 14 attempts x possessify's FIRST fixpoint (K165). `host.py tr|pr --engine=vm rl1600`; 0.31/1.19/4.2/17 s at 200/400/800/1600.
- F4 CONFIRMED (size, low: lowered caps only): "the build should still test the floor against the threshold" newly REFUSES patterns BASE accepts. Built as thr (low_pr + that test, caps 30000/60000): `(?:(?:(?=a|b)[ab]c|d){0,K}|y){41}needle`, K = 27, 28, 30: BASE and prototype compile, thr refuses "at least 90,105 bytes". The floor at the stop (90,001) says nothing about whether the finished size passes 120,000. Fix: drop that sentence; a stopped attempt runs the ladder (accepts two more: K = 26, 34).
- held: newly accepted matchers run (ora.py): node cap lowered to 3,000: 38 patterns against libpcre2 10.46-class system library, 2,589 subjects, 2,332 matches, all spans and captures equal; 23 patterns libpcre2 itself refuses (error 120-class, size) checked on $0 against python re: 1,096 equal, 37 unequal on one pattern, where python also disagrees with libpcre2 on a smaller form and pcrec agrees with it (80 of 80).
- F5 CONFIRMED (check, medium): none of the report's seven checks nor EARLY_NO sees the slip "capacities published after the stop / invented". Built as cap1 (prototype with st_fc[0]=st_sc[0]=1): W1, W2, H, the 4-level sequence, twelve {41}, EARLY_OK, EARLY_NO all give the same K and WHY. `(?:(?:(?:(a)|abc){26}c){14}+|y){15}` --engine=vm ships K=2 in the prototype and K=1 in cap1. tri3.log, 300 random patterns: 7 change K, 7 are refused. Fix: add that witness with K=2 asserted, and one refused-under-the-slip pattern: `(?:(?:(?:(?:a|b){0,17}?c){9}|y){12}?){12}+needle`.
  The same list does not see F1 as K either (W2 changes only WHY, size-model -> cap-rescue). Fix: assert K and WHY, and add a ring whose K moves:
  `(?:((?:(?:(?:(?:a(?>b|cb)d|e){12}f){3}g){20}h){0,14}i(?2)?)(a(?3)?)(a(?4)?)(a(?5)?)(a(?1)?)){0}x(?1)` (K=1 right, K=2 under F1).
- F6 SUSPECTED (memory/answer, low): the prototype's `inst` sum leaves out nsplice, and no saturated count is refused as such; it relies on 3 x cap being below 2^24, false at --max-emit-code-bytes above ~5.6 MB. The node cap caught every shape tried (wsplice4, twelve {41}, caps 4e9). Fix: refuse on saturation directly, splice slots included, and add the sabotage row.
- F7 (for the `accept-rescued` ruling, not a defect): acceptance is common on nested repeats, not 1 in 600: 35 of 100 random patterns in each of two shipped-cap cells (83 of 250 in another). libpcre2 refused all 33 of those I ran, and on up to 4,000-byte subjects the accepted matchers gave up on 648 of 1,349 (615 frames, 30 steps, 3 work); never a wrong span.

WHAT HELD
- Slot count: multiplied = walked in every family (nine counters, npush, both island sums, maxcopies, nrevcaps) and = emitted for eight families (nlblow by its existing check): corpus x 2 (byte, utf8), 25,000 generated patterns, 0 mismatches. Every family reached inside a repeat (guard, low, lblow, mark, rev, ctr, lookmark, lookpos, splice). Not reached by either: conditionals (not implemented). (?C1) is refused inside a called group; \K inside a lookaround.
- Floor premise: code and total floor never passed the finished size, corpus --engine=vm (5,690 measured attempts); the two floors were equal on all of them, so the total cap's arm has no witness.
- Memory: 60+ hostile shapes (nests, rings to 1,600, splice chains, words, lookbehinds, captures, utf8 classes, caps raised to 4e9, --unroll=8): highest peak 102 MB. No new shape over 500 MB; over 10 s only F3.
- Complexity (cpu s at n, 2n, 4n): nest depth 24/48/96 0.05/0.10/0.19 linear; sequence 100/200/400 0.20/0.20/0.32; words 100/200/400 0.41/0.52/0.72; ring 200/400/800 0.27/0.92/3.75 quadratic, as BASE.
NOT DONE: no repository suite run; sabotage slips tried only for F1, F4, F5; checks' red-on-BASE taken from the report's own figures; hybrid stamp carrying a node figure not observed.
VERDICT: ready with listed fixes (F1, F2, F4, F5, F6).

## Rulings (main, 2026-12-22)

BUILD GO for K196 on this design: a memory bug, first in the order the owner set on 2026-12-22. Lane ledgerbuild.

- **F1:** a stopped default attempt is never a candidate of the size choice. The design's sentence that its sizes become lower bounds is wrong and goes; its capacities stay real.
- **F2:** all the readers listed are in the build, found again by grep.
- **F3:** K165's, not this lane. **F4:** the sentence is dropped: a stopped attempt always runs the ladder.
- **F5:** both witnesses are added, K and WHY asserted, and the ring whose K moves under F1.
- **F6:** a saturated count refuses directly, splice slots included, with a sabotage row.
- **`accept-rescued`: YES** (F7 read first). Such a pattern compiles today with `--unroll=1`, and its near neighbours are accepted today; a matcher that runs out of frames says so by its error code, and no span was wrong. The spec says that acceptance does not promise a match within the default limits.
- **`quoted-bound`: YES:** two WHY stamps may say "at least N"; spec hunk in the same change. Is it an abi event? D207: only if it changes interface or scaffolding; the lane reads D94 and says which, before the build.
- **`quoted-bound`, REPLACED 10:45:** the lane read D207 and match_api.md section 6: a new form of a WHY stamp is an abi event. The stamps keep `N > CAP` with no abi event; the spec says when N is a lower bound and when it counts nodes; "at least" and the unit wait for [IFACE-PUSH].
