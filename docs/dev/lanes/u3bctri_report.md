# u3bctri report: triage of the red make test on lane/u3bc (3aeeaa352, abi 115)

## Summary
All 9 red sections are classes (a)/(b): tests that read a public entry's name
or byte count, which 3d-C legitimately moved (one private body `<prefix>__<name>`
plus public forwarders). No class (c) defect found. Counts: (a) 8, (b) 1, (c) 0.

DEFECT CLASS (D203): a reader keyed on the public entry name (or its byte count) now reads
a one-line forwarder. Sibling readers found by grep: run_anchored_match.sh (3 extractors),
run_presence.sh (1 list), run_encoding_checks.sh (2 regexes + the head), run_code_tests.sh
(1 witness), writers.tsv (2 rows). A checker mis-parse (scratch_builder_check) is a second,
separate class: a continuation-line pointer parameter was read as a declaration.

## Per-section diagnosis
- test-resource (a): `a{5,25000}` rung pin 767195 -> 768067 (+872).
- test-anchored-match (a): extractors read `rx_match`/`rx_match_caps`/`rx_search`, now forwarders (so its negative checks were reading an empty body); now `rx__match`, `rx__match_caps`, `rx__search`.
- test-cpset-structure (a): 12 EMITTED_BYTES manifest rows +869..+872, nothing else moved.
- test-core (a, checker): scratch_builder_check read `StrBuf *c, ...` on the continuation line of fwd_own's new multi-line head as a file-scope declaration; fixed in the checker (the code is sound).
- test-code (a): artifact-as-callout witness `oc_match` -> `oc__match` (public one is a `jmp` forwarder).
- test-encoding-checks (a): the DD12a twin normalizer did not know `rx__search`/`rx__search_run` heads and kept the byte side's lone `static` line.
- test-memfn-finder (a): run_presence body list lacked `rx__search_in`/`rx__search`.
- test-partlayout (a): writers.tsv lacked private `P__search` and `P__next` noclone rows.
- test-cloud-population (b): `make cloud-reweight KIND=mech` (S4453 was in no shard).

## Fixes
One commit per section on lane/u3bc (git log, prefix `u3bctri`). Each section re-run alone
(nice, -j2) green; results in STATE AT HANDOFF.

## STATE AT HANDOFF
All 9 sections re-run alone, each green (rc=0): resource, anchored-match, cpset-structure, core, code, encoding-checks, memfn-finder, partlayout, cloud-population.
Final full make test OWED: job 200-main-u3bctri-test (queued by this lane).
