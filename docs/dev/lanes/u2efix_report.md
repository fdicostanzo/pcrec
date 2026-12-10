# Lane u2efix report: r164 FIX-NOW on [CHECKERS] U2e, and the merged U2 stack (2026-12-04)

Branch `lane/u2efix`, cut from `lane/u2e` at abcba337d. Opus. Review:
docs/dev/reviews/2026-12-04-r164-u2ecode.md (findings and "Manager rulings").
This branch is the ONE branch that lands the U2 stack: U2c-2, U2c-3, U2d, U2e
and their fix lanes (u2c2fix, u2c3fix, u2dfix, u2c2fix2), plus r164's fixes.
No abi bump. No default byte moves (spot below; the full sweep is OWED).

## Premise test

`git grep -n pcrec_dfa_pair_matches_nothing -- src` hit src/ir/dfa.c,
src/core/internal.h, src/facts/kset.c and src/gen/emit_dfa.c. The function
read `rd->s0` and `rd->s1u[u]` directly, not the start-index accessor. The
premise held (expected: true). After the fix the function reads no start
field: it calls `pcrec_dfa_interior_dead` (src/ir/dfa.c), which reads every
start-index column row through `seed_cell`.

## Stack merge

Each merge ran alone, then its conflicts were resolved, `make strict` ran
clean, and the merge was committed before the next one. Where a fix lane's
ruled change met older code it fixed, the fix lane's change won.

**(a) `git merge lane/u2dfix`** (b7170d0f0, pin commit f3b061cf1). Six files
conflicted:
- src/ir/dfa.c: U2e's `decline_rows[]` table and `pcrec_dfa_seedcol_has_dead`
  sat beside r161's computed `pcrec_dfa_primed`, which is read off the
  column. Both were kept. U2e's inline `facts.primed` reader is gone (r161
  won).
- tests/core/product_check.c, six hunks:
  - The enum: both `CK_PRIMEDECLINE` and `CK_UTF8`.
  - The cases: both sides.
  - The facts block: U2e's decline-row and ACCEPT-UNIFORM checks were PORTED
    onto r161's behavioural loop over `F_N` machines. Each `p` row is now
    expected against `differ[f]` and skipped where `primed` has no evidence
    (a `\G` host). `r` reads the AST's upcoming side and `d` reads `hits`.
    The checker-list `cons` comparison is gone (r161).
  - The wrap: the gate argument plus the `arena held` read.
  - The hook: both kinds.
  - The tail: the count and read rows, then the accept-uniform line.
  - `run_utf8` called the pre-r161 `fwd_seed(cx, fd, fn, s, n, from)`. It
    now takes the row from `prime_row` (a build error at first, fixed in
    f3b061cf1).
- docs/design/checkers.md:
  - The ADMISSION-COPY DONE row (U2e) was kept with EDGE-EMIT's r162 text,
    plus U2e's "MOVED to U2e-2" sentence.
  - u2dfix's PLAN rows and U2e's U2e-2 row were both kept.
