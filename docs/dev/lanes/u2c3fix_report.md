# Lane u2c3fix report (2026-12-04)

Branch `lane/u2c3fix`, worktree `worktrees/u2c3fix`, cut from `lane/u2c3` at ba41cd4b9. It carries
review r161's FIX-NOW list, two rulings (`primed` as a machine fact; priming overflow through the
decline table), and the three u2c3tri reds. Everything is still dark. Default bytes did not move:
no abi bump. Rulings file `u2c3fix_rulings.md`: empty at every checkpoint.

Commits: 0c1c39b66 (merge u2c2fix), 2f8bc80f3 (merge main), e3525eba3 (WIP 1, triage reds),
c83cefbe4 (WIP 2, code), 813657744 (WIP 3, sabotage rows), f00c368a1 (WIP 4, docs and pins), plus
this report.

## Premise test

Each ruling's premise was checked before building on it. All of them held.

- r161 COMPLEXITY-2 (the sparse read is a linear scan): it held. With the pre-fix linear read put
  back as a plant (S3904), `(?:ab(?<=ab)){K}` costs x7.2 CPU per doubling (K^3). Fixed, it costs
  x4.4-4.9.
- COMPLEXITY-3 (the walk table is uncharged and per build): it held. Charging cells only gives
  13,023 on `xy(?:(?<=xy)){1000}z`. Charging the walk's work gives 1,015,023.
- `primed` as a machine fact: the column can be read after the build. A constant column is common
  (`foo(?<=oo)`). Reading primed off the column agrees with the behavioural control on all four
  machines of every case.
- IDENTITY-1: it held. Before the fix, the priming-decline row's optional build refused the
  compile. Planting the old behaviour (S3910) reproduces the refusal.
- COMPLEXITY-5 (the 13-alternative family refuses): it still refuses on this branch. The priming
  table builds (3,264 rows), then the search build refuses at the 32,000-state cap in 2.0 s. The fix
  stays PLAN, as ruled.

## Merge of u2c2fix

`lane/u2c2fix` was merged alone (0c1c39b66). Two files conflicted:

- `docs/dev/history/claude_md/docs__dev__lanes.md`: resolved as a union.
- `tests/core/product_check.c`: resolved as a union. `run_count`/`count_charged` sit before the
  CK_OPTDECLINE block, which keeps its `opt_arena_grew` / `OPT_ARENA_MAX_GROWTH` / `arena_held` /
  `run_optdecline`.

`make strict` was clean after the merge. `main` then merged cleanly (2f8bc80f3) and brought in the
r161 review.

## Triage reds

The three u2c3tri reds were fixed in e3525eba3:

1. **test-registry `limits_check`**: `GCHK_PENDING` (-1) was an undispositioned constant. It is a
   sentinel, not a limit, so it now has a row in `NONLIMIT_ALLOWLIST` with its reason.
2. **test-codegen `run_facts_checks` (include graph)**: `src/opt/dfamemo.c` included the
   facts-private `facts_derive.h`.
3. **test-codegen `run_facts_checks` (link symbols)**: `dfamemo.c` called the facts-private
   `pcrec_width_walk`.

Reds 2 and 3 were fixed as ruled, with the carve-out shape. The new public header
`src/facts/nfa_width.h` declares the NFA-grain width walk, and `kset.c` still defines it.
`facts_derive.h` includes the new header. `dfamemo.c` and `product_check.c` include `nfa_width.h`,
and `dfamemo.c` is NOT made a facts owner. The check reads the header as public
(`PUBLIC_HDRS`), the Makefile's `FACTS_HDRS` lists it, and `src/facts/CLAUDE.md` states the
NFA-GRAIN SURFACE rule.

Results: `limits_check` 44 passed, `run_facts_checks` 18/0.

## Fixes by id

- **COMPLEXITY-1(a)**: each start-index column row's closure is charged by its list length, even
  when the row projects to an existing state (dfa.c seedcol loop). Sabotage S3911. Two count pins
  moved, with reasons: n=31 to 474,073 in [440000, 510000], and the 73-class n=26 to 317,453 in
  [290000, 345000].
- **COMPLEXITY-2**: the sparse `gchk` is expanded once per state (`gchk_expand`: a stamped dense
  buffer `cq`/`cqstamp`/`cqgen`), so `gchk_get` is O(1). `CloProd.gchk` and the closure's gchk
  parameter were deleted. The CPU ratio row builds K=1024 and K=2048, takes the least of 3 builds
  for each, and allows at most x6.0. Fixed it measures x4.35-4.85, planted x7.24. 6.0 is the
  midpoint, not a tuned figure. Sabotage S3904.
