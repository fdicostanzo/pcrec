# Lane u2e2b2: U2e-2 build step 2, the emitter's first commit (a) PRIME

Branch `lane/u2e2b2`, cut from 8ba158a7a. Build go: owner 2026-12-04,
"u2e2-build: go". Design: docs/design/checkers.md, "U2e-2: the emitter"
(REVISION 6), commit (a). Stopped before (b) RESOLVE, as briefed.

Commits: 4bd05c515 (the axis row, the pool emit site, the role accessor),
ad395142d (the .rxt file, the runner, the axis text and spec, the pins),
fe653fd13 (plants, the `prodemit` mech arm, the start-readers census),
536fb396d (emit_sweep's declared-new renumbering), plus this report's commit.

## Premise test

TRUE on the unmodified base (8ba158a7a, built in scratch):

    build/pcrec-harness --harness=product -p rx --features lookaround -o pt.c --pattern '(?<=ab)c'

stamps `RX_ENGINE "vm"` and `RX_ENGINE_WHY "a lookaround hosted as a checker
product (its emitter is not built) at pattern offset 0"` (the
`product-unemitted` decline), `RX_DFA_START "end-minus-width"`.
`product_check '(?<=ab)c' abcx` reads `facts primed 1110 resolves 0001 dist
0001 rows 3/1`, 4 search states; the artifact (under the levers, branch) has 4
classes, 3 priming rows over 3 priming classes, `before` 2. E-9's numbers (4
states x 4 classes, 3 priming rows, before 2) match the machine facts.

## Lever

`product-emit` already existed from step 1 (select_engine.c
`forces_product_unemitted`). Not rebuilt. It is exercised by
run_product_emit.sh: without it, `--engine=dfa` refuses (7 compile
failures on product_prime.rxt), so a dropped lever cannot pass on the VM.

## PRIME

- AXIS D: `primed` is row 1 of `dfa_seeds[]` (applies
  `!u->formw && pcrec_dfa_seed_rows(s->d) > 1`, cells through
  `pcrec_dfa_seed_of`); `seeded` is 2, `constant` 3. `DfaSeed`'s
  `bool table` became an `emit_table` column (NULL for `constant`).
- The priming table (`<p>_prime_<fwd|rev>_class[256]`, `_next[nrows*ncls]`)
  is emitted ONCE at file scope through the table pool by `prime_pool_emit`,
  called right after the stamps in `pcrec_emit_dfa` (before either entry
  branch). The role accessor `dfa_prime_of` maps dfa/adfa/nedfa to
  `Job.nfa.prime` and rdfa to `Job.rnfa.prime`, and asserts
  `nprime == prime->nrows`. `prime_pool_emit` loops over every Job machine
  (dfa, adfa, nedfa, rdfa, lmdfa, the x* set, xprio, chkdfa) and refuses
  with an internal error when a machine with `nprime > 0` is unmapped.
- Every start does the window walk and then the column read. Forward: the
  walk covers `[from - before, from)`, clamped at 0, or from 0 when `before`
  is unbounded. Reverse (`DfaDir.prime_at`): the walk goes right to left over
  `(e, e + before]`, clamped at the subject end. Then
  `<p>_<m>_primed_seed_state[row * NCLS + class]`. For `(?<=ab)c` the
  emitted text matches E-9's splice.
- No custom gotos, no new setjmp path. The pool's own `pcrec_tbl_done`
  accounting covers the tables (nothing pooled stays unemitted).
- The default output does not move. Primed machines are reached only under
  `--harness=product` (U3 lifts that). The only declared delta is the
  `--list-axes` seed rows: 1 primed, 2 seeded, 3 constant. The spec
  (registry.md ¶6¶3b) and emitter_form.md's Axis D table were updated in the
  same change. Nothing a default artifact carries moved, so this is not an
  abi event.

### Reconciliation 1: emit_attempt's 11 vs the design's 10

`emit_attempt` has 11 `last_accept_position = scan_position` sites
(emit_dfa.c 16325, 16347, 16354, 16375, 16382, 16388, 16416, 16424, 16428,
16434, 16439).

- Ten are scalar-bit records: `pcrec_sb_puts` gated on an `accept` bit of a
  view.
- The eleventh (16354) is the class-indexed record, which already reads
  `<p>_is_accepting_by_class[i*ncls + forward_class]` at run time (the
  word/`(?m)$` axis, M6.2 wave C).

The design's "ten records" counts the bit-gated ones. Its (state, view, atom)
helper should key the eleventh on its atom too, or say that it stays
table-read. This is for (c) to settle, and it does not touch (a).

