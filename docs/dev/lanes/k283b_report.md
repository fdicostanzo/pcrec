# k283b — review r430 applied to the fix of K283

Code, test and sabotage row at 09a5a816c (branch lane/k283). Review: r430 (critic report in scratch `crit-k283/`).

## The findings

- **F1, done.** `build_dfa_body` (`src/ir/dfa.c`) frees `tab` and sets `tab`, `tabcap`, `n` at entry, so its header
  comment is true. `pcrec_mark_finish_listing` (`src/opt/mark_finish.c`) keeps only the element charge.
  `checker_build` (`src/opt/dfamemo.c`): the reset BEFORE its build was redundant and is removed; the free after the
  copy stays (it gives the arrays back before the arena they point into goes). The memo-hit path is covered too: two
  lines free `d->st`/`d->tab` before `dfa_copy`. No caller restores into a used `Dfa` today, so no test reaches them.
- **F2, done, NO WITNESS.** `pcrec_build_nfa` (`src/ir/nfa.c`) resets `chks` and `chkcap` beside `chkmap`. The second
  build needs `--engine=dfa`'s attach, a lookaround the DFA hosts as a checker, and a finish NFA over 131,072 states
  while the main DFA still fits. `(?=bcd)(?:(a*)(b*)(c*)(d*)e){9000}` crosses the NFA cap after the checker entry, but
  only under `--engine=vm`, which never builds twice; under `--engine=dfa` the large forms I tried (15 minutes) route
  the lookaround to the VM and refuse. S6000 is unused.
- **F3, noted only.**
- **F4, done.** Each `ALONE` case in `tests/captures/finish_check.py` names its listing line, reason included;
  S5989's reach greps the whole decline line.
- **F5, done.** `mark_finish.c`'s header says a late decline ends an open listing with its line and no `end`.

S5989 now deletes the four reset lines of `src/ir/dfa.c`: `reach:ok(1/1),finish:3fail/137pass  DETECTED`.

## Gate: nothing moves for a plain compile

No pattern moved.

- Base (main, built from a borrowed copy) against this tree, `-o o.c`, exit code, stdout, stderr and files equal,
  8 in parallel: default 1510 patterns, 0 differences; `--engine=dfa` 1510, 0 differences.
- The review's comparison (listing against no listing), its `diff.py` unchanged: default 1510, 0 differences; each
  `--engine=dfa` arm (byte, utf8) 1510, 1 difference, `(?:^|,)(a|b)*a(?:a|b){12}`, the review's own filter artifact
  (F5), as in r430.

## Checks

- `make -s strict`: `strict: whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes`
- `make -j4 test-anchored-match test-core test-checkers-d27`: EXIT 0; `the lever alone: patterns 5, WRONG 0`;
  `product_check: 896 passed, 0 failed`; `product_check collide: 872 passed, 0 failed`
- ASan build: the 5 `ALONE` patterns with and without the listing, no report (rc 1,1,1,0,0 in both); 10 patterns that
  build a checker (lookarounds, `\b`), default, `--engine=dfa`, `--engine=dfa` with the listing: no report
- `make test-plan-lint` rc 0 (`checks failed: 0`); `make test-doc-lint` rc 0 (`doc_census: DONE rc=0`)
- `scripts/m6read_check_sab_anchors.py` passes; `tests/ci/cloud_population.sh` (`all kinds hold their populations`);
  `check_sab_reach_arms.py --selftest` (`reach-arm lint: green`); `summary_lint.py --drift` (0 drifted)
- The cloud mech shard table is unchanged: no row added or removed, only S5989's file and text.

## Found, not fixed: a second use after free (K283's class, older than this lane)

`PCREC_DFA_BUILD_TRACE=1`, a finish build that DECLINES: `build_trace` (`src/opt/dfamemo.c`) calls
`pcrec_dfa_ncell(d)`, which reads `d->org->has_nl`, and `org` is arena memory the decline released.
ASan `heap-use-after-free` on main's tree too:

    PCREC_DFA_BUILD_TRACE=1 build-asan/pcrec --features all --engine=dfa -p rx -o o.c --pattern '((a)|ab){0,3000}c'

