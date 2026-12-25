# k261: legal end-pinned patterns refused with an internal error (K261, 2026-12-25, opus)

## Summary

- Both patterns of K261 compile, and so do all the generated ones main refuses (169 of 50,000 in byte, 112 of 50,000 in utf8). No `.c` text of main's moved.
- **Cause.** A match can end at `n` or before a final newline; a tie is both ends from one start. The tie fact was read off every state of the tagged reverse machine, and some are closed for "a word byte stands at the subject's end", which no text has. For `\w$|x\s\b$|\s$` the only tie state (9) is reached from that start (`s1u[1]`: 2 to 7 to 9), never from `s0`. `\n\s\b$|\s(?<!b)$` is the same.
- **The forward probe was right**: the tie fact over-counted, so today's code gave no wrong answer here.
- **A second cause, found by the sweep**: `(\B(?<=ab)\s+?$)` ended in "carries a scan edge and is named by seed family". Fixed too, and written into K261.
- **One gate is red and needs main's ruling**: `test-startset`, next section.

## The open question (R-1's choice B is NOT built: its stop condition is met)

The start-set rules allow the DFA start-byte skip in an `unanchored` or `landmark-walk` scan only, and `test-startset` fails on five new blocks of `b3_rows.rxt` that carry it in the re-scan of a `rev-end` artifact.

**Correction: main has this pair already.** My first probes were too narrow and I reported it as new. Over 504 patterns (7 prefixes, 12 bodies, 6 ends), main at default settings emits it for 11 byte patterns and 0 utf8, and with `--harness=no-rev-end-onewalk` for 335 byte and 275 utf8. No corpus pattern has it, so the check never met it. Choice B would move the 11 (all `first-class-bounded`, in a capture group):

- `(?<=\W)\s+?`, `(?<=\W)\s\s??`, `(?<=\W)\s{1,3}?`, each before `\n{0,8}$` and `(?:\n|$)$` (6)
- `(?<=\W)\n?\s+?` before `$`, `\Z`, `(?:$|\z)`, `\n{0,8}$`, `(?:\n|$)$` (5)

- Main's 11 are right: 0 of 1,259,176 cells differ from libpcre2, and the lane emits the same bytes. The lane's 28 cases: 0 of 1,712,264.
- **Choice A (my leaning now)**: the check's rule describes less than main does. Admit a scan that begins at a proved start in `dfahat_checks.py` and `census_s1.py`, regenerate the S3 manifest. No source change, no mover.
- **Choice B**: still possible as a separate change with its own movers. It only removes a skip that cannot move. S5468 is unused.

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
| queued: test-codegen | **RED**, 2 timing controls in `run_landmark_walk.sh` (7.5x and 6.0x growth, 8x wanted). Other jobs shared the box, mine among them: known, not this lane's (R-3) |

## State at handoff

- Branch `lane/k261`, not merged. `make test` not run (a code round comes first). Rulings: last read R-3; R-1 stopped at its own condition, R-2 applied, R-3 noted.
- OWED, queued: `k261-recid3`, the identity gate. The codegen re-run is dropped (R-3: the two timing controls are known).
- OWED after the ruling: test-startset; for choice B also movers, sweeps and pins again.
