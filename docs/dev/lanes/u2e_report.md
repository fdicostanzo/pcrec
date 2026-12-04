# u2e report: [CHECKERS] U2e, the decline readers, the distance readers, the UTF-8 checker gate, the lever

Lane u2e (opus), worktree worktrees/u2e, branch lane/u2e, cut from lane/u2d at 70f3908fe.
Every process ran under `nice -n 19` (owner hold-nice, 12-03).

STATE: delivered for review (R-1 option (ii) applied; owed runs queued, see STATE AT HANDOFF).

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

Under R-1 the census's "step 5" rows split: the `primed` AXIS D row (A21) and the emitter rows of D
(the accept tables, `dir_rev_bound_accept`, the attempt emitter) are U2e-2's; the lever row is this
lane's.

## Decline readers

ONE machine-fact table, `decline_rows[]` (src/ir/dfa.c), and ONE query, `pcrec_dfa_site_declines(d,
SITE)` (internal.h). Each declared site (`PcrecDeclineSite`) names the ONE fact it reads; no site
reads a fact by hand:

| site | fact | reader (file) |
|---|---|---|
| reseed | `primed` | `cand_select` (emit_dfa.c): a NEXT-slot row whose `u.pf.reseeds` column is set is skipped before `cand_applies`, so the row's own column, not a name, marks a re-seeding form (A1, A2) |
| window-reseed | `primed` | `pf_window_of`'s `reseed` conjunct (A5; no kit event) |
| pinned | `primed` | `start_pinned_applies` (A6) |
| landing | `primed` | `start_landing_applies` (A7) |
| scan-head | `primed` | `dfa_seed_can_be_scan_head` answers TRUE, its safe direction (A8) |
| rev-end | `resolves` (of `Job.rdfa`) | `locate_rev_end_applies` (A9) |
| cover-entry | `primed` (of `Job.adfa`) | known.c `cc_entry` (A10) |
| cover-accept | `dist_accepts` | known.c `cc_unmarked`, detail "distance" (A11) |

The dead-start readers (B) read the start-index column: `dfa_start_from_context` adds
`pcrec_dfa_primed`; `dfa_seed_has_dead` ends in `pcrec_dfa_seedcol_has_dead` (a dead cell in ANY row);
the engine-empty proof (A23) treats a primed machine as seeded and loops over every column row
through `pcrec_dfa_seed_of`.

Checked: product_check's facts block states the eight site -> fact pairs BY HAND (checkers.md 3.10)
and reads each machine's expectation from its CHECKER LIST (consumed / upcoming / any nonzero
`adist`), not from the fact record, so a swapped table row reads red; plus the column reader against
a direct `pcrec_dfa_seed_of` scan. On every checker-free machine every fact is false, so every site
passes through unchanged (default byte identity, below).

## Distance value readers

ACCEPT-UNIFORM (carried table, r155 ACCEPT-3): ONE `pcrec_dstate_accept_uniform(d, st)` (internal.h)
on `pcrec_dview_accept_cmp` (accept, adist, edge). Read by scanedge.c `class_invariant` and emit_dfa.c
`state_acc_varies`. scanedge's chain-member tests read the same compare: `member_ok`'s end-view test
compares `adist` too, and `same_shape` compares views through a new `acc_same` (the removed
`end_acc_of` was its only other home). On checker-free machines `adist`/`edge` are 0, so the compare
equals the old `accept`-only one.

A FINDING, stated plainly: no built machine distinguishes the two compares yet. product_check counts
states whose views agree in `accept` and differ in `adist`/`edge`: 0 over every product case, and 0
over five extra probes written to provoke one (word-boundary hosts around tentative accepts,
`(?:\ba|ba)(?=b{0,2}c)b*` and four siblings; probes not kept). So an accept-only plant at
ACCEPT-UNIFORM has no witness today and NO mech row is filed for it (an UNDETECTED row by
construction); the facts-block check stays (it is exact by definition, reads all three members by
hand). The witness is owed with U2e-2, whose emitter is the first reader that can observe it.

The other `adist` readers in table D are emitters, all U2e-2's (R-1 items (c), (d)).

## UTF-8 checker gate

3.1's gate input, built: `pcrec_nfa_wrap_unanchored(cx, nfa, PcrecWrapGate)` with `COMPILE` (the
host's own start gate, both compile.c callers, byte-identical) and `NONE` (no gate built, no omission
check: the checker's). `checker_build` passes `NONE` for its consumed side, and its start-gated
encoding refusal is DELETED. (Also fixed here: the parameter first shadowed a local `gate`, which
`make strict` caught; renamed `wgate`.)

