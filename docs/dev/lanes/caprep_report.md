# caprep: design of the two repairs of the DFA captures

2026-12-27, lane caprep (opus), branch `lane/caprep`, base df292afb3. Design only; no product source is changed.

## Summary

The design is `docs/design/dfa_engine/capture_repairs.md`. Its two repairs are independent.

- **R1, the joined store: a C form exists.** Each span's END is stored through the unsigned type that corresponds to `ptrdiff_t`. It is
  legal C; that it stops the join is a property of gcc's vectorizer, so a machine-code check goes with it. Over the 542 splits, search
  functions with a join: 254 before, 0 after, at gcc -O2 and -O3. `<p>__step` must read the end the same way (51 default artifacts otherwise
  reload the slot). A local for the end gave no gain in hint runs.
- **R2, the start after a lookbehind.** The skip's row states the byte sets its text has TESTED behind the landing; the start's writer folds the
  run-time read over them and writes a number where all outcomes agree. Default 117 patterns, `--no-captures` 114.
- **R2 reaches 3 splits, not 12.** Of the 12 that read a primed start after a skip, 3 have nothing tested behind, 4 are partly proved and 2 have
  sets that let more through (`splits13.txt`; its thirteenth, `\B(ab|cd){2,3}\B`, has a one-byte start with nothing tested behind).
- Tables that no start reads any more must go: 104 of the 120 trial artifacts failed the harness's `-Werror` for them. The design's unit R2a prepares that.
- Default output moves: R1 4,170 DFA and 1,638 VM texts, 3,170 and 13 gcc -O2 bodies; R2 117 and 117.

Rulings file: no entry at the last read.

## Decisions

Taken here (for the critics to attack):

- R1 is unconditional, one pair included: 88 default artifacts join a single pair, each time one value with itself (`one_pair.txt`).
- R2's fact is "tested by the text", never "true of every match"; at the entry it asks "least offset equals K".
- The priming tables are written after the body, so that only those read are emitted (unit R2a, byte-equal, first).

For main:

1. **A kit request.** R2 needs `mf_result` to say which bytes the landmark's text tests at each offset. Without it 32 of the 117
   default patterns and none of the 3 splits are repaired. Recommendation: file it now; the timing night needs it.
2. **The VM's own writer joins stores too**: 507 of 2,621 default VM artifacts in a search or iterator function, 374 with this form applied there.
   Recommendation: a row of its own, after the timing night; it is outside D241.
3. **R1 moves today's find-all code for most DFA patterns.** Recommendation: the night's set takes default find-all patterns without groups.

## Checks run

All in borrowed copies, returned. Scripts and output: `caprep_evidence/`.

| check | result |
|---|---|
| premise | both seen: the joined store in `(dog\|cat\|bird\|fish)`, the primed read after the skip in `((?<=foo)bar)` |
| R1 answers, `split_check.py`, 542 splits against libpcre2 | 81,300 subjects, 38,471 matches, 0 failed |
| R1 forms, 7 patterns, gcc -O1 -O2 -O3 -Os, clang -O2 -O3 | `forms.txt` |
| R1 joins and bodies, corpus of 7,329 | `sweep.txt`, `bodies.txt`, `step_diff.txt` |
| R2 answers, 120 movers against libpcre2, every start | 32,400 subjects, 12,521 matches, 0 wrong (unused-variable warnings off) |
| R2 constant against today's read, trap where they differ | 0 traps; planted one off at the restart, 24 of 120 patterns trap |

Not run: `make test`, arm64 (read only), any timing window. The nanosecond figures are single hint runs. R1's split answers were
checked with the writer changed but not the step's read; the step's form was compiled and counted, its answers not run.

## State at handoff

- Waits for the critic round, then the build: R1; R2a, R2b, R2c.
- Sabotage ids are TBD in the design (S5770 on).
- The trial patches apply to df292afb3. `r1.patch` has the writer only; `rd3.py` `step()` makes the reader's text. `r2.patch` leaves the
  unused tables in and reads the kit's record directly. `patch3.py` adds the trap. The scripts name this lane's scratch paths.
