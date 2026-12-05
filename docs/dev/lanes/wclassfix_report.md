# wclassfix report -- [5b] A_WCLASS arm in bot_outside_looks

STATE: done (make test owed: job 295-wclassfix-test, expect none reason=exec rc)

## Premise test
`make test-cpset-structure` on lane/u2e2b1 (8ba158a7a-era source, same walk) is RED per the queue log
(job 270-u2e2b1-test, job.log.make): "FAIL: [5b] A_WCLASS shares an arm with A_CLASS ...
src/opt/select_engine.c:594". Cause read in source: `bot_outside_looks` listed
`case A_WCLASS: case A_CLASS: ...` as one leaf arm. On this branch, after the fix, the same target prints
`PASS: [5b] no arm shares A_WCLASS with A_CLASS`.

## Defect class
An AKind switch that gives A_WCLASS the A_CLASS arm. The A_CLASS arm reads the code-point SET; a wide class
(U+0080..U+00FF, e.g. `é`) must be treated through its byte child `a->l`. The house rule is the wclass census
[5b] (tests/codegen/wclass_census.py, from docs/design/cls_tree_design.md §7 a2): no label run holds both.
Here the leaf arm returned false without looking at the byte child; the byte child holds no BOT node, so no
answer depends on it today, but the walk was wrong by construction (the next BOT-bearing byte child would be missed).

## Fix
src/opt/select_engine.c `bot_outside_looks`: `A_WCLASS` moved out of the leaf arm into the descend arm
(`case A_WCLASS: case A_CAP: case A_REP: case A_ATOMIC: a = a->l; continue;`), mirroring the other walks
(internal.h, endwin.c, startset.c: `a = a->l`). Comment cites the census.
Answer check: 24 compiles (6 patterns with wide classes under lookahead/lookbehind/`\b`, x default and
`--engine=vm`, x `-e byte` and `-e utf8`, `--features all`, `--emit-main`) are byte-identical (source and
diagnostics) between a build of 8ba158a7a and this tree. `make strict` clean. (scripts/emit_sweep.py was tried
first but yielded to queued jobs under the box lock and did nothing in 13 min; the direct spot replaces it.)

## Sibling count
Grep: `git diff $(git merge-base HEAD main) HEAD -- src | grep -nE '^\+.*(switch \(|case A_)'` (the brief's base
e59931999 already contains the walk, so the lane-wide base was used). New `switch (a->k)` walks added by
lane/u2e2b1 + u2e2b1fix: exactly 1 (`bot_outside_looks`); the other new switches are on `id`, `role`, `m`
(non-AKind). Siblings fixed: 0 further. Whole-tree census: the [5] population check passes (floor met).

## Gates
- `make test-cpset-structure`: PASS incl. [5b] (this tree).
- `make strict`: clean.
- `make test-codegen`: rc=0, run_group 22/22 passed.
- Why [5b] did not run earlier: it lives in `test-cpset-structure`, part of `make test` only; r170's critics are
  read-only and never run make, and u2e2b1's own gate (job 270) was the first full `make test` after R2 added the walk.
- Plant coverage: S365 (S365_wclass_walks_the_set.sh) already plants this shape in the census; no new sabotage row.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Owed: queue job 295-wclassfix-test (make test, niced).
Local `make test-cpset-structure` and `make test-codegen` (niced, -j2): both rc=0 (codegen: 22/22 scripts passed; no `*** [test-` lines).
