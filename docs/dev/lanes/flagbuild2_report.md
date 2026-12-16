# Lane flagbuild2 — [FLAG-DEMOTE] C2..C6, report

Lane: flagbuild2 (opus), branch `lane/flagbuild2` (from lane/flagbuild's
partial delivery `833817bfa` = C0+C1), 2026-12-15. Brief: finish the
[FLAG-DEMOTE] build per `docs/design/flag_demote_map.md` rev 2.1, recipe in
`docs/dev/lanes/flagbuild_report.md` ("Commits"). Rulings file:
`docs/dev/lanes/flagbuild2_rulings.md` (R-1..R-7 read).

## Summary

All five remaining commits are written: C2..C6 demote the other 18 denials
to internal keys (x2..x19) and drop the bit-45 alias. With C0+C1, all 21 are
done. **26 free bits** now: 59-63 plus the 21 freed (4, 5, 6, 7, 12, 15, 17,
22, 23, 24, 28, 29, 35, 42, 43, 45, 50, 51, 53, 54, 56). Bit 55 stays the
kit's. The closing gate finds 0 hits for the 21 macros and the 21 `-fno-`
spellings in `lib/`, `docs/spec`, `docs/guide`, `README*` and `examples/`,
and 0 in src/cli string literals.

**Validated:**
- C2: fully green (local build, identity, two-binary, suites; below).
- C3: the default-identity sweep passed (0 movers).
- C3 tail, C4, C5, C6: written inside the 20:00-01:00 hold, so each has only
  the hold's checks: single-file `gcc -fsyntax-only -Wall -Wextra`, `bash -n`,
  `py_compile`, `m6read_check_sab_anchors.py` rc=0, and `flag_access_check.py`
  PASS (57 keys = 37 public + 20 internal).

**OWED after 01:00** (listed under STATE AT HANDOFF):
- builds, `make strict`, default identity, two-binary arms;
- the suites;
- the axes registry pin re-measure;
- the R-6/R-7 witnesses;
- cloud dispatch. The pre-push hook runs `make strict`, which needs a fresh
  build, so no cloud ref could be pushed during the hold. My question to main
  about `--no-verify` got no answer, so I did not bypass the hook.

## Commits (C2..C6) with their gates

### e2477bc2a: C2, batch A

Demotes revdet x2, counter x3, length-prune x4 and view-edge x5. Also holds the
R-3 fix (mech shard table) and the R-4 fix (K37 lever sites through
`pcrec_run`).

Gates, all green, local, before 20:00:

| gate | result |
|---|---|
| default identity, byte and utf8, vs parent | 0 movers |
| two-binary length-prune, byte/utf8 × c-default/c-vm/emit-ir | 6/6 zero |
| two-binary view-edge, same cells | 6/6 zero |
| rungdiff, counterkdiff, mrldiff, atomic_diff, scan_edge_census, gen_timeout_tests | rc=0 |
| uprops | 91/0 |
| premul_table | 16/0 |
| island | 45/0 |
| form_census | 1/0 |

### 9d8d1d4c2: C3, batch B

Demotes possessify x6, atomic-discharge x7, poss-ctx-follow x8 and
poss-bref-first x9.
- KEPT mask: `PCREC_NO_SPLICE_CALLS` plus the contract bits (R3).
- Prechecks `KEPT_ALWAYS` is now just ` -fno-splice-calls `.
- Possessify (e) flipped: both levers leave `rx_info.flags` unchanged.
- Mech rows S4581-S4584.

Gate: default identity sweep vs C2, every 3rd pattern of 8088, **0 movers**.
The C3 two-binary arms are OWED: the atomic-discharge sweep hit its 240 s
bound before 20:00.

### 1a5bbbc50: R-5 fixes

- The ladder's deny write is a compound literal, so the `-DPCREC_NO_*`
  reference builds are free of `-Wclobbered`.
- Axes registry coverage pin 251 → 281, measured on the C3 build at 20:00:02.
  That ~1 s registry check started 2 s into the hold.

### 82c22ca75: C4, batch C

Demotes anchored-dfa x10, start-pinned x11, start-width x12, start-landing
x13, rev-end-onewalk x14, vm-anchor-bound x15 and end-window x16.

