# Lane k278d: the allocation-failure test meets a declared fallback (2026-12-30, opus)

**Done, test side only; no edit under src/.** Main's reading holds, and the red was luck of the sampling on both trees.

## 1. The premise, on main's code
Every one of the 20 `says_add` calls of W10's twice-run compile was failed alone, on main (16,124 allocations) and on the
branch (16,469). Same result on all 40: whole answer (the old code 1), the line printed at once. W10 tries one call in 81
on main, one in 83 on the branch; 2491 falls on the branch's step only. On the branch W14 (sampled, one in 66) had the same hidden red.

## 2. The 345 allocations more: work done for nothing in this compile (REPORTED, not mended)
`fit_row_waits` (`src/core/compile.c`, K278) walks the whole of `fit_rungs[]` a second time at each arrival. Two arrivals
here (113 and 232 allocations); the row `drop-landmark-walk` asks the emitter's choice again, and that asks the kit's window
question (336 in `wd_alloc`, 9 arena blocks). Neither arrival has `dfa_disabled`, and only `drop-prefilter` after a DFA
overflow reads `dial_spent`, so the second walk could not differ. Cost: 5.0 M of 5,073 M instructions (0.1 %, one run each).
Shape of a mend, for main to rule: return false where `dial_spent` is already set, and let a row state that it can wait
(a cell), so that only such rows are asked twice. A test of `dfa_disabled` in `fit_row_waits` would copy the row's own.

## 3. The test
- `tests/core/alloc_fallbacks.tsv`: one row, `says_add`, by function (`alloc_inject.h` now names the function of every call).
- Every call of a listed function is a trial, in a sampled sweep too (W10, W13, W14). It passes only if the answer is whole,
  a whole line was printed between the failed call and the next allocation or free, and the rest of stderr is what the
  unfailed run says (less that line where it is there). Lost line: code 12; refused: code 11. Both sweeps, W1-W14 and W10.
- Each row must be met, from one place in its function. Count printed: 20 in W10, 2 in W14, `says_add .. answered 22 trials`.
- Sites judged by reading, every raw call: src 27, memfn/src 13, cli 32 (analyze's 4 are K250's `xmalloc` family).
  Only `says_add` answers whole another way. All others refuse or end the run. Nearest to it: `pcrec_sb_echo`'s "a value not
  shown: out of memory", a refusal whose text is shorter, which `cli_alloc_check.py` already requires.
- Not covered: no row of `cli_alloc_check.py` compiles a pattern that says such a line; one that did would need the table there.

## 4. Its control
S5968 (the line dropped): DETECTED (resource 1 fail, 197 pass). Four plants on borrowed copies, W14 and the W10 row alone, all red: dropped (20 of 20
and 2 of 2 calls), another text printed (3 and 2: only a line that ships can be compared), earlier kept lines lost (2 and 1),
`abort()` (signal 6). Shard-table row added by hand (shard 102, an estimate).

## Checks
`make strict` 0; `test-resource` 198 passed, 0 failed (F6(b) and K99 green); `make alloc` (single and sustained) 75 and 2
passed, 0 failed; `test-doc-lint`, `test-spec-history`, `test-plan-lint`, `test-claudemd-size` 0; `cloud_population.sh`,
`check_sab_reach_arms.py --selftest`, `m6read_check_sab_anchors.py` green; `docs/summary/testing.md` re-verified.

## STATE AT HANDOFF
OWED: the cloud runs' verdicts (test; mechrows S5967 S5968; name k278d, owner main) and main's ruling on item 2. Rulings: empty.
