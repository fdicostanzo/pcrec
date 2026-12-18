# flipref3 report: [FLIP-LOSSES] unit 2d, the description's per-kind rule (byte-identical)

Lane flipref3 (opus), 2026-12-18. Branch lane/flipref3, cut from main f45805433. Design:
docs/design/dfa_engine/flipcand_design.md rev 2.4, "Small refactors" 2d and H1 "THE LOOKBEHIND DESCRIPTIONS AND
RM-7" (1). Rulings applied: D168 add. 5, R-a, R-b, F7 (B) with its three overrides (r248 and r249 rulings), D207
(no emitted byte moves), D195 (no public bit).

## Summary

Unit 2d is built as the byte-identical refactor the design specifies, and nothing more. Its code is in 17e3c292e.
Its checks, sabotage rows and pins are in a4d763e78.

- src/facts/desc.c now holds the piece description's PER-KIND RULE, `pcrec_pd_node`. It mirrors `pcrec_ph_node`. The
  repeat decision sits beside it as `pcrec_pd_rep_form`, with `pcrec_pd_of_rep` for the description each decision
  writes. desc.c also holds the public byte alphabet `pcrec_pd_bytes`, which moved here from req.c's static
  `rb_pd_join`/`rb_pd_same`/`rb_pd_bytes`.
- Every default description write in the run walk (src/facts/req.c) now reads the rule. The `A_REP` decision is asked
  ONCE per repeat (`RbRep.form`). That one answer is T2 row 1's predicate at the default arms, and it is the
  description rows 1-3 write.
- Restored arms keep their old writes. Under any restored arm, row 1 keeps `runs.maxw == 0`, and rows 1-3 write their
  own old form.
- Not touched: the item (`rb_look_item`, `rb_ctx_item`, `rb_zero_look_pos`, `rb_guard_of_head`) and its five anchors.
  No facts.def row, listing or limit was changed.
- Verified before 19:50 (results below): the 2d facts are identical to main's build. I compared 16 patterns, the
  design's witnesses among them, under the default and all six restore arms: 112 compiles, 0 diffs. The three
  override witnesses print the values the design gives. Two hand plants show that both override paths are needed.
- OWED (queued, not-before 01:00): the full identity sweeps, the corpus-wide restore gate, make test and 15 mech
  rows.

## 2d Per-kind rule

THE RULE (src/facts/desc.c, `pcrec_pd_node(cx, cfg, a, body, pos)`). Its arms follow the design's list:
- `A_CLASS` and `A_WCLASS` (each its own arm, for the wclass census [5b]) give the caller's position, or none if the
  caller has none.
- `A_EMPTY` gives `unit`.
- `A_EOL`, `A_CTX`, `A_GSTART`, `A_KRESET`, `A_LOOK` and a check callout give `zero`.
- A consuming callout, `A_BREF`, `A_VAR` and `A_CALL` give none.
- `A_CAP` and `A_ATOMIC` give their body.
- `A_REP` gives `pcrec_pd_of_rep(pcrec_pd_rep_form(a, body))`.
- `A_CAT` and `A_ALT` are an internal error, as in `pcrec_ph_node`.

There is no `default:`, so `-Wswitch` is the alarm when a kind is added. The rule reads only the node, the body and
the caller's position. desc.c still includes no facts_derive.h (run_facts_checks.sh CARVE is unchanged and its
include check passes). `grep -n 'RbWalk\|RbRuns\|rn_' src/facts/desc.c` prints nothing.

THE REPEAT DECISION (`pcrec_pd_rep_form`) says UNIT when the body is described and its WIDEST group has width 0.
`pd_norm` sorts groups by width, so this is the same test as "every group width 0". It requires `ng >= 1`, so a wall
body cannot pass vacuously (r248 F8). Otherwise it says POW when `rmin == rmax`, else NONE.

