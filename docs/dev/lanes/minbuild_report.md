# minbuild: [DFA-MIN-FAST] build units B1 + B2 (n log n DFA minimization)

Lane minbuild (opus), 2026-12-01. Branch `lane/minbuild`, cut from main 5c9038e9e. Build go: owner 2026-12-01, "min-fast-go: go". Design: `docs/design/min_fast.md` rev 1 with review r128's Manager rulings; B3 is NOT in this build ([REFINE-BY-PRIM]).

## STATE AT HANDOFF

- **Done.** Commits:
  - B1 `8df25cc0b`;
  - B2 `e0042338f`;
  - the alloc_check W6 re-pin `f71a722a0`;
  - S3663 on the core arm `452e0527b`.

  This report and its history-index line are the last commit.
- **Rulings file** `docs/dev/lanes/minbuild_rulings.md`: empty at launch and at every re-read (before each commit, before the validation chain, before this report). Last R-n applied: none.
- **STOP rule**: not triggered. There are no emitted-byte movers and no answer changes, and both witnesses hold their bound with a wide margin.
- OWED: none. (The cloud runs below are dispatched, not awaited, as the brief says.)
- **Next**: the CODE round with a soundness lens on the primitive's contract (r128 rulings). The manager updates ride-along register row PR-1 (text proposed under WHAT LANDED).
- **Scope incident, reported and cleaned.** My first B1 mech launch ran without sourcing `scripts/tmpdir.sh`, so the matrix put its scratch under `/tmp/pcrec-mech-sabotage.Zv7FOp`. That broke the boilerplate's /tmp rule. I killed the run with `scripts/safekill` and removed that one directory (650 MB) with `find ABS -delete`. Every later run sourced the temp root.

## WHAT LANDED

**B1: the primitive, dark** (`8df25cc0b`)
- `src/ir/partition.c` (new).
  - It holds the refinable partition (`pcrec_partition_{words,init,mark,split,refine_by,canon}`) and `pcrec_refine_coarsest`.
  - It follows [VL08]/[Val12] with the contract clauses (a)-(e), all stated in its header:
    - (a) an all-marked block does not split;
    - (b) cords are nonempty label classes;
    - (c) `mark` is idempotent (one compare);
    - (d) the smaller part takes the new index, and on a tie the marked part does;
    - (e) blocks are ranked by their lowest element.
  - Initial blocks and cords are built by one counting-sort helper (`group_by_key`), which skips empty ids. That skip is how clause (b) is realized.
  - Storage: the caller's array for a partition; the caller's Scope for `pcrec_refine_coarsest`, which opens no scope of its own.
  - Every scope result goes into a plain local (L4).
  - There is no `malloc(`-family text in the file, comments included (checked by grep).
- Declarations sit in `src/core/internal.h`'s ir group.
- `tests/core/partition_check.c` (new) is wired into `tests/core/run_core_tests.sh` with a floor of 14 sub-checks. Its drills:
  - (i) the literal drills for (a), (c), (d) and (e), with `nb <= n` asserted;
  - (ii) the pair-table reference, written from the definition: exhaustive over n <= 4 with 2 labels and 2 initial partitions (789,612 runs), then 20,000 seeded random machines up to n = 64 (6,731 of them merging, floor runs/4). The random machines have views, unused labels in the middle and at the end, and shuffled transitions;
  - (iii) a duplicate-(tail, label) input;
  - (iv) a 20,000-state chain, measured at 0.0019 s against a 0.1 s bound.
  - One gap: the cord count (b) is internal and cannot be asserted; only `make asan` would see an overrun. The check's header says so.
- Sabotage rows S3663 (S-a, labels ignored; suites `core harness`) and S3665 (S-c, canon by highest element; suite `core`).
- CLAUDE.md lines were added in `src/ir/` and `tests/core/`.

