# k261: legal end-pinned patterns refused with an internal error (K261, 2026-12-25, opus)

## Summary

- Both patterns of K261 compile, and so do all the generated ones main refuses (169 of 50,000 in byte, 112 of 50,000 in utf8). No `.c` text of main's moved.
- **Cause.** A match can end at `n` or before a final newline; a tie is both ends from one start. The tie fact was read off every state of the tagged reverse machine, and some are closed for "a word byte stands at the subject's end", which no text has. For `\w$|x\s\b$|\s$` the only tie state (9) is reached from that start (`s1u[1]`: 2 to 7 to 9), never from `s0`. `\n\s\b$|\s(?<!b)$` is the same.
- **The forward probe was right**: the tie fact over-counted, so today's code gave no wrong answer here.
- **A second cause, found by the sweep**: `(\B(?<=ab)\s+?$)` ended in "carries a scan edge and is named by seed family". Fixed too, and written into K261. Critic r371 met it on main in another shape (R-5): `(?s)\b_{0,2}(?>__).*\Z` and two relatives. Main refuses all three in byte and utf8; all three compile here, are in `b3_rows.rxt`, and differ from libpcre2 in 0 of 611,660 cells (the first two also with `a` for `_`, which the subjects lack).
- The start-set check's rule was narrower than main's own code; it is widened under R-4, next section.

## The start-set rule (R-4, choice A)

The start-set rules allowed the DFA start-byte skip in an `unanchored` or `landmark-walk` scan only. The patterns of the second cause carry it in the re-scan of a `rev-end` artifact, so `test-startset` went red. Main does the same today: 11 of 504 probed byte patterns at default settings, all `((?<=\W)...)` groups such as `((?<=\W)\n?\s+?$)` and `((?<=\W)\s\s??(?:\n|$)$)`. No corpus pattern showed it.

- (a) `dfahat_checks.py` and `census_s1.py` admit a scan that begins at a start already proved, read off the emitted text (`startset_lib.proved_start_scan`): the skip is in one scan, entered at a start tested for "no match" just before. The name `rev-end` is not read. `[dfa-proved]` holds that three broken forms of the text are refused.
- (b) Two of the 11 are in `b3_rows.rxt`, with libpcre2's answers.
- (c) S5468 takes the re-scan off the proved start. The answers stay the same, so only this rule can see it. DETECTED, 3 checks fail.
- (d) The S3 manifest has seven new rows, none gone, all `tests/endmark/b3_rows.rxt`: 578, 598, 631, 664, 691 (the second cause's), 711, 742 (main's two).
- Sound: main's 11 patterns differ from libpcre2 in 0 of 1,259,176 cells, the lane's 28 cases in 0 of 1,712,264.
- Declining the skip there (R-1's choice B) is not built: it gains nothing measured and moves working patterns.

## Decisions

- **The fact is made exact; the check is not relaxed.** The tie fact is a third question to the run walk of K174 and K178 (`PcrecDfaFacts.ties`, src/ir/dfa.c). A disagreement with the forward probe is still a hard error; S884 plants a true one.
- Such a pattern takes the `two-seed` form ("cannot tie"), so a missed tie would now be a wrong end: S5460 plants one.
- Second cause: the scan-edge pass knows the forward machine by its place in the Job, and the marked machines were asked before they were put there. It now runs after the swap (S5459).
- No spec change and no `abi` step.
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
| `run_b3_checks.sh`; `b3_rows.rxt` under asan and ubsan | 55 pass, 0 fail; 682 cases clean under each |
| rows S5458, S5459, S5460, S884, S4250 | all DETECTED |
| queued: strict, registry, rxtsource, endmark, revend-twin, core, cloud-population, three doc sections | no error line |
| after R-4: `run_dfahat_checks.sh`, structural part; `run_b3_checks.sh` again | 33 pass, 0 fail; 55 pass, 0 fail |
| queued: test-codegen | **RED**, 2 timing controls in `run_landmark_walk.sh` (7.5x and 6.0x growth, 8x wanted). Other jobs shared the box, mine among them: known, not this lane's (R-3) |

## State at handoff

- Branch `lane/k261`, not merged. `make test` not run (a code round comes first). Rulings: last applied R-5.
- No source change since the sweeps and the first section run; R-4 and R-5 touched tests, the census script and documents.
- OWED, queued, in this order: `k261-recid3` (the identity gate), `k261-pins2`, `k261-sections2` (all of test-startset with its answers part, registry, rxtsource, endmark, core, cloud-population, three doc sections).
- `k261-pins2` WRITES the tree: the five corpus blocks added under R-4 and R-5 move the rxtsource, D3 and `s2_vm_forced` pins. Its diff must be committed; until then test-rxtsource is expected red on the branch as committed.
- `d3_floor.tsv` still carries the `[RE-READ]` marks it had before this lane.
