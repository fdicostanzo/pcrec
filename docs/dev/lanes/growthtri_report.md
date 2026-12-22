# growthtri: red growth cells on main

## Summary

Verdict (a): the refusal changed and no pattern lost anything. The commit is 45c64738a (k179fix, 2026-12-06).
The red is wider than the eight cells of shard 8: **48 cells** were red on main (16 atomic, 32 group and named),
all `plus`, core `lit` or `litalt`, at depth 250 and at E + 1. Fixed in the check's data; `src/` is untouched.

## Cause

- 45c64738a did two things together. In `src/ir/nfa.c` the NFA state cap became an overflow arrival, so `auto`
  declines to the VM instead of refusing. In `tests/growth/run_growth.py` a stability cell naming
  `PCREC_MAX_NFA_STATES` was made to force `--engine=dfa`.
- An atomic group that is not a discharged possessive repeat, and a captured pattern, have no DFA. Under the forced
  engine they answer "(?>...) requires the VM engine" or "this pattern requires captures" before any NFA is built.
  Either half alone turns these cells red: under `auto` the same patterns now refuse on VM nodes or the replication
  product.
- Builds from `git archive` of 45c64738a~1 (37f47e4aa), 45c64738a and main 41b8ba666, atomic.plus.sole.lit:

  | depth | engine | parent | 45c64738a and main |
  |---|---|---|---|
  | 16 | auto | NFA exceeds | VM exceeds 131072 emitted nodes |
  | 250 | auto | NFA exceeds | replication product |
  | 15, 16, 250 | dfa | requires the VM engine | requires the VM engine |

- DFA discharge did not move: `(?>a)c`, `(?>a)+c`, `(?>a|b)+c` refuse under `--engine=dfa` on the parent as on
  main, and `(?>a+)b` compiles under it on both. `src/opt/atomic.c` removes only a group whose body is one repeat.
  A corpus count was not run.
- Under `auto` the new refusals are what K179 intends. One wording difference: the VM-node text carries no
  "raise with" hint, which the NFA text had.
- Last green: before 45c64738a (the atomic depth 16 and 250 refusals reproduced on its parent; the group and named
  cells were not rebuilt there). Nobody saw it because the last cloud `growth` run before 51147869800 was
  46006280689 on 2026-11-27, growth is in neither `make test` nor the full cloud suite, and lane k179fix ran
  `--only spine` (its report).

## What was fixed

- `tests/growth/plus_edges.tsv`: the 24 `group`, `named` and `atomic` rows that named the NFA cap now name
  `PCREC_MAX_VM_NODES` at E + 1 and the replication product at depth 250 (the `bref` rows' shape, so depth 250 is
  declared unpaired `far-limit-differs`). Four edges moved deeper, because `auto` now compiles past the old one:
  `group` and `named` `plus.sole.lit` 15 to 16, `plus.sole.litalt` 14 to 16. Header comments updated.
- `tests/ci/cloud_growth_shards.tsv`: regenerated (`make cloud-reweight KIND=growth`), since eight cell ids moved.
- `tests/growth/CLAUDE.md`: the unpaired row count, 52 to 76.
- `run_growth.py` unchanged: its forced-DFA rule keys on the limit name, and still applies to `ncgroup`, `inline`
  and the explicit cells, which have a DFA.
- What the sweep no longer tests: the NFA cap on atomic and captured nests. No route reaches it there.

## Checks run

All on the lane's build (main's compiler), dev box, `--no-ladder -j 2`.

- Every `matrix/atomic.*`, `group.plus.*` and `named.plus.*` cell (288): 288 passed, 0 failed.
- Every stability cell naming the NFA cap, before the edit (100): 48 failed, all in the rows edited; 52 passed
  (`ncgroup`, `inline`, `spine`, `memory`).
- `--pairs` rc 0 (705 pairs, 170 unpaired), `--selftest` rc 0, `--shard-check` PASS (1618 cells, 96 shards).
- Not run: the memory ladder, the ASan library stage, `make test`.

## Seeing it earlier

A stability cell is a compile that must end in one named refusal, so it is cheap next to the limit cells and needs
no gcc. Put that half where a change to a limit or to engine selection cannot miss it: either add the cloud
`growth` kind to the full suite (`/pcrec-test full`), or add a `--kind stability --no-ladder` selector to
`run_growth.py` and run it in `make test` after measuring its wall time (not measured here). The first costs no
code; the second reports on the lane that made the change, not weeks later.

## STATE AT HANDOFF

STATE: delivered.
OWED: none
- Follow-up, not blocking: the regenerated shard table still carries the old cells' measured weights under reused
  ids (`group` and `named` `plus.sole.*@16` were stability cells and are now limit cells). Reweigh with
  `MEASURE=1` after the next cloud growth run.
- Cloud run 51147869800 was still in progress when read; its other shards should show the group and named reds.
- Rulings file: empty at every read, no R-n applied. No sabotage id used.