Checked: product_check's `CK_UTF8` kind, against libpcre2 in UTF mode, from every character boundary:
`(?<=éé)x` (132 positives / 2005 subjects), `(?<!éa)x+` (948), `(?<=[^a]{2})x` (420), `x(?=éa)`
(64), all PASS. Product_check: 679 PASS / 51 NOTE / 0 FAIL (pin 675 -> 679). The witness at the CLI,
`-e utf8`, `(?<=éé)x`: `ééx` -> match 4 5, `xééx` -> 5 6, `éx` and `éé` -> nomatch, with and
without the lever (the lever's compile is the VM's, below).

## Lever row and admission

- The row: `product` in `pcrec_look_rows[]` (src/parse/ctxnode.c), between `ctx-node` and the
  fallback (the registry's last-row tie still holds: 18 rows display `lookaround`). act
  LOOK_BUILD_LOOK, dfa_host LOOK_DFA_CHECKER, vm_host LOOK_VM_INLINE, mask DFA|VM, reach WIDTHS.
- Its lever: `PcrecHarnessOptions.product`, spelled `--harness=product` (cli/main.c, pcrec-harness
  only; build/pcrec rejects it), a new `lever` column on the row that `--list-axes` lists. Added to
  run_axes.sh's `INTERNAL_ARMS`.
- ADMISSION-COPY: `pcrec_look_product_body_ok` (ctxnode.c), iterative on CAT/ALT spines, is the ONE
  home of 6.1's admission (classes, empties, concatenation, alternation, BOUNDED repeats; any
  capture, cut, assertion, nested lookaround, `\G`, `\K`, reference, call, callout, variable
  declines). `checker_build` now ASSERTS the node's recorded row (`dfa_host == LOOK_DFA_CHECKER`)
  before building; `checker_kind_ok` is documented as the structural backstop only.
- `(?<=a|^)b`: `^` is an assertion in the body, so the row declines and the fallback takes it: a VM
  compile, never an internal error (with and without the lever).
- THE DECLINE ROW (R-1): ONE `analyses[]` row, `product-unemitted` (src/opt/select_engine.c), reads
  the recorded row's `dfa_host` COLUMN of every lookaround (never the name) and answers VM only, why
  "a lookaround hosted as a checker product (its emitter is not built)". Node-derived (no flag lifts
  it). Under the lever the artifacts of `(?<=ab)c`, `(?=ab)a`, `x(?!a{2,3})`, `(?<=éé)x`,
  `q(?<=[^a]{2})x+` differ from the default's ONLY in `RX_ENGINE_WHY` (diffed).
- Checked: run_core_tests.sh's lever-row section, expectations stated from 6.1: 4 admitted bodies ->
  product (VM), 5 outside the admission (`(?<=a|^)b`, `x(?=a+)`, `(?=(?>ab))a`, `(?=a\b)a`,
  `(?<=a(?=b))b`) -> the fallback, `(?<=a)b` -> ctx-node (DFA); plus the lever-off control.
- The --list-axes delta (the ONE declared dump delta this unit owns; `seed 1 primed` is U2e-2's):
  `ctx-node 2 product ... --harness=product ...` is new and the fallback moves to `ctx-node 3`. Every
  other surface (`--list-syntax/-definitions/-verbs/-families/-limits/-schema`) is identical to the
  base binary (diffed). emit_sweep's `--dumps-declared-new` now accepts `KEY@F` (judged by the LINE
  on the REF side, since the order field shifts); the job declares `--dumps-declared-new
  --list-axes:ctx-node@2 --dumps-declared-rows --list-axes:ctx-node@2`. Checked in-process: the
  declared pair passes, no declaration and a self-compare read red. A limit, said plainly: for an
  insertion that renumbers, `ctx-node@2` and `ctx-node@3` as the "new" row describe the same edit, and
  both pass.
- Spec hunk: docs/spec/tuning.md §2.32's table gains the row (three rows; the lever named as
  internal; "the table answers as the two rows around it" without it).

## Emitter

Not built, by R-1: U2e-2, recorded in checkers.md's carried table as its own unit with the list (a)
the priming table and seedcol as emitted tables + the `primed` AXIS D initializer at
search/adfa/nedfa, (b) the emitted RESOLVE phase, (c) `adist` recording across every accept-probe
form, (d) EDGE-EMIT; with it, the `product-unemitted` row is deleted, the lookaround diff becomes the
answer gate (§4 gains the lookbehind files), the 51-row state-count check, and PROJECTION-NONMONOTONE's
design question. EDGE-EMIT and PROJECTION-NONMONOTONE rows say "MOVED to U2e-2".

## Lookaround diff under the lever

