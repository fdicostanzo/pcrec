# u2e report: [CHECKERS] U2e, the decline readers, the distance readers, the UTF-8 checker gate, the lever

Lane u2e (opus), worktree worktrees/u2e, branch lane/u2e, cut from lane/u2d at 70f3908fe.
Every process ran under `nice -n 19` (owner hold-nice, 12-03).

STATE: in progress (WIP 1: the census).

## Premise test

Both premises hold at 70f3908fe:
- `build/pcrec --list-axes` has no `product` row: the `look-row` axis lists `ctx-node` and
  `lookaround` only, and AXIS D lists `seed 1 seeded`, `seed 2 constant`.
- A checker build under a start-gated encoding refuses: `checker_build` (src/opt/dfamemo.c) fails
  with "internal error: a checker build under a start-gated encoding (the wrap's gate parameter is
  not built yet)" whenever the encoding has a `start_cls`, so `(?<=éé)x` under `-e utf8` cannot build
  a checker.

## Reader census

Found by grep at 70f3908fe, then by role. Three greps, each re-run on this tree:
- the design's vocabulary (3.10): `dfa_needs_seed|_seed_state\[|pf_moved_reseed_of|pf_emit_ofs_reseed|
  CandReseed|revend_seed_state|pf_dfa_start_set|pf_window_of|locate_rev_end_applies|cc_unmarked|cc_entry|
  start_landing_assert_unseeded|dfa_seed_can_be_scan_head|dfa_start_from_context|dfa_seed_has_dead|
  dfa_entry_can_be_dead|dfa_premul|start_pinned_applies` over src;
- the accept POSITION readers (3.2 item 5): `\.accept\b|kn_acc` over src (7 files + internal.h
  comments: compile.c 1, kset.c 5, emit_dfa.c 32, known.c 13, dfa.c 7, dfamemo.c 1, scanedge.c 3);
- the start-state family (3.10): `\bs1[ug]\[` over src/*.c (86 lines: emit_dfa.c 56, dfa.c 13,
  scanedge.c 9, minimize.c 4, known.c 4; the design's T count was 79);
- by role: every reader of `Job.nfa` (the exact NFA, which a PRODUCT lowering builds with `N_CHK` and
  `erased == 0`) and of `Nfa.erased`, and every NFA-kind switch that meets `N_CHK`.

The REASON a reader matters: under a PRODUCT lowering `Job.nfa.erased` loses `NFA_ERASED_LOOK`, so
every reader that relied on "a lookaround erases the NFA" to stay on the superset now passes, and
every reader of the start family that assumed "the start depends on at most one byte" is wrong on a
primed machine.

### A. Fact readers that DECLINE (the machine-fact record)

| # | site (emit_dfa.c unless named) | reads | action |
|---|---|---|---|
| A1 | the NEXT rows whose form `reseeds` (`.reseeds = true`: offset-set-bounded :10943, run-pinned :10951, offset-set-bounded :10959, offset-set :10966, handoff-reentry :10974, first-memchr-bounded :10982, first-class-bounded :10991), selected by `cand_select` :11343 | the RESEED writes `seed_state[byte before]`, a one-byte seed | DECLINE row `reseed` (primed), read ONCE at `cand_select` off the row's own `reseeds` column, so every NEXT asker (the 7 that never derive AXIS D included) agrees |
| A2 | `pf_dfa_start_set` :8202 (the hat), its assertions :8222/:8225 | the re-seed's exactness | covered by A1: both hat rows reseed, so the column test skips the row BEFORE its predicate (3.10's "the primed decline precedes the hat's assertions") |
| A3 | `pf_moved_reseed_of` :7269 | one-byte moved reseed | unaffected: emitted only under a hat row (A1 declines it) |
| A4 | `pf_emit_ofs_reseed` :7913 (guard `dfa_needs_seed`) | one-byte reseed | unaffected: emitted only under an offset row (A1); on a primed machine with `natoms` = 1 its own guard would have SKIPPED the reseed silently, which is why A1 must decline the row, not this guard |
| A5 | `pf_window_of` :6975, `bool reseed` | offers `MF_ENTRY_RESEED` to the kit | DECLINE row `window-reseed` (primed): the offer keeps its one PARKED alternative; no kit input changes (3.10, r133 SEEDS-4) |
| A6 | `start_pinned_applies` :10094 (P3 reads `s1u[]` only) | every live seed accepts | DECLINE row `pinned` (primed) |
| A7 | `start_landing_applies` :10149 (assertion `start_landing_assert_unseeded` :10080) | an unseeded machine (L3) | DECLINE row `landing` (primed), tested before the assertion. `land_char` (A13) usually declines first, not always: `a(?:|c(?<=xac))` holds Λ |
| A8 | `dfa_seed_can_be_scan_head` :13688 | is a seed a scan-edge head | DECLINE row `scan-head` (primed): the answer over-answers TRUE (its own safe direction: one folded compare per search) |
| A9 | `locate_rev_end_applies` :4966 | rev-end's walk has no RESOLVE phase | DECLINE row `rev-end` (resolves, of `Job.rdfa`) |
| A10 | known.c `cc_entry` :280 (C6) | the walk's entry from `s1u[]` | DECLINE row `cover-entry` (primed, of `Job.adfa`, the machine cover walks, r135 FIXCHECK-5) |
| A11 | known.c `cc_unmarked` :269 (C5), `cc_width`/`cc_end`/`cc_after` (C7/C10/C11, `kn_acc_*` :69/:81) | the walk depth at an accept is the match end | DECLINE row `cover-accept` (dist_accepts, of `Job.adfa`), beside `!tagged` |
| A12 | known.c `cc_anchored` :260 (`job->nfa.erased`) | erased NFA | passes on a PRODUCT build; A10/A11 carry the decline (3.2 item 5) |
| A13 | src/facts/kset.c `wdrain` :155 (`N_CHK` arm), read by `pcrec_land_char` :586, `pcrec_kset_walk`, `pcrec_run_pin` (facts.c :407/:418/:684) | `N_CHK` is an ASSERTION (sets `asrt`, passes) | unaffected: exact readers decline on `asrt` (land_char's `assert-at-start`/`assert-after`, `accept_free` is the assertion-stopped closure); superset readers see the ERASE frontier (they skip less) |
| A14 | src/ir/nfa.c :1343 `pcrec_width_walk` (`N_CHK` zero-width), facts.c :423 | the width fact | unaffected: a lookaround is zero-width, so the PRODUCT widths equal the ERASE widths |
| A15 | the AST-level facts (startset.c, req.c, endwin.c, widths.c, startanch.c, desc.c: their `A_LOOK` arms) | the AST, not the lowering | unaffected: one AST under both lowerings |
| A16 | `revend_seed_state` :14474, the rev-end walks :14510-:14593 | one-byte seed | unaffected: under rev-end only (A9) |
| A17 | the landmark (lmwalk.c :185, compile.c :565 `lmnfa.erased`) | erased lmnfa | unaffected: lmwalk builds ERASE (3.1's table), today's conjunct declines |
| A18 | `CandReseed` emit_dfa.c :5869, emit_vm.c :11515 `vm_plan_reseed` | the VM hybrid's prefilter | unaffected: the prefilter is ERASE-lowered, never a checker (3.10) |
| A19 | emit_vm.c :3871 (`!job->nfa.erased`, exact hybrid prefilter) | erased NFA | unaffected: the VM route builds ERASE (`exact_lo` is PRODUCT only when the DFA is chosen, compile.c :3182) |
| A20 | the ENG_ATTEMPT dispatch :15989-:15998 (`seed_state`/`gstart_seed_state` at every attempt) | one-byte seed per attempt | admission row `attempt-look` (step 5; a LOOKBEHIND with a BOT node outside the bodies never builds a product) |
| A21 | AXIS D `seed_applies` :6574, `dfa_seeds[]` :6640 | the start seed | the `primed` row (step 5) |
| A22 | the form check :13543 (`reseeds && dfa_needs_seed`), `pcrec_dfa_scan_state_written` :9568 | NEXT's `reseeds` | unaffected: both read the NEXT row A1 already declined |
| A23 | the engine-empty proof :4846 (`fseed`, `start_acc` over `s1u[]`) | "cannot accept or leave the start state" | READ the column: a primed machine is treated as seeded and every column row's start state is asked (a search at from > 0 starts there) |

### B. Dead-start readers (READ the start-index column, no fact)

| site | action |
|---|---|
| `dfa_start_from_context` :4378 | true on a primed machine (its start depends on the bytes before) |
| `dfa_seed_has_dead` :4387 | also true when any start-index column cell is dead (one machine query in dfa.c) |
| `dfa_entry_can_be_dead` :4401, `dfa_premul` :4434 | through `dfa_seed_has_dead` |

### C. The start-index column's structural readers

minimize.c :234-236 (the remap) and scanedge.c :350-363 (the root set) were routed by U2c-3. The other
`s1[ug][` lines read `s1u[]` as the ONE-BYTE seed family on machines A1-A23 decline or route; the
lines inside dfa.c are the builder's own.

### D. The accept DISTANCE value readers (`adist`)

| site | kind | action |
|---|---|---|
| scanedge.c :231 `class_invariant` | comparator | ACCEPT-UNIFORM: `pcrec_dstate_accept_uniform` |
| emit_dfa.c :4322 `state_acc_varies` (callers :4467, :5245, :16021) | comparator | ACCEPT-UNIFORM (negated) |
| scanedge.c :277 (end view vs plain accept), :314 `acc_of`, :320 `end_acc_of` (chain member value) | comparator | read the accept OUTPUT (accept, adist) through `pcrec_dview_accept_cmp` |
| scanedge.c :260 `pcrec_state_view_invariant` (read by `pinned` P2, :10110/:10119) | comparator | through `class_invariant` |
| emit_dfa.c :13325-:13329 (`acc`/`accval`, the scan-edge chain record) | emitter | the lever's emitter (step 5) |
| emit_dfa.c :4084 `acc_cell`, :4093 `accw_cell`, :14785-:14795 (the accept tables), :6712 `acc_emit_tail_by_class`, :9635/:9661 (the stay skips' records) | emitter | the lever's emitter (step 5): the recorded end is `pos - adist` forward |
| emit_dfa.c :9693 `dir_rev_bound_accept` | emitter (reverse termination) | EDGE-EMIT (step 5): reads `pcrec_dfa_view_edge` |
| emit_dfa.c :16021-:16147 (the attempt emitter's accepts) | emitter | the lever's emitter (step 5; a lookahead in an ENG_ATTEMPT artifact moves, 6.1) |
| emit_dfa.c :5472-:5498 (the orientation legend) | truth only (comment text) | unaffected |
| emit_dfa.c :10108/:10118 (`pinned` P1) | truth | declined on primed (A6); a lookahead-only start state's accept truth is still "a match begins here", P2 compares the output |
| emit_dfa.c :14511 (`zero_at_n`, rev-end) | truth | under rev-end only (A9) |
| compile.c :511 (B3's marked `xrdfa`) | comparator | unaffected: the marked builds are ERASE (3.1's declared non-combination) |
| known.c `kn_acc_*` | position reader | DECLINE A11 |
| kset.c :248-:446 (`w.accept`) | an NFA walk's flag, not a DFA accept | unaffected |
| dfamemo.c :344 (a checker's acceptance) | a checker machine, no `adist` | unaffected |
| dfa.c, minimize.c | the owner and the partition (U2b, r154) | done |

Compared with u2c3's list (about 25 sites, its report "Premise test"): the same population plus
A13-A19 and A23, which its list did not name; A23 (the engine-empty proof) is the one with a
consequence: unrouted, a primed machine whose `s0` never escapes would be declared EMPTY although a
search from > 0 starts in another column row.