- **COMPLEXITY-3, including 6(c)**: `prod_reach` became `near_table`. It is built once per `Nfa`
  inside the priming walk and stored on `PcrecPrime` (`near_off`/`near_slot`). It is charged by its
  work (states entered plus edges crossed) through `subset_charge`. `prod_open` reads the table from
  `nfa->prime`, guarded by a DFA_INVARIANT. A new count row pins `xy(?:(?<=xy)){1000}z` at
  1,015,023 in [940000, 1090000]. Sabotage S3912 (cells-only charge, 13,023).
- **COMPLEXITY-5 (doc)**: `PROJECTION-NONMONOTONE` in `checkers.md` is restated. The growth is
  ~w_c-fold. The 13-alternative family is its pin (base builds 144 states; this branch refuses).
  The row is a GATE INPUT of U2e-2, the unit that admits the product, and its trigger is marked
  FIRED.
- **CHECKS-1**: product_check runs `pcrec_scanedge_dfa` on the search, match-here and retry
  machines (skipped on a declined machine), and the simulation takes scan edges
  (`fwd_end_from`). Two rows: S3905 (seedcol not remapped) and S3906 (rows >= 1 not roots).
- **CHECKS-2 + SIMULATE-2**: the facts line is behavioural on search, match-here, retry and
  reverse:
  - primed <=> some start's answer moves between its column row and row 0;
  - dist_accepts <=> a reached accept read a nonzero adist;
  - resolves <=> the AST's lookaround side;
  - row 0 == s1u.

  Reverse evidence is driven from every end e in 0..n. Sabotage S3913, a checker-list primed that
  this control catches.
- **CHECKS-3**: the REACH floors were re-aimed at witness cases. S3839 is `\(\?<=ab\)c` and S3840
  is `a\(\?=bc\)b\?`. Both witnesses are among the red lines when planted.
- **CHECKS-4**: S3907 (`before` one short, 94 red), S3908 (priming `cap` ignored, 2 red) and S3909
  (GCHK_PENDING interned, 1 red: the 512 count row).
- **CHECKS-7**: `point_looks` FAILs a case with more than 64 lookarounds (SAVE_MAX 64 plus an
  `over` flag).
- **SIMULATE-3**: `\G` hosts are seeded from `s1g`. A `\G` host with a consumed checker is NOTEd
  "not driven". Two cases were added: `\Gc(?=ab)` (all @from PASS) and `\G(?<=ab)c` (NOTEs).
- **CHECKS-5 (doc)**: the `before = -1` arms are UNWITNESSED until U6 (checkers.md 3.2, r161
  paragraph (f)).
- **CHECKS-6 (doc)**: the `run_core_tests.sh` comment now says 14 NOTE->PASS and 6 new NOTEs.
- **PLAN rows** in the carried table, each with a trigger:
  - SEEDCOL-DEDUPE: COMPLEXITY-1(b).
  - PRIME-WALK-WIDTH: COMPLEXITY-4.
  - DEPTH-WALK-PRIMITIVE: COMPLEXITY-6(a).
  - CLASS-REFINE-COPIES: COMPLEXITY-6(b).
  - The fix for COMPLEXITY-5 lives in the PROJECTION-NONMONOTONE row, with the fired trigger.

**Bug found and fixed in this lane** (not filed as a K entry, because it was in this lane's own
code): K=2048 segfaulted in product_check. The cause was a use-after-free: product_check ran
`pcrec_scanedge_dfa` on a DECLINED machine. The landing of a decline releases the arena its rows
lived in (ASan: `arena_top_unwind`). Now the scan-edge pass is skipped on a declined machine, and
`pcrec_dfa_primed` returns false for a declined machine. No other out-of-scope bug was found, so no
K172+ was filed.

## primed as a machine fact

`PcrecDfaFacts` is now {`resolves`, `dist_accepts`}. `bool pcrec_dfa_primed(const Dfa *d)` (dfa.c)
returns true iff some row >= 1 of the built start-index column differs from row 0 at some atom. It
returns false for a declined machine. It is a derivation over the built column, so minimization and
scanedge, which remap the column, keep it true by construction. There is no second writer.

