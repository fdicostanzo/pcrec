# CRITIC firstunit: flipcand (r235)

## Findings

### FIRSTUNIT-1 (CONFIRMED; design + answer/speed; effort S to fix in the note; blast radius: RM-2's gate)
RM-2 smuggles a MOVER. The register section (note lines ~133-135) says checkers.md open row `s0-fresh-charge` "RIDES with
RM-2". That row's fix shape (checkers.md:1570) is "charge the configurations the walk visits" instead of the product
compare in `pcrec_dfa_s0_fresh_over_budget` (dfa.c:4351). That changes the fact's VALUE on every `s0_fresh=budget`
machine, which RM-2 promises to keep ("the stored fact and its trace field keep today's values", byte-identical).
Repro at T (built compiler, PCREC_DFA_BUILD_TRACE set, 3 compiles):
`(?<=[^a]{7})aYZQW|(?<=[^b]{7})bYZQW|(?<=[^c]{7})cYZQW`: search machine `s0_fresh=budget` (753 states), `RX_DFA_PREFILTER "none"`;
its siblings `(?<=[^a]{7})aYZQW` (13 states) and the two-arm form (109 states): `s0_fresh=1`, `RX_DFA_PREFILTER "handoff"`.
The budget exit is what holds the 3-arm pattern at `none` (the RESEED decline on `DFACT_S0_STALE`). A visited-configuration
charge would very likely prove it fresh and flip it to handoff: bytes and timing move. Expected: `s0-fresh-charge` is
NOT CARRIED by RM-2, and stays a checkers.md row with its own trigger (or is the feature's own mover under H6). RM-2 keeps the
product compare, with a `{s0}` target, unchanged.

### FIRSTUNIT-2 (CONFIRMED by reading; design; effort S/M; blast radius RM-1 and the E design)
RM-1's "one primitive, the seed image (every start-index cell over every priming row and context atom)" is NOT the
question its named callers ask. At T, the 7 enumerations ask 5 DIFFERENT sets:
- dfa.c:3580 `dist_accept_walk`: row x atom FILTERED by `seed_cells_live` (K178), plus `s1g[]`. Sabotage S4400 "the never-match
  walk starts in every start-index column cell, infeasible ones included" plants EXACTLY RM-1's definition here. Routing this
  caller through the unfiltered image is a mover, which that sabotage exists to catch.
- dfa.c:4387-4396 `pcrec_dfa_s0_fresh`: priming rows REACHABLE from row 0 x 256 bytes, keeping (state, row, class) as a
  CONFIGURATION. A set of states cannot feed it, because the walk needs the row and class with each state.
- emit_dfa.c:4671 `dfa_seeded_entry_can_be_dead`: rows x the classes an accept can see (`rcl`), asking for DEAD (-1) cells.
  A state set has no dead member.
- emit_dfa.c:5104 `unanch_start`, :8740 `reseed_cell_accepts`: all rows x atoms (the note's definition).
- emit_dfa.c:14633 precondition (8): all rows x atoms PLUS `s1g`, and it reports (u,row) in its internal-error text
  (`seed_cell_not_edge_head(..., u, row)`).
- dfa.c:4294 `pcrec_dfa_interior_dead`, :4551 `pcrec_dfa_seedcol_has_dead`: `seed_cell` directly, so they are invisible to C3's grep.
So either the primitive is an ITERATOR over (row, atom, cell) with caller-stated filters (live / reachable / class
mask / `\G`), or "the hand loops become its callers" is false. A forced single set moves bytes (S4400's direction). The note also
DECIDES which image E reads (the unfiltered one). That choice belongs to the design step (H3: the reachable image vs every cell), and
RM-1 should not fix it. Expected: RM-1 states the primitive as an enumeration with stated filters. It names which
callers join at byte identity (unanch_start, reseed_cell_accepts, precondition (8)) and which do not (dist_accept_walk, s0_fresh, the
class-masked dead test). The definition E reads goes to H3.

### FIRSTUNIT-3 (CONFIRMED by anchor map; maintenance/answer; effort S; blast radius RM-1 checks)
RM-1's Checks list is wrong by location. S4484 and S4485 anchor in `pf_emit_ofs_reseed` (emit_dfa.c:8731, the CALL of
`reseed_cell_accepts`), not in any loop RM-1 rewrites. The sabotage rows anchored IN RM-1's moved loops are missing:
S4400_never_walk_all_seed_cells (dfa.c:3582, dist_accept_walk), S4080_seeded_entry_row_zero_only (emit_dfa.c:4671),
S3950_interior_dead_row0 (dfa.c:4294) and S3892_seedcol_dead_row0_only (dfa.c:4551, if "dfa.c's own" loops join).
RM-1 also claims S4 (`seed_cell_at`, `dfa_s0_cell`), but omits S4030_prime_never_applies and S4483_primed_reseed_one_byte_row
(seed_cell_at:6978/6980). Map: $R/firstunit/anchor_map_mine.tsv (anchor_map.py at T over 29 functions).

### FIRSTUNIT-4 (CONFIRMED by reading + anchor map; answer (latent) / design; effort S; blast radius RM-3)
RM-3 says the entry set is "read by its three readers" (pf_open, pf_close, the block-fires population). There is a FOURTH:
`emit_scan_loop` (emit_dfa.c:14987, :15075, :15153) places the NEXT block on the generic or the EDGE path by
`s0head = dfa_start_is_scan_head(d)`. That predicate's header (emit_dfa.c:14884) states the premise: "The candidate-start
prefilter fires at `s0` and NOWHERE ELSE (`pf_open` writes its guard), so when `s0` is a head the prefilter belongs on
the EDGE path". start_readers.tsv:63 classifies it START0. Under E, a seed-image state that is a scan-edge head would run its
block on the wrong path. RM-3 must route this reader through the row's set too (at `{s0}`: byte-identical). A related reader:
scanedge.c `collect` (start_readers.tsv:40, START0, "skips s0 as a non-accepting head candidate") belongs on H5's list.
The binding sabotage S227_scan_edge_entry_s0_only (emit_scan_loop:15047, the K-class "s0 vs the seed family" lesson) is
missing from RM-3's Checks.

### FIRSTUNIT-5 (CONFIRMED by anchor map; maintenance; effort S; blast radius RM-3/RM-4 checks)
RM-3's Checks do not bind RM-3's code. S813 and S814 anchor in `emit_req_landmark_move` (emit_dfa.c:8961), which is S9, RM-4's
site. S4443 and S4444 anchor in `pf_emit_ofs_land` (:8794). They are useful SEMANTIC witnesses (K182, the no-move reseed), but
they sit at no RM-3 line. The rows that DO anchor in RM-3's code and are missing: S4487_scan_state_written_one_byte
(`pcrec_dfa_scan_state_written`:10498, a reader RM-3 rewrites through `pf_reseed_can_fire`) and S227 (FIRSTUNIT-4).
Only S3072 and S784 (pf_close) are both named and anchored.
NO sabotage anchors in `pf_open`, `dfa_s0_reentered` or `pf_reseed_can_fire`, and these are the three bodies that lose the constant
`s0`. RM-3 should say so and name the plants its design must add (e.g. `dfa_s0_reentered` answering a constant, against
`(?<=(?s).{64})x`; pf_open's set membership against the RESEED witnesses), or name the existing pins that catch them.
RM-4 names no checks. Its site's anchored rows are S813, S814, S1701, S1702 (emit_req_landmark_move /
pcrec_emit_req_attempt_reentry) and S463 (emit_req_handoff_rest).

### FIRSTUNIT-6 (CONFIRMED by reading + anchor map; design; effort S; blast radius RM-2 generic writers)
RM-2's generic-writer list (the reset in build_dfa_body, dfa.c:3700, and `dfa_copy`'s `*dst = *src`, dfamemo.c:188) guards a shape
RM-2 does not change: RM-2 keeps the scalar `s0_fresh`. The per-state/per-image fact E needs is a shape change that NO unit owns.
Its writer list also misses the third generic writer of a per-state record column: `pcrec_scanedge_dfa`'s injective remap
(scanedge.c:891-895 renumbers `facts.edge_read` and drops states, and S3905_scanedge_seedcol_unmapped anchors there).
`s0_fresh` is computed BEFORE that pass (dfamemo.c:557-565), so a state-indexed fresh fact would be stale or misindexed after the remap.
Expected: the shape change is either an RM unit (gate: no-mover, all three writers named, S3905 and S4480 binding) or explicitly
the feature's own record change with those writers handed to the design.
No anchor lies inside `pcrec_dfa_s0_fresh` or `_over_budget`. RM-2's only named sabotage, S4480, anchors at the CALL site
(pcrec_build_min_dfa:546/563). The generalised walk's per-target test (dfa.c:4402) has no plant. Say so and name one.

### FIRSTUNIT-7 (CONFIRMED by reading; design (goal 4 events); effort S; blast radius RM-1..RM-3)
No unit names its EVENT or a concrete gate. "Each is answer-identical and byte-identical ... (gate: no-mover with byte
identity)" names no instrument. The committed one is scripts/emit_sweep.py ([BSWEEP]: argv streams under --features all, the
facts stream, the --list-* dumps), plus the RESEED decline witnesses (tests/lookaround/run_product_emit.sh) and product_check.c for
the fact's value, which no emitted byte shows (the `s0_fresh=` trace). Name the streams and axes per unit: primed machines are reached only
with lookbehind under --features all, and the -fno-long-lookaround-dfa deny.
The carrying event is implied as "the [FLIP-LOSSES] build go" (D191 add. 2). But RM-1, RM-2 and RM-3 serve ONLY mechanism E (the
seed-state skip). (b) needs none of them. E's adoption is still open: H3 (soundness), H6 (dense losses x0.13 -> x0.29) and the
owner's `flip-recovery-bar`. So these are remodels the feature may not need. By the skill's step 4 they are CONDITIONAL units, like RM-4,
with the event "the design step adopts E (the seed-state skip) as a built row". Otherwise they are register rows with that trigger.
They should not be unconditional first units of a feature whose (b)-only outcome is live.

