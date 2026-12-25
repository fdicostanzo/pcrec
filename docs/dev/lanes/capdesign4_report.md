# Lane capdesign4: the captures design repaired for U4d (review r359)

THE OWNER'S PAGE HOLDS: the same 471 patterns are split, and no figure on it moves by a point.

## Summary

`docs/design/dfa_engine/fixcap_design.md` carries r359's six design findings and ruling R-2. No product code; the trial is
`capdesign4_evidence/trial4.patch` on U4a's commit 9aacaa7c4.

**ASKERS-1.** The class: search text that names a match-here entry. 27 places in `src/gen` write an entry's name; 21 are
definitions and helpers, 4 call the search, 2 are the class, both the end-pinned search's tie. The rule (4.2): text written
for the search runs only the machines its FINISH row declares, so on a split no function a search reaches takes an `rx_ctx`. The two repairs,
on the 56 split patterns whose text has the edge (1 of the census, 55 hand-written or generated), against today's artifact:

| | wrong / search give-ups | size | search, short | search, 4 KB |
|---|---|---|---|---|
| control: the split as it was | 0 / 34 | | | |
| **A, the anchored machine's scan inside the search (recommended)** | 0 / 0 | 0.74 | 0.43 | 0.32 |
| B, a split does not take `verify-at` for a tie | 0 / 0 on 52; 4 refused | 0.82 | 0.56 | 0.48 |

A is smaller and faster than B on every one, and is the landmark walk's own verify with a second client. The review's pattern (60 KB): today 1
with large buffers, control -3, A and B 1. `(\s$){1,3}`: right in all; 6,330 bytes today, A 4,556, B 5,082.

**The rest**
- ASKERS-2: the need belongs to the hand, not the route. `RX_END_WINDOW` then equals the group-free twin's on 463 of 463 (30 wrong before).
- ASKERS-4: `dfa_walks` made a second stamp wrong, not known to r359: `RX_DFA_UNIFORM_FOLDS` moved on 28 patterns, 3 when corrected.
- COORD-1, REC-3 and the reader table: written from U4a's code, checked by a grep census (`readers4.py`).
- COVER: 11 of the 15 readers have a witness: 3 in the code, 1 in the comments, 7 only in the records of a check build; 4 cannot
  have one, with the reason (4.7).

## Decisions

1. Repair A. The tie keeps its call where the DFA writes the entries, so no artifact that is not split moves.
2. The edge is checked on the emitted text (4.7), not by a list of patterns.
3. New in 4.5: under `-fprefilter` the 32 patterns that can match empty are split too. Their find-all's retry after an empty match
   stays a metered VM attempt, today's text; and 22 patterns with a lookaround are not split under that flag.
4. R-2 applied: question 3 is off the page, section 7 states the ruling.

## Checks run

| check | result |
|---|---|
| repair A against libpcre2, 1,205 split patterns (463 census), texts to 65 KB, no / 1-entry / 4,000,000-entry buffers | 9,923,038 calls, 0 wrong, 0 search give-ups |
| the 104 of them that had matched nothing, on matching words | 2,079,332 calls, 0 / 0; 26 still match nothing |
| the census read as utf8 (431); splits that can match empty (32) | 3,696,974 and 254,794 calls, 0 / 0 |
| the edge in the text: default, `--tune` +2 and -2, utf8 | 0 with A; 56 (default) without it |
| the trial with the split off against U4a's compiler, 1,885 patterns | equal |
| section 5's table again, 503 patterns, 7,764 rows | every answer equal; no mean or median moves by more than 0.02 |
| `make test-doc-lint test-plan-lint test-spec-history`, `summary_lint.py`, `scripts/lanecheck` | clean (3 other summaries drift, not from here) |

Limits: match-here gave up on 397 long texts (allowed, today's text); 451 texts were skipped because libpcre2 hit its own limit.
Instructions, not time. The trial is not U4d's code. `make test` not run (no product change).

## State at handoff

STATE: complete, docs and evidence only. Rulings applied up to R-2. OWED: nothing. Next: main reads 4.1, 4.2, 4.5, 4.7 and 9 and accepts
them or not; U4d starts from there. The kept trial copy was returned.
