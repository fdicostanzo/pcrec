# landfix — r188 F1-F6 on the landproof change

Lane landfix (sonnet), 2026-12-07, branch `lane/landfix` cut from `lane/landproof` a7cac0d66.
Brief: apply docs/dev/reviews/2026-12-07-r188-landproof.md F1-F6 as ruled (Manager rulings 1-4).

## Summary

F1-F6 applied. The assert is now one primitive read; S4412 re-aimed and still DETECTED; the doc
corrections are in. The default path is byte-identical (a refusal predicate only; `make test-codegen` green).

## Changes

- F1: `start_landing_assert_unseeded` (src/gen/emit_dfa.c) computes
  `seeded = dfa_start_from_context(fd) || dfa_needs_gseed(fd);`. Truth-table check against the old
  condition: `dfa_start_from_context` is `dfa_needs_seed || s0 != s1u[UPC_PLAIN] || pcrec_dfa_seed_rows > 1`
  and `dfa_needs_gseed` is the `s1g[u] != s1u[u]` loop, exactly the old three terms plus the loop.
- S4412: SAB_BEFORE2/AFTER2 re-aimed (the call swapped back to the old three-term hand copy). S4302's plant
  touches only the decline row, so it is unchanged.
- F2/F4: start_landing.md §2.4 paragraph, checkers.md `landing` witness row and LANDING-DELETE-OR-PROVE row,
  and the run_product_emit.sh comment now give the cause as a checker context byte outside the first-byte set
  (r188's sweep: `[ab](?:c(?<=bac)|)` and `[ax](?:c(?<=xac)|)` 0 wrong; `[ab](?:c(?<=xac)|)` 13,242;
  `[ab](?:c(?<=xyac)|)` 16,354); the `zxacb` cell answers 1,3 (libpcre2 2,3), not 0,2.
- F3: Lemma 1 qualified "on an UNPRIMED machine"; the §2.6 L3 row's "ASSERTED, Λ.1 implies it" removed (L3 is a
  conjunct on a primed machine); §8 (d) closed; the code comment's census scoped to unprimed machines.
- F5: "§2.4 below" now "§2.4 above". F6: "more than one row" reworded to "some start-index row past 0 starts an
  atom in a different state from row 0".

## Plants

Mech `bash tests/mech/run_sabotage_matrix.sh S4302 S4412` at 11a55c42a: both DETECTED,
`== mech run COMPLETE: 2 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0 ...)`.

## Runs

- Build, then `bash tests/lookaround/run_product_emit.sh`: 22 passed / 0 failed.
- `make test-codegen`: 0 failed, run_group 22/22.
- OWED: the branch `make test`, queued as box-queue job `200-landfix-b2026120713271596693.test` (perfrun, owner
  landfix). Expect no `*** [Makefile:N: test-X]` line; read with `scripts/verdict`.

## STATE AT HANDOFF

- STATE: delivered. Rulings file empty at every read; no R-n applied. Last code commit 11a55c42a.
- OWED: job `200-landfix-b2026120713271596693.test` (verdict unread).
- F7 not in this lane (ruled PLAN).

## Addendum (lane landfix2, 2026-12-07)

`make test-core` on the branch failed with one line: census row `start_landing_assert_unseeded` in tests/core/start_readers.tsv was stale after r188 F1 (the function now reads the start state only through `dfa_start_from_context(fd) || dfa_needs_gseed(fd)`). The census (tests/core/start_readers_check.py fact 1) lists only functions that read a start member DIRECTLY; other callers of the primitives (e.g. emit_dfa.c:6845, 9709) have no rows, so the convention is to delete, not re-aim. Row deleted (commit 042ae076d); the reads stay covered by the primitives' own SEED rows `dfa_start_from_context` (s0,s1u +pcrec_dfa_seed_rows) and `dfa_needs_gseed` (s1g,s1u). `make test-core` is green (PASS: start readers, 47 functions). OWED: job `200-landfix2-b202612071446401620553.test` (branch make test, verdict unread).
