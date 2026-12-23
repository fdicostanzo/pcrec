# bool7cfix: the fixes of review r300 on the machines for `A & B` and `A & ~B`

Lane bool7cfix (opus), 2026-12-22, branch lane/bool7cfix, cut from lane/bool7c 802655ec4. Review: `docs/dev/reviews/2026-12-22-r300-bool7c-code.md` (on main). BASE is 0a1ce4af2.

## Summary

Both slow compiles are gone. Lookaround patterns compile no slower than BASE x1.027 in 78 measurements, and up to 20 times faster. 200 filters under a repeat of 800 cost
1.3 G instructions; they cost 87.4 G. No answer, byte, status or message moved. The checks now see all three versions of the code that r300 found invisible (F3, F4, F8).
Owed: the cloud runs.

## What was built

**F1, F2** (`src/ir/dfa.c`). `pay_add` copies the members below and above its own in one block each. Every edit of a payload goes through `pay_edit`, which looks up an edit already made
and otherwise calls the one function for its kind.
- Always remembered: an edit at a checker node. The candidate remembered it from 8 members only, and one or two lookaheads in a counted loop then stayed at x1.10 and x1.14 of BASE.
- A step or an end-of-subject edit is remembered from 8 members (`PAY_EDIT_MIN`; the measurements at 1, 8 and 16 are in its comment).
- **What limits its entries: a fixed cap of 32,768 a machine** (`PAY_EDITS_MAX`), which is 1,179,648 bytes. The arena also keeps the outgrown copies, about as much again. A program with more useful edits than that pays the old price for the rest.
- `IdMap`, a table of tuples with a value, now serves this memo and the step memo, which had its own copy of that code. That moved the anchors of S4827 and S4901.
- Two counters in `Ctx`, `pay_cells` and `pay_kept`, exist for the pins and gate nothing.

**Tests.** `span_check named`: 4 more cells (two for F3, one each for S5010 and S5006), answers from libpcre2 and the Python definition. `pins`: `a+&a` 2/2 (F4), a repeated lookahead 25/20 (F8), and four lines on the
edits walked and kept. The families and their counts are unchanged. The runner uses `resolve_pcre2.sh`, compares its family list with span_counts.tsv, and shows the number of wrong answers of a red part. The mech arm reads the skip line,
but only when nothing failed: without libpcre2, S5012 now reads SKIPPED-no-oracle and S5045 is still DETECTED (both run).

**Rows** S5043 to S5051; S5052 to S5054 are unused. Re-aimed: S4827, S4901, S5006, S5010, S5011. Probes: S5001, S5006, S5010. Headers: S3470, S4999, S5001.

**Texts.** F7 and F9 as listed; one sentence in K200; the conditions of F7 and F10 to F13 under the U7d table of span_row.md, F14 in U7e's row. `run_span_check.sh` (it is in tests/bool_ops/, not tests/checkers/) is in `san_excluded.txt`:
`run_bool_ops_tests.sh`, which is in the manifest, runs its slice with the sanitizer flags.

## Checks run

Instructions of one whole compile, `perf stat`, M = 10^6. The C was the same in every row.

| pattern | BASE | 802655ec4 | now |
|---|---|---|---|
| `(?:` + `(?!aab)` 40 times + `a?){50}` | 3,873 | 6,312 | 360 |
| the same, 80 times | 13,514 | 22,833 | 683 |
| 80 different lookaheads, `[ab]?`, {50} | 30,810 | 48,205 | 2,424 |
| `(?:a?` + `&a*` 200 times + `){200}`, `{400}`, `{800}` | refused | 5,552; 21,950; 87,374 | 126; 365; 1,278 |
| the same with one filter | refused | 143; 516; 1,987 | 117; 413; 1,574 |
| `(?:` + `(?!aab)` 100 times + `a){800}` (r300's leftover) | over 100 s | not run | 42,300, 3.8 s |

Worst against BASE: `(?:a(?=(?:a{2}){0,8}b|(?:a{3}){0,8}c))*`, x1.027. Against 802655ec4 this family costs up to x1.15, at 30, since its edits never repeat; at 40 it is 496 M on BASE, 211 M there and 240 M now.

| memory | 802655ec4 | now | edits kept, bytes, in each machine |
|---|---|---|---|
| `(?:a(?=a{1,320}b))*`, the largest family | 398 MB | 405 MB (x1.02) | 32,768; 1,179,648 |
| `(?:a(?=(?:a{2}){0,30}b\|(?:a{3}){0,30}c))*`, the worst ratio | 18 MB | 23 MB (x1.26) | 18,025; 786,432 |
| 320 different lookaheads, {20} | 142 MB | 145 MB (x1.02) | 32,768; 1,179,648 |

| check | result |
|---|---|
| package off, 6,272 distinct corpus patterns, byte and utf8, each auto, dfa, vm: C, stderr, status against BASE | 0 moved in 37,632 |
| 700 generated patterns of 1 to 12 lookaheads in a loop, byte and utf8, the same comparison | 0 moved in 1,400 |
| `product_check` | 896 passed, 0 failed, 106 notes, as before |
| `span_check full` | 26,781 programs, 1,064,926 cases, 0 wrong; every pinned count as before; the serial run gives the same 176 lines |
| `make strict`, test-core, test-bool-ops, test-checkers-d27, test-registry, test-resource, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size | rc 0 |
| test-lookaround, test-ci-shards, test-cloud-population | rc 0 (test-lookaround was stopped once by my own 280 s bound, then run to its end) |
| the san-list part of test-codegen, run alone | pass, 190 runners |
| anchors, AFTER-text and reach checks over the whole ledger | rc 0 |

**Rows through the mech runner**: S5043 to S5051, S5001, S5006, S5010, S5011: 13 of 13 DETECTED. Each red line was read on a hand-made plant for S5043 to S5051, S5006 and S5010, and is the one its header names.

**Not seen by any check**: a return to one insertion per member in `pay_add`. The answers are the same and the memo hides most of the cost; only an instruction count shows it.

## STATE AT HANDOFF

- Rulings file read at each commit: it holds its header only.
- OWED, in the cloud on the commit named in the handback: `test`, `recidentity`, and `mechrows` for S5043 to S5051, S4995 to S5012, S3470, S4827, S4901 (30 ids). S4827 and S4901 were re-aimed and not run here.
- docs/summary/checkers_lookaround.md: its U7 line is brought up to date. docs/summary/search_kit.md drifts too, not by this lane.
- The deliver file names `tests/checkers/run_span_check.sh`, a path that does not exist (it is tests/bool_ops/); main was told. lanecheck stays red on that line until main corrects it.
- At the landing: regenerate the shard table (r300 F16).
