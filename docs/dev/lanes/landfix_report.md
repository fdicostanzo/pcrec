# landfix: the small landing fixes of reviews r291 and r292

## Summary
TASK A on lane/cpset2 (from lane/cpset), TASK B on lane/posmass2 (from lane/posmass), commit c8dc5c23c. Rulings file empty at every read. F5 is not built: filed as K205 (the next number named in wake.md). No S4923. No artifact byte can move from TASK A by construction (a counter, comments; no corpus sweep run here).

## Finding by finding
- r292 F1: FIXED. S4881's SAB_DESC and the Section 1f comment say only the shuffled cases go red.
- r292 F2: FIXED. pcrec_cpset_visit counts each fold link fold_link_in looks at into the cpset work record; Section 1f case "N caseless letters in a word" (under 8 steps per operation). Now: 10000 / 20000 steps over 5000 / 10000 operations (2 per operation). With d9526deee's fold.c and only the counter: 2946000 / 5892000, the case prints FAIL (run by extracting the case from the script). S4922 planted by hand: 46000 / 92000 (over 8). Its mech run is owed.
- r292 F3: FIXED, compile.c comment uses cpset.c's wording. F4: FIXED, parse.c adds "one step per interval".
- r292 F5: NOT BUILT, more than about ten lines with a witness. Measured, instructions:u of the whole refusal, n = 2000/4000/8000: disjoint classes 46M / 180M / 712M (quadratic, co_char_min 99% at 8000); control (?:a|ab) branches 1.4M / 2.3M / 4.2M. K205.
- r291 F1: FIXED on posmass2. Facts rows .*87.*78 req_whole_run 3738 by default and utf8 (new bin letter u in the table), sabotage S4917. With the cube order dropped both rows read 3837 (run_facts_checks.sh FAIL, facts-rep); unplanted: 22 cells, 24 checks passed, 0 failed. No source change.

## Checks run
Both trees: make strict rc 0; test-cloud-population checks (tests/ci/cloud_population.sh) all pass; mech shard table regenerated (cloud_reweight.sh mech); m6read_check_sab_anchors.py ok; check_sab_reach_arms.py --selftest green; VALIDATE_ONLY for S4922 S4881 S4884 (cpset2) and S4917 (posmass2). posmass2: run_facts_checks.sh green.

## STATE AT HANDOFF
Rulings applied: none (file empty). Owed, queued at prio 295, each chain waits job on job:
- cpset2 (in order): landfix-b20261222115719742589.build, landfix-b20261222115719742589.registry, landfix-b20261222115719742589.codegen, landfix-b20261222115719742589.resource, landfix-b20261222115719742589.mech (rows S4922 S4881 S4884).
- posmass2 (in order): landfix-b20261222115720744362.build, landfix-b20261222115720744362.registry, landfix-b20261222115720744362.codegen, landfix-b20261222115720744362.mech (row S4917).

---

# Earlier lane of the same name (kept unchanged below)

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
