# Lane k265b: the test gaps review r403 found around the K265 fix

## Summary

Review r403's F1, F2, F4, F5 and F6 are done; F3's seven ordinary patterns are tests now. No pattern
answered wrongly. No compiler code changed: src/opt/possessify.c gained two comment sentences.

- `tests/possessify/refempty.gen.py`: every pattern of the review's "Patterns for the suite", the ones
  F6 names and the two atomic ones of "What held". libpcre2 with its own auto-possessification off
  (`nap=1`). The two patterns Python answers differently are marked so in the block's comment.
- `refempty_diff.py`: the same in `OTHER` (the five ordinary patterns are corpus only: their letters
  are not the sweep's). `PY_DIFFERS` keeps Python off the two. The rows that write a cut run a second
  time under `--harness=no-possessify`, in the same pool (1003 rows, floor 990).
- Sabotage: S5815 (a group already resolved), S5816 (a name's kept sum), S5817 (only the harmless-cut
  removal reads wrongly: the clause is off only while possessify is denied).
- F4: one sentence each at `fst_leaf`'s `A_LOOK` and `A_CALL` arms.
- F5: two rows in `tests/callouts/advice_check.py`; k265_report.md says "the advice".
- F6: `(?:c(k?)){2}b+\1` pinned at 2 of 3 loops possessive in run_possessify_tests.sh. With every loop
  counted as giving back it reads 1 of 3 (run once in a borrowed tree).

## Decisions

- S5817 keys the plant on the possessify deny, the only edit of one site found that leaves the marking
  walk right and the cut removal wrong. A default compile is unchanged, so its only suite is the sweep.
- Two advice rows, not one: the review lists both verdicts.
- The second pass is chosen by the pattern's text (a possessive sign or `(?>`), not by what the pass
  removed. Python is not asked there.
- ARMED_FLOOR stays 250: the sweep reads 261 (260 before).
- F3's narrowing is not built (ruled: after K266).

## Checks run

- Sweep on the fixed build: 2618 rows, 5,249,090 cells, 0 wrong, 0 refused; 1098 patterns also against
  Python, 0 differ. 45 s at 4 processes.
- refempty.rxt regenerated: additions only, no earlier line changed.
- Sabotage S5810 to S5817 at 938672f01: 8 of 8 detected. S5815 and S5816 are red by corpus (32, 33
  cases) and sweep (5, 4 rows); S5817 by the sweep only (47 rows).
- advice_check.py: 143 passed, 0 failed.
- regen_pins.py: nothing lost; diff committed. DFA axis on refempty.rxt: 0 undocumented refusals.
- Sabotage anchors, cloud_population.sh, check_sab_reach_arms.py --selftest: green.
- `make test-possessify` (advice check is in test-callouts; run alone, above), `make test-codegen` (23 of 23
  scripts) and `make strict`: green, at 24da4be88. The whole `make test` was not run.
- Box: at most 4 processes per suite, nice 19, beside the box lock. The mech runner ran its 8 rows side
  by side, so that run held more than 4 processes for about ten minutes.

## State at handoff

Committed; the report's commit is the tip. OWED, dispatched as the last act: cloud `test`, `asan` and
`mechrows` (S5810 to S5819 as asked; S5818 and S5819 are not used). No verdict read.
For the landing: possessify.c's change is comments only, after the commit the identity pins name.
K266's lane also edits possessify.c and refempty_diff.py.

Rulings file: k265b_rulings.md, none applied beyond the review's own.
