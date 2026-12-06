# u2ftri report: triage of the U2f D27 findings F1 and F2 (no fix)

## Summary
Both findings reproduce on main 37d630cd5 (built in the lane worktree). F1 is a PRE-EXISTING hole in the size-cap ladder (an over-cap DFA artifact has no decline-to-VM row), reached by a default compile with no lookaround and no lever. F2 is a false premise in the never-match proof (the machine table is not reachability-closed), with a default-reachable sibling. Filed as K177 (F1) and K178 (F2) in docs/dev/known_issues.md; no plan rows, no src edits.

## F1
Premise test: `build/pcrec-harness -p rx --features all --harness=product --engine=auto --pattern '(?<=[^a]{24})a|...|d'` exits 1, "pattern too large: 1452061 bytes of emitted C source (limit 1000000". N=31: 3,209,831 B refused; N=20 (807 KB) and N=21 (930 KB) ship with the drop-anchored and drop-premul rungs fired.
Cause: `fit_rungs[]` (src/core/compile.c:1339-) has no row that sets `dfa_disabled` on the SIZE label; the only such rows (sel1-collapse, sel1-drop, compile.c:1352 and 1366) are on OVERFLOW. The refusal is raised at compile.c:3637-3676 with `size_cap_refused` set, `fit_walk` finds no row, and `refuse` stands. limits.md 3.3.4 paragraph 2 and 8.4 describe exactly this ladder; checkers.md 3.7's "overflow declines under auto" is true of the state caps only.
Class: an auto-route decline that exists for one cap family (state/element) and not its sibling (emitted bytes). Rule broken: D158 (optimizations never reduce a pattern's ability to complete) and src/ir/CLAUDE.md "Overflow is a RESULT".

## F2
`(?<=ab)(?<!b)c` under the lever: `never_matches ... no`, scan "unanchored"; the three comparison patterns read `empty-machine`/"empty".
Cause (src/ir/dfa.c:3654-3680): the start-index column `seedcol` is the full cross product of priming row and previous-byte atom. The cell (row "after ab", atom "last byte not b") is infeasible but gets a seed whose `c` step accepts (emitted `rx_forward_primed_seed_state[8],[9],[11]` = state 4; only `[10]`, the feasible cell, is state 0). `pcrec_dfa_accepts_nowhere` (dfa.c:3864) scans every state, so it sees that accept. Reading (a): an unreachable accept kept, not a tentative-accept reading and not a wrong-machine consumer.
Default sibling, no lever: `a$b`, `^a$b`, `$a`, `\Aa\zb`, `a\Zb`, `(?m)a$b` read `no` (6 of 8 never-matching default dfa patterns probed); in `a$b` the accept is a `b` step from the EOL-view variant state, which is entered only on `\n`. Python `re` agrees none of these match anything.
Class: a proof that reads a table that is not reachability-closed; breaks checkers.md 3.8's "reachable by construction ... exact (READING)".

## Siblings
- F1: `git grep -c "\.on = FIT_L_SIZE" -- src/core/compile.c` = 10 SIZE rows, 3 DFA-scoped, 0 decline the engine; `git grep -n "FIT_DD_SET" -- src/core/compile.c` = 2 rows, both OVERFLOW. Default witnesses (plain build/pcrec, no lever): `[ab]*a[ab]{13}c?d?e?f?` refused at 1,071,145 B (compiles under `--engine=vm`, 24,128 B), `c?d?e?f?g?h?` refused at 1,325,499 B; `c?d?` ships at 812 KB. So it is not a lever bug.
- F2: callers of `pcrec_dfa_accepts_nowhere`: 5 (kset.c:638, emit_dfa.c:4812, 5131, 5133, dfa.c:3919). Readers of `seedcol`: 6 files (`git grep -l "seedcol\|pcrec_dfa_seed_of" -- src`). The infeasible cells also cost states and cap charge (dfa.c:3672), adjacent to F1.

## Fix shapes
- K177: one SIZE-label row `decline-dfa-size` after drop-premul, eligible by `fit_sel1_eligible`, `!dfa_disabled`, the failed engine was the DFA (`dfa_was_engine`, compile.c:2745), sets `dfa_disabled` as sel1-drop does. Checked: the emitted size is known at the refusal (compile.c:3637-3650, one setjmp, K53-SELRETRY shape); the decline path is exercised today by the N>=32 lever case; adds one retry to COMPILE_MAX_ATTEMPTS (compile.c:716) and fit_tables_selfcheck; needs limits.md 3.3.4/8.4 and checkers.md 3.7 hunks, a stamp decision and the REACH_ONLY sabotage run.
- K178: make the accepts-nowhere test reachability-aware (worklist from live starts, seedcol cells, variants on their guard byte), reusing the walker at dfa.c:3314 if it fits; no emitted byte moves. Construction-side pruning of infeasible cells is the second step (abi event, tied to K177's state accounting).

## STATE AT HANDOFF
Triage complete, nothing owed. Last ruling applied: none in u2ftri_rulings.md (empty; the brief's manager rulings of 2026-12-06 applied: F3 no, no new rung/cap/limit row). Scratch: /var/tmp/pcrec-pcrec/scratch/u2ftri/. Worktree build only (`nice -n 19 make -j8`); no make test run. Open point for the manager: checkers.md 3.7 says "no new rung" while K177's fix shape adds one SIZE-label row, so the H-LADDER trigger needs a ruling before any build.
