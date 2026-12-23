# bool7d: unit U7d, patterns with `&` and `&~` compile to C and run

Lane bool7d (opus), 2026-12-23, branch lane/bool7d, cut from lane/landstack4 7e3ecda9b. Design: `docs/design/checkers/span_row.md`; build go D222.

## Summary

With `--features all,bool-ops` a pattern with `&` or `&~` now compiles to a DFA artifact and answers search, match, find-all and whole as libpcre2 does through a
callout: 0 wrong over 26,822 programs and 1,065,233 cases of the emitted C, all ten routes taken. The 23 working programs of the census compile, and give the answers
the design prints. A program over a limit is refused with a text that helps it; none names the VM. With the package off no artifact moved, in 37,914 compiles.
No abi change. Owed: the cloud runs named at the end.

## What was built

**The design's conditions, in its order.**

| condition | what was done | evidence |
|---|---|---|
| row 14 removed | the check and `PCREC_BOOL_BUILT` are gone; the registry says `built` for both rows | `runs.tsv`, 30 programs beside the refusals |
| routes counted | the emitted runs count ten stamps and are red on a zero; the family `route` takes the rare ones | S5101 |
| pages in the same change | pattern_language.md §7¶1, §7.13; limits.md §3.3.3¶3 (new), §3.3.4, §3.3.4a, §3.9¶4, §8.7; tuning.md §2.11, §2.32; the compliance index; the guide | test-registry, test-spec-history, test-doc-lint |
| tests that name row 14 | `span_check` asks that every program compiles; S4951 deleted; four rows that leaned on row 14 re-aimed | mech runs below |
| `--warn-emit-bytes`' advice | a DFA artifact's line says the size is tables, and names no unroll factor | S5100 |
| dead find-all retry | `reports_empty` reads the filters: `.*&..` has no retry machine, 15,720 bytes, the same as `.+&..` | S5092, S5093 |
| memory of many filters | a checker's scratch build is released once its tables are copied: 616 to 59 MB (320 filters), 1,228 to 111 MB (640) | S5094; ASan with the arena poisoned |
| UTF-8 in the limit tests | the password program builds in bytes and is refused in UTF-8 | `limits.tsv` |
| `pcrec_checker_bearing`'s reader | the driver: checkers in an attempt that says it has none is an internal error | S5091 |
| ladder exclusion, limit messages | overflow is refused under every `--engine`, from the one table `decline_kinds[]`, by a third advice column | `limits.tsv`, S5086 to S5089, S5095 |
| no `memo=hit` | a program built twice, whose retry machine would hit | S5090 |
| a lookbehind beside `&` past 16,384 cells | builds: the budget does not apply | `limits.tsv`, S5088 |

**Review items left to U7d.** r296 F3: the audit pairs row and route (10 rows, 24 cells). r296 F4: a route with no text is an internal error (S5096). r298 F6, F7: a refusal
about a definition's text names the definition (S5097). r298 F10, F11: rows 1, 4 and 10 give only advice that works where it is given (S5098, S5099, S5102). r298 F13: written down, not
changed: an exact mark in `landmark_ctx` that a filter or a `(?!b)` narrows is said so at the field; only a trace reads it. Flattening a chain of chains is linear: 50,000 operands under
240 groups 205 to 66 MB.

**What a user without the package can see.** Two things, neither in an artifact. The large-artifact warning of a DFA artifact has new words. The build trace
(`PCREC_DFA_BUILD_TRACE`) names the attempt machine's state limit `states-goto`, where it said `states`; one pin of `run_decline_pins.py` follows.

**Not done, written down.**
- Time of many equal filters: 320 take 1.9 s and 640 take 3.9 s, as before, since each is built again. One machine for equal filters would answer it.
- `x&(?:(?:a&b)&c)` is still refused by row 3: only `A&(?:B&C)` flattens inside a filter.
- `match_api.md` §6.3.3 and §8.2, `cli.md` §1.13, §1.15, §2.10 and `ir_listing.md` §1 are U7e's by the design, and still say nothing of `&`.