**B2: minimization through the primitive** (`e0042338f`)
- `src/opt/minimize.c`:
  - Moore's loop, `state_sig`, the signature hash table, the `keys` copy, `has_end` and the rps3c comment are deleted.
  - `accept_partition` builds the initial partition with the primitive: it refines by {state : bit b of `up[u].accept`} for every atom u and every bit b.
  - The transition list has labels 0..ncls-1, then EOL = ncls and END = ncls+1. END is always present, and both views are resolved as before.
  - It then calls `pcrec_refine_coarsest`. The rebuild block is unchanged; its `part`/`nparts` are now the canonical output.
  - It keeps the same single scope (S3595's count of 1 holds) and the same `pcrec_scope_close` line (S3599's anchor).
- `tests/resource/run_resource_tests.sh`:
  - K7_CPU 45 -> 10 s, and its comment is rewritten with the measurement;
  - SIZECAP_CPU/SIZECAP_SECS are DELETED (manager ruling sizecap-fold). Section 1b uses K7_CPU/K7_SECS, and the old comment moved verbatim into `tests/resource/NOTES.md` (new);
  - the REFCAP margin comment is updated;
  - new **Section 1d**, two witnesses under `--engine=dfa`, with a bound of `MINFAST_CPU` = 1 s CPU, the reach probe `_ENGINE_SEL "forced"`, and the load guard on 123/124: `[a-z]{0,30000}` and `(?:a|b){1,31000}`.
  - The second witness is at 31000 per ruling sb-row-margin: the S-b plant measures 17.8 s there, 17.8x the bound, so it clears 6x.
