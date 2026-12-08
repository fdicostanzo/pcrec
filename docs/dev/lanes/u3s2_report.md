# u3s2 — [CHECKERS] U3 build step 2: the deny, row 2's `-fprefilter` yield, the re-aims

Lane u3s2 (opus), 2026-12-08, branch `lane/u3s2` from main fedd02745.
Charter: docs/design/checkers.md "U3: the default flip" (REVISION 11.1),
Step 2, with the owner's rulings D206 (deny PUBLIC, spelled
`-fno-long-lookaround-dfa`, row 2 only). Rulings file `u3s2_rulings.md`: R-1
(manager, 2026-12-08) applied; it confirmed this lane's reading of the
re-aims.

## Summary

Premise test held: bit 58 was free in lib/pcrec.h (59-63 stay free), and
checkers.md carries D206's ruling block ("The owner's questions").

1. **The deny.** `PCREC_NO_LONG_LOOKAROUND_DFA` is bit 58, with its
   axes.def row. It is row 2's `deny` cell in `pcrec_look_rows[]`
   (src/parse/ctxnode.c). It is masked out of `rx_info.flags` like every
   answer-identical axis. Today it is a default no-op: row 2 still needs
   its test-only lever.
2. **The yield.** `PcrecLookRow` gains a `yields_to` column. It holds a
   flag key under which the row is transparent, exactly as under its deny.
   `look_row_admits` reads it beside the deny. Row 2 holds
   `PCREC_FORCE_PREFILTER`; rows 1 and 3 hold 0. Row 2's applies text
   gains "; `-fprefilter` denies it as its deny does", word for word in
   tuning.md §2.32 row 2.
3. **`--list-axes` row 2** now prints the deny's macro, bit and spelling.
   `emit_kind_row` already gave a deny bit precedence over a literal. The
   lever text producer (axes_dump.c) and the accessor only it read
   (`pcrec_harness_lever_name`) are deleted.
4. **Spec (D80).**
   - tuning.md: §2.57 with the `(bit 58)` heading, its TOC, summary-table
     and flags-table rows, the §2.32 row 2 cells, §2.32¶2, and §2.5¶11.
   - registry.md: §6's `cli_flag` row and §7¶5. The `harness-only:` value
     and arm are retired (PUBLIC).
5. **Registry.**
   - axes_registry_check.sh's `harness-only:*` arm is retired.
   - S3953 is deleted; the producer it planted is gone.
   - The pin moves 249 -> 251, measured: −1 harness-only check, +3
     (macro/bit, the cli flag RUN on build/pcrec, the `(bit 58)` heading).
6. **Cloud.** cloud_axes_shards.tsv gains the deny's job (shard 20,
   weight 387, the lever row's basis). `cloud_axes_check.sh`: PASS, 20
   shards run the unsplit sweep's 128 jobs and 34 passes exactly once.
   `run_axes.sh` derives the job from `--list-axes`, so it needs no edit.
   `AXES_PLAN` shows `plan-job -fno-long-lookaround-dfa (..., bit 58)`.
7. **Sabotage.**
   - S4423: row 2's deny ignored.
   - S4424: the yield ignored.
   - Each is killed by a new row in run_core_tests.sh's lever leg:
     - the deny row: `(?<=ab)c` under the lever plus the deny gives
       `RX_ENGINE "vm"` with today's WHY, `cmp`-equal to `pcrec`'s default
       artifact;
     - the yield row: `(?<=ab)c` under the lever plus `-fprefilter`
       compiles, `cmp`-equal to `pcrec -fprefilter`.
   - The design's `S<next>`: S4415-S4422 are taken by run_product_emit.sh's
     runner plants (m6read_check_sab_anchors.py flagged the collision), so
     the rows are S4423/S4424. The highest id on main and in every worktree
     was S4422.
8. **Re-aims.** See "Re-aims" below.

**Design notes (STOP RULE: reported, not redesigned):**

- **THE INVOCATIONS' `-fprefilter` half cannot see the yield.** The design
  says the `-fprefilter` half is "the SAME pair" (lever + deny vs base).
  Under the deny, row 2 is already transparent, so that pair is identical
  whether or not the yield exists. The binding sentence beside it says
  "lever + `-fprefilter` == today's `-fprefilter`". I ran both:
  - **B**: the literal pair, streams 1-2 plus stream 7;
  - **B2**: a LEVER-ONLY wrapper with `--extra=-fprefilter`, streams 1-2.
    This is the run that binds the yield.

  Stream 7 cannot use the lever-only wrapper. Its base arm (no flag) moves
  under the lever: `--emit-ir` refuses on a pattern that wins the DFA.
