# CRITIC checks — r139 minbuild

## Findings

### CHECKS-1 — S3663's stated reason for dropping the corpus arm did not reproduce; a scoped corpus arm measures clean (SUSPECTED, design/maintenance)
- Claim under test (tests/mech/sabotages/S3663_refine_labels_ignored.sh:9-13, commit 452e0527b): under plant:S3663 the corpus arm hits `-Werror=maybe-uninitialized` in the harness's generated-code compile, so mech scores ANOMALY.
- Probe: plant:S3663's binary emitted 1,168 corpus patterns. Each emitted file was compiled with the harness's GENCFLAGS `-O1 -std=gnu11 -Wall -Wextra -Werror` (tests/harness/run.sh:233); 150 of them were also linked with tests/harness/driver.c the way run.sh:2196 does it (`-I$bdir`, `-DRXT_HAS_VARS` when gen.h defines RX_NVARS). The patterns were: 200 from base/altcls/anchored; 400 random rows over every .rxt with `engine vm` and `perr` excluded, using their encoding (61 utf8) and `-i`; 180 of those under `--engine=dfa --no-captures`; all 38 endmark b3 rows; 300 rows with an anchor or view (`$ \b \B \z \Z \A \G ^ (?m)`). Every emitted file differed from SUBJECT on the 10 I compared, so the plant reaches. Result: **0 gcc errors**. I also ran the real harness on `tests/revend` and `tests/landwalk` with the plant (`TMPDIR=<scratch> PCREC=plant PROCS=2 bash plant/tests/harness/run.sh .../revend .../landwalk`): `cases failed: 146`, `cases passed: 1353`, **no `error:` line** (log checks/h/h.log). Witness sizes ranged from 1-state to the corpus's largest DFAs in those directories.
- Where the claimed failure could come from, if it is real: the K28 family. src/gen/emit_comb.c:348-360, emit_iter.c:405 and emit_dfa.c:16919 record that gcc -O1 raises a false maybe-uninitialized once a degenerate machine, such as a single dead state whose `_search` always returns 0, gets inlined into a caller. On which side is the defect? The plant's DFA is a well-formed partial DFA, just the wrong one: accept blocks are respected and every class gets its representative's edges. So from the C emitter's point of view it is a machine real minimization could produce, with one exception. The plant also minimizes the REVERSE machine with the same broken primitive, so the forward and reverse machines no longer recognize mutually reversed languages. That is an invariant the search/landing emitters may legitimately assume, so a gcc warning arising from that mismatch would be a defect of the PLANT. I tried SUBJECT on degenerate empty-language shapes that real minimization does produce (`(?!)`, `a^b`, `$a`, `[^\x00-\xff]`, `x\z\A`, `\b\Bq`; auto and `--engine=dfa`, linked with driver.c, `-Werror`). All compile clean, so I could not build an emitter-latent witness.
- What would confirm it: the one harness log line `gen.c:L:C: error: ... [-Werror=maybe-uninitialized]` from the B2 measurement, plus its pattern. Re-emit that pattern on SUBJECT with the forward and reverse machines minimized independently, then check whether the warning site reads a reverse-walk result.
- Consequence and proposal: the row lost its only end-to-end witness that minimization's output depends on the primitive's labels. Today partition_check proves only the primitive in isolation. Proposal: restore the arm, scoped with `SAB_SUITES="core harness"` and `SAB_HARNESS_TARGET="tests/revend"`. That target measured 146 failing cases and 0 compile errors here. The arm costs about 120 patterns, not the corpus. Effort: one line plus a re-measure. Blast radius: this row only.

### CHECKS-2 — S3665's SAB_REACH_POP counts a comment and a non-discriminating drill (CONFIRMED, maintenance)
- tests/mech/sabotages/S3665_partition_canon_highest.sh: `SAB_REACH_POP="tests/core/partition_check.c|\\(e\\) canon|2"`. Three lines in partition_check.c match. Line 84 is a comment (`/* (e) canonical numbering...`). Line 89 is the expect `(e) canon ranks blocks by lowest element`, and that expect PASSES under plant:S3665: blocks {0},{1},{2},{3},{4,5} rank identically by lowest and by highest element. Only line 96, `(e) canon renumbers a block whose index is not its rank`, is a drill (i) witness.
- Repro: `kit.sh pcheck plant:S3665` gives `rc=1 PASS=11 FAIL=3`. The failing lines are `(e) canon renumbers...`, `(ii) exhaustive ... 83512 mismatches` and `(ii) random ... 6427 mismatches`. Line 89 does not fail.
- Failure scenario: delete the line-95/96 expect (the only literal witness) and the floor still reads 2, so it stays green. The row would still be DETECTED through drill (ii), so this is not a blind row, but the floor certifies a population that does not exist. Also, SAB_DESC says the "literal canon drills" (plural) see it; only one does.
- Fix: make the regex `canon renumbers a block|run_one\\(a, n, L, tr, init, ninit, lmap, nlabel, 1\\)` with MIN 2, or anchor it on `"\\(e\\) canon renumbers` with MIN 1 plus a second line for drill (ii). Effort: trivial. Blast radius: the row only.

