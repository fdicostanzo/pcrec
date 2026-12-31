# k283 — the finish listing reads freed memory after a decline (K283)

## Cause

`--harness=finish-listing` builds the finish into `Job.fdfa` (`src/core/compile.c`, the call of
`pcrec_mark_finish_listing`; `src/opt/mark_finish.c` `finish_body`). The compile then goes on, and
`pcrec_mark_finish_attach` (compile.c, ahead of emission) builds the finish AGAIN into the same `Dfa`.

After a decline the first build's arena has been released (`src/core/frame.c` `arena_top_unwind`, then
`src/core/arena.c` `pcrec_arena_release_to`) and the landing sets only `d->n = 0` and the start ids
(`src/ir/dfa.c` `pcrec_decline_framed`). `d->st`, `d->tab` and `d->tabcap` stay. `build_dfa_body` does not reset
`n` or `tab`, so `intern` finds the old table's entries and reads released arrays.

Under ASan (poisoned arena) all three patterns: `heap-use-after-free`, read in `view_same`
(`src/ir/dfa.c:3311`) under `intern`, `org_starts`, `build_dfa_body`, `finish_body`,
`pcrec_mark_finish_attach`; freed by `pcrec_arena_release_to`; allocated by `pcrec_arena_alloc`.
Without ASan: signal 11 on the first two patterns; on `((a)|ab){0,4000}c` the stale states read as already
interned and the compile ends rc 0 where the plain run refuses it.

This is the brief's cause: the compile goes on after the listing's decline with a machine already given back.

## Class and sibling sites

A test listing that runs a BUILD inside the compile and leaves its state behind for the compile that goes on.

- `grep -c '^PCREC_LEVER(.*BIT' src/core/harness_levers.def`: 12 bit levers. Of the ones that only print or add
  text (`finish-listing`, `scan-choice`, `run-choice`, `arm-reach`), only `finish-listing` runs a build;
  `scan_say` (`src/opt/scan_choice.c`) and `RUNCHOICE` (`src/facts/facts.c`) print a row already chosen, and
  `arm-reach` adds the kit's counter table. The others change a choice on purpose. **Sibling sites: none.**
- `grep -rn 'pcrec_build_min_dfa(' src`: only `src/opt/mark_finish.c` can reach one `Dfa` twice (listing then
  attach).
- LATENT, NOT FIXED (outside the listing's path): `build_dfa_body`'s header says it "resets `d`'s per-machine
  fields unconditionally at entry: one `Dfa` is reused", but `n`, `tab` and `tabcap` are not reset, and a decline
  leaves `tab` pointing at emptied states. Any new second build into one `Dfa` meets this. For the manager:
  `lane/finisher` moves this code.

## Change

`src/opt/mark_finish.c` `pcrec_mark_finish_listing`: after printing, free `d->st`/`d->tab`, zero `Job.fdfa`
(the attach then builds as in a plain compile) and give back `cx->subset_elems` (the listing's element charge,
which the attach pays itself). Nothing changes without the lever.

The give-back of the element charge has no check of its own: the finish is held to 4,096 states and no small
pattern comes near the element budget, so I have no witness for it.

Tests: `tests/captures/finish_check.py` `lever_alone` (5 patterns: the 3 refused, 2 compiled, `--engine=dfa`,
with and without the listing: same exit code, same stderr after the listing's lines, same artifact bytes). It
runs in `run_finish.sh` and so in `make test` and the mech `finish` arm. Sabotage S5989 (S6000 unused).
`tests/ci/cloud_mech_shards.tsv` regenerated (`make cloud-reweight KIND=mech`).

No `.rxt` row: the three patterns are wrong only under the test-only lever, and their plain behaviour is a
refusal; they are in the suite through `lever_alone`.

## Checks (at 116e080d0)

- premise, before the fix: listing rc 139, 139, 0 (plain: rc 1, 1, 1); ASan use-after-free on all three
- S5989: `reach:ok(1/1),finish:3fail/137pass  DETECTED`; `mech run COMPLETE: 1 rows (unexpected: 0, ...)`
- `make -s strict`: `strict: whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes`
- `make -j4 test-anchored-match` (owns the listing): rc 0; `the lever alone: patterns 5, WRONG 0`; every
  `checks failed: 0`
- `make test-plan-lint` rc 0; `make test-doc-lint` rc 0 (`doc_census: DONE rc=0`)
- ASan build (`build-asan/pcrec-harness`), 5 patterns with and without the listing: no sanitizer report; rc
  1,1,1,0,0 in both
- `scripts/m6read_check_sab_anchors.py`, `tests/ci/cloud_population.sh`
  (`cloud population: all kinds hold their populations`), `check_sab_reach_arms.py --selftest`
  (`reach-arm lint: green`), `summary_lint.py --drift` (0 drifted)

## Cloud run

`make test` at 116e080d0, kind `test`, name `k283`, not waited for.

    116e080d018a994467651e65acde5d873009d3e7	refs/heads/cloud/main/test/k283

## OWED

OWED: none. (The cloud verdict reaches main as CLOUD-DONE.)

## STATE AT HANDOFF

Code, test and row committed at 116e080d0 on lane/k283; not merged, lane branch not pushed. K283's entry in
`docs/dev/known_issues.md` is left to the manager. Rulings file: no R-n entries.
