# u2e2b3cfix report: r172 fixes on U2e-2 step (c) (2026-12-04, lane u2e2b3cfix, sonnet)

Branch lane/u2e2b3cfix, cut from lane/u2e2b3c 7b3383abe. Review r172's Manager rulings 1-4 applied; IDENTITY-3/4 NOT done (they are the (b) lane's remodels). Default emitted bytes do not move; abi stays 113.

PREMISE TEST (unmodified branch, recorded before the fixes): CHECKS-1's V2 plant (`att_record`: `if (!avk->dist || cell == 1)` -> `if (1)`), built from a 7b3383abe archive: `run_product_emit.sh` RED (`checks passed: 10, failed: 3`; `product_value.rxt: passed 57 failed 2`, `'^a(?=bc)' carries no accept_value - 1...`). IDENTITY-2's V1 plant (`acc_kind_checked` firing on `avk_tagged(d)` alone) on the same archive: `(\s+)$` rc 0 and `([^/]+)$` rc 0 (the check is never asked of a reverse-only tagged walk).

## Fixes

1. CHECKS-1: sabotage row S4120 (tests/mech/sabotages/S4120_attempt_record_drops_distance.sh), the V2 edit, witness `^a(?=bc)`/`abc` (`0 3` vs `0 1`), suite `prodemit`. REACH is an artifact delta: `last_accept_position = scan_position - 2;` is in the unplanted `^a(?=bc)` artifact and absent from the planted one. DRILLED on an archive of the delivered HEAD: unplanted `checks passed: 12, failed: 0`; planted `passed: 10, failed: 3` (the same three lines as the premise). The atom key of (VIEW, atom) is named UNWITNESSED in checkers.md with the critic's trigger (Docs 4).
2. CENSUS-1: run_product_emit.sh's MATCHES table gained `bar(?=baz)`/`barbaz`/0 -> 3, `abcd\b|ab(?=cd)d*`/`abcda`/0 -> 2 and `x(?=y{300})`/`x`+300 `y`/0 -> 1 (the scan-edge chain's `forward_accept_value = 301u` record in `rx_match`). Because a `|` pattern cannot sit in the middle of a `|`-separated row, the row format is now `file|subject|startpos|end|pattern` (pattern last, as DEADSTART's); the 15 existing rows were reordered mechanically, and `_match` compiles under `--features all` (`\b` needs more than `lookaround`). Run: `bash tests/lookaround/run_product_emit.sh` -> `_match: 18 cells answer libpcre2's`, `checks passed: 12, failed: 0`. The chain row's witness is named in checkers.md's census table (Docs 3).
3. IDENTITY-1: `acc_cell_type` (src/gen/emit_dfa.c) asks `acc_kind_of(d)` ONCE per machine and evaluates each cell once (was: the kind re-asked per cell through `acc_cell`/`accw_cell`, the winning cell twice). instructions:u, `taskset -c 7`, least of 3, `--max-emit-bytes=100000000`, 1,000 / 2,000 random words of 4-9 letters: before 4,033,651,234 / 5,842,076,631, after 4,019,623,685 / 5,824,058,649 (-0.35% / -0.31%). perf of the 1,000-word compile after: `acc_cell_type` 0.05%, `avk_tagged` 0.07%, `avk_cell_accept` 0.27% (the cell derivation itself, inherent), against the critic's 0.80% for the four before. I did NOT cache the element type on the machine: a cache would need a mutable field on a `const Dfa` (or a new IR fact) for a per-call cost that is now one cell derivation per cell, 4-6 calls per artifact; judged not worth a new field (say so if (b)/(d) make it worth it, they add work on the same tables). No answer moves: emitted C byte-identical (Gates).
4. IDENTITY-2: the non-combined rule is asserted ONCE per machine in src/ir/dfa.c, right after `facts.dist_accepts` is derived (`DFA_INVARIANT(cx, !(d->tagged && d->facts.dist_accepts), ...)`), both directions, off the emitter. `acc_kind_checked` is deleted and its two callers (`dfa_form_derive`, `emit_attempt`) read `acc_kind_of`; the table comment names the new home. Sabotage row S4121 (tests/mech/sabotages/S4121_tagged_nonbinding_check_asked_everywhere.sh): the V1 shape in the new home (the assertion fires on every tagged machine), suite `endmark` (b3_rows.rxt compiles `(\s+)$` and `([^/]+)$`), REACH = both witnesses compile on the unplanted tree to a tagged reverse walk (`__builtin_ctz(revend_dist)`, printed twice). DRILLED on an archive of HEAD: planted `(\s+)$` -> rc 1 `internal error: a machine is both tagged (B3) and dist_accepts ...`; `run_b3_checks.sh` planted `checks passed: 20, failed: 26`. Memory: DFA_INVARIANT is the file's own `pcrec_ctx_fail` path (one `setjmp`, `compile_driver`'s; Job/arena owned), so no new allocation and no new setjmp path; no goto added.
5. DEADSTART-1/CHECKS-2 (KEEP): S4063's and S4080's headers now say they guard the never-narrower bound as a TEXT pin (the artifact carries RECOVER's dead-entry statement); the stale SEGV/dead-sentinel witness text is removed.

## Docs

1. ANSWERS-1/2: docs/design/checkers.md (c) "Reverse record: the MIN rule" gains the interim-move sentence (two classes, the five witnesses with libpcre2's answers, ~6,100 cells, lever-only), and gate item 3a's after-(b) list gains `(?<=b{3})b+`/`bbbbbbb`/3 -> `3 7`, `(?<=[a-z]{2})[a-z]+`/`aaaaa`/2 -> `2 5`, `(?<!ab)c+\d{4}`/`cc1111`/0 -> `0 6`; its after-(d) list gains `(?<!ab)c+`/`cc`/0 -> `0 2`, `(?<!b\n)c*$`/`c`/0 -> `0 1`. Every expectation re-derived with python3 `re` (it agrees with the review's libpcre2 figures).
2. CENSUS-2: the census paragraph says the grep is blind to the sites (c) added (the ONE decode and the MIN arms print through `f->dir->recv`/`f->accv`), names the role grep (21 hits) as the instrument, and corrects "five of the ten" to seven (the 11th record is the wide read).
3. CENSUS-1: the census table's chain row names `x(?=y{300})` as the forward chain's witness and the MATCHES net.
4. CHECKS-1: the attempt paragraph carries the atom half of the (VIEW, atom) key as UNWITNESSED with its trigger (the first ENG_ATTEMPT host whose EOL view under the newline atom accepts at a different distance from its plain view); gate item 7's `att_record` plant names S4090 (wide read) and S4120 (the distance).
5. DEADSTART-1: "(a) PRIME" and gate item 7 carry the corrected sentence (the DEADSTART hosts did NOT move to DEADCOST; the test is KEPT; unreachable, 0 dead entries over 18.9M cases; S4063/S4080 pin the never-narrower bound as text).
6. DEADSTART-2: run_product_emit.sh's DEADSTART header cites K176's "SINCE (c)" as the proof (not the denied lane report) and calls the nine cells a regression guard.
7. CHECKS-3: S4093's header records that its net is LOUD only under tests/harness/run.sh's default `-Werror` GENCFLAGS and silent under `make asan/ubsan/san`.

## Gates

Run locally (niced, -j2):
- `make strict`: clean.
- `bash tests/lookaround/run_product_emit.sh` (PCREC=build/pcrec): `checks passed: 12, failed: 0`.
- `python3 scripts/m6read_check_sab_anchors.py`: all anchors resolve, runner plant twins pass; `VALIDATE_ONLY=1 ... run_sabotage_matrix.sh S4120 S4121`: 2 definitions valid.
- Default byte identity (quick): the crafted rev-end pairs, the heavy rows and the witnesses (21 patterns) x {default, -i, --engine=vm}, `--features all`, lane tip 7b3383abe's binary vs this build: 63 compiles, 0 DIFF (C, header, stderr).
- Sabotage drills: S4120 and S4121 as above (red on plant, green unplanted).
- test-codegen: started locally; its verdict is in the queued `make test` (the box was held by `360-u2e2b3c-test`, so make test-core/-lookaround/-memfn-arch/-compound were not run separately).

OWED: 370 (make test), 371 (mech rows + REACH_ONLY), 372 (full emit_sweep vs 7b3383abe; patterns file = the lane's crafted pairs + heavy rows + the four fix witnesses). See STATE AT HANDOFF.

## STATE AT HANDOFF

- Branch lane/u2e2b3cfix at the commit carrying this report (WIP commits before it). Rulings file: last R-n applied: none (the rulings file was empty at launch and at every checkpoint; r172's Manager rulings 1-4 applied as briefed).
- Owed, queued (niced; `bash -n` and `--dry-run` passed; scripts in `/var/tmp/pcrec-pcrec/scratch/u2e2b3cfix/jobs/`):
  - `370-u2e2b3cfix-test`: make test.
  - `371-u2e2b3cfix-mech`: S4120 S4121 S4063 S4080 S4093, then REACH_ONLY on S4085-S4093, S4001, S881, S887, S4063, S4080, S4081, S4120, S4121.
  - `372-u2e2b3cfix-sweep`: emit_sweep vs 7b3383abe (scratch `base/pcrec` = the lane tip's binary), all streams with dumps. 0 movers expected.
- Not verified here: make test as a whole; the full corpus identity; the mech REACH_ONLY on the touched rows.
- NOT done by design: IDENTITY-3/4 (the (b) lane's REMODELS FIRST), the closure critic (manager's step 7).
- Scratch: `/var/tmp/pcrec-pcrec/scratch/u2e2b3cfix/` (base binary, premise and drill trees `prem/`, `drill/`, measure script `meas.sh`).