### Reconciliation 2: does (a) need `primed` exact?

No. The over-approximation only adds a primed column where the answer does
not depend on it. Measured on `x*(?=ab)[ab]+`: its REVERSE column is primed
and emitted, and both the base and the branch read 0 bad over the
differential (every subject of a small alphabet, every start, `_search`,
`_match` and `_next` against libpcre2). An over-approximated column costs
bytes (one walk plus one table), never an answer. The design stands.

A corollary for the plants: a REVERSE-priming plant needs a witness whose
answer depends on the reverse column. Any lookahead past the match end also
gives the forward machine a nonzero adist, so every such witness
(`(?=ab)|a`: 570 bad with PRIME alone) needs (c) first. The reverse-priming
plant therefore moves to (c)'s commit. In (a), the reverse text is covered by
REACH (S4032 and the runner's block 7).

## Tests

`tests/lookaround/product_prime.rxt` (from `product_prime.gen.py`):
- 7 blocks and 62 cases; every expectation comes from libpcre2 10.46 through
  tests/lib/p2gen.py.
- `mg` lines are new: a global count by repeated probe searches, now a p2gen
  key.
- verify_rxt (python): PASS=62 FAIL=0 SKIP=0.

Oracle counts under both levers:

| run | passed | failed | compile failures |
|---|---|---|---|
| default compile (VM; test-corpus) | 62 | 0 | 0 |
| `--harness=product --harness=product-emit --engine=dfa` (branch) | 62 | 0 | 0 |
| the same levers, base harness (control) | 26 | 36 | 0 |
| `--harness=product --engine=dfa`, no product-emit (control) | - | - | 7 |

`tests/lookaround/run_product_emit.sh` implements gate item 3a. It is in
`make test-lookaround` and is the new mech arm `prodemit`. It checks:
- each FILES row under the levers;
- every block's artifact: `RX_ENGINE "dfa"` plus `primed_seed_state` (REACH,
  7 of 7);
- 10 `_match` cells, libpcre2 ANCHORED-verified (no `.rxt` line reaches
  `_match`).

An empty population is red. Result: checks passed 3, failed 0.

Differential (scratch cmp.sh): the lever artifact against libpcre2 over every
subject of the pattern's alphabet, every start, `_search`, `_match` and
`_next`.
- `(?<=ab)c`: 0 bad of 5463 (the base build has 314 bad).
- `(?<=abc)x`, `(?<=a[bc])x`, `(?<!ab)c`, `x(?<=ax)`, `(?<=a)b(?<=ab)`,
  `bar(?=baz)`, `(?<=a{300})c`: 0 bad.
- Witnesses that later commits own still read bad with PRIME alone:
  `(?=ab)|a` 570 and `z(?=ab)` 86 (both (c)), `(?<=ab)c+` 86 ((b)).

Plants (S4030-S4032, arm `prodemit`), drilled red by hand on the branch with
the runner (each applied, harness rebuilt, reverted):

| id | plant | REACH | drilled |
|---|---|---|---|
| S4030 | `seed_primed_applies` answers false (primed never taken) | `(?<=ab)c` artifact is DFA + `primed_seed_state[` | red: 0 pass / 16 fail (62 cases fail, 7 blocks lose the table, `_match` cells wrong) |
| S4031 | forward window one byte short (`before - 1`) | `prime_position = handoff_position > 2` | red: 1 pass / 6 fail (26 cases, `_match` abc@2 -> `-`) |
| S4032 | role map drops rdfa (the emit-entry role check is the net) | `x*(?=ab)[ab]+` carries `reverse_primed_seed_state[` | red: 0 pass / 4 fail (the internal error "a machine carries a start-index column (3 rows) that no machine role maps") |
| (c) | reverse priming window wrong | deferred to (c): no answer-bearing witness before (c) (above) | - |

The design's planned role-map plant was a primed `lmdfa`. No `lmdfa` is
primed today: the landmark site declines on `primed` (`decline_rows[]`), so
no pattern reaches that row. S4032 plants the same check (the
every-primed-machine-is-mapped loop) with a reachable witness.

`scripts/m6read_check_sab_anchors.py`: every plant applies. The mech matrix's
`VALIDATE_ONLY` passes on the 17 rows queued.

## Gates

