# flipref2 report: [FLIP-LOSSES] units 2c (arch RM-1) and 2d (arch RM-7)

Lane flipref2 (opus), 2026-12-18, branch lane/flipref2 cut from main 4cf0c3a1a. Design:
docs/design/dfa_engine/flipcand_design.md rev 2.1, "Small refactors (D191 add. 2)" 2c and 2d. Build go: D212 add. 1
(`flip-build-go`) and the flipcen census (C-E1 PROCEED for 2c, C-b1 PROCEED for 2d).

## Summary

STATE: stopped (2c delivered; 2d STOPPED under the brief's STOP RULE, a design premise fails).

| unit | commit | state |
|---|---|---|
| 2c arch RM-1 | ae894f6e8 (+ b42720b4b, the src/ir/CLAUDE.md line) | built, byte-identical on every arm run (table in "Byte identity") |
| 2d arch RM-7 | none | NOT BUILT: the design's shape for the stored item cannot be built byte-identically (finding D1 in "2d Stored item") |

PREMISE TEST. The three 2c joiners: **3** found, each the shape the design says (`unanch_start`'s row x atom loop,
`reseed_cell_accepts`'s, `dfa_form_derive`'s precondition (8) atom x row loop with the `s1g` cell after each atom's
rows). The five RM-7 sabotage anchors: **5** found (`scripts/anchor_map.py` over `rb_look_item`, `rb_ctx_item` and
`rb_zero_look_pos`: S3372, S3373, S3378 in `rb_look_item`; S3376 in `rb_ctx_item`; S3377 in `rb_zero_look_pos`; each
anchored once, matching the design's list).

Findings, reported rather than absorbed:
- D1 (2d, STOP). The item is not a fact of the pattern alone. The run walk assembles it at each lookaround from the
  body's walk value, at every level of nesting. A producer run before the walk would have to walk every lookaround
  body a second time. This is set out in "2d Stored item".
- C1 (2c, witness). The design's counting witness for `seedit-pre8-s1g` is "a primed `\G` compile". No such
  compile reaches precondition (8) on the DFA route. I probed every pattern line of the corpus (7,171 distinct)
  with a temporary probe that is not committed. No compile that enters the (8) loop has `s1g[] != s1u[]`, whether
  the machine is primed or not. A primed `\G` host routes to the VM. The row's witness is therefore the primed
  compile that does enter the loop, and its `s1g` cells equal its row-0 cells (S4622's header says so).
- C2 (2c, more loops of the same shape). The design's three joiners are not the only row x atom loops over the seed
  image. `dist_accept_walk`, `pcrec_dfa_s0_fresh`, `pcrec_dfa_interior_dead`, `dfa_seeded_entry_can_be_dead`
  (emit_dfa.c, the `seed_of < 0` loop) and the seed-table emitter (emit_dfa.c, `upc_of_class` loop) also loop over
  it. Each asks a different set: live cells, dead cells, or class-indexed cells. All of them are on arch RM-1's
  "DO NOT JOIN in this unit" list or of that kind, so I left them alone. They are listed here as the iterator's
  future callers.

## 2c Seed-image iterator

- `PcrecSeedIter`, `pcrec_dfa_seed_iter(d, with_gstart)`, `pcrec_dfa_seed_iter_next(cx, d, &it)`. Declared in
  src/core/internal.h directly after `pcrec_dfa_seed_of` and defined after it in src/ir/dfa.c. The iterator yields
  `u`, `row`, `state` and `gstart` per cell. It visits every cell, dead ones included, and applies no filter, so a
  filter stays with the caller that asks for it (arch RM-1).
- ORDER. The order is atom-major: each atom's column rows (through `pcrec_dfa_seed_of`), then that atom's `s1g[u]`
  when the caller opted in (reported as row 0 with `gstart` set). This is precondition (8)'s own order. Its
  internal-error text ("state %d carries a scan edge and is named by seed family %s[%d] (column row %d)") still
  names the same first failing (u, row), and the family string is "s1g" or "seed" exactly as before. The other two
  joiners do not depend on order: `unanch_start` accumulates with `||` and `reseed_cell_accepts` returns early.
- Joiners, with their hand loops deleted:
  - `unanch_start`: the `fseed` widening, iterated without the opt-in. The local `rows` is gone.
  - `reseed_cell_accepts`: iterated without the opt-in.
  - `dfa_form_derive`: precondition (8), iterated with the `s1g` opt-in.
- The image-MEMBERSHIP accessor is NOT built here. It lands at E's wiring.
- tests/core/start_readers.tsv:
  - `unanch_start` now rests on `+pcrec_dfa_seed_iter` instead of `+pcrec_dfa_seed_rows`.
  - `dfa_form_derive` reads `s0` only and rests on `+pcrec_dfa_seed_iter`. Its `s1g` read moved into the
    iterator.
  - New ACCESSOR row: `pcrec_dfa_seed_iter_next`, which reads `s1g` and rests on `+pcrec_dfa_seed_of`.
  - `python3 tests/core/start_readers_check.py` passes all five facts (52 reader functions, 21 rested-on calls).
- src/ir/CLAUDE.md's dfa.c line now names the iterator.

## 2d Stored item

NOT BUILT. STOP RULE: a design premise fails. The design says the item's assembly "moves req.c -> desc.c and the
item becomes a stored fact", with these properties: PF_CORE, owner src/facts/desc.c, depends "", DENY 0, and the
run walk reads it through a NON-PASS `_stated` accessor. All of this is supposed to be byte-identical. The code at
4cf0c3a1a does not allow that shape, for three reasons, each read off the source:

1. The item is an output of the walk, not an input to it. `rb_look_item` (src/facts/req.c) takes the BODY'S WALK
   VALUE `b`, which `rb_zero_item_into` computes by recursing (`rb_walk(w, a->l, &t[0])`) just before. It reads
   that value's run fields `br->all`, `br->maxw`, `br->lg`, `br->rg` and `br->never`, plus the walk-built head
   `b->head` and description `b->desc`. Two of the five anchored lines are exactly these reads:
   - `u->lg = br->lg` (S3372): a lookahead's `lg` is the guard of a lookbehind nested in its body, which is the
     walk's own run state.
   - `g = rn_pre(br->lg, g)` (S3378).

   A producer that runs before the walk and is stored (PF_CORE, depends "") would need a second walk of every
   lookaround body to produce those fields. That is a second producer of the body's runs, which the design's own
   G4 ("no second left-context producer") forbids. Storing the item DURING the walk instead makes the walk both
   the writer and the reader of the fact. Then there is no seam for the `_stated` accessor to sit on, and the item
   is the walk's fact, not desc.c's.
2. The item depends on walk parameters. `rn_admits` (the run's position domain, `ReqWalkParams.pos_set`) ends an
   item term. Under `-fno-req-run-fold` the domain is 1, and the item then differs. `rb_ctx_item` reads
   `onebyte_max`. Restored arms (the harness lever) change the body values it reads. The walk itself runs only
   when `req_set` or `req_whole_run` is asked and not denied (`pf_derive_req_walk`, src/facts/facts.c). So an
   item the walk produces is absent under `-fno-req-byte`, which contradicts the design's DENY 0 rule ("the item
   stays listed under them").
3. A move to desc.c inverts a layer. desc.c is the description leaf that req.c reads (`#include "facts/desc.h"`).
   It includes only core/internal.h and desc.h, and it names no run type. The three functions are written in the
   run walk's private machinery: `RbWalk` (req.c-private), `RbRuns`, `rn_put`/`rn_app`/`rn_pre`/`rn_pos`/
   `rn_admits`, `rb_guard_of_head` and `rb_never_pos`. Moving them means exporting that machinery to desc.c, so
   that the description layer depends on the run walk.

What would be byte-identical and fit the code, offered as options for the design owner. I built neither (D77):
- (a) Keep the assembly in req.c, and have the walk RECORD each positive lookaround's item, keyed by node, as an
  output beside `req_pieces` (owner req.c, the walk's deny mask, epoch 2). LC reads that record. This is
  "stored", but it is not PF_CORE with depends "", and it is not DENY 0.
- (b) Split the item. The width-group EXPOSURE the design decides under H1 ("it EXPOSES the item's width groups,
  each exact") is a fact of the DESCRIPTION alone, and could be a desc.c producer of per-lookbehind width-group
  byte sets. The run walk's guard (the united `pcrec_pd_tail_head` read plus its `br->lg`/`rg` clauses) would stay
  in req.c and read nothing new. That gives LC its input without moving the five anchored lines. It is no longer
  "the three functions move", so the design's "Deletes" bullet and its re-anchor list would change.
- The arch note's RM-7 (r237 N-1) and D168 add. 4's "the assembly moves into `desc.c`" both predate a check of
  the item against these dependencies. Whichever option is ruled should restate that sentence.

Nothing under src/facts/ was edited. S3372, S3373, S3376, S3377 and S3378 are untouched and still anchor once each
(`python3 scripts/m6read_check_sab_anchors.py`: PASS). No PF_FACT row, `--emit-facts` row or
docs/spec/facts_listing.md hunk was written.

## Byte identity

The instrument is scripts/emit_sweep.py from the worktree, run with `--no-self-check` and under the box lock. REF
is main 4cf0c3a1a, the unit's parent: `--ref-bin` points at a build of the clean worktree saved before any edit,
or `--ref 4cf0c3a1a` where the arm needs the harness binary. SUBJECT is the 2c build, src identical to ae894f6e8
(b42720b4b adds only the CLAUDE.md line). Logs are in `$PCREC_TMPDIR/scratch/flipref2/sweep-2c-<arm>.log`.

| arm | result |
|---|---|
| base (`--features all`, corpus 8,089 argv keys, all streams) | `emit_sweep: DONE rc=0`, every stream `movers=0 asymmetric=0` |
| `--extra='-e utf8' --no-differ-floor` | `DONE rc=0`, every stream `movers=0 asymmetric=0` |
| `--arms start` (`--ref 4cf0c3a1a --bin` 2c with its pcrec-harness) | `DONE rc=0`, every stream `movers=0 asymmetric=0`; the 46 start arms read equal differ/stamp/refusal counts on both sides |
| `--extra=-fno-long-lookaround-dfa --no-differ-floor` (deny arm) | `DONE rc=0`, every stream `movers=0 asymmetric=0` |
| `--trace` (`--ref 4cf0c3a1a --tree-rev b42720b4b`) | `DONE rc=0`, every stream `movers=0 asymmetric=0`, `trace: CLEAN` |

My first start-arm run read rc=2. I passed `--ref-bin` with no `pcrec-harness` beside it, so the
`--harness=no-start-pinned` lever arm had no binary. That was a set-up error, not a mover. The re-run above used
binaries that have the harness beside them.

## Checks and sabotage

Sabotage ids S4620-S4622 come from the brief's range S4620-S4639. Before taking them I checked that none existed:
`ls tests/mech/sabotages | grep -E '^S46[23][0-9]_'` was empty.

| check | result |
|---|---|
| S4620 `seedit-unanch-rows` (REACH-ONLY: the plant gives `unanch_start` an iterator stopped after row 0) | `bash tests/mech/run_sabotage_matrix.sh S4620 S4621 S4622` at ae894f6e8: pop 1, reach:ok(1/1), corpus 0fail/66pass, prodemit 0fail/35pass, **UNDETECTED (EXPECTED)**. The witness `(?<=abc)(?<!xabc)y*` has an accepting cell at row 5, atom 0 while `fs` does not accept, so the plant flips `start_acc` there and no byte moves (r244 F7's reading confirmed) |
| S4621 `seedit-reseed-live` (a row-0-only filter enters `reseed_cell_accepts`) | same run: reach:ok(1/1), prodemit 1fail/34pass, **DETECTED** |
| S4622 `seedit-pre8-s1g` (REACH-ONLY: precondition (8) iterates without the `s1g` opt-in) | same run: reach:ok(1/1), **UNDETECTED (EXPECTED)**. The run's trailer reads `== mech run COMPLETE: 3 rows (unexpected: 0, undetected: 2, unreached: 0, anomalies: 0 ...) at ae894f6e8` |
| `python3 tests/core/start_readers_check.py` | PASS (5 of 5), run before any make test |
| `make strict` | clean |
| `python3 scripts/m6read_check_sab_anchors.py` | PASS (all runner plants apply) |
| `bash tests/ci/cloud_population.sh` after `make cloud-reweight KIND=mech` | all kinds hold their populations; tests/ci/cloud_mech_shards.tsv rewritten and committed in 2c |
| `python3 scripts/check_sab_reach_arms.py --selftest` | green |
| `make test-codegen`, `make test` | OWED (queued; keys below) |

## STATE AT HANDOFF

STATE: stopped. 2c is delivered: byte identity is complete on all five arms, and make test plus its mech rows are OWED. 2d is not built: finding D1 waits on the design
owner's ruling between options (a) and (b), or another. Last ruling applied: none (flipref2_rulings.md was empty
at every read).
- Commits on lane/flipref2: ae894f6e8 (2c), b42720b4b (src/ir/CLAUDE.md), plus this report's commit.
- OWED queue jobs (batch b20261218152711840294, chained, each waits for the one before to go green): `300-flipref2-b20261218152711840294.build`, `301-flipref2-b20261218152711840294.test` (make test via perfrun; covers test-codegen), `302-flipref2-b20261218152711840294.mech` (S4620 S4621 S4622; S3372 S3373 S3376 S3377 S3378 are not queued because 2d did not touch them).
- Identity: COMPLETE on all five arms (base, utf8, start, deny, trace), each `emit_sweep: DONE rc=0`.
- The temporary witness probe (stderr prints under an environment variable) was reverted before the 2c commit.
  `grep -c FR2 src/gen/emit_dfa.c` reads 0. Nothing was written outside the worktree and the lane scratch.