### CHECKS-3 — S3664 is red in core too (an undeclared, deterministic net); the row's "RUN SOLO" caveat holds only for its declared arm (CONFIRMED, doc)
- `kit.sh pcheck plant:S3664` gives `rc=1 PASS=12 FAIL=2`: `(d) smaller UNMARKED part takes the new index` and `(d) on a tie the MARKED part takes the new index` (partition_check.c:74-82). So a full `make test` catches the plant deterministically through core, whatever the load.
- The resource arm, the row's declared reach proof, is also LOUD. Section 1d's exact command (`watchdog -s 120 -c 1 -m 512m -- pcrec -p rx --engine=dfa`) exits rc=123 on both witnesses under the plant, against rc=0 with `_ENGINE_SEL "forced"` on SUBJECT. Plant CPU is 18.53 s and 18.01 s, against 0.06 s and 0.06 s on SUBJECT (load average 12 at the time).
- Keeping `SAB_SUITES="resource"` alone is right, since adding core would mask the reach proof. But the header (S3664_partition_larger_half.sh:1-12) should say core also sees the plant, so nobody reads a resource-arm INCONCLUSIVE as "the plant is uncaught". Note the converse too: partition_check drill (iv), "the chain that made Moore quadratic" with a 0.1 s bound, does NOT catch S3664 (0.0019 s under the plant). On that chain the marked part is always the 1-element half, so drill (iv) is no complexity net for clause (d); Section 1d is the only one. Effort: comment only.

### CHECKS-4 — partition_check drill (i)'s canon literals cannot tell "lowest" from "first-stored" or "highest" (CONFIRMED, maintenance)
- I compiled my own clause-(e) mutant: canon takes the block's FIRST stored element instead of its minimum (partition.c:115 replaced by `;`). It passes both drill (i) `(e)` literals and is caught only by drill (ii) (`(ii) exhaustive` and `(ii) random` FAIL). Neither literal produces a block whose first-stored element is not its lowest AND whose rank changes because of that. The design says (e) is "the one numbering rule every caller reads", yet the literal drill catches only one of the two plausible wrong rules (S3665's, and only through line 96). The pair table covers it, so this costs no detection today. But if drill (ii)'s reference ever changes its own numbering (the shared-assumption risk), clause (e) would be under-tested. Fix: one more literal. VERIFIED in my scratch (checks/mut/lit.c): n=4, `refine_by({3,0})`, then canon. SUBJECT gives `out=0110`; both my first-element mutant and plant:S3665's library give `out=1001`. The tie puts {3,0} in block 1 stored as [3,0], so the first-stored element, the highest and the lowest disagree. Effort: trivial.

## PROBED-AND-HELD

- **(a) Plant classification, compared to SUBJECT** (core nets via `kit.sh pcheck`, SUBJECT = `rc=0 PASS=14 FAIL=0`):
  - S3663 is LOUD in core: `rc=1 PASS=12 FAIL=2`, with `(ii) exhaustive` at 473,944 of 789,612 mismatches and `(ii) random` at 14,439 of 20,000.
  - S3665 is LOUD in core: `rc=1 PASS=11 FAIL=3`, with `(e) canon renumbers`, `(ii) exhaustive` at 83,512 and `(ii) random` at 6,427 (see CHECKS-2).
  - S3664 is LOUD in resource: Section 1d's exact command gives rc=123 on both witnesses (plant CPU 18.53 s and 18.01 s, SUBJECT 0.06 s and 0.06 s, SUBJECT stamps `_ENGINE_SEL "forced"`). It is also LOUD in core (CHECKS-3).
  - S3595 is LOUD. `pcrec -p rx --pattern 'a(b|c)+d'` refuses with "a scope's close did not release down to its mark" (rc=1), and partition_check aborts (rc=134).
  - S3599 is LOUD in the corpus: the same compile refuses with "a scope left open at the end of a successful attempt" (rc=1). partition_check is SAME (rc=0, as expected: the row's edit is in minimize.c, and its core net is scratch_builder_check's L2-static rule, which I did not run).