`checkers.md` 3.10 marks rev 3's checker-list reading as SUPERSEDED and points to 3.2's r161
paragraph (d). That paragraph records the 77-of-178 constant-column measurement and the
answer-free argument.

product_check checks the fact behaviourally on all four machines: the `facts` line's `primed` digit
matches whether any start's answer moved. The S3913 plant goes red on 10 lines.

## Priming overflow via the decline table

- `pcrec_prime_walk(cx, nfa, maxrows, maxcells, host, optional)` runs through
  `decline_framed`, the same arm/setjmp/land helper `pcrec_build_dfa` now uses.
- The record is `prime_machine[optional]`.
- An overflow goes through the ONE `dfa_decline` with the HOST's kind:
  - a mandatory host refuses, as before;
  - an optional host declines: it sets `overflowed`, the arena-top unwind releases the walk's arena
    and the table is not kept.
- `dfamemo.c`'s `prime_build` passes the host's `optional` and traces "built" or "overflowed". A
  failed walk ends the host build as a decline.

The witness is product_check's CK_PRIMEDECLINE row. It uses the n=32 family through an optional
build first over its Nfa. The compile does not refuse, `overflowed`=1, no table is left, the charge
is 97,782 and the arena grows by +0. Sabotage S3910 (always mandatory) turns it red with the old
refusal.

Doc:
- 3.1's build-site table: the priming row reads "the HOST's kind".
- 3.11's ONE-decline-exit paragraph: one sentence saying "optional never refuses" holds by
  mechanism, not by compile.c's build order.

## Gates

| gate | result |
|---|---|
| `make strict` | clean (after the final code) |
| `make test-registry` + `make test-codegen` (nice 19, one run, 398 s) | rc 0, no `*** [test-` lines |
| `tests/core/run_core_tests.sh` | green. product_check 543 PASS / 51 NOTE / 0 FAIL / 0 inconclusive (pinned). scope_check 48 sub-checks |
| product_check re-pin 528/41 -> 543/51 | +12 PASS / +10 NOTE from the two `\G` cases; +3 PASS rows: priming-decline, walk-work count, CPU ratio. Reasons are in `run_core_tests.sh` |
| CPU pin | x4.35-4.85 per doubling, at most x6.0 (planted x7.24) |
| `m6read_check_sab_anchors.py` | all anchors resolve (1551 rows). No existing row needed re-anchoring |
| `check_claudemd_size.sh --all` | within limits |
| emit spot check vs main (038a7ccc5, built in scratch), 10 patterns x {auto, dfa}, `--features all`, lookaround ones included | 20/20 byte-identical, stderr identical |
| `instructions:u` (perf stat -r 5) vs main, heavy rows + the nested-loop/context family | worst +0.018% (`(?:a(?=b))+(?:(?:c(?=d))+)+e`); `(a\|b)*a(a\|b){12}` +0.003% |
| plants | each of S3904-S3913 drilled red by hand (FAIL lines: 1, 2, 1, 94, 2, 1, 1, 2, 1, 10). S3839-S3844 re-drilled red: 75, 42, 70, 57, 1, 14 |
| full `make test` | OWED: queue job `210-u2c3fix-test` |
| mech S3839-S3844 + S3904-S3913 | OWED: queue job `211-u2c3fix-mech` (16 rows field-validated) |
| full emit sweep vs main | OWED: queue job `212-u2c3fix-sweep` |

## STATE AT HANDOFF

- Branch `lane/u2c3fix` is committed and clean. HEAD is this report's commit.
  It is not merged to main.
- Queue jobs, all owner u2c3fix, each stage niced:
  - `210-u2c3fix-test`: make test via perfrun.
  - `211-u2c3fix-mech`: S3839-S3844 and S3904-S3913.
  - `212-u2c3fix-sweep`: emit_sweep `--ref main`, out `/var/tmp/pcrec-pcrec/scratch/u2c3fix/sweep`.
- Nothing is running from this lane. Scratch is in `/var/tmp/pcrec-pcrec/scratch/u2c3fix/` and is
  not committed. It includes a main build under `main/`, which the manager can delete.
- Open for the manager:
  - COMPLEXITY-5's fix is PLAN and still refuses the 13-alternative family. It is a gate input of
    U2e-2.
  - The CPU ratio row is a timing assertion inside `make test`, with ~25% margin each way. It is
    least-of-3 and niced. If it flakes under a loaded box, the cure is the margin, not a retry.
