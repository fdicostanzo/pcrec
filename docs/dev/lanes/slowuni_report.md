# slowuni: compiles that grow faster than the pattern (K162, K158, K166, K164)

## Summary

K158 is fixed. K166 and K162 are closed by measurement. K164 is narrower and stays OPEN. No artifact, listing or message moved.

Premise test, main b952570c8, one compile each at n, 2n, 4n, 8n (instructions by `perf stat`; peak memory):

| entry | witness | n | M instructions | MB | holds? |
|---|---|---|---|---|---|
| K162 | `[\p{L}\p{N}]` x n | 1,000 | 221 / 464 / 1,193 / 4,188 | 12 / 27 / 83 / 144 | the step at 8,000 is there (x3.5) |
| K162 | `(a)a` b x n `x` | 1,000 | 233 / 309 / 460 / 762 | 8 / 10 / 14 / 22 | no: linear since K150 |
| K158 | the K162 witness, ASan build | 8,000 | 38,680 / 110,253 / 382,638 / 1,443,501 | 308 / 319 / 389 / 502 | yes |
| K166 | `(?:ab(?<=ab))` x n | 250 | 367 / 607 / 2,462 / 1,982 | 11 / 16 / 39 / 68 | no: 843 and 3,259 MB before K150's fix |
| K164 | a cycle of n groups, last one settles first | 500 | 246 / 763 / 2,608 / 9,552 | 7 / 9 / 15 / 26 | yes |

After:

| witness | n | before, M | now, M |
|---|---|---|---|
| K158, ASan | 8,000 | 38,680 / 110,253 / 382,638 / 1,443,501 | 17,326 / 24,449 / 38,697 / 67,193 |
| K158, ASan, 131,069 copies | - | over 300 s | 11 s of CPU |
| K158, `lookbehind.plus.second.lit@15`, ASan | - | 348 s | 7 s |
| found beside K158: n different classes over one table, `--engine=vm`, plain build | 2,000 | 669 / 1,882 / 5,984 / 20,924 | 375 / 734 / 1,445 / 2,873 |
| K164 | 500 | 246 / 763 / 2,608 / 9,552 | 111 / 222 / 444 / 887 |

**K162 and K158 are not one cause.** K162 is the DFA attempt: n states of up to n threads each (`make_state_plain`, `step_plain` in src/ir/dfa.c, 53 % at 8,000), which the automatic route's 30 M elements end at n = 7,746. That is why the cost peaks and drops. K158 is `vm_cls_reads` (src/gen/emit_vm.c): `strstr` asked again from each hit over the finished VM text, 79 % of the ASan profile.

## Decisions

1. CLASS of K158: a loop over a long text's hits that hands the rest of the text to a library call. `git grep 'strstr('` finds 14 lines in src (before the fix), 2 in memfn/src. Four loops in src walk emitted text a hit at a time and now use the new `pcrec_text_find` (src/core/sb.c): `vm_cls_reads`, `pcrec_vm_stmt_respell`, `vm_floor_add`, `mark_count`. Left: the two loops over held `#include` marks (a few per artifact), and the kit's two (formhash.c, mismatch.c: one form's text; the kit's files).
2. The re-spelling also compared each read with every recorded one, quadratic in a plain build. It now asks a `PcrecNames` index.
3. K164: `cg_iterate` (src/opt/callgraph.c) evaluates a group again only when a value it reads fell. Same fixpoint, same bound on the rounds, same internal error.
4. K166: nothing was built. 20 more families were searched for a store no budget sees; the most memory was 293 MB, where the element budget stops.

LEFT, with the reason:
- K164: a group whose width falls many times is evaluated each time (`waves` in slowuni_evidence/prem.py: 505,002 evaluations for 2,002 groups; 4.1 G instructions at 4,000, was 7.2 G). The cure is Dijkstra's order over the nodes of the bodies, a new mechanism.
- K162's step: the size and the price of an element are K200's question, the owner's.
- With the size limits raised, a cycle of n linked calls writes n x n snapshot lines (582 MB at 400 groups, the same on main). At the shipped limits it is refused early. Not filed.

## Checks run

- Identity against b952570c8: `scripts/emit_sweep.py` rc 0, 0 movers and 0 asymmetric in every stream (8,341 patterns, 504 composition files, 7 listings). 13,500 compiles of random recursive and class patterns (slowuni_evidence/cyc.py, seeds 1 and 7): exit code, stderr and C text, 0 moved.
- New counts in tests/resource Section 1f, no clock: `vmrespell` (index steps), `cgwidth` (evaluations), and strstr_work.c, which counts the bytes a whole compile hands to `strstr`, so any pass that does this again is seen.

| row | planted bug | by hand |
|---|---|---|
| S5383 | the count of reads asks `strstr` | red: 28.5 M and 111.9 M bytes for 158 and 276 KB of C |
| S5384 | the re-spelling asks `strstr` | red: 56.9 M and 224.7 M bytes |
| S5385 | the re-spelling searches its entries | red: 0 index steps |
| S5386 | every group evaluated in every round | red: 30,200 steps for 200 groups, 120,400 for 400 |

- S171 re-aimed (its anchor was in the rewritten loop). S5387 and S5388 are unused.
- rc 0 on 23e6b65c0: strict, test-resource (182 passed), test-recursion, test-core, test-alloc, test-codegen, test-registry, test-rxtsource, test-findings, test-doc-lint, test-spec-history, test-plan-lint, test-claudemd-size, test-cloud-population, the sabotage anchors, `summary_lint.py --drift`.
- "By hand" is the plant in a scratch copy run through the new cases of Section 1f, not the matrix. The first S5386 figures are at N = 200; the case in the tree runs at 500.
- The per-doubling report on the spines and the group chains: 53 points, no REPORT line.
- What the checks do not see: K164's rest, and a rescan through a call other than `strstr`.

## State at handoff

Branch lane/slowuni on b952570c8, committed. Rulings file: empty. No spec text changed: nothing a caller sees moved.
OWED: the matrix verdict of S171, S5383, S5384, S5385 and S5386 (five rows, so one cloud `mechrows` run, named in the message to main), and the full suite with asan, ubsan and growth (main's).