Carrier and evaluator changes:
- `cand_select`, `cand_applies` and `cand_ask_check` read `PcrecDenies`.
- `CandList.fact_xdeny`.
- `RevendFormRow.xdeny`.
- facts.def gains an `xdeny` column and a `pf_xdeny[]` gate.
- `PfWhy.xdeny`.

Tests and mech:
- The lever rule is one function, `tests/lib/lever_bin.sh`, with its exec
  form `tests/lib/pcrec_lever`. The resource tests route 15 sites through it.
- Mech: rows S4585-S4588; S295, S741 and S810 re-aimed or re-anchored;
  probes run `$TREE/build/pcrec-harness`.

Gates: hold checks only. Everything else is OWED.

### ac5aae12e: C5, batch D

Demotes cls-fold x17, ctx-node x18 and run-overlap x19.

Carriers:
- clskit `DENY_FLAG[]` rows are `{flag, xkey}`.
- memfn `deny_map` rows are `{flag, xkey, mf}`. The reverse map is
  `pcrec_memfn_deny_pair`.
- `PcrecLookRow.xdeny`.
- The `registry_check.c` ctx-node denial rides a `PcrecHarnessOptions`
  record.

Direct compiler calls that now carry a lever go through the lever rule:
facts_checks, core K190, product_emit CHKBUILDS, ctxnode `engine_of`,
`runcmp_check.py`, memfn `rows_check.py` (its traced pcrec is now built
`-DPCREC_HARNESS`), and the wordctx reference build.

Mech:
- Rows S4589-S4591 added.
- S431, S393 and S571 re-anchored.
- Six stale anchors fixed. Two were my own drift from earlier commits: S3966
  (C4's `PfWhy` NULL) and S4567 (1a5bbbc50's compound literal).

Gates: hold checks only.

### 33ba9b41e: C6, the drop and the closing gate

Bit-45 alias removed: the CLI accept, the driver's rewrite and the KNOWN
operand are all gone.

Other changes:
- Registry: the reserved-block rule replaces the retired-bit rule. A keyless
  position, free or the kit's, is on no `--list-axes` row. It reports the
  free count.
- `IDENT_ARMS_PIN` 50 → 49.
- Mech: S462 and S1110 (the alias rewrite) are deleted with their mechanism.
  Their detectors were the alias's own tests; S596 carries the same plant.
- Docs: lib/cli CLAUDE.md, NOTES, docs/testing.md (a lever note and the
  remaining spellings), and a CHANGELOG [Unreleased] entry.

Gates: hold checks only, plus the closing-gate grep (0/0/0).

## R-5 table: every failed job of the C0+C1 cloud runs, and later finds

| run | shard | check | cause | fix |
|---|---|---|---|---|
| test 49682297603 | 3/18 | test-cloud-population (mech) | new rows S4566-S4576 not in `cloud_mech_shards.tsv` | C2 e2477bc2a: reweigh with `tests/ci/cloud_reweight.sh mech` in every batch (R-3) |
| test 49682297603 | 5/18 | [K37] codegen | C1's re-spelled lever calls had no bound | C2: routed through `pcrec_run` (R-4); in C4 the rule became one function, lever_bin.sh |
| asan 49682567418 | 4/4 | [K37] | same | same |
| ubsan 49682477077 | 4/4 | [K37] | same | same |
| test 49682297603 | 9/18 | test-registry axes coverage, 257 vs 251 | +3 checks per demoted key (the shipped-binary refusal pair plus the listing check) | 1a5bbbc50: pin 281 at C3. C4/C5/C6 pin OWED (re-measure) |
| ubsan 49682477077 | 2/4, 3/4 | `-DPCREC_NO_GSTART` / `-DPCREC_NO_TRIE` reference builds: `-Wclobbered 'dw'` compile.c | a const local across the FAIL setjmp | 1a5bbbc50: compound literal, no local |
| mechrows 49682844668 | 9/10 | S4570 compound_part_drops_xdeny UNDETECTED | R-6: below | OPEN (witness after 01:00) |
| mechrows 49682844668 | 8/10 | S4569 fitsel_no_xdeny UNDETECTED | R-7: below | OPEN (witness after 01:00) |
| (local, C5) | — | m6read anchors: S3966, S4567 stale | my C4 and 1a5bbbc50 edits moved their anchor text | ac5aae12e re-anchored |

As of the last query, axes 49682384261, mech 49682655938 and recidentity
49682744494 had no failed jobs. The C2 cloud test, 49685665526 on e2477bc2a,
was still queued.

