# bool7dfix: the fixes of review r309 on U7d (`A & B` compiles to C)

## Summary

F2 to F8, F10 to F13 of r309 are done as ruled; F9 is not one line and stays noted. A filter's machine is now charged to the subset elements by the
cells of its table, for every pattern with a checker, and no corpus artifact moved. Six messages or pages said something untrue and are right now.
The spec-first author's cases run in `make test` as `test-bool-ops-d27`: 302 patterns, 1,594 cases, 0 failed once lane revend (K224) was merged in.

## What was built

| finding | what changed | what holds it |
|---|---|---|
| F2 | `checker_build` charges states times classes through `pcrec_subset_charge`, the one place that counts elements | limits.tsv "filter tables" (2 programs), S5107; two charge windows of product_check moved by what their checkers' tables hold (128 and 1,795) |
| F3 | a chain three deep in resolver_check | S5103 |
| F4 | `sr_island` asks `pcrec_first_in_text` with the predicate `pcrec_island_node`, as rows 9 and 10 do | definitions `island`, `island_own`; S5104, S5105 |
| F5 | the size note says "The DFA grows with repeat counts and alternatives.", and names `&` filters only beside an `&` | two `warned` checks; S5109, S5100 re-aimed |
| F6 | "this pattern needs more than N DFA states, and a pattern with '&' has no other engine; ..." | limits.tsv "states not the &", decline_refusal_check |
| F7 | row "unspliced": a called group over the splice limits is told to write it out; a recursive call is not | limits.tsv, refusals.tsv; S5108 |
| F8 | facts_listing.md §4.1.2, cli.md §1.13, `--help` of `--max-auto-dfa-elems` | test-spec, test-cli |
| F10 | a limits.tsv line "entries behind", S5106; headers of S5086, S5088, S5093, S5095 and S4926 | S5106 |
| F11 | the two figures at the memo bypass | comment |
| F12 | the `retry` check reads the exit code; emit_drive.h asks match_caps, next_n in threes, and searches from two later starts | see "Checks run" |
| F13 | tests/bool_ops_d27/, its section, sanitizer script and shard rows; span_row.md names lane andd27 | |

Pages: pattern_language.md §4.3¶1 (without a maximum), §7.4¶1, §7.13¶2, §7.13¶4; limits.md §3.3.1, §3.3.3, §8.7. libpcre2 agrees on the §4.3¶1 witness:
`(?:|aa|b|a){0,2}?(?:(?<=aab)|(?<=xa))` on `xaab` gives 1,2 in both. §7.13¶4 says which fault is named first; probing showed that only the first two
kinds (an empty operand, a misplaced `~`) go by the leftmost, so the page says that and no more.

**F2, measured before and after** (W = the 62 letters and digits in a row; peak MB / million instructions):

| family | k | before | after |
|---|---|---|---|
| `a[a-z]*` + k `&~(?:W){500}` | 4 | 84 / 6,845 | 84 / 6,845 |
| | 8 | 144 / 13,649 | refused, 141 / 13,585 |
| | 16 | 264 / 27,258 | refused, 141 / 13,551 |
| `.*` + k `&~(?:W){200}` | 32, 64, 128 | 285, 507, 963 / 67,478, 122,263, 231,887 | refused, 141, 127, 129 / 14,725, 12,990, 13,001 |
| `a(?:b` + k `&~.*a.{12}` + `)` | 80, 160, 320 | 20, 32, 57 / 4,468, 8,923, 17,832 | the same |
| k word filters | 250, 500, 1000 | | the same |

The largest programs that only the charge refuses, k before to k now: `(?:W){500}` filters, at least 40 to 7 by default and 12 under `--engine=dfa`; `.*a.{12}`
filters, 457 to 332, and at least 700 to 532 under `--engine=dfa`. limits.md names them. Sixteen `(?:W){500}` filters build again (264 MB) with
`--max-subset-elems` and `--max-auto-dfa-elems` raised.

One program outside `&` can feel it, only when the caller raised another limit: with `--engine=dfa --max-lookaround-dfa-cells=99999999999`, four times
`(?!(?:W){500})a` built and is refused now. No test holds that.

**The spec-first suite, what changed from the author's copy.** Answers: none. The four patterns with an `&` in a lookaround became refusals, `a~&` is told
about its `~`, `a&(?:~b)` must compile, and the state limit has its new words. `make_cases.py` writes `cases.tsv` byte for byte.
The runner takes `$TIMEOUT_BIN`, `$SANFLAGS` and the temp root's rule, and pins its two counts, so a short list is red.

**Not done.** F9: the core does not know which file is the target's own (the CLI prints another file than the reach root in some cases), so the cure needs a new
fact, not a line; r85's limit stands. S5110 was not used.

## Checks run

Every new or re-aimed row was run once on the committed tree 7e11ea9fc: S4954, S5100, S5103 to S5109, 9 of 9 DETECTED, each new row by exactly one failing check.

Every new check was seen red: seven plants in emit_drive.h's subject (a wrong end and a wrong value in match_caps 42 each, next_n dropping its third 36, next_n without
an end 43, search deaf to its start 42, deaf to a later start 40, fixed at two 2); the retry check against a compiler that refuses `.*&..`; the spec-first
suite on 3 crashing patterns before the merge, on a changed answer (67 patterns) and on a shortened list.

Identity: the final build against the branch's base with lane revend's src change on it, the package off: 6,404 distinct corpus patterns, eight arms (byte and
utf8 by auto, dfa, vm, and dfa with the lookaround cells raised). 0 artifacts, exit codes or other messages moved. The size note has its new words on
85 patterns, listed in `bool7dfix_notes.tsv`. The same sweep run with F2 alone, against the base without revend, moved 0 of 6,319: so the charge is made everywhere.

Exit code 0, each from a direct run on the merged tree: `make strict`, test-bool-ops, test-bool-ops-d27 (also JOBS=1, same lines, and once under
ASan and UBSan), test-core, test-alloc, test-registry, test-rxtsource, test-codegen, test-cpset-structure, test-doc-lint, test-spec-history, test-cloud-population,
test-cli, test-spec, test-reject, test-claudemd-size, test-plan-lint, test-ci-shards, `m6read_check_sab_anchors.py`.
Two were red first. test-core: two pinned charge windows in product_check.c now include their checkers' tables; both edges moved by the measured difference, and
the rows that lean on them were run again: S3834, S3909, S3911, S3912, S3936, 5 of 5 DETECTED. test-spec-history: this report spelled a section number in a form the check does not read.

## STATE AT HANDOFF

Branch lane/bool7dfix, with lane/revend 4c642fe73 merged in (one conflict, the generated mech shard table, written again from
`measured_mech.tsv`; the sanitizer table too). Nothing is half done.
For main: docs/summary/checkers_lookaround.md is behind span_row.md (`summary_lint --drift`). The two new test-section weights are estimates until CI records them.
Cloud runs named `bool7dfix` were sent on the last commit: test, recidentity, growth and mechrows for the 14 rows above. Their verdicts are not read here.
Left on disk: one kept work directory of a suite run, `/var/tmp/pcrec-pcrec/tmp.Qypb15KiIl`.
