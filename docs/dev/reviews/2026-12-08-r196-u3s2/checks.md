# CRITIC checks: u3s2 (r196)

## Findings

### CHECKS-1 CONFIRMED (maintenance/contract: `make test` RED) -- S3953's deletion breaks `scripts/check_sab_reach_arms.py --selftest`, so `make test-codegen` [REACHARM] goes red
The [REACHARM] self-test builds both of its controls by copying tests/mech and then `open()`ing
`tests/mech/sabotages/S3953_lever_listed_unmarked.sh` (scripts/check_sab_reach_arms.py `selftest()`, the `row = ...S3953...` line)
and rewriting its `SAB_SUITES="axesreg"`. The subject deletes that file and leaves the script untouched.
Repro (read-only, light): `( cd /home/pcrec/projects/pcrec/worktrees/crit-u3s2 && TMPDIR=<scratch> python3 -I scripts/check_sab_reach_arms.py --selftest )`
-> `FileNotFoundError: ... tests/mech/sabotages/S3953_lever_listed_unmarked.sh`, rc=1. The same command on BASE
(`/var/tmp/pcrec-pcrec/scratch/crit-u3s2/base`) prints both controls `red (good)`, `reach-arm lint: green`, rc=0.
tests/codegen/run_codegen_tests.sh's [REACHARM] block runs `--selftest` and `bad`s on a non-zero rc
("check_sab_reach_arms.py --selftest is red"), so `make test-codegen` (and so `make test`) is RED at the subject.
The charter's retirement list (checkers.md Step 2, "THE REGISTRY'S READERS OF THE REPLACED CELL") named the arm, S3953 and
the spec rows, but not this READER of the S3953 FILE (a reader by file path, not by the cell); the lane's grep for readers
missed it. Fix shape: re-point both controls at a surviving row whose SAB_SUITES is one arm that runs its REACH_POP script
(e.g. S3898: `SAB_SUITES="core"`, REACH_POP `tests/core/run_core_tests.sh`; control 1 = move it to an arm that never runs
run_core_tests.sh), or carry the control row's text inline in the script so it stops depending on a live row (the general
form: a self-test control must not read a production row by name). Sibling sites by grep: `S3953` also stands in
tests/ci/cloud_mech_shards.tsv (see CHECKS-2), tests/mech/CLAUDE.md, tests/mech/run_sabotage_matrix.sh comments,
docs/testing.md and run_codegen_tests.sh comments (history text, harmless). Effort: small. Blast radius: every `make test`
on the branch (and main after landing) until fixed; the lane's "make test GREEN" claim, if made, was not of this tree.

### CHECKS-2 CONFIRMED (maintenance: `make test` RED, section test-cloud-population) -- tests/ci/cloud_mech_shards.tsv not regenerated: S3953 EXTRA, S4423/S4424 DROPPED
The subject adds S4423, S4424 and deletes S3953 but leaves tests/ci/cloud_mech_shards.tsv (row `S3953 44 95.7 ...`, no S4423/S4424
row). Repro (text-only, ~7 s): `( cd /home/pcrec/projects/pcrec/worktrees/crit-u3s2 && PCREC_TMPDIR=<scratch> bash tests/ci/cloud_population.sh )`
-> `FAIL: kind mech ... DROPPED (in no shard): S4423 / DROPPED (in no shard): S4424 / EXTRA (no such sabotage on disk): S3953`, rc=1
(kinds axes/ubsan/asan PASS). cloud_population.sh is `make test-cloud-population`, a TEST_SECTIONS member, so `make test` is RED
on a second section besides CHECKS-1; in the cloud mech run the two new deny/yield plants would run in no shard (the deny's
"only binding" never run by the cloud matrix). The charter's step 2 names the AXES table row (landed, and the axes kind PASSes)
but not the mech table; the house fix is the one the FAIL prints: `make cloud-reweight KIND=mech`, committed. Effort: trivial.
Blast radius: make test, the cloud mech kind.