- `make strict`: clean.
- `tests/core/start_readers_check.py`: green.
  - FIELD gains `prime` (r167 D6).
  - The census gains the role accessor `dfa_prime_of` (ACCESSOR), the pool
    site `prime_pool_emit` (EMIT, `+dfa_prime_of`) and five builder-side rows
    (`pcrec_build_nfa`, `prime_call`, `prime_build`, `pcrec_build_min_dfa`
    BUILD; `prod_open` FACT).
  - `build_dfa_body`'s READS gains `prime`.
  - The stale `emit_machine_tables` row was re-aimed to `seed_table_seeded`.
  - Reconciliation: the design said "one row: the role accessor". The
    emitter has exactly one reader of the table, but the builders in
    src/ir and src/opt also read `Nfa.prime`, so the census needs their rows
    too.
- The pins moved by the new file:
  - rxtsource census: CENSUS/RUNSH +1 file / +7 blocks / +62 lines;
    C3_PASS and C3_VERIFIABLE +62.
  - `manifest_s2_vm_forced.tsv`: +6/-1. All 7 blocks are `--engine=vm`
    start-set movers. `(?<=ab)c`'s (text, options) twin `startpos.rxt:69`
    now sorts after `product_prime.rxt:26`, which takes its id.
  - `(?<=abc)x` keeps `d27/adversarial.rxt:77`.
  - `tests/axes/start_landing_movers.tsv` and `tests/ucp/ctxnode_route.tsv`
    also name `startpos.rxt:69`. Both are read by explicit id (a floor count;
    a per-row compile), so they are unaffected.
- emit_sweep, dumps stream:
  - `--dumps-declared-new` had no renumbering for a KEY@ORDER row inserted
    before its key's other rows; `gone` has it.
  - Fix (536fb396d): the same rule, mirrored.
  - Checked both ways on the dumps stream against 8ba158a7a: declared,
    0 movers; undeclared, 1 mover (the seed rows).
- Compile cost, `instructions:u` (perf stat), base against branch, default
  compiles:

  | pattern | base | branch |
  |---|---|---|
  | `(?<=ab)c` | 36,852,545 | 36,856,145 |
  | `a(b\|c)+d` | 58,040,403 | 58,039,548 |
  | `[a-z]+ing` | 101,266,764 | 101,266,647 |

  All within noise. The added work is `prime_pool_emit`'s 10-machine loop,
  which skips any machine with `nprime == 0`.
- Emitted bytes (lever DFA artifact against the default VM artifact):

  | pattern | lever DFA | default VM |
  |---|---|---|
  | `(?<=ab)c` | 15366 | 22082 |
  | `(?<=abc)x` | 15558 | 22095 |
  | `(?<!ab)c` | 16758 | 22315 |
  | `x*(?=ab)[ab]+` | 21894 | 29003 |

- Ride-alongs from r170b (the CHECKSNEW-2 prefix plant in
  harness_levers_check.py; CHECKSNEW-7's short-extra length test in
  product_check): NOT triggered. This lane touched neither check.
- The full `make test`, the mech rows and the full emit sweep are OWED (the
  queue jobs below). Locally run: run_product_emit.sh, verify_rxt,
  run.sh under both levers, `make test-spec test-spec-history`, strict,
  start_readers_check, the anchor check, the mech field validation.

## Next unit

(b) RESOLVE, per checkers.md's order:
- witness `(?<=ab)c+` (86 bad with PRIME alone);
- then (c), the accept value. Its witnesses are `(?=ab)|a` and `z(?=ab)`.
  (c) also takes the reverse-priming plant (above) and reconciliation 1's
  eleventh record.

## STATE AT HANDOFF

- Branch `lane/u2e2b2`. Head: this report's commit, on top of 536fb396d.
  Worktree clean after it.
- Queued (niced; `bash -n` and `--dry-run` passed):
  - `310-u2e2b2-test`: make test via perfrun.
  - `311-u2e2b2-mech`: S4030-S4032 plus the 14 rows whose anchor lines the
    branch changed: S222 S269 S276 S3074 S439 S460 S468 S480 S744 S74 S787
    S83 S881 S887.
  - `312-u2e2b2-sweep`: full emit_sweep against 8ba158a7a with dumps,
    declared `--dumps-declared-new=--list-axes:seed@1`. Expected movers: none
    beyond that.
- Not waited on; verdicts go to the queue's watcher.
- Rulings file `docs/dev/lanes/u2e2b2_rulings.md`: empty at every
  checkpoint; no R-n.
- Scratch: /var/tmp/pcrec-pcrec/scratch/u2e2b2/ (ref build, oracles,
  differential, job scripts).