### R-6 / R-7: why the two rows are undetected, and the witnesses

**R-7's check-reach question.** No: the C1 identity arms never exercise the
xdeny path at the fit or compound sites.
- The arms compile the identity corpus at the default cap. The fit ladder
  runs only on an over-cap attempt.
- So `fit_premul_applies`' xdeny read is reached only by an over-cap DFA
  pattern under a premul denial. That denial comes from the lever or from the
  dial at `--tune=-2/-1`.
- A compound part's `.xdeny` matters only on a compound artifact under a
  lever, or after a ladder write.
- No check reads an output there. The two rows share one blind spot.

**S4569 (fit selector), the plan.** With the plant, the selector loses
`xdeny`, so `drop-premul` reads as applicable under a premul denial. The
result is one no-op retry: same size, same artifact bytes. Two outputs move:
- the `fallback` trace record (`FIT_TRACE`, a `PCREC_CAND_TRACE` build)
  gains a `drop-premul` row;
- `<PREFIX>_ENGINE_SEL` can move to `size-cap-retry`, but only where no later
  fired row carries a cell.

The witness goes in `run_fallback_table.sh`, which already uses trace builds:
- compile an over-cap DFA pattern under `--harness=no-premul-table` (and at
  `--tune=-2`) with a small `--size-cap`;
- require that no `drop-premul` fallback record appears;
- control: without the denial, one appears.

**S4570 (compound part), the plan.** The plant drops the part's `.xdeny`.
- The site is reached by ANY compound artifact under a lever whose part
  contains what the lever denies. Example: `--harness=no-alt-island` on a
  compound whose VM part has an island.
- With the plant, the part keeps its island, and the artifact moves.
- The witness (compound suite):
  - the compound artifact under the lever equals the compound built from
    parts compiled under the same lever;
  - and it differs from the default (K35).
- I will also try r241 F11's form: a part over cap under a ladder-written key.
- The SITE is not re-aimed; only a witness that reaches it is added (R-6).
- If no compound under a lever moves (the island part is VM-only, which may
  exclude it from compounds), the row is recorded UNREACHED with that reason
  and removed from the active set.

## Identity and arm manifest

- `tests/axes/xaxis_manifest.tsv`: x0..x19 all landed=yes as of C5. The
  `PCREC_XAXIS` row set equals the manifest equals tuning.md's 20 "(internal
  key x<n>)" headings. This is held by `run_axes.sh`'s FATAL; its local run
  is OWED.
- `IDENT_ARMS_PIN`: 50 through C5 (public + lever arms), 49 at C6.
- Default identity:
  - C2: 0 movers.
  - C3: 0 movers (every 3rd of 8088).
  - C4, C5, C6: OWED, parent vs commit, byte and utf8.

## Two-binary comparison

Each pair is the parent's `build/pcrec -fno-X` against the commit's
`build/pcrec-harness --harness=no-X`, on c-default, c-vm and emit-ir, byte and
utf8. The G6 declared lines are exempt.

| batch | axes | result |
|---|---|---|
| C2 | length-prune, view-edge | 0 movers (6/6 each) |
| C2 | revdet, counter | covered by rungdiff/counterkdiff green |
| C3 | 4 axes | OWED |
| C4 | 7 axes | OWED |
| C5 | 3 axes | OWED |

Sweep scripts: `$PCREC_TMPDIR/scratch/flagbuild2/sweeps*.sh`.

## Bench inbox item draft

Map §4.2, verbatim. Main files it once the branch lands on main, naming that
sha as pin P. All 20 are now in the list, as the draft assumes.

