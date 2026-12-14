# u3red: triage of the 11 red make-test stages on the lookaround default flip

Lane u3red (sonnet), branch lane/u3red cut from lane/u3fix 25bd598b1. Premise test
(`grep -cE '\*\*\* \[(Makefile:[0-9]+: )?test-' <log>`) printed 11. Every stage was rerun alone in the
worktree and reproduced red; main (301f6dc5d, scratch worktree u3red-main) was run for encoding-checks,
memfn-rank and partlayout: all green there.

## Red stages

| stage | class | evidence | fixed |
|---|---|---|---|
| test-vm | a | K110 rows: `-fno-long-lookaround-dfa` restores `(?<=...) at pattern offset N`; ir-listing 851a1cb9: deny restores line 18 | y |
| test-assertions | a | endvar identity: 95 lookaround patterns are DFA now; both compilers under the deny: 0 failed | y |
| test-premul-table | a | check reader misses `rx_<dir>_primed_seed_state`; `[cells]` sweeps an indexed reverse table | y |
| test-cpset-structure | a | one row (`(?<=foo)bar`) moved vm -> dfa; deny restores the old row | y |
| test-encoding-checks | a (DD12a(ii)) + b-candidate (DD12a(i)) | DD12a(ii): deny restores 3 entries; DD12a(i): one pattern, see Defect class | partial |
| test-startset | a | `(?<=ab)z\|\bw` RX_VM_RESEED: deny gives (adaptive, adaptive-dense) | y |
| test-cand-oracle | a | two witnesses; deny restores `adaptive-dense` and `BOUNDARY vm LOWER`; rerun rc 0 | y |
| test-memfn-rank | a | door-start_bytes 60 default, 70 under the deny (floor 61 -> 54) | y |
| test-compound | a | `--harness=product` was retired at bc59ecf30 (U3 step 4c); the K172 row still used it | y |
| test-partlayout | a | new writer `P_prime_fwd`; 72 population patterns left the compound layouts; rerun rc 0 | y |
| test-cloud-population | a | S4530 in no shard; `make cloud-reweight KIND=mech`; rerun passes | y |

The two presumptive (b) leads are NOT defects:
- The Segmentation fault at tests/code/run_code_tests.sh:561 is the deliberate control row "a segfaulting
  segment is not a trap (the control): exit 139" (the log line right after it is a PASS; SIGILL traps
  precede it, same shape). It is in the INLINE-C section and is not in any red stage.
- "internal error: compound part: engine: unstated" is the expected refusal text of the row
  `refused  compile of an unstated part` in tests/compound (the table prints the diagnostic it asserts).
  test-compound's one FAIL was the retired `--harness=product` row (`pcrec-harness` now answers
  "unknown option '--harness=product'", rc 1; main's still accepts it).

## Cause per stage

- test-vm: (1) six K110 rows (`ab(?<=ab)` and kin) asserted `engine_why` names the lookbehind; the DFA hosts
  it now, the stamp is empty (spec tuning.md §2.32 row 2: "a lookaround the row hosts is never itself named").
  (2) tests/codegen/manifests/ir_listing_baseline/851a1cb9.ir: `engine vm forced by:` was the lookbehind
  under `--engine=vm`; now `--engine=vm`. Re-aim: the six rows carry the deny; baseline line 18 edited
  (the listing is otherwise byte-identical).
- test-assertions: run_endvar_identity.sh. A DFA-hosted lookahead/lookbehind checker reads the subject end, so
  its machine interns the third (end) view although the pattern spells no `\z`; those patterns were VM
  artifacts where the view plays no part. Both compilers now run under the deny.
- test-premul-table: run_premul_table.sh. (1) The seed-table reader's name regex `rx_[a-z]+_seed_state`
  missed `rx_anchored_primed_seed_state` (new checker-product emission; dead -1 cells), so 209 anchored
  machines read as "indexed with no dead seed cell" ([bound]). (2) `[cells]` kept an artifact for its
  premultiplied forward table and swept its reverse table too, which can be indexed (dead primed seed).
- test-cpset-structure: the sample's one lookbehind row. RX_ENGINE "vm"->"dfa", RX_DFA_TABLE "mixed",
  RX_DFA_PREFILTER "handoff", the VM stamps gone, bytes 39374 -> 34269. Re-recorded, diff read.
- test-encoding-checks: DD12a(ii) `(?<=a{1,2})x` read 2 residual seam entries (floor 3): the DFA lookbehind
  emits no `fwd_step`; witnesses now compile under the deny. DD12a(i): see Defect class.
- test-startset: dfahat_checks.py `(?<=ab)z|\bw` (hybrid RESEED density row) compiles under the deny.
- test-cand-oracle: cand_oracle_witnesses.tsv `adaptive-dense` row and run_cand_oracle.sh's `\w{1,2}(?:(?=)|)$`
  BOUNDARY row, both lookahead hybrids before the flip.
- test-memfn-rank: population floor `door-start_bytes` (K35 floor, ~10% below its measure). Default 60, deny 70:
  ten door passes left the population with the lookarounds. Floor 54.