- tests/core/CLAUDE.md and the lanes history: both sides.
- run_core_tests.sh pins: 704 -> 708 (U2e's 4 CK_UTF8 lines). The collide
  pass runs no CK_UTF8 case.
- src/parse/CLAUDE.md auto-merged 2 bytes over its 12 KB limit and was
  trimmed.

**(b) `git merge lane/u2c2fix2`** (f50ca55a4, pin commit c7adcfb34).
Six files conflicted:
- src/ir/dfa.c `decline_framed`: r163 R-3's emptied view now sits under
  U2c-3's `bool` return. The merge adds one thing: the start-index column is
  emptied too (`seedcol = NULL`, `nprime = 0`). The column is start ids, and
  the r163 rule is that no start id may advertise a released machine. The
  one-state-cap witness in product_check now also fails on a surviving
  column.
- tests/core/product_check.c: the cap1 line sits beside the count/read rows.
- docs/design/checkers.md §3.11: r163's paragraph plus U2c-3's "priming walk
  takes its host's kind" sentence, with the emptied column named.
- src/facts/CLAUDE.md: r163's facts.c line plus U2c-3's nfa_width.h line. A
  stale `_failed` mention was dropped; that function was deleted by r163.
- Lanes history: both sides.
- Pins: 708 -> 709 (cap1). Collide 689 -> 690, because the cap1 line also
  prints there.

**(c) `git merge main`**: "Already up to date". main (8d5ea09b5) was already
contained through lane/u2c2fix2.

**Re-pins, with reasons:**
- `PRODUCT_CHECK_PASS` 704 -> 708 -> 709 -> 724, and `_NOTE` 65 -> 66. The
  last step is r164: +1 the nullable CK_UTF8 case, +13 the `z(?=ab)` case,
  +1 the never-match line, +1 NOTE accept-uniform.
- Collide 689 -> 690 -> 704/66.
- scope_check is unchanged: 50 in the suite. 49 is the standalone count; the
  suite adds one sub-check.
- axes coverage 248 -> 249: R-8, the harness-only row is now run.

## Census by role

Found BY ROLE, not by symbol. There were two greps over src/, with comments
stripped and each hit attributed to its enclosing function by brace depth:
- Role 1: every function that reads a start state directly
  (`(->|\.)(s0|s1u|s1g|seedcol|nprime)`).
- Role 2: every "proves empty / never matches" reader
  (`never_match|matches_nothing|accepts_nowhere|engine_is_empty|interior_dead|entry_can_be_dead|o->empty`).

**Count: 39 role-1 functions and 11 role-2 sites.**

The role-1 census is now a CHECK: tests/core/start_readers.tsv holds one row
per function with its role and disposition, and
tests/core/start_readers_check.py enforces it in `make test` (test-core).
Role-1 dispositions:

| role | n | functions and disposition |
|---|---|---|
| BUILD | 2 | `build_dfa_body` (assigns starts, builds the column); `decline_framed` (empties starts AND column: merge (b)) |
| ACCESSOR | 5 | `seed_cell` (NEW: the one cell read), `pcrec_dfa_seed_of`, `pcrec_dfa_seed_rows` (NEW, R-6), `pcrec_dfa_primed`, `pcrec_dfa_seedcol_has_dead` (now through `seed_cell`) |
| EMPTY | 5 | `pcrec_dfa_pair_matches_nothing` (FIXED, R-1); `unanch_start` (the pair proof + fs + every row via `pcrec_dfa_seed_rows`, R-6); `dfa_entry_can_be_dead`, `dfa_seed_has_dead` (column via `pcrec_dfa_seedcol_has_dead`); `dfa_gstart_dead` (NEW name: the `\G` family, which has no column) |
| SEED | 11 | `cc_entry` (`cover-entry` decline); `dfa_reseed_exact` (`reseed`); `dfa_seed_can_be_scan_head` (`scan-head`); `start_pinned_applies` (`pinned`); `start_landing_assert_unseeded` (`landing` first); `revend_seed_state`, `revend_nl_last` (`rev-end`; R-5 PLAN); `dfa_start_from_context` (R-6 accessor); `dfa_needs_seed`, `dfa_needs_gseed` (the one-byte family's own question); `cand_from_live_seeds` (ENG_ATTEMPT: `attempt-look` OWED by U2e-2, R-2) |
| EMIT | 6 | `emit_attempt`, `dfa_form_derive`, `emit_machine_tables`, `emit_island`, `isl_forward`, `isl_tables`: dark (`product-unemitted` declines every product machine's DFA route), U2e-2's emitter |
| START0 | 3 | `collect` (scanedge), `dfa_s0_cell`, `dfa_start_is_scan_head`: `s0` alone is the position-0 start, never a column member |
| REMAP | 3 | `pcrec_minimize_dfa`, `pcrec_scanedge_dfa` (remap every start and column cell), `in_degrees` (every column row counted as a root) |
| CHECKER | 1 | `checker_build` (a checker machine's own start; checkers are unprimed) |
| ROUTE | 2 | `emit_unanchored`, `start_pinned_assert_routing` (internal-error assertions, never an answer) |
| LEGEND | 1 | `emit_state_legend` |

Role 2 (emptiness readers without a direct field read):
- `pcrec_dfa_accepts_nowhere`: scans every state, so it is column-independent.
  Held.
- `pcrec_never_matches` (src/facts/kset.c): reads the pair proof. Fixed by R-1.
- `compile_driver`'s `PF_NEVER_MACHINE` reads: read the fact. Fixed by R-1.
- `attempt_cand` and `locate_empty_applies`' attempt arm: read
  `accepts_nowhere`. Held.
- `locate_empty_applies`' DFA arm: reads `unanch_start`. Fixed by R-1/R-6.
- `dfa_engine_is_empty`: reads the LOCATE row's result. Held.
- `cand_bound_bot_applies` and `cand_bound_gstart_attempt_applies` (the
  ENG_ATTEMPT BOUND rows): read `dfa_interior_dead(d, d->s1u)`, which is
  "every interior start dead" over row 0 only. This is the SAME CLASS as R-1.
  FIXED: they now read `pcrec_dfa_interior_dead` (every column row). The
  `\G` half reads `dfa_gstart_dead`.
- `emit_scan_loop`'s dead entry: reads `dfa_entry_can_be_dead`. Held.
- `pcrec_dfa_interior_dead`: NEW, the class's one home.

The class is bigger than the review's single sibling count. Besides R-1's
site, the forward half of the pair proof had the same shape (`fd->s0 < 0`
alone). It now asks "every start dead" too, which is byte-identical on every
default build (spot below). The two ENG_ATTEMPT BOUND rows were also members.

The witness shows the defect was real and wide: under the old reverse half,
12 of product_check's 55 cases with a reverse machine and libpcre2 positives
would have been called EMPTY (S3949/S3950 drills, first `a+(?=a?b)`).

## Fixes by id

- **R-1 (class level):** described above.
  - `pcrec_dfa_pair_matches_nothing` = no forward accept, or EVERY start of
    either machine dead (`s0` and `pcrec_dfa_interior_dead`).
  - The witness is product_check's never-match line: no case with a libpcre2
    positive may be proved empty. 12 cases reach a primed reverse machine
    with row 0 dead (floor 6), and `z(?=ab)` was added as a case.
  - The control is R-14's check.
  - Sabotage S3949 (a hand row-0 read) and S3950 (the accessor reads row 0)
    are both red: 12 of 55 proved empty.
- **R-2 (doc):** dfa.c's comment now says the `attempt-look` row is OWED by
  U2e-2, not built. U2e-2's row (e) lists it, with the WHY walk's checker
  term, as a precondition of deleting `product-unemitted`.
- **R-4:** `pcrec_dview_dist_cmp` (adist, then EDGE) is new in internal.h,
  and `pcrec_dview_accept_cmp` calls it. scanedge's `member_ok` keeps its
  one-directional truth test on `accept` and compares positions through it,
  so EDGE is no longer dropped. checkers.md's ACCEPT-UNIFORM DONE text is
  corrected.
- **R-6:** the two hand reads now go through `pcrec_dfa_seed_rows(d)`:
  - `dfa_start_from_context`, and `unanch_start`'s `fseed` plus its
    `fd->seedcol ? nprime : 1`.
  - `pcrec_dfa_seed_rows(d)` is `nprime` on a primed machine, else 1.
    "> 1" is now the one spelling of "the start depends on more than one
    byte".
- **R-8:** `--list-axes` now lists the lever as
  `harness-only:--harness=product`.
  - registry.md §6's `cli_flag` value set gains the `harness-only:` kind.
    §7¶5 says such a spelling is RUN against pcrec-harness (which must
    accept it) and build/pcrec (which must refuse it).
  - axes_registry_check.sh does exactly that.
  - It also now runs EVERY dumped `cli_flag`, including macro-less rows; the
    old skip was the gap.
  - Coverage pin 248 -> 249. Sabotage S3953 (the lever listed unmarked) is
    red.
- **R-9:** tuning.md §2.32¶1 row 2's `applies` cell and the dump's text are
  now the same words. The stale "a one-character body meets `ctx-node`
  first" is replaced by "a body row 1 admits takes row 1 first unless
  `-fno-ctx-node` denies it". ¶2 says such a set takes row 2 under the lever.
- **R-11:** row 2's action cell states the `--engine=dfa` refusal's wording,
  and that a registry VM-only construct is named first.
- **R-12:** product_check's `utf8_done` flag is set at `run_utf8`'s end, and
  only then is a CK_UTF8 compile error a `continue`. Drilled under the
  S3893 plant: the failures now print FAIL lines with their message, where
  before they exited 0 silently.
- **R-13:** `run_utf8` seals E1 itself (`pcrec_facts_seal_e1`, as compile.c
  does; the compile re-seals after the hook). This lets the host take its
  REAL COMPILE gate, and removes the accident r164 found.
  - The nullable host `(?<=éé)x?` was added.
  - S3893 now reaches only that case (REACH_POP `x\?",.*, CK_UTF8 },` 1).
    Drilled: under the plant the nullable case FAILs with "a checker machine
    with a class axis" (the gate's own effect), and the non-nullable case
    passes.
- **R-14:** tests/core/start_readers_check.py and start_readers.tsv, run by
  run_core_tests.sh. Two checks:
  - (1) A function reading a start state directly and missing from the census
    is RED, and so is a stale row.
  - (2) Every `PcrecDeclineSite` must be asked by exactly one
    `pcrec_dfa_site_declines` call outside dfa.c.
  - It also states what it cannot see (an alias, a macro).
  - S3951 (a new hand reader in `cand_bound_gstart_attempt_applies`) and
    S3952 (the `pinned` reader call deleted) are both red.
  - U2e-2's row (i) records that each site owes an answer-checked deletion
    plant.
- **R-15:** the accept-uniform line is a NOTE ("unwitnessed; U2e-2 owes the
  first witness"). This is recorded on the ACCEPT-UNIFORM row and as U2e-2's
  row (j).
- **R-16:** S3893's REACH_POP is the one nullable case line, so the enum line
  no longer counts.
- **PLAN, in U2e-2's row:** (f) R-3, one engine-slot home; (g) R-5, rev-end's
  hazard set and the marked build's `erased` decline; (h) R-7, one lever
  declaration (trigger: this design round or `end-mark` U4).
- **Perf (a gate finding, fixed):** the merged stack measured +1.33%
  instructions:u vs main on `a{1,4200}`.
  - Callgrind vs U2d put +0.87% of it on U2e's out-of-line scanedge
    `acc_same` and `pcrec_state_view_invariant` calls.
  - `acc_same` is now inline with a file-scope zero view, and `member_ok`
    reads an inline copy of the view predicate.
  - The row is now +0.81%, and every row is within 1% (below).
- **Re-anchored:** S3892 (`pcrec_dfa_seedcol_has_dead` loops rows through
  `seed_cell`; the intent is unchanged).

## K172

Filed in docs/dev/known_issues.md as K172, "`.rxt` compiles silently drop 7
of the 8 harness levers", with no plan row (a bug, D203).
- Repro, run here: the same pattern via `.rxt` writes the lever-off
  `RX_ENGINE_WHY`, and via `--pattern` it writes the product row's.
- The recount found that `PcrecHarnessOptions` has 10 members, and the gate
  names 1 (`walk_arms`).
- The class-level fix shape is one `harness_any` predicate, plus a
  `.rxt`-driven lever row as the control.
- Not fixed here.

## Gates

All gates ran on the merged tree, inline, niced:

| gate | result |
|---|---|
| make strict | clean (after each merge and on the final tree) |
| make test-core (incl. product_check normal + collide, scope_check, lever rows, start readers) | EXIT 0: product_check 724/66/0 and collide 704/66 (pinned), scope_check 50, start readers 39 rows, decline sites 8 |
| make test-registry | first run red ONLY on the axes coverage pin (249 vs 248, R-8's new run of the lever row), re-pinned; re-run EXIT 0 (gate2_test-registry.log) |
| make test-codegen | EXIT 0 (22/22 groups); re-run clean after the S3953 drill rebuilt build/ mid-run: gate2_test-codegen.log (see STATE) |
| valgrind `product_check optdecline` (k = 26, 20) | 0 errors, 0 definitely/indirectly/possibly lost |
| valgrind scope_check (parent + 17 children) | 0 errors, 0 lost |
| LSan | OWED in `u2efix-asan` (`make asan`, poison arena on: Makefile `-DPCREC_ARENA_POISON`) |
| alloc_check W8 `--decline`, injector | W8a 20/20, W8b 94/94 diagnosed, nothing stranded |
| alloc_check default, injector | W1-W4, W6, W7 control, W7/W3, W5, W5 eol: all PASS |
| emit spot vs main (40 patterns x {C default, C vm, `--emit-facts` byte, `--emit-facts` utf8}) | 160 compiles, all rc 0, 0 movers |
| `--list-*` vs main | only `--list-axes`: `ctx-node@2 product` new (now `harness-only:` marked), lookaround 2 -> 3, and u2c2fix2's `fallback` `forcing` row gone (15 rows renumbered -1); every other dump identical |
| perf instructions:u vs main (`-r 5`) | worst `a{1,4200}` +0.811% after the scanedge fix (was +1.326%); nested-loop +0.04..+0.07%; context family +0.08..+0.53%; growth +0.42%; facts force loop +0.01%; all within 1% (scratch/u2efix/perf.log) |
| plants drilled red inline | S3893 (re-aimed), S3949, S3950, S3951, S3952, S3953; the rest of S3834-S3953 on the branch: OWED in `u2efix-mech` (69 rows) |
| m6read_check_sab_anchors.py | 0 stale (after S3892's re-anchor) |
| full emit sweep vs main | OWED `u2efix-sweep` (dumps by hand, above) |
| make test | OWED `u2efix-test` |

## STATE AT HANDOFF

STATE: delivered, validation partly OWED.
- Last ruling applied: none. The rulings file is empty at every checkpoint.
- Queue keys OWED (owner `u2efix`):
  - `220-u2efix-test` (make test via perfrun)
  - `221-u2efix-mech` (69 rows: S71, S3797, S3798, S3834-S3953 present on
    the branch)
  - `222-u2efix-sweep` (full emit sweep vs main; streams c-default, c-vm,
    emit-ir, composition, facts, emit-ir-auto, stderr; dumps judged by hand
    above)
  - `223-u2efix-asan` (make asan, poison arena)
- Each job was dry-run before `add`.
- The registry re-run is green (EXIT 0). The codegen re-run was still
  running at handoff (first run EXIT 0); its verdict is the last line
  (`EXIT <rc>`) of `$PCREC_TMPDIR/scratch/u2efix/gate2_test-codegen.log`,
  and `u2efix-test` covers it too.
- The u2e lane's dead sweep (`--dumps-declared-new: expected one argument`)
  is not reused. Its argument was a value beginning with `--`. This sweep
  declares no dump rows: the dumps are judged by hand.