> I-nn (pcrec to bench): [FLAG-DEMOTE] (D195, owner 2026-11-12). From pin P (the
> first main commit after the demotion lands; we will tell you the sha), 20
> deny flags stop being public options and become test-only levers of the
> second binary `build/pcrec-harness` (built by `make`, same libpcrec, same
> generated code). `-fno-X` -> `--harness=no-X` for X in possessify, revdet,
> counter, length-prune, atomic-discharge, premul-table, anchored-dfa,
> start-pinned, alt-island, cls-fold, vm-anchor-bound, end-window, ctx-node,
> view-edge, run-overlap, poss-ctx-follow, poss-bref-first, start-width,
> start-landing, rev-end-onewalk. `-fno-req-set-lead` is removed (use
> `--memfn=no-pres-set-lead`, byte-identical today). Default artifacts are
> byte-identical across P and the abi number does NOT move, so no abi threshold
> can find P. We suggest an OPEN-ENDED rule instead of extending
> `HARNESS_LEVER_PINS` by hand: at each pin, read that pin's own `--list-axes`
> `cli_flag` cell for the axis (it names `-fno-X` before P and
> `--harness=no-X` from P) and pick the binary by the cell's family. The LOCAL
> tier (`compiler = pcrec`, `$PCREC_LOCAL_FLAGS`) cannot express a demoted deny
> from P; it needs a local `pcrec-harness` path. Two-deny testees: none today
> (0 of 64 configs; 3 deny one), so the one-`--harness=`-per-testee rule binds
> nothing yet. What moves on your side: `DENY_FLAGS` (12 entries) and their
> testee_id words (both the deny word and the harness token feed the id: keep
> the WORDS stable), `configs.toml` `:661,:726,:732`, about 81 selfcheck.py
> lines, the `HARNESS_LEVER_PINS` refusal text ("retired" is wrong for these),
> and 26 rows of the `list_axes.tsv` archive at the first new pin (`deny_bit`
> reads `x<n>` for the 20). Please reply either way: when you can take the
> adapter change, and whether you want the harness binary path exposed by
> pin.sh.

## Spec and registry hunks