- test-compound: see above.
- test-partlayout: (1) writers.tsv had no row for `<p>_prime_<side>` (`static inline`, emit_dfa.c:7102):
  added A8. (2) 72 of 387 population patterns (all lookaround hybrids) are plain DFA artifacts with no
  compound parts, so the subject census fell 365 -> 315; subject facts are read under the deny (the
  attribute census stays on the DEFAULT artifact so new writers are still found).
- test-cloud-population: the branch added sabotage row S4530; the mech shard table regenerated.

## Defect class

No wrong answer, crash or internal error was found. One finding is a b-candidate, NOT fixed (needs a ruling):

- test-encoding-checks DD12a(i) (3 FAIL lines, one pattern): `(?:cat|bat)(?<=[cb]at|a{1,3}t)s` byte vs utf8
  now differ OUTSIDE the data-only bar. Repro: `build/pcrec --features all -e byte -p rx -o - --pattern P`
  vs `-e utf8`: byte stamps `RX_REQ_RUN "62617473@0/feffffff"` and emits `rx_mf1_ofsskip__body`; utf8 stamps
  `@3` and emits no `ofsskip__body`. Under `-fno-long-lookaround-dfa` both encodings agree (@3, body present),
  and on main both agree. Both lookbehind alternatives are ASCII, so an encoding-keyed run position and kit-row
  selection on the DFA-hosted lookbehind is unexplained; answers agree (`cats`, `bats` -> match 0 4 in all four
  builds). The K50 rule says a shape change the artifact does not announce is what the check exists to find, so I
  did not re-derive the manifest row (tests/codegen/manifests/k50_gate_refinement.txt:413, now STALE) or deny
  the population. Mechanism broken: dd12 / K50 "no encoding conditional on the hot path" (docs/testing.md
  DD12a; tests/codegen/CLAUDE.md). Sibling count: `grep -c '(?<[=!]' k50_gate_refinement.txt` = 6 lookaround
  rows already in the manifest; of the 13 undeclared rows 6 were reached and the 7th diverger is this one.
  Candidate K entry: "DFA-hosted lookbehind: byte/utf8 differ in REQ_RUN position and ofsskip kit row on an
  all-ASCII body". Class-level fix shape: find which of the two paths (the byte or the utf8 lookbehind width /
  run-offset derivation in the checker product's REQ_RUN placement) consults the encoding, make both read the
  body's byte width; then the K50 row re-derives away. The alternative ruling is "benign, declare it": a stamp
  the check's `form_moved` reads. Needs the owner of the checker product to choose.

Two points the manager should know although they are class (a): (1) the endvar re-aim hides the fact that a
DFA-hosted lookaround artifact is NOT byte-identical with and without the third view (inherent: the lookaround
needs the subject end); the gate's claim stays about `\z`-free patterns without a hosted lookaround. (2) The
checker-product's anchored/forward/reverse primed seed tables carry dead cells, so they are indexed ("mixed")
by the existing seed precondition; premul-table's [bound] is correct about that once its reader sees them.

## Fixes

One commit per stage on lane/u3red (message carries the deny-restores proof); files: tests/vm/run_vm_tests.sh,
tests/codegen/manifests/ir_listing_baseline/851a1cb9.ir, tests/codegen/run_endvar_identity.sh,
tests/codegen/run_premul_table.sh, tests/codegen/run_cpset_structure.sh, tests/codegen/manifests/m5_stage1_stamps.tsv,
tests/codegen/run_encoding_checks.sh, tests/startset/dfahat_checks.py, tests/codegen/run_cand_oracle.sh,
tests/codegen/cand_oracle_witnesses.tsv, tests/memfn/rank_check.py, tests/compound/run_shell_checks.sh,
tests/partlayout/writers.tsv, tests/partlayout/run_partlayout.py, tests/ci/cloud_mech_shards.tsv. No src/,
cli/, lib/, memfn/src/ edit; no `.rxt` file touched (no pin regen owed).

## Checks run

Standalone reruns in this worktree (build/ built from lane/u3red): see the per-stage table. After the fixes:
`make test-vm`, `test-assertions`, `test-startset`, `test-compound`, `test-cpset-structure` rc 0 (make stage reruns on
the committed tree); `bash tests/codegen/run_premul_table.sh` rc 0 (checks failed 0); `make test-cand-oracle`,
`test-partlayout`, `test-memfn-rank`, `test-cloud-population` rc 0 / PASS; `bash tests/codegen/run_encoding_checks.sh`:
DD12a(ii) green, DD12a(i) 3 FAIL lines (the one pattern above), 12 passed / 3 failed. Not run: the full `make test`
(owed to the manager), `make strict`.

## Owed runs

None queued by this lane. The manager queues the full `make test` after reading this report; the one
expected remaining red is test-encoding-checks DD12a(i) until the ruling above.

## STATE AT HANDOFF

Last ruling applied: none (docs/dev/lanes/u3red_rulings.md was empty at every checkpoint, last read just
before this report). Worktree worktrees/u3red-main (a scratch of main) is removed with
`scripts/wtprune --apply --force u3red-main` at the end.

OWED: none
