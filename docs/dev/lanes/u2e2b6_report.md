# u2e2b6 — [CHECKERS] U2e-2 step 6: (f) deletion, (i) plants, (j) pin

Lane u2e2b6 (opus), 2026-12-05. Branch lane/u2e2b6, cut from lane/u2e2b5pin a98c2cb8c. Build go: owner
2026-12-04 "u2e2-build: go". Scope: this worktree plus `$PCREC_TMPDIR/scratch/u2e2b6/`.

Commits, in order: 52d71090f (closure r174b rulings 2), b6c1aa5c4 (GENERAL-4), a842b607c (STRUCTURE-2),
c21a3766e (f), 32582f571 ((f) follow-up: lever-table member floor), 5bba71288 (i), 48b9aa04a (j),
f59be3164 (gate item 4 as a check), 358db5b80 (S4251/S4252 red-cell headers), then this report.

## Premise test

Measured on the base build (a98c2cb8c, scratch `base-harness`) and on the (f) build (`f-harness`):

| build | levers | `(?<=ab)c` engine | WHY |
|---|---|---|---|
| base | `--harness=product` | `vm` | "a lookaround hosted as a checker product (its emitter is not built) at pattern offset 0" |
| base | `--harness=product --harness=product-emit` | `dfa` | — |
| (f) | `--harness=product` | `dfa`; `_search` on `abc` from 0 -> `2 3` (libpcre2 `2 3`) | — |

The premise held: the lever alone landed on the VM with the product-unemitted WHY before (f), and on the DFA with
the right answer after it.

(g) and (h) were checked as built before (f):
- `harness_levers.def` exists and has one reader each in the parser, the dump and the row gate.
- `decline_rows[]` has fact SETS.
- `revend_build_one(..., accepted)` carries the erasure conjunct.
- `tests/core/harness_levers_check.py` exists.

## Carried first

Closure r174b rulings 2 (commit 52d71090f):

- **CLOSURE-1.** product_edge.gen.py/.rxt now say "Eight of the ten blocks". The product_resolve by-class
  comment now says the floor is `search_from` or 0 since (d) and that the `\B` block witnesses it. Both `.rxt`
  files regenerate byte-equal, and no manifest row moved: the two added comment lines sit after every pinned row.
- **CLOSURE-2.** S4230's header now carries its actual red cells, each one an ASan heap-buffer-overflow:
  - `(?<!ab)c+` on `cc` from 0;
  - `-fno-premul-table` on `c` from 0;
  - `(?<!ab)c*\z` on "" from 0.

  `bcc` from 1 is GREEN on that plant. checkers.md's r174 records (3) now says the same.
- **CLOSURE-3.** checkers.md marks the superseded (b) Shape, FLOOR and B1 simulator text. The twin and edge
  table comments are emitted only under `-fcomments` (PCREC_CMT_NONESSENTIAL), so this is lever-only text and no
  abi event. A 40-row default spot check was 0 DIFF.

## Before (f)

**r174 ruling 4, GENERAL-4 (b6c1aa5c4).** rev-end's `resolves` member was redundant, so it is deleted: the
`rev-end` decline row is now `DFACT_PRIMED` alone.
- Evidence: the ten rev-end hosts (`(?<=ab)c+$` and nine others; list in checkers.md "AS BUILT, r174 GENERAL-4")
  gave 0 diff against libpcre2 with the kit's mdrv up to length 7, between 52K and 1.6M cells per host.
- New finding: once `resolves` is gone, the marked build's erasure conjunct becomes load-bearing. Deleting it
  alone (new plant S4250) is a compile-time internal error at `prime_pool_emit`: "a machine carries a
  start-index column (3 rows) that no machine role maps to a priming table".
- Sabotage rows:
  - S3889 retired.
  - S3997 and S3999 re-anchored.
  - S3999's "removed alone" leg is now S4250.
- run_core_tests.sh DSET_ROWS gained `lever (?<=ab)c\s*$ =rev-end 0`, so 6 rows became 7.
- The population re-run over the r172 population is OWED (job `427-u2e2b6-g4pop`).

**r174 ruling 3, STRUCTURE-2 (a842b607c).** Where the edge table equals the accept table, it is now folded. The
fact is derived once in `dfa_form_derive` (`fold_edge` → `DfaForm.edge_is_acc`). A folded machine emits no edge
table, and its floor-0 arm emits no edge record. This is lever-only.
- Answers: 0 diff on 9 patterns × {premul, `-fno-premul-table`}.
- New plants:
  - S4251, always fold: red on the RESOLVE edge cells.
  - S4252, never fold: red on the EDGE_FOLDS row.
- Size and compile cost, measured with lever + `--engine=dfa`, `instructions:u`, least of 3:

| pattern | bytes before | bytes after | instructions before | instructions after |
|---|---|---|---|---|
| `(?<=ab{64})b*` | 160,619 | 139,587 | 199,037,044 | 189,153,622 |
| `(?<=ab)c+` | 21,403 | 20,969 | 29,368,828 | 29,273,826 |
| `(?<!x{300})c+` (no fold) | 124,935 | 124,935 | 98,876,056 | 98,885,568 |
| `(?<!ab)c+` (no fold) | 23,013 | 23,013 | 30,162,895 | 30,173,488 |

