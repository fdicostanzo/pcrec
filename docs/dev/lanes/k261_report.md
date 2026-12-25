# k261: legal end-pinned patterns refused with an internal error (K261, 2026-12-25, opus)

## Summary

- Both patterns of K261 compile now, and so do all the generated ones main refuses: 169 of 50,000 in byte, 112 of 50,000 in utf8. No artifact of main's moved.
- **Cause.** A match can end at `n` or before a final newline; a tie is both ends from one start. The tie fact was read off every state of the tagged reverse machine. Some of those states are closed for "a word byte stands at the subject's end", which no text has.
- **The forward probe was right**, so today's code gave no wrong answer here. The tie fact was the side that counted too much.
- **The sweep found a second cause in the same function**: `(\B(?<=ab)\s+?$)` ended in another internal error ("carries a scan edge and is named by seed family"). Fixed too. It is written into K261; main may want to give it a number of its own.

## The trace

`\w$|x\s\b$|\s$`, tagged reverse machine at the failure (10 states, gdb):

| start | END view | reads | tie |
|---|---|---|---|
| `s0`: nothing right of the end (the only start the walk uses) | state 0 | 0 to 4 or 5, 5 to 8; accepts {0}, {0}, {1} | none |
| `s1u[1]`: "the byte at `n` is a word byte" | state 2 | 2 to 7 on a newline, 7 to 9 on `x`; state 9 accepts {0, 1} | yes, of no text |

`\n\s\b$|\s(?<!b)$` is the same with the word contexts: its tie state 9 is reached only from `s1u[1]` and `s1u[2]`.

## Decisions

- **The fact is made exact; the check is not relaxed.** The tie fact is a third question to the run walk K174 and K178 built (`PcrecDfaFacts.ties`, src/ir/dfa.c). A disagreement with the forward probe is still a hard error, and S884 plants a true one.
- **Such a pattern takes the `two-seed` form**, the table's row for "cannot tie". So the fact now decides an answer in that direction too: S5460 plants a missed tie, on a new pattern whose end would then be wrong.
- **Second cause.** The scan-edge pass asks whether a prefilter writes a start state mid-scan. The answer knows the forward machine by its place in the Job, and the marked machines were asked before they were put there. The pass now runs after the swap (S5459).
- No spec change and no `abi` step: a refusal goes away and no emitted text moves.

## Siblings

All 376 internal-error raises were read by message. Most test a precondition or compare one computation made twice. Five compare two derivations where one side may count what no text does:

| site | the side that may over-count |
|---|---|
| src/gen/emit_dfa.c, "live interior start state" (two raises) | the machine's interior starts, against the pattern's start anchor |
| src/ir/nfa.c `cstart_check_omission` (two raises), src/facts/kset.c (one) | a walk that passes assertions as if they held (K237 was this) |
| src/gen/emit_dfa.c `seed_write_live` | every cell of the start-index column, some of which no run selects (K178) |
| src/gen/emit_dfa.c, the DFA hat's reseed | every start state |
| src/gen/emit_dfa.c `seed_cell_not_edge_head` | the same column; reached, by the second cause and not by an over-count |

None of the five was reached by an over-count in any sweep below. That is a search, not a proof.

## Checks run

Base for every comparison: main at efaff552c.

| check | result |
|---|---|
| generated end-pinned patterns, 50,000 byte + 50,000 utf8 (`tests/endmark/tie_sweep.py`) | 0 internal errors, 0 refused, 0 movers |
| anchored family, 12,000 byte + 12,000 utf8 | 0 internal errors |
| answers against libpcre2, every start | byte: 65,640 + 653,538 + 68,110 cells; utf8: 264,072 cells (150 sampled, 6 once-refused); 0 differ |
| `emit_sweep.py`, byte and utf8 | 0 `.c` movers; 14 asymmetric rows, all new patterns main refuses (they also move stderr) |
| `run_b3_checks.sh` | 54 pass, before the pins commit; again in the queued sections |
| rows S5458, S5459, S5460, and S884, S4250 beside them | all DETECTED |
| asan, ubsan: `b3_rows.rxt` (569 cases) and 1,000 generated compiles each | clean (before the last added block, `(?:x|\Bx\n)$`) |
| `regen_pins.py` (queued) | green, 0 lost; populations grew by the new patterns |
SEE_SECTIONS

## State at handoff

SEE_STATE
