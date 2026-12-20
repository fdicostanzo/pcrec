# r57peak report: the commit behind R-57's 67 KB compile-peak difference

## Answer

The premise is inverted. The kit's legs tree does not lower the peak. The memgate base side ("main" on the box at
12-16 ~01:00) is HIGHER because it contains the [ENG-TDFA] U3 landing, which the kit tree (branched from 7e62eefe3)
lacks.

1. Commit: **640de4185** "tdfau3fix: F4 go_visit descends by pcrec_live_arm only; F6 spine scratch from the arena; F1/F9
   facts.h comments" (lane tdfau3fix, 2026-12-15, inside merge 9d3f6fb0b = lane/u3land, main 2026-12-16 00:21). It
   raises this cell's requested peak by exactly 65,464 B; the rest of the 66,802 B (1,338 B) is the group_offsets fact
   commit 5be86083b. Together the U3 merge adds exactly +66,802 B (1,435,544 -> 1,502,346).
2. Intended: yes. The change moves `group_offsets`' per-spine element and offset arrays from `pcrec_scope_malloc` (freed
   per spine) to `pcrec_arena_alloc(&g->cx->arena, ...)` (held until the compile ends). It answers review r240 F6
   (docs/dev/reviews/2026-12-15-r240-tdfau3.md: "no allocator call per spine"). The cost is that the arrays are no longer
   released one by one, so the live peak rises on a cell with many sequence spines. Nobody recorded that the REQUESTED
   peak moves; r240 F6 audited allocator-call counts (W rows), not the memgate peak. U3's own report has no memgate run.
3. Today's main matches base because U3 is on main: 9d3f6fb0b is an ancestor of a69634a69 and of HEAD
   (6c2473822). Measured: 1,502,514 B at both, i.e. base's 1,502,346 plus 168 B of later work. Nothing reverted it and
   nothing adds it back: it was never on the kit tree.

Why the kit legs read MOVED: `make memgate` compares MEMGATE_BASE (default the box's `main` ref) against the tree under
test. 210-kit-legbase had the tree at 7e62eefe3 (pre-U3) against a post-U3 `main`; 210-kit-fix1215legs had ba5bb6d36
(7e62eefe3 + kit test/tooling only) against the same `main`. Neither side changes src/, so both legs show the same
U3-sized move in the opposite direction from R-57's framing (base up, not tree down). The base 7e62eefe3 vs tree ba5bb6d36
diff has no file under src/, cli/, lib/ or memfn/src/ (only memfn/tests, scripts, tests/mech, tests/memfn, docs).
No kit action; main-side the verdict MOVED is correct and the move is an explained, intended footprint cost of U3
(a main-side rise, not a kit improvement). One follow-up for main to consider (not mine): a one-line note that U3 trades
+66.8 KB peak on `lookbehind.plus.last.litalt@250` for fewer allocator calls.

## Method

1. Read R-57, mgaa_report.md "Cause", and the 12-15/16 journals; identified the legs tree as lane/memfn-fix1215 @
   ba5bb6d36 (14252fe9a = the K187/S3061 merge before the last three fix commits); base = 7e62eefe3 (their merge-base).
2. `git diff --name-only 7e62eefe3 ba5bb6d36`: no compiler source differs. So no commit on the tree can move the
   compiler's peak. That sent the search to the OTHER side of the comparison (memgate's base = `make memgate`'s
   MEMGATE_BASE ?= main).
3. Premise test on the Mac: built base and tree sides (git archive, `make CC=gcc-16 ... -include alloc_inject.h`, like
   memgate prep), wrote the cell pattern with memgate's own population code (run_growth.build_cells, id
   `matrix/lookbehind.plus.last.litalt@250`, 3503 bytes, same sha1 on both sides), linked mg_drv.c -DMG_PEAK.
4. Walked main's first-parent history 7e62eefe3..a69634a69 for the 1,435,544 -> 1,502,346 step: found the U3 merge
   9d3f6fb0b, then its lane commits 5be86083b, 474cc5457, 640de4185, 0895b55ed by the same measurement.

Mac adaptations (scratch only, nothing in the tree edited): `mg_drv.c` copy uses `<malloc/malloc.h>`/`malloc_size`, and
the `--wrap=pcrec_arena_*` arena split is dropped (Apple ld has no --wrap); the first column (requested peak) does not
depend on it. The capped `gdrv one 2097152 ...` flip cannot run on the Mac (RLIMIT_DATA cannot be set to 2 MiB:
"cannot set the memory cap"), so the OOM vs too-large flip itself was not reproduced here, only its cause, the peak.

## Evidence

Per-ref requested peak of the cell pattern (first column of `printf '1\tall\t0\t%s\n' PAT | mg_peak`, uncapped,
Mac aarch64, gcc-16; scratch /var/tmp/pcrec-claude/scratch/r57peak/, script `meas.sh NAME REF`):

| ref | what | requested peak (B) |
|---|---|---|
| 7e62eefe3 | memgate base of the kit legs (legbase "tree") | 1,435,544 |
| ba5bb6d36 | the legs tree (lane/memfn-fix1215) | 1,435,544 |
| c92018e4c | main just before U3 | 1,435,544 |
| 5be86083b | U3: group_offsets fact (dark) | 1,436,882 (+1,338) |
| 0895b55ed | U3 tip before the fix commit | 1,436,882 |
| 640de4185 | U3 fix: F6 spine scratch from the arena | 1,502,346 (+65,464) |
| 474cc5457 | U3 fix, later | 1,502,346 |
| 9d3f6fb0b | main at the U3 merge | 1,502,346 |
| a69634a69 | main (mgaa's A/A tree) | 1,502,514 |
| 6c2473822 | main HEAD today | 1,502,514 |

Delta U3 merge vs its first parent: 1,502,346 - 1,435,544 = 66,802 B, identical to the Linux numbers in mgaa_report.md,
so the Mac reproduces both base and tree peaks to the byte (the Linux "base" = post-U3, "tree" = pre-U3 kit).
Source diff of the change: `git show 640de4185 -- src/facts/groups.c` (two `pcrec_scope_malloc` -> `pcrec_arena_alloc`).
Scratch dirs to prune (not git worktrees): base, tree, m_u3p, m_u3, m_a696, m_head, m_w1, m_w2, m_w3, m_w4 under
/var/tmp/pcrec-claude/scratch/r57peak/. No extra git worktrees were created.

## STATE AT HANDOFF

Last ruling applied: none (rulings file empty at the final re-read).
Fact-finding done; no src change; report only. The capped gdrv flip was not run (Mac cannot set the 2 MiB RLIMIT_DATA).
OWED: none