Every hunk landed in its batch's commit (D80). Spec prose names no
`--harness=` spelling: demoted axes are named by words ("the ctx-node
denial") plus the LEVER sentence.

| batch | tuning.md | other spec files |
|---|---|---|
| C2 | §2.3/2.4 (revdet/counter), §2.6 (length-prune), §2.37 (view-edge): headings "(internal key x<n>)", TOC, §2¶4 rows, §4 rows, §5.4 cells | limits/match_api cross-mentions |
| C3 | §2.2, 2.8, 2.44, 2.45; §2¶3 KEPT rule (R3) | cli.md §1.18; the guide |
| C4 | §2.14/2.15/2.25/2.26/2.47/2.48/2.50 and §5.4 rows | limits.md rung 0a; match_api.md (4); registry.md fact-deny sentence; facts_listing.md §4.1.3¶2 |
| C5 | §2.22, 2.32, 2.38; the §2.57 cross-mentions | cli.md §1.18 (ctx-node out of the engine-selecting list); match_api.md (2); pattern_language.md §4.5¶1 |
| C6 | §2.40 retitled "set-leads (retired; the kit deny …, bit 45 free)"; ¶2 says bit 45 is FREE and pointed at §4; §2¶4 row; §4 row removed; §5.4 cell; §2.29¶1 | registry.md `pres-set-lead` row |

Registry rules:
- `axes_registry_check.sh` asserts the shipped binary refuses both the
  lever and the old `-fno-X` for every `PCREC_XAXIS` row.
- The reserved-block rule replaces the retired-bit rule (C6).

## D195 addendum and plan text

For main to commit (the lane does not edit decisions.md or plan.md):

- **D195 addendum** (replaces the C1 lane's draft):

  > D195 addendum (2026-12-15, [FLAG-DEMOTE] C0..C6, lanes flagbuild and
  > flagbuild2): the 21 denials are out of the public header. Twenty are
  > INTERNAL KEYS (`PcrecXKey`: the address of an axes.def `PCREC_XAXIS` row,
  > x0..x19; `PcrecXSet` sets), reachable only as pcrec-harness levers
  > `--harness=no-<axis>`; bit 45's alias was dropped (its deny is the kit's
  > `--memfn=no-pres-set-lead`). Their bits are FREE: 26 free (59-63 plus the
  > 21), bit 55 the kit's. A free bit is ignored at intake (tuning.md §4¶1b)
  > and on no listing row (the registry's reserved-block rule). Not an abi
  > event and not a stamp event: default artifacts and `rx_info.flags` do not
  > move (retracts the Consequences' 'abi event where the kept-flag set
  > changes', r241 F15). The lever rule for tests is one function
  > (`tests/lib/lever_bin.sh`).

- **plan row [FLAG-DEMOTE]**: "STATE:started; C0..C6 written
  (lane/flagbuild2 tip in the deliver line); all 21 demoted or dropped,
  26 free bits; C2 validated green, C3 default identity 0 movers; C3-C6
  local builds/identity/two-binary/suites and the R-6/R-7 witnesses owed
  (STATE AT HANDOFF of docs/dev/lanes/flagbuild2_report.md); then the
  bench inbox item at the landing sha."

## Cloud runs

This lane dispatched none. Pushing a `scripts/cloudrun` ref runs the pre-push
`make strict`, which needs a fresh `build/`. Local builds are barred from
20:00 to 01:00. Main's own run on the C2 tip was test 49685665526.

Per R-8, the cloud dispatch belongs to the box job
`150-main-flagbuild2-validate`. It runs only if every local gate is green.
Its branches will be:
- `cloud/main/<kind>/flagbuild2` for the full suite: test, axes, ubsan,
  asan, mech and recidentity, all at ref 6ca31bc66;
- `cloud/main/mechrows/flagbuild2-rows1.rows.*` and `-rows2.rows.*` for the
  rows, 47 in all: the 15 added rows S4577-S4591 and the 32 modified or
  re-anchored rows.

The job appends its `git ls-remote origin 'refs/heads/cloud/main/*/flagbuild2*'`
proof to its VERDICT file. None of these runs had been dispatched when this
report was written.

## STATE AT HANDOFF

STATE: PARTIAL delivery (R-8). The last ruling applied is R-8.

- **Clean green point:** C2, e2477bc2a.
- **Committed but unvalidated:** C3 9d8d1d4c2, 1a5bbbc50, C4 82c22ca75,
  C5 ac5aae12e, C6 33ba9b41e, and the report commits. C3's default identity
  is 0 movers.
- **Code tip:** 6ca31bc66. The commits after it touch only the report.

OWED: main-flagbuild2-validate (boxqueue key; job copy
`$PCREC_TMPDIR/scratch/flagbuild2/job_validate.sh`; not-before
2026-12-16T01:00, cap 2 h, nice -j2). Verdicts go to
`$PCREC_TMPDIR/scratch/flagbuild2/job/VERDICT` and `SUMMARY`. The job works
PER COMMIT, one git-archive tree for each of C2..C6:
- builds each tree, then builds the tip in this worktree and runs
  `make strict`;
- default identity, parent vs commit, byte and utf8, for c3/c2, r5/c3,
  c4/r5, c5/c4 and c6/c5;
- two-binary lever arms per batch: C3 4 axes, C4 7, C5 3, byte and utf8;
- 38 emit_sweep runs in all, at `--every 6 --jobs 2`, three streams each.
  The sample is every 6th pattern, not every 3rd, to fit the 2 h cap.
- If everything is green, it dispatches the cloud suite and both mechrows
  runs; if anything is red, it stops before the cloud.

**Owed to the NEXT lane (not in the job):**

1. The local suites that the cloud suite does not stand in for. The cloud
   suite runs make test, axes, the sanitizers, mech and recidentity, which
   covers them. The axes registry coverage pin (281 at C3) is re-measured
   there.
2. **R-7, witness for S4569 (fit selector).** It must reach
   `fit_premul_applies`' xdeny read and read an output that moves:
   - Pattern: an over-cap DFA attempt (small `--size-cap`) under a premul
     denial. Run it twice: once with the lever `--harness=no-premul-table`
     and once with the dial at `--tune=-2`.
   - With the plant, one extra no-op `drop-premul` retry fires.
   - The witness reads the fallback trace (a `PCREC_CAND_TRACE` build,
     `tests/codegen/run_fallback_table.sh`): the record names `drop-premul`.
     Where no later fired row carries a cell, it reads `<PREFIX>_ENGINE_SEL`
     instead.
   - Control: without the denial, `drop-premul` does fire.
3. **R-6, witness for S4570 (compound part).** It must reach the part
   compile's `.xdeny` in compound.c:
   - A compound artifact under a lever whose part contains what the lever
     denies. Examples: `--harness=no-alt-island` with an island in a VM part,
     or `--harness=no-premul-table` with a DFA part carrying premul tables.
   - Or r241 F11's form: a part over cap under a ladder-written key.
   - The compound under the lever must differ from the default (K35) and
     equal a part-by-part build under the same lever.
   - If no compound part can carry the denied form, record the row
     UNREACHED with that reason and remove it from the active set.
   - The site is never re-aimed.
4. The bench inbox item, sent at the landing sha (main).