## Built

**(f) (c21a3766e, 32582f571).** Deleted:
- the `product-unemitted` `analyses[]` row;
- `forces_product_unemitted` and `PRODUCT_UNEMITTED_WHY`;
- the `product-emit` lever: its `.def` row and its `PcrecHarnessOptions` field. The argv spelling went with the
  row, so `--harness=product-emit` is now "unknown option".

`product_seen` stays, because `ix_product` (the island exclusion) is its one caller.

Readers fixed by grep:
- 41 files moved from `--harness=product --harness=product-emit` to `--harness=product`. These include 33 sabotage
  REACH lines, the `.gen.py`/`.rxt` headers, run_product_emit.sh's LEVERS and run_core_tests.sh. The regenerated
  `.rxt` files are byte-equal.
- run_core_tests.sh's lever section: four product rows re-pinned to `dfa`.
- S3896 re-aimed to the island exclusion's mask: the row stays and answers `ENGM_DFA`, so it is distinct from S4006.
- S3992 re-anchored.
- S3994 re-aimed to `t3_product_applies` and renamed `S3994_lever_product_dead.sh`.
- harness_levers_check.py's member floor: 11 → 10.

Also in this change:
- tuning.md §2.32 row 2 rewritten (D80).
- `make strict` clean.
- Sabotage anchors all resolve (1,654 rows).
- Smoke checks:
  - `(?<=ab)c` and `bar(?=baz)` → dfa.
  - `(?<=ab)c|^d` and `\G(?<=ab)c` → vm, WHY `(?<=...) at pattern offset 0/2`.
  - The island refusal is intact.

**(i) (5bba71288).** run_product_emit.sh gained a DECLINE section: one libpcre2 cell per decline site, under the
lever. Each site got a deletion plant (a reader call removed, or a `.decline` role set to CDR_NONE). The table
gives each plant's actual red, verified with planted harnesses:

| site | row | witness | red on the plant | artifact delta |
|---|---|---|---|---|
| reseed | S4253 | `(?<=ab)c\b` `acabc`/0 | `-` (want `4,5`) | PREFILTER memchr-bounded→handoff, 15 lines |
| window-reseed | S4254 | `(?<=ab)c[de]f` `abcdf`/0 | COMPILE FAILURE: dfa_form_derive's re-seed guard | 410 lines |
| pinned | S4255 | `(?<!ab)c*` `abc`/2 | `2,3` (want `3,3`) | START reverse-pass→pinned, 94 lines |
| scan-head | S4256 | `(?<=ab)x{8}` `_match` `abxxxxxxxx`/2 | `-` (want end 10) | scan-edge jump + label, 2 lines |
| rev-end | S4257 | `x(?=a\n)a$` `xxa\n`/0 | `-` (want `1,3`) | SCAN unanchored→rev-end, 175 lines |
| cover-accept | S4258 | `a(?=bc)b?` `aabc`/0 | `1,4` (want `1,3`) | SCAN→cover, START→attempt-start, 167 lines |

rev-end's witness is re-aimed per GENERAL-4 to a primed `rdfa`.

Three sites have no answer witness:
- **landing** and **cover-entry**: UNWITNESSED. Deleting either moves no artifact on any of 18 product patterns ×
  {auto, `--engine=dfa`}.
- **landmark**: reaches its form (`-fno-rev-end` gives `landmark-walk`, a 174-line delta) but moves no answer on
  1.6M cells. It is a COST decline since (a), and S4000 remains its structural net.

All 15 new or edited rows' REACH commands answer their expect token on the (f) build.

**(j) (48b9aa04a).**
- `abcd\b|ab(?=cd)` joins product_check, and ACCEPT-UNIFORM's NOTE is now a `> 0` PASS pin; it measures 3 states.
- product_check moves from 805/80 to 819/79; collide from 784/80 to 798/79.
- Revert plant S4259 (`pcrec_dstate_accept_uniform` compares `accept` alone) is red: "abcd\b|ab(?=cd): facts:
  search: state 7 accept uniformity".
- No answer-level red: `abcd\b|ab(?=cd)d*` and `abcd\b|ab(?=cd)` emit byte-identical artifacts on the plant and
  give 0 diff over 1,611,328 cells each.

## Gate