- **"the ~60 suite rows (6.3's) that mean the VM path gain the deny"** is
  unclear at fedd02745. The matrix has no per-row flag mechanism. 6.3 makes
  that population step 4's survivor count. I asked main (one line) and
  built my reading; see "Re-aims". **R-1 confirmed it.** The design-text
  correction to record: step 2's "the ~60 suite rows (6.3's) that mean the
  VM path gain the deny" should read "the ~60 sabotage-suite witnesses are
  step 4's survivor count (6.3's own binding)". Step 2 re-aims only the
  three populations listed under "Re-aims".
- **The lever-off row** ("without the lever the row never applies") became
  the deny row, by the step's own rule (lever vs default -> lever vs lever
  + deny). S3898, whose REACH_POP named `lever-off`, now names `lever-deny`.
  An ungated row makes `pcrec`'s default artifact a DFA artifact, so the
  deny row's `cmp` sees it.

Readers grepped for the new row (r192 process row), with what each
needed:
- lib/pcrec.h and axes.def: the row.
- cli/main.c's `cli_axis_apply`: derived, so no edit.
- axes_dump.c `--list-axes`: derived, the declared stream-5 row.
- `emit_info_def`'s mask: derived from axes.def, so no edit.
- run_axes.sh: derives the job, so no edit. Its FATAL on a header bit with
  no row is satisfied.
- axes_registry_check.sh: three checks, re-pinned.
- cloud_axes_shards.tsv: the row added.
- tests/ci/measured_axes.tsv: unmeasured axes have no row, so none added.
- tuning.md's four tables and §2.57.
- lib/CLAUDE.md's DENY-family list.

Surfaces that print a stamp or flag (r194 process row):
- `--list-axes` is the only one that names the flag.
- `rx_info.flags` masks it.
- No artifact stamp is its own: `<PREFIX>_ENGINE` is the consequence.
- There is no `--list-flags` (r194 F11), and the CLI help names no `-f`
  axis.

## Commits

- 7a0a8f4b9: the deny (bit 58), the yield column, `--list-axes` row 2, the
  spec hunks, the retired harness-only arm and the registry pin, the
  cloud shard row, S3953 retired, S4423/S4424 and their kill rows, the
  S126 re-anchor (the `yields_to` cell), and the test rows'
  initializers.
- 22857c57c: the re-aims (REACH rows, 6.3's named suite rows, the two-arm
  checks, S3898).