THE WALK'S READS (src/facts/req.c):
- `rb_class_into` passes the class's byte set as `pos`.
- `rb_zero_unit_into` now takes the node and asks the rule. Both T3 cases (`RB_ZERO_EMPTY`, `RB_ZERO_UNIT`) call it,
  column-aligned so S1925's `RB_ZERO_ITEM` anchor is unmoved. The row tables (S1921, S1922, S1928, S1929) are
  unchanged.
- `rb_zero_item_fin` reads the rule for its `zero`.
- `rb_gap_into` takes the node and asks the rule (none).
- `rb_rep_val` asks `pcrec_pd_rep_form` once into `RbRep`. T2's row predicates now take `(w, q)`. `rb_rep_width0`
  answers `q->form == PD_REP_UNIT` at the default arms and `runs.maxw == 0` under any restored arm.
- `rb_rep_desc` gives rows 1-3 the rule's description of that decision at the default arms. Under a restored arm it
  gives the row's own old form (unit, copies, none).
- `rb_assert_into`, `rb_rep_best_val` and `rb_rep_gap_val` keep their `none` writes. `rb_init`'s `unit` is the
  accumulator's identity, not a node's description, so it stays.
- `pcrec_req_walk`'s `PdCfg` names `&pcrec_pd_bytes`.
- `rn_common_head` and `rn_common_tail` call `pcrec_pd_bytes.join`.

WHY BYTE-IDENTICAL AT THE DEFAULT ARMS: row 1 fires exactly when the decision is UNIT. Row 2 fires exactly when it is
POW, because it is not UNIT and `rmin == rmax`. Row 3 fires exactly when it is NONE. So each row writes what it wrote
before: unit, `pcrec_pd_pow(body, rmin)`, none. The remaining question is whether the decision is UNIT exactly where
`runs.maxw == 0` held before. That is r248 ready2d's argument, and the identity sweeps test it over the whole corpus.

DESIGN SENTENCES THE CODE CONTRADICTS: none that matter.
- The design says the walk's "two `rb_zero_unit_into` arguments" read the rule. Here the argument became the node
  itself and the ask moved inside `rb_zero_unit_into`. It is the same rule with one call site, so only S1926's line
  needed a re-anchor.
- S1906's witness had to change (below).

DOCS: src/facts/CLAUDE.md's desc.c line names the rule, the decision and the alphabet. Its anchor list moves
S1905/S1906 to desc.c and adds S4640. Two wordings were compressed to stay under the 12 KB limit: 12,283 bytes. desc.h's
header no longer says the alphabet is req.c's. The design text was not edited (the lane has no design charter).

## Restore gate

