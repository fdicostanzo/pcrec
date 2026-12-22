# lmspine: K148 and K150, the landmark walk's two growth defects

Lane lmspine (opus), 2026-12-21, branch lane/lmspine from 915868797. Bug lane, go quoted in the brief (owner, 2026-12-21).

## Summary

- K148 (stack crash) and K150 (quadratic memory) are fixed in `src/gen/lmwalk.c`, with no new cap and no change in who is refused.
- `x` + `\b` x 30,000 + `y`, `(?=a)` x 14,000 + `a`: SIGSEGV before, 38 to 39 KB of stack now; the five K148 families compile up to the NFA-state limit (about 131,067 elements) on the 432 KB thread.
- `(?:a|b)` x 5,000: 3.46 GB before, 129 MB now.
- No emitted byte moved: 0 movers over the corpus at byte and at utf8, and 0 differences on 8,000 random landmark-shaped compiles.
- K162 (quadratic character spines) had the same cause and now measures linear. It is left OPEN with an addendum: the go did not name it. Manager's to close.

## Cause

- K148: `lm_flatten` and `lm_maxw` recursed on the left child of the concatenation spine, one C frame per element, against the iterative-spine rule (coding.md §2.4). `lm_maxw` did the same on the ALTERNATION spine, which the entry did not name: 81 KB of stack at 2,000 unfactorable alternatives, 145 KB at 4,000. It could not be made to crash on the budget thread: at 8,000 the walk was not reached.
- K150: for every candidate landmark, `lm_walk_pre` copied the whole prefix into a new spine. A SECOND quadratic term sat behind it: `lm_prefix_nfa` lowered the whole prefix to an NFA again for each candidate. Removing only the copy leaves the second one (plant S4757 is refused at a 256 MB cap where the fix passes at 128 MB).
- `lc_g1` also visited the whole tree twice per candidate (time only).

## Fix

- `lm_flatten`, `lm_maxw`: `PCREC_SPINE_EACH` on both spines. Recursion is only into an item hanging off the spine, so depth is the group nesting.
- `lm_prefix_facts` replaces `lm_prefix_nfa`: erasures, consumed bytes and maximum width are folded over the elements as the candidate position rises; each element is lowered once, alone. Exact because a concatenation's NFA is its elements' fragments joined (`nfa_cat`), so the erasures and byte sets are unions and the width a sum.
- The prefix spine is built once, for the chosen candidate, by the shared `pcrec_spine_build`; `lm_cat` is deleted.
- The `\G`/`\K` question is asked once per decision (`lm_start_mover`).

Peak resident memory and compile CPU, shipped caps, budget thread (`lmspine_evidence/meas.py`):

| shape | n | base MB / s | fixed MB / s |
|---|---|---|---|
| `(?:a\|b)` | 1,000 / 2,000 / 4,000 | 168 / 644 / 2,540; 0.15 / 0.48 / 1.63 | 16 / 32 / 90; 0.10 / 0.16 / 0.32 |
| `(?:a\|b)(?:c\|d)` | 1,000 / 2,000 / 4,000 | 636 / 2,508 / not run | 24 / 57 / 169; 0.15 / 0.33 / 0.69 |
| `[ab]\b` + `@` | 1,000 / 2,000 / 4,000 | 314 / 1,236 / over 4 GB | 8 / 12 / 19; 0.08 / 0.15 / 0.30 |
| `x` `\b` `y` | 15,000 / 30,000 / 60,000 | crash at 30,000 | 32 / 59 / 114; 0.11 / 0.20 / 0.42 |
| `(?=a)` + `a` | 15,000 / 30,000 / 60,000 | crash at 14,000 | 30 / 56 / 108; 0.11 / 0.23 / 0.42 |

BOUND: the walk's own memory and time are linear in the pattern's size, its stack constant in length. What is left above linear in `(?:a|b)` (x2.8 from 2,000 to 4,000) is the DFA's state sets (massif: `intern` and the memo's copy of it, 78% at 4,000), which the existing DFA work budget bounds: from 8,000 on the memory flattens (`a` x 8,000 / 16,000: 137 / 144 MB).

## Sibling sites

Grep: `lmspine_evidence/arms.py` lists every function under `src/` that calls itself on `->l` and names A_CAT, A_ALT or a default arm: 32 functions. I read the concatenation arm of every one it did not mark as iterating, and checked four it did mark (`vm_det_seq`, `rd_reverse`, `rd_walk`, `vm_rev_emit`); the other marked ones rest on the pattern match and the probe below.

