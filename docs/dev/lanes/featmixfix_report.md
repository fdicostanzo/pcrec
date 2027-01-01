# Lane featmixfix: review r449's fixes to the shared pattern set and the fact proof

2026-12-31. Branch lane/featmix, continued from 3c27a45cf with main merged (554ccbfe0, no conflict). Tests, scripts and
docs only: nothing under src/, cli/, lib/ or memfn/src/.

## Summary

- Every FIX-NOW of r449 is in: neither suite stays green in the states the review named.
- The fact proof now proves 11,885 statements (was 11,799) on 2,540 patterns (was 2,508), none wrong.
- Both cloud test failures of the old tip are mended (the anchored-match one needed two rows by hand).
- No wrong fact and no wrong answer was found in the compiler.

## Fixes by finding

- F1: a compiler that dies (the tree's `compile_verdict`) is a `DIED` line naming the pattern and the signal; the set's own
  listing (`mixed_set.listing`) stops the same way.
- F2: a claim pcrec refuses to read is a `REFUSED CLAIM` line.
- F3: a twin for each bound: a run's head and tail, a length's lower and upper, a group place's start and end.
- F4: `mixed_check.py` runs `emit_sweep.py` once over a tree holding the set alone and reads its own count; for each row with
  `&` the three other argv streams must differ from the bare text's.
- F5: the sweep asks `by_name_modules`, which raises on a failure.
- F6: leading setting verbs move before the question's wrapper; an unmatched refusal keeps its own text, so it is red. The
  8 patterns left have two named reasons (a comment or `\Q` that eats the wrapper's `)`; nesting).
- F7: a `dead` group is a claim of its own kind, with a twin; `conditionals` is in the question; the small group reader no
  longer counts a condition `(?(..)` as a group.
- F8: the reasons for `cannot be said` are held by name; a derived width or first-byte value that is not read says so.
  `nullable` as a first-byte value is read as "states none".
- F9: the facts stream may drop only `password` and `ucp-short-and` for size.
- F10: `convert` stops on a first operand that is a complement or holds an anchor, and on a filter with a grouped `&`.
- F11: the matrix header names S6054 and S6055.
- F12: a sentence in docs/testing.md; the scripts under [FEATURE-MIX] in plan.md (`next:`). Its old `next:` words about the
  brief rule moved to `status`.
- F14: the `--list` self-comparison is deleted. `groups()` is not shortened (optional).
- test-gentimeout: `mixed_check.py` roots its temporary files through `tests/lib/pcrec_tmproot.py`; no second site.
- R-4: two rows in `tests/captures/split_model.tsv`, `(é|è)(\d\d)` and `(\d+)é`, both `moves`.
- R-5, R-6: `tests/axes/run_axes.sh` lists one cause, `needs the VM engine, which cannot run '&'` (`BOOL_NO_VM`), for
  `--engine=vm`, `-fprefilter` and `-fno-long-lookaround-dfa`. Only `bash -n` was run on this edit; whether another flag
  reaches the same refusal is not known until the cloud axes run reads.
- The review is filed as `docs/dev/reviews/2026-12-31-r449-featmix-code.md` with the critics' texts beside it. The three
  process changes are in `docs/dev/guide/critics.md` (two) and `.claude/skills/pcrec-critic/briefs.md` BR-14 (one).

## Planted bugs

Each row's own edit was applied to a borrowed copy, built, and its suite run; all four are red by the message meant.

| row | bug | what the check says |
|---|---|---|
| S6058 | a listing of a pattern holding `foobar` ends by `abort()` | 10 lines `DIED .. the compiler died (signal 6) on ..` |
| S6059 | the length filter drops its upper bound | `FLOOR twin width, reads some: 744, floor 1991` |
| S6070 | the sweep's `main()` turns every row back to plain bytes | `sweep: the program gives no count of 61 rows with & their own features` |
| S6071 | a moving group is listed `dead` | 589 `WRONG .. dead:` lines, each shortest text setting the group |

The reach probe reads all four REACHED. The mech runner itself runs them in the cloud (more than three rows).

## Numbers before and after

| | before | after |
|---|---|---|
| statements proved | 11,799 | 11,885 |
| patterns with a statement answered | 2,508 | 2,540 |
| refused for an unnamed cause | 141 | 0 |
| lengths proved | 2,044 | 2,075 |
| groups never set, proved | 0 | 16 |
| twins reading `some`: run / width / group | (one bound each) | 904 / 2,032 / 437 |
| `test-mixed` checks | 12 | 13 |

Floors re-pinned with `--pin` (98 % of today's counts) because the verbs' move answers more patterns, `dead` is a new kind,
and the twins are stricter. The reason lines now include `cannot be said`.

## Tests

On the box, on the merged tree: build; `test-mixed`, `test-factproof`, `test-gentimeout`, `test-codegen` (23 of 23 scripts),
`test-rxtsource` (348, 0), `test-doc-lint`, `test-plan-lint`, `test-spec-history`, `test-ci-shards`, `test-cloud-population`,
`test-claudemd-size`, `make strict`, `scripts/tests/emit_sweep.py.test` (49, 0; run serial): all green.
Both suites at `JOBS=1` and `JOBS=4`: stdout and stderr identical. After R-4: `tests/captures/run_split.sh` 7, 0.
Box, partial (R-4, R-7, R-8): a whole `make test` of 4f9b15d02 was stopped by main at part 28 of 97 with no failure.
NOT run on the box: the rest of the corpus-walking suites and the axes over tests/mixed (the queued run was taken out before
it started). The cloud runs on the final commit stand for them (R-8).

## For the landing

- `cloud_mech_shards.tsv` is regenerated: on a conflict, run `make cloud-reweight KIND=mech` again.
- `docs/summary/testing.md` re-read, unchanged but for its `verified:` line.
- The old tip's cloud runs: mechrows green; test run 53033928222 red in shards 9 and 17 only, both mended here. Axes run
  53034009551: shards 20 and 22 (R-5, R-6) are the refusal above; this lane did not read its other shards.
- To check: `tests/axes/run_axes.sh` says `tuning.md` documents every bit-flag axis but the force pair as never refusing.
  `-fno-long-lookaround-dfa` now refuses an `&` pattern beside a longer lookaround; whether `docs/spec/tuning.md` says so was
  not looked at.
- `plan.md` [FEATURE-MIX] changed (`next:`, `status`).

## STATE AT HANDOFF

- Last rulings entry applied: R-8.
- owed: none. The cloud runs on the final commit are dispatched and not waited for (main reads them).
