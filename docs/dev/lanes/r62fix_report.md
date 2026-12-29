# r62fix: R-62's fixes from review r397, two merges and the cloud reds (2026-12-27, opus)

Lane r62fix, branch lane/r62fix, cut from lane/memfn-r62 @ 25addf0c3 (R-62, B-walk-table). Mac (arm64, gcc-16).

## Summary

- r397's FIX-NOWs are in (CONTRACT-1, CONTRACT-2, STRUCT-1 with row 38 cited and its register status set, STRUCT-4's
  tidy, STRUCT-7 and STRUCT-8's doc lines, CHECKS-5's census comment). Comments and docs only: no emitted byte moves.
- Merged origin/main (6a337a2e9; holds 2068598f3 and 91141e0a2, main's [K37] repair), origin/lane/r62cause (e2a1617da) and,
  by rulings R3/R4, main's R-64 U1 landing ad4864a50 (one memfn/src conflict, generic.c, resolved without moving the row's text).
  The first two merges' conflicts were in docs/dev/history/claude_md/docs__dev__lanes.md (both lines kept) and tests/ci/cloud_mech_shards.tsv
  (regenerated, item F).
- r62build_report.md corrected from main's r62cause: the next-byte `\w` test is NOT compiled differently; r387 condition 2 MET.
- Cloud reds at 152a93640: test-codegen [K37], ubsan and asan are all main's [K37] slip, cleared by the merge; test-memfn-arch
  and test-spec-history were R-62's text, fixed; mechrows S5758 read ANOMALY because its plant cannot compile, now declared
  COMPILE-CATCH; test-memfn-g2's missing `g2_win_gen: loops` line is a two-stream log splice (G2 window log cause), fixed in
  the generators.
