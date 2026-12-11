# k185fix report (r218 FIX-NOW items)

STATE: done (validation owed: the queued make test)

## Fixes
- Rebase onto main: `git rebase main` clean; u3bb's S4002 re-anchor dropped as already applied (407010aea). Four k185 commits replayed.
- EMIT-1 (r218): docs/spec/tuning.md §2.18¶3 now quotes `if (<m>_is_stop(state)) goto ...` and says why there is no dead conjunct. EMIT-2: the three live comments (emit_scan_loop header in src/gen/emit_dfa.c, two in src/opt/scanedge.c) no longer name the old test. EMIT-3: the comment states "cannot be dead at run time; on the seeder arm the text may hold the sentinel". Comment-only, no emitted byte moves. Commit "k185fix: EMIT-1 ...".
- CHECK-2/3/4 in tests/codegen/run_opt_werror.sh (floor 3 witnesses; loud SKIP for non-gcc CC; any refused arm FAILS). Drills (scratch copy): manifest cut to 2 rows -> rc 1 "floor is 3"; CC=clang -> SKIP lines, rc 0; a harness wrapper refusing `cat` on byte/utf8 arms -> "2 arm(s) refused", rc 1; unplanted tree -> "4 passed, 0 failed", rc 0.
- CHECK-1: FILEPIN (tests/codegen/run_recursion_identity.sh) and the K185 entry's cite in docs/dev/known_issues.md re-pinned to 91493dfd6, the last src-touching commit on the rebased branch (later commits touch only tests/docs; `git diff 91493dfd6 HEAD -- src lib cli memfn shared` is empty), so the pin is reachable and names the fixed source.

## GENFORM-1
Investigation, not a guard by assumption. Tripwire in a `git archive` copy (scratch, never the worktree): at `pf_emit_ofs_reseed`'s seed-table read, report `dfa_seed_has_dead`. Over every distinct corpus pattern (6169) x 4 arms (24676 emits, 22508 rc 0), run under scripts/watchdog: the site was reached 435 times, `dfa_seed_has_dead` held 0 times. Unreachable on the corpus, so the fail-loud `pcrec_ctx_fail` was added at that site. Before/after emit compare over the same 24676 emits (same -o path, sha1 of the artifact + rc): 24676 identical, so no emitted byte moves (no abi event). Class: a seed-table write with no dead test (same as K185/K176); sibling grep from r218 (4 emitted is_dead tests all leave) stands. The general form (one helper for every statev write from a table) stays the PLAN row r218 proposed.

## Checks run
`make strict` in the worktree after each unit (clean); `scripts/m6read_check_sab_anchors.py` after the src commits (52 staged checks passed, 0 failed); `bash tests/codegen/run_opt_werror.sh` on the tree (4 passed, 0 failed).

## Owed runs
Queued: 200-main-k185fix-test (full make test via perfrun, 89 sections, log under worktrees/.boxqueue/, completion line `sections ran: 89/89`). Includes test-codegen (identity gate (B) re-pin, run_opt_werror) and the S-anchor sabotage rows.