`tests/lookaround/run_lookaround_diff.sh` gained the `LOOK_FLAGS` hook (every compile except
vlb_accept.py's own driver). Run as `LOOK_FLAGS=--harness=product PCREC=build/pcrec-harness`: 11
checks passed, 0 failed (§1 11446 pcre2-only cells, §4 72 patterns default vs VM, §5 661 patterns,
§8 195 patterns, all 0 disagreements).

SAID PLAINLY: this checks the lever route's declines and the VM's answers. It is NOT yet the product
machine's answer gate: no product machine is emitted (every admitted lookaround declines to the VM),
so §4's "default vs --engine=vm" compares two VM artifacts. That gate moves to U2e-2.

## Bounds and cost

- No new budget site: the lever row adds no build (its DFA route declines before any DFA build of the
  host); the checker builds that product_check drives are U2b-U2d's, under their existing rows.
- Compile cost, `instructions:u`, median of 5, taskset core 7, vs base 70f3908fe (built in scratch):
  25 rows = u2d's 19 heavy and nested-loop rows + its 3 lookbehind rows + `(?<=ab{64})b*`,
  `x(?=[ab]{12}c)` and `(?:(?:a*b*)*c?){400}d` (the nested-loop family at a larger n). Worst
  +0.214% (`(?:\w+\s){2,3}\w+`, utf8 ucp), the nested family +0.002%. Within 1%.
- Default byte identity: the emitter's new readers all pass through on checker-free machines (every
  fact false, `adist`/`edge` 0); the full proof is the owed u2e-sweep (0 movers expected, the one
  declared dump delta above).

## Sabotage

Fifteen rows, S3884-S3898, suite `core`, all REACHED (`REACH_ONLY=1`: rows=15 reached=15), anchors
resolve (`m6read_check_sab_anchors.py`):

| row | plant | witness |
|---|---|---|
| S3884-S3891 | each `decline_rows[]` entry reads the wrong fact (reseed/pinned/landing/cover-entry -> resolves, window-reseed/scan-head -> dist_accepts, rev-end/cover-accept -> primed) | product_check facts block |
| S3892 | the dead-start column reader scans row 0 only | product_check facts block |
| S3893 | the checker wrap takes the COMPILE gate (the UTF-8 gate reverts) | product_check `utf8-search@from` |
| S3894 | the admission admits an unbounded repeat | lever-row section `x(?=a+)` |
| S3895 | the row applies under its lever with no admission | lever-row section `(?<=a\|^)b` |
| S3896 | `product-unemitted` answers both engines | lever-row section (engine dfa) |
| S3897 | the ADMISSION-COPY assert inverted | product_check (every build) |
| S3898 | the row applies without its lever | lever-off control |

S126 re-anchored (the rows' new `lever` column). Verdicts: the owed u2e-mech (16 rows). NOT PLANTED,
with the reason: ACCEPT-UNIFORM (no witness machine, above); the site READERS' presence in the
emitter (`cand_select`, `pf_window_of`, ... ): on a checker-free machine they pass through, and a
plant that inverts one moves default bytes that only test-codegen and the sweep see, and test-codegen
is red on this branch by inheritance; they get lever witnesses with U2e-2's emitter.

## STATE AT HANDOFF

- Branch lane/u2e, commits on 70f3908fe: WIP 1 26d5a3cf6 (census), WIP 2 b8bedb3a8 (decline rows,
  ACCEPT-UNIFORM, UTF-8 gate), WIP 3 32c45fb57 (lever row), WIP 4 538161a31 (checks, sabotage), the
  S126 re-anchor, and the final commit with this report. Last ruling applied: R-1 (option (ii)).
- Run here, green: `make strict`; `make test-core` (product_check 679/51/0, lever rows); 
  `run_ctxnode_tests.sh` (502/0); the lookaround diff under the lever (11/0); REACH_ONLY 15/15; anchors.
- INHERITED RED (not fixed, per the manager): lane/u2c3's and lane/u2d's make test red on
  test-registry and test-codegen; this branch inherits it. Seen here: test-registry's one FAIL is
  `GCHK_PENDING = -1` in src/ir/dfa.c, an enum member on neither limits allowlist, present at base
  70f3908fe (triage lane u2c3tri). u2e-test will read RED on those two stages.
- OWED, queued (box queue, every stage `nice -n 19`), keys: `206-u2e-test` (make test),
  `207-u2e-mech` (S3884-S3898 + S126), `208-u2e-sweep` (emit_sweep vs the base binary in scratch, 0
  movers + the declared `--list-axes` delta), `209-u2e-axes` (make test-axes incl. the new
  `--harness=product` arm). None is chained on u2e-test (it inherits a red). Job scripts:
  /var/tmp/pcrec-pcrec/scratch/u2e/jobs/.
- Next unit: U2e-2 (checkers.md carried table), its own design round first.