- **Anchors**: `python3 -I worktrees/crit-minbuild/scripts/m6read_check_sab_anchors.py` gives rc=0, "sabotages checked: 1444 (1506 anchor sites) all anchors resolve" and "runner plants checked: 81 ... all runner plants apply". S3599's anchor `    pcrec_scope_close(&sc);` occurs exactly once in the rewritten minimize.c (line 175). S3595's description ("minimize.c's tables: every DFA compile") still holds: the primitive allocates into minimize's scope too.
- **SAB_REACH_POP regexes vs sites**:
  - S3663 `run_one\(a, n, L, tr, init, ninit, lmap, nlabel, 1\)` matches exactly 1 line (partition_check.c:264, drill (ii) random, a witness).
  - S3664 `^minfast_case '` matches 2 lines (run_resource_tests.sh:1234-1235), the two live witness calls.
  - S3595 `pcrec_scope_open\(` matches 1 line (minimize.c:93).
  - S3665 matches its site, but see CHECKS-2.
- **(b)** See CHECKS-1: 1,168 plant emits plus 160 harness patterns, 0 compile errors. I could not reproduce the claimed failure, so I could not classify it beyond the forward/reverse-consistency argument.
- **(c) partition_check independence and mutants**:
  - Independence: `reference()` (partition_check.c:146-174) is a pair-table fixpoint over `tr[s*nl+a]`. It calls nothing in partition.c, reads none of PcrecRefineIn's arrays, and derives its lowest-member numbering itself (`cls[p] = cls[q]` for the first undistinguished q<p). The only shared assumption is contract (e) itself (lowest-member numbering) and partial-function semantics (`(tp<0) != (tq<0)` distinguishes). Both are the contract, not a shared implementation.
  - PASS floor 14 = exactly the 14 `expect()` calls: 10 in drill (i), 2 in (ii), 1 in (iii), 1 in (iv). Each prints one PASS or FAIL, and rc!=0 on any FAIL or crash also reds, so the floor counts the sub-checks it should. The random drill's own floor (`merging >= runs/4`) measured 6,731 of 20,000 (33.7%). The exhaustive run count is pinned exactly (789,612).
  - My mutants, each in a copy of partition.c linked ahead of libpcrec.a (checks/mut/), one or more per clause. All were killed except one equivalent mutant:
    - (a1) an all-marked block splits into an empty part: rc=134, (a) literals FAIL.
    - (a2) an all-marked block keeps its marks: rc=1, 4 FAIL (a, ii, ii, iv).
    - (b1) cords for EMPTY labels too: rc=139 (SIGSEGV even in a plain -O1 build; the header's "a plain build may not" is conservative).
    - (c1) mark not idempotent: rc=1, both (c) literals and (iii) FAIL.
    - (d1) the UNMARKED part wins a tie: rc=1, only `(d) on a tie` FAILs.
    - (e1) canon by first-stored element: rc=1, only drill (ii) FAILs (CHECKS-4).
    - (e2) canon = raw block index: rc=1, 5 FAIL.
    - (x1) the splitter loop starts at b=2 (skips one splitter): rc=1, (ii)x2 and (iv) FAIL.
    - (x2) the loop starts at b=0: SURVIVES, an equivalent mutant (one extra splitter, same partition).
- **(d) alloc_check W6 re-pin arithmetic: CONSISTENT.**
  - Each `pcrec_scope_malloc`/`calloc` is 2 injectable libc calls: `rec_take`'s calloc plus the block's malloc (src/core/arena.c:119, 197).
  - BASE minimize, on a call that merges nothing: 5 scope entries plus `keyseen` (freed), i.e. 6 entries = 12 points.
  - SUBJECT: 5 in minimize (init, tail, label, head, part) + 2 in accept_partition (st, members) + 7 in pcrec_refine_coarsest (bst, bkey, cst, ckey, a0, adj, fill) = 14 entries = 28 points. That is +16 per call. With a merge, seq and ns are +2 entries in both trees, so the delta does not change.
  - Under the dual tree, R139_COUNT=1 on `^abc|x+$` prints 5 calls (n=7/4/3/3/7), all with nparts=n, so the +16 holds for every call.
  - 5 x 16 = +80 = 1141 - 1061. Of that, +64 absorbed (1080 - 1016) = 4 calls and +16 diagnosed (61 - 45) = 1 call. That fits the comment's account: the outer compile's own minimize (diagnosed), plus the part/compound-walk calls (absorbed).
  - Caveat: I counted calls with the CLI (`-p rx -o`), not the library call alloc_check makes; the 5-call total reconciles exactly with the +80.
- **Not probed** (budget): K7_CPU 45 -> 10 s against Section 1's other cells on ubuntubudu's slower core, and the deletion of SIZECAP_CPU/SIZECAP_SECS.
- **Compile budget used**: about 1,495 pcrec compiles of the 1,500 (sweeps 1,168, harness 160, timings 8, dual 1, plant refusals 2, degenerate shapes 12, early checks 20).

CRITIC COMPLETE

