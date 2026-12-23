# bool7bfix: the fixes of review r298 on the `&` and `~` syntax (U7b, module `bool-ops`)

Lane bool7bfix (opus), 2026-12-22, branch lane/bool7bfix, cut from lane/bool7b dbbe2a8b7, which it replaces.
Review: `docs/dev/reviews/2026-12-22-r298-bool7b-code.md` (on main), its Rulings.

## Summary

Every FIX-NOW and DOC item of the rulings is done. With the package off no byte, status or message moved over the corpus. With it on every
program with an operator is still refused. Not done here, by ruling: F7, F13, the code half of F6, the advice texts of F10 (callout) and
F11, F16. Owed: the cloud `test`, `recidentity` and `mechrows` runs. The rows were planted by hand, not run by the mech runner.

## What was fixed

| finding | what |
|---|---|
| F1 | `edge_class` stops at code point 255 and answers "another character" for anything past it. The check counts basic blocks of a second build of span.c, not time: 100 dots 83,384 in byte, 83,484 in utf8, 400 dots 333,684. The old loop: 334,265,484 in utf8 |
| F2 | `p_cat`, when it drops an empty beside an empty, keeps "a written empty text" if either was one. 44 spellings probed. Now legal: `(?:)` or `(?i:)` before or after any run of settings, `(*UCP)(?:)`, `(?x) (?:)`, in a `~` operand, in an arm. Still empty: `(?i)`, `(?i)\Q\E`, `(*UCP)` alone |
| F3 | flattening keeps the smaller of the two flag offsets |
| F4 | `pcrec_span_record` writes `Ctx.span` and `Ctx.nbools` again at the end of the derivation; the driver asks `pcrec_span_verify` after the atomic discharge and calls a stale record an internal error. Passes read: derivation (copies and drops, fixed); altcls, altnf, discharge, encoding lowering (edit in place or rebuild only parents of the node) |
| F5 | a definition whose own `features` line disagrees with the artifact's list on a by-name module is refused, both directions, naming module, definition and the line's place. No line: follows the artifact. The comparison asks the row flag, not the name `bool-ops`. Spec: rxt_format.md §1.5, pattern_language.md §7.13 |
| F6, F12, F14 | the sentence on definitions narrowed; limits.md §3.10: 128 more bytes a level with the package on (measured: 210 levels on 128 KB, 250 without); register rows 3, 19, 46, 55 answered in span_row.md; the derivation arm says what stands in front of it |
| F8 | see the two lists below |
| F9 | the sentences in the spec, the guide and `--help`; `--explain` says the operators need the module and are not built |
| F10, F11 | a possessive is named as one; the `~` text says "at the very start of an operand of '&', before any option setting"; "that pcrec could not remove"; a comment at the flattening |
| F15 | one `pcrec_defwrap_of` for the two copies; the two walks use `PCREC_SPINE_EACH` |
| F17 | the two comments (refusals.tsv's header, features_opt_check part 7) |

**Cells.** 114 refusal texts (91 before), 48 cases in `resolver_check.c` (32 trees, 9 row 8 refusals, 5 records, 2 counted costs), 6 definition cases.
What a wrong tree would show is compared as a tree: `a$\Z&a`, `(^a)&.`, `(?>^a)&.`, the two chains longer than four, `a&(?i)b|c` with a caseless `c`.

**Rows.** Corrected: S4929 (removes the whole test: all 14 row 2 cases red), S4944 and S4947 (say they give the same evidence), S4949 (tests the
readers' tie). New, 12: S4955 record not rewritten; S4956 a call inside an operand; S4985 a callee inside an operand; S4986 two newlines; S4987 inner
flag lost; S4988 long chain; S4989 F5; S4990 F1; S4991 F2; S4992 F3; S4993 groups not entered; S4994 right shape read late.

## Checks run

Direct exit codes, at most 3 processes under `nice`.

| check | result |
|---|---|
| package off against 55732f402, 6,272 distinct corpus patterns, `--features all`, C, stderr and status: byte and utf8, each auto, dfa, vm | 0 moved in 37,632 comparisons |
| ten patterns with `&` or `~` as text, sets none, std1, all, same six arms | 0 moved in 180 |
| package on, 12,000 generated patterns with `&`, against dbbe2a8b7 | 0 accepted, 0 internal errors, 11,881 same |
| the 119 that differ | F2 48, F10 (the noun) 70, F3 1, none unexplained |
| compile cost, package off, 11 everyday patterns, byte and utf8, instructions, median of 5 | x1.00001 to x1.00055 |
| `make strict`, `test-core`, `test-bool-ops`, `test-reject`, `test-cpset-structure`, `test-registry`, `test-cli`, `test-spec` | rc 0 |
| `test-cloud-population`, `test-spec-history`, `test-doc-lint`, `test-claudemd-size`, `test-ci-shards`, `test-plan-lint`, summary lint | rc 0 |
| whole ledger: anchors (1,893 rows), AFTER names, reach arms and its self-test | rc 0 |
| 29 rows planted by hand in scratch copies (S4927 to S4929, S4941 to S4956, S4985 to S4994) | 29 red, every reach population met, control green after each worker |

I read the red lines of the 12 new rows and of S4929, S4943, S4947, S4949 and S4951: each is red for its header's reason.
S4944's red lines are identical to S4947's. For the other 11 rows I read only the counts.
S3709 was not planted here; it is in the cloud run.

## STATE AT HANDOFF

- The mech shard table is regenerated with the measured times (12 more rows); no `.rxt` block was added, so no corpus count moved.
- The generated patterns do not reach F5 (definitions) or the `~` text of F10; the section's cells do.
- Owed: the verdicts of cloud `test`, `recidentity` and `mechrows` (30 ids, S3709 included), branches `cloud/main/*/bool7bfix*`.
- The review's two guide lessons are accepted by main and are not written here; `resolver_check.c`'s header states the second for this suite.
- For U7d: a new pass that copies or drops nodes after the derivation must call `pcrec_span_record`, or the driver stops with the internal error.
