# k261: legal end-pinned patterns refused with an internal error (K261, 2026-12-25, opus)

## Summary

- Both patterns of K261 compile, and so do all the generated ones main refuses (169 of 50,000 in byte, 112 of 50,000 in utf8). No `.c` text of main's moved.
- **Cause.** A match can end at `n` or before a final newline; a tie is both ends from one start. The tie fact was read off every state of the tagged reverse machine, and some are closed for "a word byte stands at the subject's end", which no text has. For `\w$|x\s\b$|\s$` the only tie state (9) is reached from that start (`s1u[1]`: 2 to 7 to 9), never from `s0`. `\n\s\b$|\s(?<!b)$` is the same.
- **The forward probe was right**: the tie fact over-counted, so today's code gave no wrong answer here.
- **A second cause, found by the sweep**: `(\B(?<=ab)\s+?$)` ended in "carries a scan edge and is named by seed family". Fixed too, and written into K261.
- **One gate is red and needs main's ruling**: `test-startset`, next section.

## The open question

The start-set rules allow the DFA start-byte skip (`first-class-bounded`) in an `unanchored` or `landmark-walk` scan only. Patterns of the second cause now carry it in the forward re-scan of a `rev-end` artifact, a pair I did not find on main: in a 100-pattern probe the 8 main refuses are the 8 that have it. `[dfa-route]` and `[dfa-movers]` fail on five new blocks of `b3_rows.rxt`.

- **It looks sound.** The re-scan begins at a start the reverse walk has proved, so its first byte is in the start set and the skip does not move. 28 such cases (byte and utf8) agree with libpcre2 on 1,712,264 cells.
- **Choice A**: allow `rev-end` in `dfahat_checks.py` and `census_s1.py`, regenerate the S3 manifest. No source change.
- **Choice B (my leaning)**: decline this skip in the tie re-scan, where it does nothing useful; the rule stays as written. A small source change that should move only patterns main refuses. Not built or measured.

## Decisions

- **The fact is made exact; the check is not relaxed.** The tie fact is a third question to the run walk of K174 and K178 (`PcrecDfaFacts.ties`, src/ir/dfa.c). A disagreement with the forward probe is still a hard error; S884 plants a true one.
- Such a pattern takes the `two-seed` form ("cannot tie"), so a missed tie would now be a wrong end: S5460 plants one.
- Second cause: the scan-edge pass knows the forward machine by its place in the Job, and the marked machines were asked before they were put there. It now runs after the swap (S5459).
- No spec change and no `abi` step. I did not widen the start-set check to pass my own change.
- **Siblings.** All 376 internal-error raises were read by message. Five comparisons have a side that may count what no text does; no sweep reached one by an over-count (a search, not a proof):

| site | the side that may over-count |
|---|---|
| src/gen/emit_dfa.c, "live interior start state" | interior starts, against the pattern's start anchor |
| src/ir/nfa.c `cstart_check_omission`, src/facts/kset.c | a walk that passes assertions as if they held (K237) |
| src/gen/emit_dfa.c `seed_write_live` | every cell of the start-index column (K178) |
| src/gen/emit_dfa.c, the DFA hat's reseed | every start state |
| src/gen/emit_dfa.c `seed_cell_not_edge_head` | the same column; reached by the second cause, now fixed |

## Checks run

| check (base: main at efaff552c) | result |
|---|---|
| `tests/endmark/tie_sweep.py`, 50,000 byte + 50,000 utf8 | 0 internal errors, 0 refused, 0 movers |
| its anchored family, 12,000 + 12,000 | 0 internal errors |
| answers against libpcre2, every start | byte 65,640 + 653,538 + 68,110 cells, utf8 264,072: 0 differ |
| `emit_sweep.py`, byte and utf8 | 0 `.c` movers; 14 asymmetric rows, all new patterns main refuses |
| `run_b3_checks.sh`; `b3_rows.rxt` under asan and ubsan | 54 pass, 0 fail; 576 cases clean under each |
| rows S5458, S5459, S5460, S884, S4250 | all DETECTED |
| queued: strict, registry, rxtsource, endmark, revend-twin, core, cloud-population, three doc sections | no error line |
| queued: test-startset | **RED**, 2 checks (the open question) |
| queued: test-codegen | **RED**, 2 timing controls in `run_landmark_walk.sh` (7.5x and 6.0x growth, 8x wanted). Other jobs shared the box, mine among them: probably load, not shown |

## State at handoff

- Branch `lane/k261`, not merged. `make test` not run (a code round comes first). Rulings file: no entries.
- OWED, queued: `k261-codegen` (batch b202612251437502813629) and `k261-recid2`, the identity gate (batch b202612251437502813912).
- OWED after the ruling: test-startset; for choice B also movers, sweeps and pins again.
- Also for main: does the second cause get its own K number?