No lever is needed; only the trace variable. Likely fix (not tried): `pcrec_decline_framed` (`src/ir/dfa.c`) sets
`d->org = NULL` with the other released members; sibling arena pointers in `Dfa` (`seg_lo`, `seg_atom`, the states'
arrays) want the same look. The pattern is already in the suite (`ALONE`), without the variable.

## Cloud run

`make test` at 09a5a816c, kind `test`, name `k283b`, not waited for.

    09a5a816cb9069591b05977b9b14cf9233484005	refs/heads/cloud/main/test/k283b

## OWED

OWED: none. (The cloud verdict reaches main as CLOUD-DONE.)

## STATE AT HANDOFF

Committed on lane/k283; not merged, lane branch not pushed. K283's entry in `docs/dev/known_issues.md` is left to the
manager. Rulings file: R-1 applied (section K284 below).

## K284 (ruling R-1): the use after free found above, fixed

Tip 0e63257b0. The sections above that say "not fixed" are superseded by this one.

**Fix.** The release is in `pcrec_decline_framed` (`src/ir/dfa.c`), which sees the declined `Dfa`. Its landing now
calls `dfa_forget_released`: frees `st` and `tab` (so the states' own arrays have no owner to be read through) and
empties `org`, `facts` (with `edge_read`), `seg_lo`/`seg_atom`/`nseg`, `ctx[]`/`nctx` and `iset[]`/`niset`;
`seedcol`/`nprime` were already emptied there. `tagged` is a plain flag and stays. `src/core/frame.c`'s paragraph (3)
says so. The trace line of a declined build prints the same plain counts; its `ncell` no longer adds the finish's
last-newline column, which it read from the released `org`.

**K283 after K284.** A declined build now leaves nothing to intern into, so the entry reset of F1 matters only for a
second build after a SUCCESSFUL one (the listing then the attach). That changes no artifact, only the attach's build
(it finds the states already there). So `lever_alone` now also runs with `PCREC_DFA_BUILD_TRACE=1` and requires the
finish's trace lines to be the same with and without the listing; S5989's reach is a listed case. Without this, S5989
was UNDETECTED at the first K284 commit.

**Tests.** S6000 (new) deletes the call; `tests/core/product_check.c`'s one-state-cap line now also requires that the
declined machine names no state table, `org`, `edge_read` or segment table. Deterministic, no ASan needed. It does not
catch a single forgotten member on a plain build; the ASan tree does for the ones a reader follows.

**Numbers.**
- ASan with the trace variable, `--engine=dfa`, `((a)|ab){0,3000}c`, `(a|b)*a(?:a|b){13}`, `((a)|ab){0,4000}c`, with
  and without the listing, and `((a)|ab){0,3000}c$`: no report. A sweep of the 1510 patterns, default and dfa (3020
  compiles, trace on): no report, no timeout.
- Gate: base (main) against the tree, default 1510 and `--engine=dfa` 1510: 0 differences. Lever comparison: as above
  (0, and the one filter artifact per dfa arm).
- `make -s strict` clean; `test-anchored-match test-core test-checkers-d27` EXIT 0 at the tip
  (`product_check: 896 passed, 0 failed`; collide `872 passed, 0 failed`; `the lever alone: patterns 5, WRONG 0`,
  also under ASan)
- mech S6000, S5989, S3926 at 0e63257b0: all DETECTED, `unexpected: 0`
- cloud mech shard table planned again (one row added); `cloud_population.sh`, `check_sab_reach_arms.py --selftest`,
  `m6read_check_sab_anchors.py`, `test-plan-lint`, `test-doc-lint`, `summary_lint.py --drift` green

**Cloud run.** `make test` at 0e63257b0, kind `test`, name `k283c`, not waited for.

    0e63257b0d8ff454ee3803c5602235a6f8b1efae	refs/heads/cloud/main/test/k283c

OWED: none. Rulings file: R-1 applied (the last entry).