| item | status | evidence |
|---|---|---|
| 1 strict | PASS | `make strict` clean after (f) |
| 1 make test | OWED | `420-u2e2b6-test` |
| test-core (local) | PASS on the pins | the re-pins in (j) came from this run's own output; the only other failure was the lever-table floor, fixed in 32582f571. Re-run OWED in 425/420 |
| 2 identity | OWED | `422-u2e2b6-sweep` (emit_sweep vs base-pcrec, 0 movers expected); the CLOSURE-3 spot check was 0 DIFF on 40 rows |
| 2 test-axes | OWED | `423-u2e2b6-axes` |
| 3 answer gate | OWED | `425-u2e2b6-gate`: `run_lookaround_diff.sh` under `LOOK_FLAGS=--harness=product` |
| 3a run_product_emit | OWED (partly measured) | in 425. DECLINE cells measured green on the (f) build; RESOLVE cells measured green on the STRUCTURE-2 build |
| 4 state count | PASS | 51 rows, each at or below its census `n_after` (sum 179 vs 294; 15 equal). Counts and engines are identical to the base under both levers. Now a two-sided pinned check (`tests/lookaround/product_state_count.tsv`, run_product_emit's STATE COUNT section) |
| 5 PROJECTION | PASS | see below |
| 6 ATTEMPT | PASS | run_core_tests.sh's ATTEMPT_ROWS section passed in the local test-core run |
| 7 plants | PARTLY | anchors resolve; REACH answered on the new rows; the full matrix and REACH_ONLY are OWED in `421-u2e2b6-mech` (15 rows in full, 68 rows REACH_ONLY) |
| 8 asan/ubsan | OWED | `424-u2e2b6-san` |
| local suites | OWED | memfn-arch, compound, codegen, rxtsource, startset: in `425-u2e2b6-gate` (frozen tree, `$S/gate/*.log`); also inside 420 |

Item 5, PROJECTION (13 alternatives, R = 250). The build counts equal E-4 exactly:

| rep | engine | search interned / charged / minimized | reverse interned (resolve) | answer cells vs libpcre2 |
|---|---|---|---|---|
| 1 | dfa | 3,265 / 1,420,138 / 15 | 7,001 (3,500) | `an` → `1 2`; `xn` → nomatch |
| 2 | dfa (match-here declined) | 6,515 / 4,015,274 / 28 | 6,986 (3,486) | `ann` → `1 3`; `xnn` → nomatch |
| 5 | dfa (match-here declined) | 16,187 / 19,029,358 / 67 | 6,941 (3,444) | `annnnn` → `1 6`; `xnnnnn` → nomatch |
| 10 | **vm** | refused | — | — |

Rep 10's WHY reads "dfa overflowed: subset construction exceeds 30000000 elements (N1 auto budget)". All rep
1/2/5 answer cells match libpcre2.

## Cost

Emitted size and compile cost for rep 1/2/5 (bytes are lever-on):

| rep | bytes | compile time | peak RSS |
|---|---|---|---|
| 1 | 788,952 | 0.16 s | 16 MB |
| 2 | 791,228 | 0.14 s | 19 MB |
| 5 | 797,794 | 0.52 s | 35 MB |
| 10 (VM, refused) | 66,906 | 1.37 s | 36 MB |

STRUCTURE-2's before/after table is under "Before (f)".

The full item-9 table (32 witnesses, lever vs default, bytes + `instructions:u` least of 3) is OWED as
`426-u2e2b6-cost`. Its outputs are `$S/cost_lever.tsv` and `$S/cost_default.tsv`, and the job ends on the
`COST-DONE` line.

## Carried

- **landing / cover-entry decline sites: UNWITNESSED.** Deleting either moves no artifact on 18 product patterns.
  The question for a later unit is whether these readers are reachable at all under the product.
- **landmark** is a cost decline. No answer witness exists, and S4000 is the structural net.
- **(j) has no answer-level red** for ACCEPT-UNIFORM. The structural pin is the net.
- Gate item 5's rep 1/2/5 cells and E-1/(a)-(j) witnesses as `.rxt` cells were NOT added. A new `.rxt` line moves
  the corpus pins, and they are measured here instead. If wanted, a follow-up re-pins with the census tools.
- The lever artifact is not byte-identical to the base under both levers, by design: STRUCTURE-2's fold and the
  CLOSURE-3 comments (comments only with `-fcomments`). The default must be 0 DIFF; that is OWED in 422.
- run_product_emit.sh's filename and "product-emit:" log labels are kept as names; the lever they once named is
  gone.

## STATE AT HANDOFF

STATE: delivered, validation OWED. Rulings file `u2e2b6_rulings.md`: empty at every checkpoint, so no R-n was
applied (last applied: none).

OWED queue jobs. Each runs on the lane tree (425 on a frozen git-archive of HEAD) with logs under
`/var/tmp/pcrec-pcrec/scratch/u2e2b6/`:

- `420-u2e2b6-test` — make test
- `421-u2e2b6-mech` — S4250-S4259 plus re-aimed S3896/S3992/S3994/S3997/S3999 in full; REACH_ONLY over 68 rows
- `422-u2e2b6-sweep` — default identity vs base `base-pcrec`, 0 movers expected
- `423-u2e2b6-axes` — make test-axes
- `424-u2e2b6-san` — make asan + make ubsan
- `425-u2e2b6-gate` — answer gate, run_product_emit, six local suites; completion line `GATE-DONE` in `gate.log`
- `426-u2e2b6-cost` — item 9 cost table; `COST-DONE`
- `427-u2e2b6-g4pop` — GENERAL-4 r172 population; `G4POP-DONE`, diff counts in `g4pop.log`

A fresh agent reads each verdict and fills the Gate and Cost cells marked OWED.
