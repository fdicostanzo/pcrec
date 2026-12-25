# tiearch: a choice depends on data, not on a method (2026-12-25, opus, architecture note)

Base: d44fb7398. Note: `docs/design/choice_ties_arch.md` (DRAFT, full form). Owner's page: `tiearch_owner.md`. No `src/` change, no build go.

## Summary
All 88 ties of `choiceties_evidence/ties.tsv` put through three forms (`tiearch_evidence/forms.tsv`, totals in `forms.out`):

| form | carried | by an exception | not carried |
|---|---:|---:|---:|
| (a) pairs of methods, many-to-many (the owner's option) | 64 | 22 | 2 |
| (b) gives and needs joined by data | 77 | 11 | 0 |
| (c) each condition asks one named question | 41 | 10 | 37 |

- LOCATE to FINISH is already joined by data; by the declared hands `cover` may finish on the VM today (`join.tsv`). Condition C1 beside the table refuses it.
- Missing are properties (28 of 41 conditions ask for one only), not positions. No new hand is needed.
- 28 of the 37 route masks repeat what the same row's text hook or take cell says; 2 differ (`pred-memchr`, BOUND `all`).
- A DFA that fills moving groups: 17 places under (a), one row and 3 exceptions under (b).
- Leaning: (b), pairs derived and printed, direct pairs as exceptions with reasons, conditions written as (c).
- Path: masks from hooks; [ROWCONJ] with class and datum; properties, reader by reader, riding captures step 4; the check. All byte-identical. Untying is separate and priced.

## Decisions
None taken. For main: two owner questions (`tie-form`, `untie-price`); three register rows proposed in the note; an architecture critic round before any design.
**Found in others' texts:** ties.tsv line 51 cites `known.c:315` for `cover`'s REPORT statement; at T that is C1's function, the statement is `known.c:748`.

## Checks run
- Compiler built at T; 17 patterns probed (`probe.sh`, `probe.out`). `masks.py`, `join.py`, `sites.sh` read T by `git show`/`git grep`.
- `forms.py` asserts 88 = 51 + 37, and each form's row sums to 88.
- By reading only: all 88 verdicts, by one reader. No second reader, no timing, no `make test` section.
- Doc lints and `scripts/lanecheck`: see the lane's last message.

## State at handoff
Complete as briefed. Rulings file: no entry at the last read. No queued jobs, no borrowed copies. findwhy's night timing is still owed there; the note does not depend on it.
