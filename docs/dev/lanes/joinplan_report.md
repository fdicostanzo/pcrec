# Lane joinplan, revision 2 (joinplan2): the join on data, in phases (2026-12-25, opus)

## Summary

Plan: `docs/design/choice_join_plan.md`, revision 2 after review r375. Owner's page: `joinplan_owner.md`. Nothing under `src/` changed; no build go.

- Four phases, in the order 1, 3 (with the character DFA), 4, 6 (main changed it; the lane proposed 3 first). The old 5 is inside 1; the rest of 2 goes with captures unit U4d-iii; 4 waits until a tie is to be cut.
- Prices sentence (F1) repeated: over 10 % behind the best, of 489: known costs 2, today's order 33, one average price per row 79.
- The option list is settled (four lists), and the tie is tried on the real 57 rows: nine ways to forget, each stops a plain `make`; the compiler so built writes the same C on 6,232 of 6,232 patterns.
- Readers of phase 1: twelve planted on 4debcc6e8. New witnesses for `dominated` and the end marks; two readers have none, with the reason.
- Bugs: 1 prevented, 7 shown, 26 neither.

## Decisions

- An answer the pattern decides goes in the facts record, not in a cell with "ask" and "once built": the record has that guard already.
- "Form of the machine" is a list of its own, so D235's design has its place. Phase 3 matters to it most: today's rule that the character form never goes back would refuse patterns the byte form compiles.
- K188 and K180 count as "neither": the first belongs to the captures work now, the second asked the wrong attempt.
- **For main to weigh:** phase 3 mends nothing today. The search for a hole found only K207's stated remainder (limits.md 8a, paragraph 5). The page says so and offers "not now".

## Checks run

- `realtable.py`, `readers.py`, `prices.py`, `holes.py`: outputs beside them in `joinplan_evidence/`. The two sweeps ran through the box queue.
- `holes.py` failed once (a pattern longer than one argument may be); the largest list went from 20,000 words to 8,000, and over 120,000 bytes is not asked.
- The two refusals repeat on the main tree's compiler of 12:57.
- NOT run: any `make test-*` section (forbidden by the brief), clang on the tied table, timing.

## State at handoff

- Last ruling applied: r375's; the rulings file is empty.
- By reading only: line counts except the tie's 132/103, 24 of the 34 bug verdicts, the walk through the two DFAs.
- Both borrowed copies are returned. Next: the short re-check, then the owner.