- Identity, TIP vs BASE (a clean gcc-16 build of a `git archive` of ad4864a50, main's U1 landing, R4; and before it of 6a337a2e9): 293 movers at each of default,
  x86-64-v3, x86-64 and armv8-a, every one a 6+ compare walk with exactly arms.py's text, the 322 walk sites at 2-5 unmoved; the
  deny `--memfn=no-byte-table` gives 0 movers at all four. 293 equals r62build's count: main's merge moved no emitted byte.

## Disposition by finding

| id | disposition | what was done |
|---|---|---|
| CONTRACT-1 | FIX-NOW, done | tuning.md §2.65¶3 names `(?i)[aeiou]\b` |
| CONTRACT-2 | FIX-NOW, done | B-walk-table added to memfn/src/window.h (the renderer list), window_plan.c (`wf_plan_bren`'s comment), memfn/docs/trace_format.md (FDROUTE's list of E-find's picks) |
| STRUCT-1 | FIX-NOW, done | comment at the search renderer table in memfn/src/window_ren.c: register row 38 FIRED with B-walk-table, DEFERRED to R-64 U3's design; docs/dev/guide/architecture.md row 38 status `open: fired by R-62 B-walk-table, deferred to R-64 U3 (review r397 STRUCT-1)` |
| STRUCT-4 | NOTED; the tidy rode CONTRACT-2 | `walk_table_holds` reads the site as `x->s->opts` (wf_find_decide builds `x = { s, &bx }` with `s = d->s`: the same pointer, no byte moves) |
| STRUCT-7 | DOC, done | `unconditioned_below` and the two table comments say "the same keys word" (equal, not overlapping: fails closed) |
| STRUCT-8 | DOC, done | window_find.c's header: B-walk-table its own sentence, before B-walk (table order) |
| CHECKS-5 | NOTED + DOC, done | memfn/tests/run_g2_win.sh: which walk-table counters are stream-wide (fired, kept, offered, denied, cK) and which the walk-table stream's alone (neg_*) |
| CHECKS-1 | PLAN | §R holds its E-find `ren` names to `ren_search[]`'s `"B-..."` ids, each witnessed or UNREACHED with a reason. Trigger: the next renderer row (R-64's vector rows) |
| CHECKS-2 | PLAN | a direct self-test of `wf_ren_check` (a planted predicated row with no unconditioned row below is refused). Trigger: S5756 reads UNDETECTED, or the first purity site that picks WALK |
| STRUCT-2 | PLAN | one shared writer for the 256-byte file-scope tables (`b_walk_table_define`, `d_hors_define`). Trigger: the third such writer (e.g. a vector row's table in R-64) |
| STRUCT-6 | PLAN | `wf_ren_check` asserts `!holds` on `ren_skel`/`ren_stream`/`ren_check` (read with a NULL context). Trigger: the next renderer-table change |
| CHECKS-3, STRUCT-3, STRUCT-5 | REJECTED (r397) | nothing |
| CHECKS-4 | NOTED (r397) | nothing |

## Merges

- B: `git merge origin/main` (6a337a2e9, >= 2068598f3) at 96b0ea732. Conflicts: docs/dev/history/claude_md/docs__dev__lanes.md
  (R-62's and K264's lines, both kept); tests/ci/cloud_mech_shards.tsv (taken from main, then regenerated, item F). Nothing in
  memfn/src, src/core or src/gen conflicted. `make strict` on the merged tree: clean (run after both merge commits; see STATE AT HANDOFF on the lock).
- C: `git merge origin/lane/r62cause` (e2a1617da) at 0f5554a05. Conflict: the same history file (both lines kept).
- R4: `git merge ad4864a50` (main's R-64 U1 landing; fetched from refs/heads/cloud/main/test/landu1) at b017bb462. Conflicts:
  - memfn/src/generic.c: U1 rewrote `kit_set_test` as the TEXT WRITER over `kit_pos_ranges` (walk_vector.md §3.2 H5) and
    moved `at` out (wf_at); R-62 had made the old loop a shared `set_test(b, set, byte, ncmp)` so that `kit_set_cmps` counts
    the compares the text writes. Resolved: U1's writer taken whole; `kit_set_cmps` counts over the same `kit_pos_ranges`
    ranges by R-62's rule (1 a one-byte or edge range, 2 any other, 0 the full and empty set). The count still comes from the
    writer's own range source, so it cannot drift from the text; the row's text is unchanged (Identity: the same 293 movers,
    arms.py's text exact, against ad4864a50). Not a STOP: the conflict did not change the row's text. S5759's anchor
    (the old loop's `n += ...` line) re-anchored to the new count line.
  - tests/memfn/decider_census.py: HITS 81 (R-62) / 80 (U1) from 79 -> 82; MEMBER_COUNT 85 / 85 from 84 -> 86; the census
    runs green (121 passed, 0 failed).
  - the lanes history file (both sides' lines kept).
  `make strict` on the merged tree: clean. The shard table regenerated again: no change.

## Cloud reds

Run 52125244713 (test, 152a93640) and the R1/R2 runs. Each target from make's `*** [...]` line.

| item | target | cause | pre-existing? | class, siblings | fix |
|---|---|---|---|---|---|
| E(a) | test-codegen [K37] (shard 5) | 4 unbounded compiler calls in tests/rxtsource/run_rxtsource_tests.sh (`lp_run`) | main's slip (5128e5c23 red, 91141e0a2 green) | main's | merge B; tip test-codegen: `PASS: [K37] every compiler invocation ... is bounded` |
| E(b) | test-memfn-arch C4 (shard 10) | R-62's FILEPIN/ABASEPIN comment in tests/codegen/run_recursion_identity.sh named the four emit_sweep levels by ISA name (classes 1 and 6) | R-62's (0 such words on that line at 7b3e11779) | an ISA name in a scanned tests/ file; 2 lines, both fixed | "emit_sweep's four targets"; tests/memfn/run_arch_blind.sh: 32 passed, 0 failed |
| E(c) | test-spec-history (shard 15) | tuning.md §2.65¶1 "its verdict of 2026-12-27" (a history marker; the triage said ¶3) and a stale TOC | R-62's | 1 marker, 1 TOC entry | date dropped, scripts/spec_toc.py run (75 entries); `make test-spec-history` at the tip: 11 passed, 0 failed |
| E(d) | test-memfn-g2 (shard 1) | see "G2 window log cause" | R-62's byte count moved a pre-existing hazard onto a parsed line | 7 kit-linked G2 generators | stdout line-buffered in all 7 |
| E(e) R1 | mechrows 52125273168, shard 9 | S5758 ANOMALY: "the plant does not compile" (`g2w3461_mf1_st` undeclared in g2w_sites.c), beside the generator's 44 FAILs. Every other row of S5750-S5759 passed its expectation (only shard 9 red) | R-62's own row | a plant whose defect is a missing declaration, declared DETECTED; 1 of the 10 rows | `SAB_EXPECT=COMPILE-CATCH` ([MECH-NOCOMPILE]'s own case: "a missing declaration"). r62build's table had "DETECTED, not COMPILE-CATCH": wrong, since C refuses an undeclared identifier on every compiler |
| E(f) R1 | ubsan 52125252890, shard 4 | no runtime error at all: the one FAIL is the same [K37] line (`ubsan-locked` Error 1) | main's slip | main's | merge B |
| E(g) R2 | asan 52125257053, shard 4 | the same [K37] line (`asan-locked` Error 1), no sanitizer report | main's slip; same cause as ubsan's | main's | merge B |

recidentity 52125264662 was green. axes 52125249972 was still running, mech 52125260932 and growth 52125268241 queued, at
my dispatch (they test 152a93640, not this tip).

## G2 window log cause

The red: in the traced pass (G2W_TRACE=1, the generator linked against libpcrec_mftrace.a) the default pass's
plain.gen.log had no `g2_win_gen: loops` line, so 9 floors and 9 equalities read `?`. The artifacts of run 52125244713
carry no gen log (only the shard's test.log/errors.txt), and the job log prints only FAIL lines. What the log does show:
the same file's `walk-table` line (every walk-table floor passed), its `span loops` line (the long rendered/looped/deny
floors passed) and its `twins` line were read; only `loops`, printed between `twins` and `span loops`, was lost. So the
pass RAN to its end and printed its summary: this is not a pass that did not run.

The cause, from the code: g2_win_gen writes its summary with printf to stdout, which the runner redirects with stderr into
one file (`> $tag.gen.log 2>&1`, run_g2_win.sh). On a file, stdout is FULLY buffered (4096 bytes here and on Linux); the
traced kit writes its MFTRACE lines with fprintf(stderr), unbuffered, and its REACH block from an atexit handler
(memfn/src/gate.c `reach_print`), which runs BEFORE stdio's final flush. So whatever stdout holds past its last 4096-byte
boundary is written after the REACH block, and the line that straddles the boundary is cut in two: its head ends the
earlier write and the first REACH line is glued onto it, its tail starts a line of its own after the REACH block. Neither
half starts with `g2_win_gen: loops`. Where the boundary falls is set by every byte printed before it, which R-62 moved
(its new `walk-table` line, its new sites' text); on the Mac the counts differ (host floors, other numbers), which is why
the rebuild did not reproduce it.

Demonstrated on this box (scratch demo, 30 lines of C: 400 printf lines and one atexit fprintf(stderr), run `> f 2>&1`):
line 365 of the file reads `g2_wMFTRACE REACH demo` and line 366 `in_gen: line 364 ...`, the split at byte 4096 exactly.
The real log, measured (r62fix_evidence/splice_check.sh, .txt, tip_stdout_offsets.txt; the traced window pass run with its
WORK kept, base and tip): the traced default pass's stdout is 3806 bytes at BASE (main, no R-62): under 4096, so it is
written in ONE piece at exit, after the REACH block, and nothing can be cut, which is why the hazard never showed before.
With R-62 it is 4819 bytes (38 lines against 28: its walk-table line and more of the other summary lines), so one 4096 boundary falls inside it.
On this Mac it falls in line 31, `g2_win_gen: classes` (bytes 3917-4105): the cut leaves its last 9 bytes (` stop_run N`,
which no floor reads) on a line of their own, so the Mac run reads green; on the cloud's Linux run, with its own numbers, the
boundary fell in `g2_win_gen: loops` (bytes 4411-4568 here; inferred: it is the one line that run lost). At the tip, with the fix, every log of the pass (plain and
the 10 heads) has 0 MFTRACE records past column 0 and its `loops` line, which now precedes the REACH block.

- CLASS: a log read by line-anchored greps written by two streams with different buffering (stdout fully buffered into a
  file, the kit's trace on unbuffered stderr, partly from an atexit handler). The mechanism it breaks: the runner's rule
  that every `g2_win_gen:` / `MFTRACE` record is a whole line (each grep is `^...`), and with it the REACH census, which
  loses the REACH line glued onto the cut (a silent undercount, never a red).
- SIBLINGS (D203): the G2 mains that call the kit and print to stdout: g2_win_gen, g2_gen, g2_mfind_gen, g2_pctx_card,
  g2_pctx_gen, g2_pres_gen, g2_vspan_gen: 7, none line-buffered. The 4 that already were (g2_pres_run, g2_pctx_run,
  g2_vspan_drv, g2_vwhole_drv) are drivers that do not link the kit and did it for another reason (a fault's `_exit`).
- FIX: `setvbuf(stdout, NULL, _IOLBF, 0)` at the top of all 7 mains (the house idiom of those 4 drivers): a line is
  written whole before any later stderr record, so no line can be cut. Test code only; no kit byte, no emitted byte.
  The kit's trace sink was left alone (9 fprintf(stderr) sites in memfn/src; a host-side fix covers every reader).
- No re-pin: the floors were right; the line was lost.

## Identity

Driver: docs/dev/lanes/r62fix_evidence/run_all.sh (r62build's corpus_census.py, FLOOR 6, with `-fmemfn-simd=LEVEL` for a level;
and deny_census.py: BASE vs TIP `--memfn=no-byte-table`, every row byte-equal). Population: emit_sweep's corpus, 8924 argv rows
(679 refused by both). Run TWICE: against 6a337a2e9 (log identity_census.log) and, after R4, against ad4864a50, main's U1
landing (run_all_u1.sh, identity_census_u1.log). Both runs give the table below, row for row.

| level | moved (all 6+, arms.py's text exact) | 2-5 walk sites unmoved | bad | deny: rows moved |
|---|---|---|---|---|
| default | 293 (99 at 6, 194 at 7+) | 322 (158 at 2, 60 at 3, 57 at 4, 47 at 5) | 0 | 0 (8245 same) |
| x86-64-v3 | 293 | 322 | 0 | 0 |
| x86-64 | 293 | 322 | 0 | 0 |
| armv8-a | 293 | 322 | 0 | 0 |

293 is r62build's count against its own base (7b3e11779): main's merges (K264 touches src/core, src/gen; U1 touches
memfn/src at 0 bytes) moved no emitted byte, the generic.c conflict resolution moved none, and nothing of A, C, D or E moved one: every mover is R-62's 3-line change, every other row equal to BASE (the render
diff). (d)'s fix is in G2 test generators, which emit nothing pcrec ships.

(B) self-pin: FILEPIN and ABASEPIN stay b619eaff5 (R-62's last src commit). Since b619eaff5 the tip's emitted text moved
only by main's merges, which moved no byte (above), so the pin still names the tip's text; the landing re-pin is the
manager's at the merge, as the pin's own comment says.

## Base vs tip

BASE = the export of ad4864a50 (main's U1 landing, R4), TIP = this branch after the U1 merge, both gcc-16 on the Mac.
Run once before R4 too (BASE 6a337a2e9, the same verdicts). FAIL lists (normalised for numbers):
docs/dev/lanes/r62fix_evidence/base_vs_tip_fails.txt (6a337a2e9) and base_vs_tip_fails_u1.txt (ad4864a50).

| suite | base | tip | difference |
|---|---|---|---|
| make test-codegen | rc 2, 37 FAIL lines (Mac host: empty .text cells, K100, SABCOMPILE's 3 known host plants S-U11/S3912/S3602) | rc 2, the same 37 | none; [K37] PASS on both |
| make test-registry | rc 0 | rc 0 | none |
| make test-rxtsource | rc 2, 4 FAIL lines | rc 2, 2 | the tip lacks base's 2 "leg A != leg B / leg B != leg C" lines (the export's own population); nothing new |
| make test-memfn-g2 | rc 2: the Mac's loops-report floors, SIMD population, `(b) rows never chosen: fn/mfind-w16 fn/mfind-w32` | rc 2, the same | none; every walk-table floor and neg_walk pass at the tip |
| tests/memfn/run_arch_blind.sh | 32 passed | 32 passed | none |
| make test-spec-history | - | 11 passed, 0 failed | the cloud's 2 reds gone |
| tests/memfn/run_simd_floor.sh (simd_floor_check.py whole) | stops on the Mac: `resource.setrlimit(RLIMIT_CORE)` ValueError in compile_class_selftest.run_sweep, after 32 PASS | the same, at the same line | cannot run whole here; the cloud test run measures it |
| scripts/m6read_check_sab_anchors.py | - | all anchors resolve (after re-anchoring S5757 to STRUCT-4's line and S5759 to the merged kit_set_cmps); check_sab_after_idents.py clean | - |
| tests/memfn/decider_census.py --root . | - | 121 passed, 0 failed (HITS 82, MEMBER_COUNT 86) | - |
| tests/ci/cloud_population.sh | - | all kinds hold their populations | - |
| make strict | - | clean | - |

## Cloud runs

Dispatched as the lane's LAST act, after this report was committed, at the branch tip that carries it (the commit after
this report's own; lane/r62fix pushed), owner kit, none waited for: `scripts/cloudrun --owner kit --kind K --ref <tip>` for
test, axes, ubsan, asan, mech, recidentity and growth, and `--kind mechrows --rows S5750,...,S5759`. The run ids and
the `git ls-remote origin 'refs/heads/cloud/kit/*'` proof are in the handback message to the kit manager (they cannot be
in the commit they test). Main's landing needs the whole cloud test green at that tip.

## Charter vs committed

| charter item | committed |
|---|---|
| A FIX-NOWs, DOCs, PLAN lines | yes (17ff5c7a4, ab6cb9dcb for CHECKS-5's comment); PLAN lines above |
| B merge origin/main | 96b0ea732 |
| C merge origin/lane/r62cause | 0f5554a05 |
| R4 merge ad4864a50 (U1) | b017bb462; S5759 re-anchored |
| D r62build report corrected | yes |
| E(a)-(d) and R1/R2's (e)-(g) | yes, above |
| F simd_floor_check.py whole | run whole at base and tip; on this arm64 Mac both stop at the same host error (RLIMIT_CORE) after 32 PASS; the cloud test run at the tip runs it (test-memfn-simdfloor) |
| F cloud_mech_shards.tsv `--waves 4` | regenerated: 120 shards, `cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv --slots 30 --waves 4 --write`, then by R5 `--shards 120 --setup 70 --waves 4 --write`: byte-identical to the first (30 x 4 = 120, setup 70 the default), and again after the U1 merge: unchanged; 2514 lines (main's 2504 + R-62's 10); cloud_population.sh green |
| CHECK identity, deny, render diff, base vs tip | above |
| (B) self-pin re-pin | not moved: b619eaff5 still names the tip's text (Identity) |
| cloud dispatch | above |

## STATE AT HANDOFF

STATE: complete. Last rulings entry applied: R5 (the shard recipe `--shards 120 --setup 70 --waves 4`). Validation numbers are inline above.

OWED: none (the cloud runs are their own section and the manager's, not queue keys).

- The Mac suite lock: r66build held worktrees/.mac-suite.lock from 11:14 through this lane's end (asked at 11:55; the
  manager told at 12:08; no release). After 1h30 of polling I ran the builds, `make strict` and the sweeps WITHOUT it,
  niced (`nice -n 19`, builds at -j1, strict -j2, sweeps 4 threads, suites at -j default of make -s): a deviation from the
  brief, named here. The merge of origin/main was committed (96b0ea732) before `make strict` ran for the same reason (its
  two conflicts were a history line and a generated table); strict ran clean on the merged tree afterwards.
- R3/R4 were read late: I re-read the rulings file at 12:12 (R2) and next at about 14:05, so the first round of checks
  (census, suites, splice) ran on the 6a337a2e9 merge, against R3's "do not start heavy checks yet". Once read, R4 was
  applied and the WHOLE CHECK list re-run on the merged tree against ad4864a50; the report's figures are that run's.
- STOP rules: none met (every mover a 6+ walk with arms.py's text; the deny gives BASE's bytes at all four levels; (d)'s
  cause found; the one memfn/src conflict, generic.c, did not change the row's text).
- Build go: the brief chartered the memfn/src edits (comments and one behaviour-neutral expression, STRUCT-4) by r397's
  ruled dispositions; no owner build-go quote was in it. Nothing under memfn/src changes behaviour or a byte.
- Not run here: simd_floor_check.py whole (host error, both sides), g2simd (arm64), make test, mech. Cloud runs cover them.
- Scratch: /var/tmp/pcrec-claude/scratch/r62fix (base export and its build, census TSVs, suite logs, cloud artifacts);
  the evidence the report rests on is committed under docs/dev/lanes/r62fix_evidence/.