### CHECKS-3 CONFIRMED (maintenance/design: a column with no reader, no binding) -- `PcrecLookRow.lever` lost its only reader; the column is now dead data
At BASE the only reader of `pcrec_look_rows[i].lever` was src/dump/axes_dump.c's `harness-only:--harness=%s` cell (with
`pcrec_harness_lever_name`). The subject deletes both, so `grep -rn '\.lever\b\|->lever\b' src cli` at SUBJECT finds NO reader of
the column (the matches are tests/memfn/d27_frame.c's unrelated `k->lever`). The row's admission reads the lever LITERALLY in
`t3_product_applies` (src/parse/ctxnode.c, `pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_PRODUCT)`), not the row's cell.
Consequences: (1) a plant `LEVER_PRODUCT,` -> `LEVER_NONE,` in row 2's data cell (or any value) changes no compile and no
`--list-axes` byte: no check can see it (learnings §3: an unbound fact); (2) internal.h's new comment on the field still says
"A lever row admits only when its lever is on" as if the cell gated it; (3) tests/core/harness_levers_check.py's dead-lever arm
stays green only because ctxnode.c names LEVER_PRODUCT in the applies function, so it cannot see this. The step-2 change made
the column dead (it removed the reader). Fix shape (either): have `look_row_admits` read the gate from the column
(`if (r->lever && !pcrec_harness_lever_on(pcrec_harness_of(cx), r->lever)) return false;`, dropping the literal from
`t3_product_applies`: one home for the gate, which also makes 4a's "the gate is t3_product_applies" edit a data edit), or delete
the column and its comment until 4c. Effort: small. Blast radius: none today (no behaviour), a misleading table column at 4a.
Note: checkers.md step 4a already says "THE ADMISSION GATE IS `t3_product_applies` ... not the row's" -- so the design knows the
cell is not the gate; the finding is that the cell is now read by NOTHING and its comment says otherwise.

### CHECKS-4 CONFIRMED (contract-of-the-step / maintenance) -- the two D27 two-arm "lever vs default" files are not re-aimed, and nothing at the subject marks them owed
R-1 (c) classification of `git grep -l -- 'harness=product' -- tests scripts` at SUBJECT (73 files: 49 sabotage rows + 24 others):
TWO-ARM lever-vs-default, RE-AIMED: run_core_tests.sh (attempt-look, decline-set `denied` row, island (b), lever-off -> lever-deny),
run_product_record.sh (control arm). TWO-ARM, NOT RE-AIMED: tests/checkers_d27/gen.py (`for mode in ("lever", "default")`;
`facts_cols`/`facts_of`: `["--harness=product"] if mode == "lever" else []`; P8-can and W3.5 read `"default"` as the VM side) and
tests/checkers_d27/lib.py (`compile_case(... mode)`: `if mode == "lever": cmd.append("--harness=product")`), run by `make test`
(Makefile `test-checkers-d27`). ONE-ARM lever (no change needed): run_product_emit.sh LEVERS/state-count/CHKBUILDS,
run_lookaround_diff.sh LOOK_FLAGS, product_*.rxt/.gen.py headers, product_state_count.tsv, the 46 lever-REACH sabotage rows.
OTHER: run_axes.sh INTERNAL_ARMS (an answer-identity arm vs default; becomes default-vs-default at 4a, the new deny job covers the
other direction), cloud_axes_shards.tsv, start_readers.tsv / CLAUDE.md / run_registry_tests.sh (text).
The charter (checkers.md Step 2, the "68 reader files" bullet) says the two D27 files "are re-aimed AT THIS STEP by the D27 lane of
step 0(a), which delivers BOTH edits"; the subject carries neither (last touch 82f8532f0, 2026-12-06), and plan.md at 5420f4494 still
lists "step 0(a) re-count lane" as pending. This is by the charter's own division of labour (the U3 builder edits neither), so it is
not the lane's defect, but step 2's own completion condition is not met by this landing alone and no artifact at the subject (no
plan line, no TODO in the files) carries the debt. Failure at 4a if forgotten: the `default` mode silently becomes the product
route, and P8-can/W3.5 cells that mean "the VM default" read the product (answer-equal by design, so likely green: a silent
loss of the VM side, not a red). Fix: a plan.md line on step 2 (or step 4a's gate) naming the D27 delivery as owed. Effort: trivial.

### CHECKS-5 CONFIRMED (maintenance, nit) -- S4423's plant is the BROAD form (both rows' denies), not the charter's "deny test skipped for row 2's column"; V1 is the faithful form
S4423 AFTER = `if (0 && r->deny && ...)`, which also kills row 1's `-fno-ctx-node`: at plant:S4423, `BIN=pcrec kit/run.sh emit plant:S4423 ... '(?<=a)b' -fno-ctx-node`
-> `RX_ENGINE "dfa"` (subject and V1: `"vm"`). So its own header's claim holds (the ctx-node suites' -fno-ctx-node legs see it:
tests/ucp/run_ctxnode_tests.sh `got_den`, registry_check.c's `eng_refuses_by_name`), and the mech row would read DETECTED even if
the core lever-deny witness died, if SAB_SUITES ever widens. Today SAB_SUITES="core" and run_core_tests.sh has no `-fno-ctx-node`
leg, so in the matrix the core kill IS the lever-deny row (replicated: V1 -> `lever-deny RED: RX_ENGINE "dfa"`). The charter's
words: "`look_row_admits`' deny test skipped for row 2's column". Fix: take V1's AFTER (`r->deny != PCREC_NO_LONG_LOOKAROUND_DFA &&`),
so the row plants exactly the deny it names (learnings §3: a plant broader than its description proves something weaker).
Effort: trivial. Blast radius: none today.

### CHECKS-6 CONFIRMED (doc) -- two CLAUDE.md lines still describe the retired lever-vs-default arms
tests/lookaround/CLAUDE.md, the run_product_record.sh entry: "a no-lever control prints none" (the control is now lever + deny).
tests/core/CLAUDE.md, the harness_levers_check.py entry: "`attempt-look` section (R2): 11 shapes x 2 engines byte-identical with and
without `--harness=product`" (now lever vs lever + deny; the same line's later U3-step-2 clause says so, so the line contradicts
itself). Effort: trivial.

## PROBED-AND-HELD

- (a) PLANT KILLS, the core lever-leg witness replicated by hand ($HARN/$PUB = each plant's own build/pcrec-harness / build/pcrec;
  script checks/witness.sh; 8 trees x 2 blocks x 2 compiles = 32): subject lever-deny GREEN, lever-pf GREEN.
  S4423: lever-deny RED (`RX_ENGINE "dfa"`), lever-pf green. S4424: lever-deny green, lever-pf RED (the -fprefilter refusal).
  S3898: lever-deny RED (the PUB reference is now a DFA artifact, cmp fails; got = vm). S126: both RED. V1: lever-deny RED.
  V2: lever-pf RED. V3: lever-deny RED. Every plant is seen by its named witness.
- Other `make test` witnesses per plant (replicated single compiles): V1 and V3 also turn island-exclusion (b) red (the refusal text
  gone, rc 1, match 0) and the decline-set `denied` row red (`RX_ENGINE "dfa"`, no `revend_dist`); V3 also changes `--list-axes`
  row 2 (deny macro/bit/cli_flag cells empty: the registry's 251 pin and bit-58 checks see it). run_product_record.sh's control arm
  would see V1/V3 too (not run: it builds a traced compiler via make). V2 (yields_to DATA cell zeroed) is seen ONLY by lever-pf
  (no --list-axes byte moves: the applies text is static), as S4424's header says. S4423 is additionally seen by the ctx-node legs
  (CHECKS-5).
- Classification, public binary vs subject (`BIN=pcrec kit cmp`, 7 plants x 3 patterns x 4 flag sets = 84 cmp = 168 compiles;
  rc-1/rc-1 pairs read DIFFER only because both have no file, discounted): V1, V2, V3, S4424: SAME on every default/public compile
  (the deny and the yield are lever-only today: SILENT to the public binary by design, LOUD in the lever witnesses). S4423: LOUD
  (`(?<=a)b -fno-ctx-node` moves). S3898: LOUD (defaults move to DFA; the deny restores `(?<=ab)c` to IDENTICAL). S126: LOUD.
- SAB_REACH on plant vs clean (checks/reach1.sh, the matrix's own executor shape): S4423 REACH ok on subject, MISS on S4423/V1/V3,
  ok on V2; S4424 REACH ok on subject, MISS on S4424/V2, ok on V1/V3. Each REACH tells its plant from the clean tree. S3898 is
  REACH_POP `run_core_tests.sh|lever-deny|1` (the block exists, 1 hit); S126 has no SAB_REACH.
- (b)(2) the 13 re-aimed REACH rows + S4423/S4424 on the clean subject and a reachsim-style fake flip tree (15 x 2 probes): all 30 ok.
  Each re-aimed probe still compiles the site its SAB_DESC names on the VM route today (the deny is a no-op without the lever).
  The rows' WITNESS suites do not carry the deny (ruled: step 4's survivor count); simulated, their witness patterns move to
  `RX_ENGINE "dfa"` under the lever (`(?<=é)x -e utf8`, ` (?=[a-z][a-z])`, `[a-z](?=[a-z][a-z]) -e utf8`, `bar(?=baz)`, `(?=ab)`),
  so at 4a those witnesses go RED on their stamp greps (loud, not silent): consistent with R-1.
- reachsim.sh's selector `\(\?(<?[=!*])`: of 783 rows with SAB_REACH, 173 selected; a grep of the other 610 for alpha spellings
  (`(*pla`, `(*plb`, `(*nla`, `(*nlb`, `(*positive_look`, `(*negative_look`, `(*napla`) and for indirect patterns (.rxt reads,
  printf, `$(`) found no lookaround probe the selector misses (the indirect ones are `\b`, callout, findings and kitproof probes).
- (b)(1) `pcrec_harness_lever_name`: no reader left anywhere. `harness-only` in docs/spec: only tuning.md §2.32 row 2's lever cell,
  which keeps the marker; replicated run_lever_fence.sh (c) `mentions()` greps on SUBJECT: empty (passes). registry.md §6 `cli_flag`
  and §7¶5 no longer describe the arm. `python3 -I scripts/m6read_check_sab_anchors.py`: rc 0. `tests/core/harness_levers_check.py`:
  PASS (LEVER_PRODUCT keeps its reader, ctxnode.c `t3_product_applies`). `scripts/check_sab_reach_arms.py` (lint): green, 273 rows
  (BASE 274: S3953 gone); its --selftest: CHECKS-1.
- (b)(4) cloud_axes_shards.tsv's new row `-fno-long-lookaround-dfa 20 387`: `tests/ci/cloud_population.sh` kind axes PASS
  ("20 shards ... 128 jobs and 34 passes exactly once"), so the spelling is the one run_axes.sh derives from `--list-axes`; same
  shard as `--harness=product`, weight 387 = that row's. (Its weight_source text reads "ESTIMATE-median-default", not "the lever's
  basis"; same number, cosmetic.)
- Row 1's `-fprefilter` refusal (`(?<=a)b -fprefilter` rc 1) is BASE behaviour too, and declared by the charter (row 1 yields_to 0).
- Compile budget used: about 330 of 600.

## End

CRITIC COMPLETE