**For the spec-first author (D27).**
- Read `pattern_language.md` §7.13 and `limits.md` §3.3.3¶3; build with `--features all,bool-ops`. The spelling is provisional.
- Pass `--no-captures` where the pattern has a plain `(...)`; without it row 11 refuses.
- libpcre2 has no `&`. Judge `A&B` by hand, or by `A` with a callout after it that tests `B` as `\A(?:B)\z` on the stretch and fails to backtrack. The answer is the first stretch in `A`'s own
  preference order that every filter passes, not the longest.
- An operand's `^`, `$`, `\A`, `\z` read the stretch, never the subject. `$` also holds before one final newline of the stretch.
- An inline option inside an operand runs to the end of the group: in `a&(?i)b|c` the `c` is caseless.
- `core.md` writes predicates, not package syntax; its lines need translating, and `census_programs.tsv` shows how.

## Checks run

Direct exit codes, at most 3 processes under `nice`.

| check | result |
|---|---|
| package off against the base commit: 6,319 distinct corpus patterns, `--features all`, byte and utf8, each auto, dfa, vm | 0 artifacts, statuses or refusals moved in 37,914; 166 warnings reworded as above |
| `make test-span-check` (machines and emitted C, each family) | rc 0, 0 wrong; the emitted counts equal the machines' in every family |
| test-bool-ops under AddressSanitizer and LeakSanitizer, compiler with the arena poisoned, and generated C | rc 0, 58 passed; the memory check says it is not asked there |
| `make strict`, test-bool-ops (59), test-core, test-alloc, test-registry, test-codegen, test-lookaround, test-resource, test-cpset-structure, test-doc-lint, test-spec-history, test-cloud-population | rc 0 |
| test-cli, test-rxtsource, test-spec, test-size, test-ci-shards, test-claudemd-size, test-plan-lint | rc 0 |
| anchor check | rc 0 |

Two suites were red on the way: test-codegen (a compiler call of a new check without a time bound) and test-lookaround (the trace name above). Both fixed and run again.

**Rows**, each through the mech runner, all DETECTED:

| row | plant | red by |
|---|---|---|
| S5086 | an overflow falls back to the VM | limits |
| S5087 | the refusal reads the VM's advice | limits, `decline_refusal_check` |
| S5088 | the lookaround budget applies beside an `&` | limits, emitted `route` |
| S5089 | the table states' text is the common one | limits, `decline_refusal_check` |
| S5090 | the memo keeps machines with filters | the memo check |
| S5091 | `pcrec_checker_bearing` without its `&` clause | 47 checks |
| S5092, S5093 | the empty match read without filters; with the wrong polarity | the retry check; also wrong find-all answers |
| S5094 | a filter's build kept | the memory check |
| S5095, S5096 | an option advised that does not help; a route with no text | limits, `decline_refusal_check` |
| S5097 to S5099, S5102 | the definition not named; advice that is refused where it is given | definitions, refusals |
| S5100 | the unroll factor in a DFA's size warning | the warning check |
| S5101 | the family `route` left out | the pinned families and a route at zero |

S5090 was green at first: the program built twice had no machine that could hit. The check now asks one that also matches the empty text. S5091 first read as a plant that
does not compile, because the driver of an empty file had no types; `emit_check` now says that no program compiled.
Re-aimed and run again: S3861, S3996, S4924, S4926, S4953, S4985, S4987, S4988, S4991, S4992. S4947 lost a sentence of its comment only.

## STATE AT HANDOFF

- Built and committed; no rulings entry was written. S5103 to S5110 are unused. No new bug was found.
- OWED: none in the box queue. In the cloud, on the commit named in the handback: `cloud/main/test/bool7d`, `cloud/main/recidentity/bool7d`, `cloud/main/growth/bool7d`,
  `cloud/main/mechrows/bool7d.rows.*` (S5086 to S5102 and the ten re-aimed rows).
- Next: the D27 author's cases, the code round, U7e.