- Recursing along the spine with a length the user controls: `lm_flatten` and `lm_maxw` only (both fixed, two spines).
- Recursing along the spine but bounded: `vm_det_seq` (declines first past its cap), `vm_cap_offsets` (called only on a body `vm_det_seq` accepted, `VM_MAX_STRIDE` bytes), `eol_tail_plain` (walks `\Z`'s own definition text). No change.
- Copying a prefix per candidate: `lm_cat` only. The other 12 spine-building sites (grep of `pcrec_spine_build` and `pcrec_ast_node(.., A_CAT)`; `q_cat` in derive.c builds its own) build each result once; `altnf.c`'s factoring rounds were not measured separately.

Probe of the whole compiler on the fixed build (`lmspine_evidence/sib.py`): 22 repeated units x 13 surrounding constructs x 2 engines = 572 shapes at n = 1,000 / 2,000 / 4,000. No crash; no shape's stack grew by more than 8 KB from 2,000 to 4,000; 556 compiled at all three sizes. 24 shapes grew by more than x3 in CPU or memory on the last doubling. I profiled two of them (callgrind) and both spend it in the DFA subset construction (`make_state_plain`, `cont_push`), not in a walk over the spine:

| family (24 shapes) | growth 1,000 / 2,000 / 4,000, worst or typical | note |
|---|---|---|
| `a?` x n | 24 / 76 / 277 MB; 0.06 / 0.24 / 0.81 s | each state holds up to n positions; bounded by the auto DFA work budget |
| `a?+` x n, `a{1,2}` x n in groups | 0.28 / 0.92 / 3.00 s worst | not profiled |
| n alternatives opening with distinct overlapping classes, `(?:..){2}z` | 0.82 / 3.1 / 15.1 s; 31 / 76 / 283 MB | worst CPU; the `(?:..)*z` form profiled |

These are not filed as K entries; the manager may want one for the last row (owner ruling growth-time-bound).

## Tests

- `tests/thread/run_compile_stack.sh` (`make test-stackdepth`): WIDTH rows for 20,000 `\b` between two classes, the same inside an optional group, and 4,000 unfactorable alternatives on a 96 KB thread; a new MEMORY arm (4,000 class elements under a 192 MB data cap) with a control (a 32 MB cap must refuse, out of memory).
- `tests/growth/cells.tsv`: the five K148 cells lost their `red`; new pair `spine/z_mid` (the run between two classes, 131,066 / 131,067); `lm_cat`, `lm_cls`, `lm_alt2` became limit/stability pairs at the emitted-code limit (7,743 / 7,744, 7,743 / 7,744, 5,474 / 5,475, bisected), and the K150 red cell is gone. Shard tables regenerated (growth, mech).
- Sabotages, each run here as a planted library through the whole script:

| row | plant | red |
|---|---|---|
| S4753 | `lm_flatten` recurses | 2 WIDTH rows, killed by signal |
| S4754 | `lm_maxw` recurses on concatenation | 1 WIDTH row, killed |
| S4755 | `lm_maxw` recurses on alternation | 1 WIDTH row, killed |
| S4756 | prefix copied per candidate | MEMORY row, out of memory |
| S4757 | prefix facts refolded per candidate | MEMORY row, out of memory |

- No `.rxt` rows: neither bug gave a wrong answer. The huge witnesses are generated cells, as ruled.
- `docs/spec/limits.md` §3.10¶1 and ¶2: the K148 exception is removed. K148, K150 marked FIXED; both plan rows moved to `plan_completed.md`.

## Checks

- Premise: both witnesses reproduced on the base build under watchdog (exit 139, exit 139, 3.46 GB).
- `scripts/emit_sweep.py --ref 915868797`: byte rc=0, utf8 (`--extra=-e utf8`) rc=0; 8,100 patterns and 489 composition files each, 0 movers and 0 asymmetric in every stream. The utf8 run waived the arm's differ floor (`--no-differ-floor`, no pin exists for it as called); identity was still required. The self-check was skipped (`--no-self-check`). The final binary is byte-identical to the one swept.
- Random differential (`lmspine_evidence/fuzz.py`): 4,000 patterns x 2 encodings, base and fixed CLI, stdout, stderr and exit compared: 0 differ; 4,484 compile, 409 of them select the landmark walk.
- `make strict`, `make test-codegen`, `make test-stackdepth`, `test-registry`, `test-resource`, `test-doc-lint`, `test-plan-lint`, `test-spec-history`, `test-claudemd-size`: rc=0. `cloud-check` 17 passed; sabotage anchors rc=0.
- Growth sweep: `spine` with the memory ladder 224 passed, 0 failed; `memory` 111 passed, 0 failed, 2 known red (K151). Per-doubling report on every spine axis: 2 REPORT lines, both `spine/named` (x3.03, x3.45), which this change does not touch. The matrix and depth tables and the sanitizer library stage of `make test-growth` were not run.
- `summary_lint.py --drift`: 2 drifted summaries (`checkers_lookaround.md`, `pred_mapping.md`), neither from anchors this lane moved.

## Cloud runs

Both dispatched at 1f05b7947, verdicts OWED (they reach the manager as CLOUD-DONE): `test` (make test) and `mechrows` (S4753-S4757 and the twelve existing rows on `lmwalk` or its gate: S1820-S1829, S1855, S4000). `git ls-remote origin 'refs/heads/cloud/main/*/lmspine*'`:

```
1f05b7947bdfd28a24f2da11f2f961f20a0136eb	refs/heads/cloud/main/mechrows/lmspine.rows.S4753_S4754_S4755_S4756_S4757_S1820_S1821_S1822_S1823_S1824_S1825_S1826_S1827_S1828_S1829_S1855_S4000
1f05b7947bdfd28a24f2da11f2f961f20a0136eb	refs/heads/cloud/main/test/lmspine
```

The `axes` kind (this is a src/gen change) follows a green `test` run, by RUNS.md; not dispatched.

## STATE AT HANDOFF

OWED: none

- That line covers this lane's own work and the box queue; the two cloud verdicts under "Cloud runs" are still PENDING and nobody has read them.
- Rulings file: empty at every read (last read before this report); no entry applied.
- Architecture note: none (bug fix). No abi number used, no new limit.
- For the manager: close K162 or not; whether the unfactorable-alternation CPU growth deserves a K entry; the code review.
- Unused sabotage ids: S4758-S4764.