### FIRSTUNIT-8 (CONFIRMED by reading; design/doc; effort S; blast radius S11)
S11 is classified SHARED ("one statement point at S10 fed by the producers"), but it has neither a unit nor a proposed register row.
The note says "Rows the note PROPOSES: none outside the remodels". The skill's step 3 says a SHARED site with no row PROPOSES one,
and step 4 says a SHARED site the feature needs now becomes a unit. The two AST producers (req.c `pcrec_run_omin`, known.c
`cover_window`'s `ctx_before`) feed their own sites at T. Either (b)'s machine-derived producer needs them merged first (then it is a unit,
with its gate and checks), or not (then it is a register row with [LOOK-LOCATE] as trigger). Today it is neither.

## PROBED-AND-HELD

- RM-2 at `{s0}` itself is byte-identical. The walk's one test (dfa.c:4402) generalises to `st in T && seed_of(r,last) != st`. With T = {s0} the
  budget, starts and answers are unchanged. The hazard is only the ride-along (FIRSTUNIT-1).
- RM-3 at `{s0}`: pf_open text, pf_close's minw/landing and dfa_s0_reentered are unchanged when every row's set is `{s0}`. Rows then add VALUES
  (separable). The row field must be a declared KIND resolved against the machine (a row cannot hold a state set), which is a wording point.
- The S-numbers the note names all exist in tests/mech/sabotages at T (S463, S784, S813, S814, S1102, S1701, S1702, S3048, S3072, S3073, S4443,
  S4444, S4480, S4484, S4485, and the rest of C16 spot-checked). None is stale (count 1 each).
- The named test files exist: product_check.c (9 `s0_fresh` reads), start_readers.tsv + check, run_dfa_stamps.sh, run_product_emit.sh.
- RM-4 is properly conditional (row 21 trigger). Its gate is no-mover per register row 21 (M).
- Anchor map: 29 functions, 33 row-pairs (firstunit/anchor_map_mine.tsv), against the coordinator's 19-row map. Compiles used: 3 (of 100).

## End
CRITIC COMPLETE