- (this report's commit)

## Bindings

- **emit_sweep.py, REF = fedd02745** (archived build), working side a
  scratch wrapper over this branch's `build/pcrec-harness`. The script is
  `$PCREC_TMPDIR/scratch/u3s2/sweeps.sh`; logs are `sweep_{A,B,B2,C}.log`
  beside it.
  - A: lever + deny, streams c-default, c-vm, emit-ir, facts, self-check
    on: self-check PASSED (all-identical at full reach), then **0 movers, 0 asymmetric** over 7,964 corpus patterns on every stream (reach: c-default 7,294, c-vm 7,294, emit-ir 7,318, facts 7,312); rc 0.
  - B: lever + deny, `--extra=-fprefilter`, streams c-default, c-vm,
    emit-ir-auto, `--no-differ-floor`: **0 movers** on c-default (2,414 reach, 5,550 both refuse) and c-vm (6,387 reach), and 0 movers on all four emit-ir-auto arms (7,964 each). rc 1, and only from `REACH FLOOR VIOLATION: 2414 < floor 4920`: the default-engine floor is applied to an `-fprefilter` arm, which refuses every pattern that wins the DFA (the design's do-or-die). It is the arm's population, not a mover.
  - B2: lever only, `--extra=-fprefilter`, streams c-default, c-vm,
    `--no-differ-floor`: **0 movers** on the `-fprefilter` arm, c-default (2,414 reach) and c-vm (6,387 reach): lever + `-fprefilter` == today's `-fprefilter` over the corpus, which is the yield. rc 1, for the same reach-floor line as B. Also expected: the DIFFER table's `<base>` rows list the lever's own default movers (495 c-default / 496 c-vm), because the one-arm run compiles each side's base too, and the lever moves those patterns VM -> DFA. These are not identity cells of the `-fprefilter` arm.
  - C: stream 5 (dumps), the plain `build/pcrec` vs base, declared
    `--list-axes:ctx-node@2`: 7 surfaces, 0 undeclared movers; the declared row moved and was judged both ways (`patterns=1 rows=1`); rc 0.
- **S4423 / S4424**: the kill rows PASS on the clean tree
  (run_core_tests.sh). The plants are measured in the queued mech job
  (OWED).
- `python3 scripts/m6read_check_sab_anchors.py`: rc 0 ("all runner plants
  apply"), after re-anchoring S126 and renumbering to S4423/S4424.
- Sections run by hand on the branch (each green):
  - tests/core/run_core_tests.sh: 0 failed.
  - tests/registry/run_registry_tests.sh: rc 0, axes_registry_check 251
    passed.
  - tests/ucp/run_ctxnode_tests.sh: 502 passed, 0 failed.
  - tests/lookaround/run_product_record.sh: PASS, 128 records over 316
    patterns, control 0 under lever + deny.
  - tests/compound/run_lever_fence.sh: PASS.
  - tests/ci/cloud_axes_check.sh: PASS.
  - `make strict`: clean.

## Re-aims

- **Lookaround REACH rows: 173 at this tree.** That is 170 at the base
  plus S4423 and S4424, which carry lookaround probes. Re-counted by the
  design's grep.
  - Each probe ran twice: on the clean tree, and on a fake tree whose
    `build/pcrec` and `build/pcrec-harness` add `--harness=product`. That
    simulates 4a. Evidence (R-1) is in `docs/dev/lanes/u3s2_evidence/`:
    the tool `reachsim.sh`, its 173-row output before the re-aim
    (`reachsim_before.tsv`) and after it (`reachsim_after.tsv`), and the
    sweep script and log tails (`sweeps.sh`, `sweep_{A,B,B2,C}.tail.txt`).
  - Before: 159 ok/ok, 13 ok/MISS (the movers), and 1 MISS/MISS (S901,
    declared UNREACHED, unchanged).
  - The 13 movers each gained `-fno-long-lookaround-dfa`: S342, S370,
    S371, S372, S495, S504, S605, S609, S746, S3686, S3688, S3718, S3719.
    All of them mean the VM path. Each carries a re-aim comment.
  - After: 172 ok/ok, 1 MISS/MISS (S901).
- **The 68 `--harness=product` readers** (22 files outside the sabotage
  directory, 48 sabotage rows at this tree):
  - Every sabotage row that names the lever probes the PRODUCT side only,
    one arm: no rewrite. At 4a the word is a no-op alias; at 4c it is
    deleted.
  - Two-arm "lever vs default" checks were rewritten as "lever vs lever +
    deny", keeping the lever word:
    - run_core_tests.sh attempt-look (11 shapes x 2 engines);
    - the decline-set control (row token `default` -> `denied`);
    - the island exclusion's default refusal;
    - the lever-off row, folded into the deny row;
    - run_product_record.sh's control arm.
  - Lever-only checks are unchanged:
    - run_axes.sh INTERNAL_ARMS. Its post-4a twin is the new deny job.
    - run_lookaround_diff.sh LOOK_FLAGS.
    - run_product_emit.sh LEVERS.
    - the product_*.rxt/.gen.py headers.
    - product_state_count.tsv.
    - start_readers.tsv and the CLAUDE.md files: text only.
    - run_registry_tests.sh: a comment.
  - tests/checkers_d27/gen.py and lib.py were NOT edited. They are the D27
    lane's, step 0(a), per r192 F15.
- **6.3's named suite rows**:
  - registry_check.c's third per-row line: `PCREC_NO_LONG_LOOKAROUND_DFA`
    beside `PCREC_NO_CTX_NODE`.
  - run_ctxnode_tests.sh §3's denied arm: `-fno-ctx-node
    -fno-long-lookaround-dfa`.
  - S342's REACH (above).
- **The ~60 sabotage-suite witnesses**: left to step 4's survivor count,
  per 6.3 (R-1).

## Runs

- Local, done: the sections listed under Bindings; reachsim before and
  after; sweeps A, B, B2 and C.
- Queued (boxqueue, owner main, prio 200), all OWED. A fresh agent reads
  them:
  - `u3s2-test`: `make test` via perfrun. Verdict: `scripts/verdict` on its
    job.log.make.
  - `u3s2-mech`: 25 rows (S126 S1668 S1669 S338 S339 S342 S3686 S3688
    S3718 S3719 S370 S371 S372 S495 S504 S605 S609 S746 S3894 S3895 S3898
    S3993 S3994 S4423 S4424). Completion line `== mech run COMPLETE: 25
    rows`. Expected: all DETECTED.
  - `u3s2-reach`: `REACH_ONLY=1` over every row.
  - `u3s2-axes`: `make test-axes` (~8 h).

## STATE AT HANDOFF

STATE: delivered, validation partly OWED.

- Last rulings entry applied: R-1.
- Commits on lane/u3s2: 7a0a8f4b9, 22857c57c, and this report.
- OWED: the four queued jobs above (keys `200-main-u3s2-test`,
  `200-main-u3s2-mech`, `200-main-u3s2-reach`, `200-main-u3s2-axes`).
  The deny's sabotage run is in `u3s2-mech`, rows S4423 and S4424.
- No open question: R-1 answered the one asked.

## r196 fixes

Lane u3s2fix (sonnet), brief rulings 2 and 3 of docs/dev/reviews/2026-12-08-r196-u3s2.md. Last rulings entry applied: none (u3s2fix_rulings.md empty). The stale `200-main-u3s2-test` (started before the fixes) was cancelled while running (`boxqueue cancel main-u3s2-test`: the KEY is the name after the priority); u3s2-mech, -reach and -axes left alone.

| item | commit | what |
|---|---|---|
| CHECKS-1 | 938ae4585 | `check_sab_reach_arms.py --selftest` carries both controls as inline synthetic rows (`S0000_selftest_control.sh` in the scratch copy); it no longer opens a live row by name. Selftest: both controls red, lint green. |
| CHECKS-2 | e0c4d6980 | `make cloud-reweight KIND=mech`: S4423/S4424 in, S3953 out; `bash tests/ci/cloud_population.sh`: "all kinds hold their populations". The file's churn is the generator's reshuffle. |
| CHECKS-3 | f381665d8 | `PcrecLookRow.lever` comment in src/core/internal.h: not read by the admission since step 2, `t3_product_applies` is the gate, the column goes at 4a/4c. The column's fate is 4a's. |
| CHECKS-5 | f381665d8 | S4423's AFTER is the narrow form (`r->deny != PCREC_NO_LONG_LOOKAROUND_DFA` guard): only row 2's deny is skipped; the header's "ctx-node legs see that too" sentence is replaced. |
| CHECKS-6 | f381665d8 | tests/lookaround/CLAUDE.md and tests/core/CLAUDE.md describe lever vs lever + deny. |
| CONTRACT-1 | 884da03c3 | tuning.md §2.57¶1 and lib/pcrec.h's bit-58 comment state the row's applies cell exactly (not-single-one-byte-characters bodies, including nullable ones; every admitted body when `-fno-ctx-node` denies row 1). Code unchanged. RAN under `pcrec-harness --harness=product`, RX_ENGINE: `(?<=ab)c` dfa, + deny vm; `(?=a?)b` dfa, + deny vm (also `(?=)a`); `(?<=a)b` dfa, + deny dfa, + `-fno-ctx-node` dfa, + both vm. |
| CONTRACT-2 | 884da03c3 | tuning.md §2.32 row 2 drops the dead `registry.md` §6 citation; docs/testing.md and run_lever_fence.sh say the marker is the fence's own (check (c)). |
| CONTRACT-3 | 884da03c3 | row 2's `applies` text, both tied copies (ctxnode.c, tuning.md §2.32): "`-fprefilter` also removes the row"; checkers.md's description of the text follows. The "lever is on" clause is 4a's. |
| IDENTITY-1 | 884da03c3 | checkers.md step 2's binding sentence names the lever-only pair (B2's shape) as the yield's binding, and the `--extra-base` reason. |
| IDENTITY-2/3/4 | c97c275c6 + OWED | docs/dev/lanes/u3s2_evidence/sweeps.sh: run Y (lever-only wrapper, `--extra-base=-fprefilter`, streams `c-vm,emit-ir,emit-ir-auto,stderr`, full corpus, `--no-differ-floor`) replaces B and B2; their rc=1 tails are removed. Y is queued as `190-main-u3s2fix-sweep`; it writes `sweep_Y.tail.txt` into the evidence dir on completion (uncommitted: a fresh agent reads it, commits it, and reports the rc). |

Not mine: CONTRACT-4, CHECKS-4 (ruling 4).

Runs OWED: `190-main-u3s2fix-sweep` (completion line `emit_sweep: DONE rc=0`, log `$PCREC_TMPDIR/scratch/u3s2fix/sweep_Y.log`; a red line or a mover is a finding to report, not to guess), then `200-main-u3s2fix-test` (`make test` via perfrun, `scripts/verdict` on its job.log.make; chained after the sweep). Pre-queue checks run clean: `check_sab_reach_arms.py --selftest`, `cloud_population.sh`, `tests/core/start_readers_check.py`, `m6read_check_sab_anchors.py` rc 0.