- Sabotage row S3664 (S-b, larger half processed; suite `resource`, RUN SOLO; it is Section 1d's reach proof).
- **K25 FIXED** and **K58** (the battery entry riding K25) CLOSED, both in `docs/dev/known_issues.md` (K58 by its own text: "fixing K25 would restore the budget's own stated ~10s target").
- Readers updated:
  - `src/core/internal.h` (the FNV note);
  - `src/opt/dfamemo.c` (the island comment);
  - `src/opt/scanedge.c` (the stale malloc/free comparison);
  - `tests/cli/run_cli_tests.sh`;
  - `scripts/cls_identity.py`;
  - `tests/lib/load_guard.sh`;
  - `docs/testing.md` (the load-guard section's 45 s);
  - `src/opt/CLAUDE.md`: the minimize entry is shortened, and the detail plus the failure-memory note move to `src/opt/NOTES.md`. It is now 12,076 B;
  - `tests/resource/CLAUDE.md`.
- Evidence: `docs/dev/lanes/minbuild_evidence/` holds `wit_b2.tsv` (the witness CPU, 3 runs each) and `wit.sh` (its driver).

**Not caller-visible.** No docs/spec hunk: no emitted byte, limit, flag, stamp or diagnostic changed. The CPU budgets in tests/resource are test-harness numbers, not caller-visible limits. There is no abi event.

**Goal 3 count** (hand-written refinement loops in `src/`): 3 at base, 2 after B2 (`refine_by`'s remap and `pcrec_clskit_atoms`).

**Proposed text for ride-along register row PR-1** (the manager's to write):
"PR-1 one partition-refinement primitive: BUILT at [DFA-MIN-FAST] B1/B2 (lane minbuild, 2026-12-01). `src/ir/partition.c`, contract (a)-(e); callers: `pcrec_minimize_dfa`. Open: `refine_by`/`eqclasses` at [REFINE-BY-PRIM] (dedupe of repeated sets, the island fix, no wide-set regression); island-machine minimization is an unlock (a mover). Checks: `tests/core/partition_check.c`, S3663-S3665, tests/resource Section 1d."

**Where the build differs from the design text** (recorded here for the next revision, per docs/design/CLAUDE.md; the note is not edited):
1. The S-b plant costs MORE than rev 1 measured: 17.5-17.8 s, against rev 1's 5.66-8.64 s. The text's `pcrec_partition_split` serves BOTH partitions, blocks and cords, so the one-line plant degrades both. The prototype's plant touched only `RP_SPLIT`'s shared macro on a different code shape. The margin is therefore wider than designed, not narrower.
2. Allocation count, which matches the design's "~17": B2 makes 14 scope allocations per minimize call (5 in minimize.c, 2 in `accept_partition`, 7 in the primitive), plus the rebuild's 2 when states merge. That is 16, against Moore's 6 (5 + the freed key list). Each is a heap entry of the one scope; the test-alloc section of `make test` exercises their unwind.

## GATES

- `make strict` (B1, B2 and final tip `452e0527b`): `strict: whole tree compiles clean with -Werror -Wshadow` (GREEN).
- Premise test at base: `/usr/bin/time -f %U+%S build/pcrec -o o.c --pattern '(?:a|b){1,8192}'` = 1.00+0.00 s. After B2: 0.01 s.
- Emit sweep, invocation (1): `python3 scripts/emit_sweep.py --ref 8df25cc0b --tree-rev e0042338f` (all eight default streams). SELF-CHECK PASSED; REAL RUN movers 0 and asymmetric 0 on every stream: c-default 7,599/7,023, c-vm 7,024, emit-ir-vm 7,048, facts 7,039, emit-ir-auto (4 arms) 7,599, stderr 7,599, composition 468/38 (88 artifacts), dumps 7/7. Every tag floor held. `emit_sweep: DONE rc=0`, 152 s. Log: `build/chainrun/20261201-114613-minbuild/sweep.log` in the worktree.
- Emit sweep, invocation (2): the same with `--variant all` (5 variants x byte,utf8). **movers 0 and asymmetric 0 in every cell; every variant self-check PASSED.** `VARIANTS: FAILED` (rc 1) on TAG FLOORS ONLY, IDENTICAL on side a (B1, whose emission is the base's: B1 touches no emitting code) and side b:
  - `lowsize/byte` and `lowboth/byte`: `no-callout 44 < 45`;
  - `lowboth/byte`: `no-dfa-overflow 1 < 3`.
  These are stale `VARIANT_PINS` floors in `scripts/emit_sweep.py`, present at base. They are not caused by this change and not this lane's pins, so they were not re-pinned. Finding for the manager. Log: `.../sweepvar.log`.
- **`make test`** (perfrun, `scripts/perfrun`, tree `e0042338f`, chain `build/chainrun/20261201-114613-minbuild/test.log.make`): RED on exactly two sections, `*** [Makefile:1775: test-resource] Error 1` and `*** [Makefile:2284: test-alloc] Error 2`. Both had ONE cause, and it was mine to fix.
  - The cause: `tests/core/alloc_check.c` W6, the compound walk, has an EXACT absorption pin of 1016 of 1061. Under B2 it read 1080 of 1141, because each minimize call now makes 14 scope allocations instead of 5 plus a freed key list. The pin's own comment says that "allocation-shape churn on the compound path re-pins it".
  - Every other section was green, including resource Section 1d and K7_CPU=10 (resource: 43 PASS, 1 FAIL (that pin), 0 inconclusive).
  - Re-pinned to 1080/1141 in `f71a722a0`, with its reader in `docs/testing.md`. Verified standalone against the injected library: base reads 1016/1061 clean, B2 1080/1141 clean (rc 0).
  - Then `make -k test-resource test-alloc test-core` at `f71a722a0` (chain `.../20261201-130915-minbuild2/sections.log`): GREEN, with no `*** [...test-` line.
  - The final tip `452e0527b` differs from `f71a722a0` only by a mech row. The cloud `test` run below covers the whole suite at that tip.
- **Resource re-time** at `f71a722a0`: `tests/resource/run_resource_tests.sh` GREEN (0 failed, 0 inconclusive), with every compile wrapped (`$S/twrap`, 61 calls). The slowest cell is `a{65535}` under `--engine=dfa` at 0.44 s CPU, against K7_CPU = 10 s: a margin of about 23x on this box (7700X, load ~10 during the run).
  - Ruling ci-runner: K7_CPU stays at 10 s. The margin on the GitHub runner is NOT yet measured; read it from the first CI run of tests/resource after landing.
- **`make test-axes`**: not run locally (the box was contended by l2build's queue). It is covered by the cloud `axes` kind below.
- `python3 scripts/m6read_check_sab_anchors.py` (final tip): "all runner plants apply, every shared id is an equal declared twin ..." (GREEN).
- `python3 tests/core/scratch_builder_check.py`: PASS (8 scope sites under the scope rules; the scope-open site list is unchanged).
- Witnesses: medians of 3, user+sys CPU, `--engine=dfa`, `docs/dev/lanes/minbuild_evidence/wit_b2.tsv`, load 2.5-3.1.

  | witness | base (Moore) | B2 | S3664 plant | bound |
  |---|---|---|---|---|
  | `[a-z]{0,30000}` | 20.26 s | 0.06 s | 17.53 s | 1 s |
  | `(?:a|b){1,30000}` | 13.56 s | 0.04 s | 16.89 s | (not used) |
  | `(?:a|b){1,31000}` | 14.34 s | 0.04 s | 17.80 s | 1 s |

  Every artifact stamps `RX_ENGINE_SEL "forced"`.

- `bash scripts/check_claudemd_size.sh --all` (final tip): 466 files within limits.
- **Reach** (`docs/design/min_fast/reach.py` against a MINPROBE build of B2's minimize.c, chain `.../reach.log`): 7,599 patterns, 14,911 minimize calls, 1,248 of which merge. That equals the design's base census of 14,911/1,248, so the corpus reaches the new path exactly as it reached Moore's.

## CHECKS AND PLANTS

Mech runs used `bash tests/mech/run_sabotage_matrix.sh ID...` with the temp root sourced. Each verdict is read from its own `== mech run COMPLETE` trailer.

| row | plant | arm(s) | verdict | tree |
|---|---|---|---|---|
| S3663 (S-a) | cords start as ONE block (labels ignored) | core | **DETECTED**, core 1 fail/11 pass, pop 1 | `452e0527b` |
| S3664 (S-b) | split always gives the new index to the marked part (larger half processed) | resource (solo) | **DETECTED**, resource 9 fail/35 pass, pop 2 | `f71a722a0` |
| S3665 (S-c) | canon ranks by HIGHEST element | core | **DETECTED**, core 1 fail/11 pass, pop 3 | `f71a722a0` |
| S3599 (existing) | minimize's `pcrec_scope_close` deleted | harness core | **DETECTED**, corpus 109,921 fail, core 1 fail | `f71a722a0` |
| S3595 (existing) | REACH_ONLY | - | REACHED (pop: 1 `pcrec_scope_open(` in minimize.c) | `f71a722a0` |

REACH_ONLY also read REACHED for S3663, S3664 and S3665.

**S3663 changed during validation.** Its first run, at `f71a722a0` with arms `core harness`, read **ANOMALY**, although core was 1 fail and corpus 6,228 fail. The plant's under-refined DFAs emit C that fails the harness's `-Werror=maybe-uninitialized` compile, and mech counts an undeclared compile failure as unmeasured. `452e0527b` drops the harness arm and keeps core, the row's designed witness. The row header records the corpus count, and the re-run reads DETECTED.

Non-mech checks that hold their own controls:
- `partition_check`: 14 PASS, 0.45 s.
- `scratch_builder_check`: PASS.
- alloc_check W6 is re-pinned as above.
- The allocation manifest is unchanged: no new scope-open site; minimize.c's one scope.
- The Section 0 allocation-site census in tests/resource is green.

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --kind K --name minbuild-K --ref 2916c8dc330ac0481406d17cc332bfd08c26a1cd`. The sha is from each run's `cloudrun: DONE rc=0 pushed 2916c8dc3` line. The three runs are dispatched, NOT awaited, and their verdicts reach main as CLOUD-DONE.

`git ls-remote origin 'refs/heads/cloud/main/*/minbuild*'`:

    2916c8dc330ac0481406d17cc332bfd08c26a1cd	refs/heads/cloud/main/axes/minbuild-axes
    2916c8dc330ac0481406d17cc332bfd08c26a1cd	refs/heads/cloud/main/mech/minbuild-mech
    2916c8dc330ac0481406d17cc332bfd08c26a1cd	refs/heads/cloud/main/test/minbuild-test

`2916c8dc3` is the report commit. The branch tip after it adds only this CLOUD RUNS text, so the clouded tree equals the delivered tree in every non-report file.