The design's three override witnesses, at the 2d build (`build/pcrec-harness --features all
--harness=restore=ARM --emit-facts`). Each equals the design's "today" value:

| arm | witness | value at 2d |
|---|---|---|
| empty | `[ab](?<=(?:a{0})*b)x` | `req_set 120`, `req_whole_run none` |
| zero | `xy(?:\b)*zw` | `req_whole_run 78797a77` |
| rep | `xy(?:a{0})*zw` | `req_whole_run 78797a77` |

THE OVERRIDES ARE LOAD-BEARING. I planted each one by hand and reverted it.
- Row 1's predicate ignoring the restored arm: under zero and rep both witnesses split to `7a77`, as r249's critic
  derived. The empty witness does not move (row 1 is passed over there).
- `rb_rep_desc` ignoring the restored arm: the empty witness moves to `98,120` / `6278`, exactly the design's "rule's
  unit would list". zero and rep do not move.

So each witness detects the plant on its own override.

SPOT IDENTITY vs main's build (f45805433, build/pcrec-harness), before 19:50: 16 patterns × {default, empty, zero,
rep, tie, alt, look} `--emit-facts` = 112 compiles, 0 diffs. The patterns were the three override witnesses,
`x(?:ab){1,2}(?:y|zz)`, and the S1905, S1906, S1907, S1910, S1925, S1926, S1927, S3374, S451 and S1653 witnesses plus
two more.

The design's corpus-wide gate ("`--emit-facts` over the corpus under each restore arm, REF vs SUBJECT, with the three
override witnesses run by name") cannot be run through scripts/emit_sweep.py. It refuses a `--harness=` lever outside
`--axis-arm`: `emit_sweep.py: error: --extra/--extra-base carries a --harness= lever without --axis-arm AXIS`. So the
lane wrote a scratch gate, `$PCREC_TMPDIR/scratch/flipref3/restore_gate.py`. It is not committed: per [TEST-HARNESS-
MIN], it is the least that gives the verdict. It enumerates the corpus with emit_sweep's own `enumerate_corpus`, so it
has the sweep's population. It runs every arm of walk_arms.def, compares `--emit-facts=byte,utf8` stdout and rc
between REF and SUBJECT, and checks the three witnesses' values on SUBJECT. It exits nonzero on any diff, a bad
witness or an empty population.

Trial on 30 corpus patterns plus the witnesses: `restore_gate: DONE arms=6 patterns=33 compared=198 diffs=0
witnesses_bad=0`. The full run is OWED (job 306).

## Byte identity

OWED. Queued as box-queue jobs, every one `not-before 2026-12-19T01:00` and every one after the build job. REF is
f45805433, the lane's parent, built from `git archive` by job 300 into
`$PCREC_TMPDIR/scratch/flipref3/ref-f45805433` with pcrec-harness beside it. SUBJECT is the worktree build at
a4d763e78 (later commits are docs only). Each sweep's verdict line is `emit_sweep: DONE rc=0`, with every stream
`movers=0 asymmetric=0`. The FACTS stream (stream 6) is included with NO filter.

| job | arm |
|---|---|
| 301-flipref3-sweep-base | base (`--features all`, every stream) |
| 302-flipref3-sweep-utf8 | `--extra="-e utf8"` |
| 303-flipref3-sweep-start | `--arms start` |
| 304-flipref3-sweep-deny | `--extra=-fno-long-lookaround-dfa --no-differ-floor` |
| 305-flipref3-sweep-trace | `--ref f45805433 --tree-rev a4d763e78 --trace` |
| 306-flipref3-restore-gate | the restore gate above, full corpus, all six arms |

Not an abi event (D207): no emitted byte is meant to move. If a sweep reads a mover, the STOP RULE applies: report
it; do not re-pin.

## Checks and sabotage

Sabotage ids come from the brief's range: S4640 is the one new row. `ls tests/mech/sabotages | grep -E '^S46[45][0-9]_'`
printed nothing before it was taken, in the worktree and across worktrees/*.

| row | change | evidence |
|---|---|---|
| S4640 `pdrule-split-as-copies` (NEW, [2d], suites facts) | plant: `pcrec_pd_rep_form` answers POW for every repeat | Hand plant: `x(?:ab){1,2}(?:y|zz)` `req_pieces` goes from `none`/`decline:not-fixed-width` to `4:[120][97][98][121]\|5:[120][97][98][122][122]`. run_facts_checks.sh [facts-rep] goes red on that cell (and [facts-pieces] on `x.*y`). REACH prints `REACH-PDRULE-SPLIT` on the clean build. The fact reader's witness `(?<=ab{1,2})c` joins at unit 4. |
| S1905 (RE-AIMED to desc.c, F7 (B)) | the decision's described test dropped: a wall body counts as width 0 (r248 F8's vacuous reading) | Same witness `(ab)x\1*y`. Hand plant: spanarms.rxt 10 cases failed; clean 0. |
| S1906 (RE-AIMED to desc.c, NEW WITNESS) | reads the NARROWEST group (the minimum width) | The old witness `ab(?:c?){2}de` cannot reach the new site: its body `c?` is not fixed-width, so it has no description. New witness `ab(?:c|){2}de` (groups of width 0 and 1). Its rows, both engines, were added to tests/litscan/spanarms.rxt with libpcre2 10.46 expectations via tests/lib/p2gen.py. Hand plant: 6 cases failed; clean 3193 passed, 0 failed. REACH re-aimed to the new pattern (`RX_REQ_RUN "6162"`). |
| S451, S1653, S1927, S1926 | RE-ANCHORED: same intent, the line text changed (`pcrec_pd_bytes.join`; `rb_gap_into(w, acc, a, ...)`; `rb_zero_unit_into(w, acc, a)`) | `scripts/m6read_check_sab_anchors.py`: 1758 rows, 0 stale |

| check | result |
|---|---|
| `make strict` | clean |
| `bash tests/codegen/run_facts_checks.sh` | 21 passed, 0 failed. [facts-rep] has 18 cells: `x(?:ab){1,2}(?:y|zz)` plus the three override witnesses were added, so the restore overrides are pinned permanently, not only at this landing |
| `python3 scripts/m6read_check_sab_anchors.py` | 0 stale anchors; all runner plants apply |
| `bash tests/ci/cloud_population.sh` | green after `make cloud-reweight KIND=mech`; tests/ci/cloud_mech_shards.tsv was committed |
| `python3 scripts/check_sab_reach_arms.py --selftest` | green |
| `python3 -I scripts/regen_pins.py` (under boxlock) | lost=0, problems=0. It re-pinned rxtsource, the startset s2 vm manifests and tests/memfn/d3_census.tsv + d3_floor.tsv (the census gained the two new compiles). These are committed. The d3 floor is kit-adjacent: the manager should check it with the kit if needed. |
| `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh tests/litscan/spanarms.rxt` | 0 `UNDOCUMENTED refusal` |
| `bash tests/harness/run.sh tests/litscan/spanarms.rxt` | 3193 passed, 0 failed |
| `make test-plan-lint` | 2 passed, 0 failed |
| `python3 -I scripts/summary_lint.py --drift` | rc 0. It names 2 drifted summaries (checkers_lookaround.md, search_kit.md) on `[FLIP-LOSSES]` and memfn requests.md. This lane did not cause them: it did not touch plan.md or requests.md. |

OWED: make test (job 307) and the mech rows (job 308): S4640, the re-aimed and re-anchored S451 S1653 S1905 S1906
S1926 S1927, and every other row anchored in a function 2d edited: S456 S465 S1887 S1907 S1910 S1925 S3374 S3382.

## STATE AT HANDOFF

STATE: built; validation OWED.
- Commits on lane/flipref3: 17e3c292e (code), a4d763e78 (checks, rows, pins), plus this report's commit.
- Last ruling applied: none. flipref3_rulings.md was empty at every read.
- OWED queue keys. All are `not-before 2026-12-19T01:00`; 301-308 each wait for the build job to go green:
  - `300-flipref3-build` (make -j16, plus REF f45805433 built to scratch)
  - `301-flipref3-sweep-base`, `302-flipref3-sweep-utf8`, `303-flipref3-sweep-start`, `304-flipref3-sweep-deny`,
    `305-flipref3-sweep-trace`: completion line `emit_sweep: DONE rc=0`, every stream `movers=0 asymmetric=0`
  - `306-flipref3-restore-gate`: completion line `restore_gate: DONE ... diffs=0 witnesses_bad=0`
  - `307-flipref3-maketest`: perfrun log `job.log.make`, verdict via `scripts/verdict`
  - `308-flipref3-mech`: 15 rows, `== mech run COMPLETE: 15 rows ...`; S4640 S1905 S1906 should read DETECTED
- The job scripts and the gate live in `$PCREC_TMPDIR/scratch/flipref3/` (jobs/, mkjobs.sh, restore_gate.py) and
  must stay until the jobs have run. REF build: `scratch/flipref3/ref-f45805433`.
- Nothing was run on the box after 19:50. Nothing was written outside the worktree and the lane scratch. All hand
  plants were reverted: `git diff` is clean against the commits.
