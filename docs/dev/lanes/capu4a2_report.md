# Lane capu4a2: the r359 fix batch on captures unit U4a

## Summary

The FIX-NOW items of review r359 are in commit 337f22c26. No emitted string changed. No abi step.

- ASKERS-3: `cand_finish_of` is a switch over the three askers; the default is the internal error. SEED takes the
  search's route (one row added to fixcap_design.md section 4.2).
- REC-1, REC-2: the analysis loop counts the writes of each recorded slot and refuses any count but one, after the loop.
  The island initialiser is gone. S5413's text now says the empty slot is refused.
- REC-5: the census reads the wider pattern of the review's `widen.py` (compound assignment, `++`, `--`, `mem*` into
  `capture_spans*`, `*capture_spans[i] =`, a bracketed index). Each is an in-memory plant of its self-test, so each is
  shown red on every run; the rest is in the docstring's "cannot see" list.
- REC-6, REC-7, REC-4: the wording, the swap line, and "except `sr_captures`".
- S5416: `look-declined` also records into the captures slot (the later row overwrites it, so only the count sees it).
  S5417: a `memcpy` into the span array in the cover walk's text.

ONE DEPARTURE from r359's wording: the `CAPV_UNWRITTEN` test STAYS, beside the new count. The count sees a row that
did not write; it does not see a `forces_captures` exit that writes its row with no `value`, which that test does.

## Checks run

| check | result |
|---|---|
| `make -j2`, `make strict` | clean |
| `run_cand_rows.sh`, `run_stmt_writer.sh`, `start_readers_check.py` | pass (census: 21 writes, 12 plants seen) |
| `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest` | clean |
| `cloud_population.sh`, after `make cloud-reweight KIND=mech` (S5416, S5417 added) | 52 pass, 0 fail |
| the review's `plant.py` on the fixed tree | every plant outside "cannot see" is red; its two 2-D controls are red, as before r359 |
| 1,720 cells, base 45c847305 against 337f22c26 | OWED (job 302) |
| S5416, S5417, one matrix run | OWED (job 302) |
| `summary_lint.py --drift` | 4 summaries drifted on [CLASS-RUN-SKIP], D208, D221; none caused by this lane |

## State at handoff

STATE: built and committed, not landed. Rulings file: R-1, the last entry. OWED, none has a verdict yet:

| run | what | where |
|---|---|---|
| `302-capu4a2-check` | the 1,720 cells, then S5416 and S5417 in one run; logs in scratch/capu4a2/, job ends `CAPU4A2-OK` | box queue |
| `300-capu4a2-sweep` | corpus byte identity against 45c847305, at 337f22c26 | box queue, not before 01:05 |
| `301-capu4a2-sweepcmt` | the same with comments on | box queue, not before 01:05 |
| `cloud/capu4a/test/u4a2` | the full `make test` | cloud |
| `cloud/capu4a/mechrows/u4a2a...`, `u4a2b...` | S5412 to S5417 and the first lane's re-anchored rows | cloud |

S5412 to S5415 are not re-run on the box; their verdict is the cloud's.
