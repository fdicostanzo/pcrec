# Lane u2c2fix2 report: r163 FIX-NOW on the recovery frame (2026-12-04)

Branch `lane/u2c2fix2`, cut from `lane/u2c2fix` at 4bf5d6080, main merged
(038a7ccc5, docs only). Opus. Review: docs/dev/reviews/2026-12-04-r163-u2c2fix.md.
No abi bump. No emitted byte is expected to move; the emit sweep is OWED as a queue job (Gates). One caller-visible dump row is
gone: `--list-axes` no longer lists the `fallback` row `forcing` (the ruled
deletion), with a spec hunk (facts_listing.md §5¶1).

## Premise test

`git grep -n FIT_FORCE_NEXT -- src` and `git grep -n "goto facts_force" -- src`
both hit at launch (compile.c:898, 1329, 1738, 2631, 2654, 2669; frame.c:48;
emit_dfa.c:12329). The premise held. After the change both greps return
nothing in `src/`.

## Per-ask FAIL frame

- **The receive table (r160 U1, R-7's general form).** `pcrec_ctx_fail` ends in
  `pcrec_frame_raise(cx, PCREC_EXIT_FAIL)` and `pcrec_frame_decline` in
  `pcrec_frame_raise(cx, PCREC_EXIT_DECLINE)`. The raise walks `Ctx.frame`
  from the innermost and does what ONE declared table,
  `frame_receives[exit][kind]` (src/core/frame.c), says. FAIL is RECEIVED by
  a FAIL frame and PASSES a DECLINE frame. DECLINE is RECEIVED by a DECLINE
  frame and REFUSED (internal error) at a FAIL frame. A FAIL with no frame
  armed goes to `longjmp(cx->jb)`, the syntax_dump doorways' case. There is
  no `abort()`. r160 F-9's arm check ("a FAIL frame's jmp_buf must be
  `&cx->jb`") is deleted, because a FAIL frame may now own any buffer.
- **The per-ask frame.** `pcrec_facts_force_all` calls `pf_force_one` for each
  fact (src/facts/facts.c). `pf_force_one` arms a FAIL frame on a local
  `jmp_buf`, so its marks are the ask's entry values. It runs
  `pf_ask(cx, f, false)` and pops. On a landing it lands, pops, records the
  fact as `absent` / `decline:force-failed`, clears `err->msg` and
  `failed_nomem`, and the loop goes on. The arrival is consumed where it
  was received.
- **R-2's class: the parse context stranded under `--emit-facts`.** frame
  rows restore what a jump skips, so the sub-parse swap became ONE
  mechanism shared by both sites. `pcrec_parse_sub_enter` /
  `pcrec_parse_sub_leave` (src/parse/parse.c) push and pop an arena
  `ParseSave` record on `Ctx.psave`. The record holds pat/patlen/pos,
  optrun_end, depth, lb_open, in_quote, ncap, the feature set, mods, opt,
  the named-group and pending-ref lists, `code_def`, and the sub-parse's
  own `pcrec_options` copy, so `Ctx.opt` never points at a dead stack frame.
  A new `parse-context` frame row restores every record above the frame's
  mark. `pcrec_eol_tail` (definitions.c) and `rc_bind` (rxt_compose.c) both
  use it. rxt_compose.c's private `RxtScope` is gone. This is the ruled
  fallback's shape (ONE parse-context row shared with rxt_compose.c), and it
  sits UNDER the per-ask frame rather than instead of it. Both are needed:
  the frame decides where control lands, and the row decides what the
  landing restores.
- **Accumulators restorable.** `PatFacts.arms_seen` got a `facts-arms` row
  (guarded on `cx->job`). No reader of its top-level value exists today
  (every derivation zeroes it at entry), so drill (7b) is its witness. The
  quiet depth already had its `facts-quiet` row (r160).
- **The `PatFacts.quiet` depth reshape, re-judged: KEPT.** Under the
  per-ask frame the depth form costs nothing extra. The row restores the
  depth at the ask's entry, and a counter (not a flag) is what nested quiet
  windows need. The reason is written at the row in frame.c.
- **R-2 gdb repro (gate).** `-O0` build. A break in `pcrec_eol_tail` under
  `--emit-facts --engine=vm 'abc$'` corrupts the sub-parse's pattern to `(`
  inside `pcrec_parse_info`. After the force loop, every field is back at
  its BEFORE value:
  `pat=abc$ patlen=4 pos=4 depth=0 feats=0x84001 inq=0 ncap=0 mods=<same>
  opt=&defo named=nil pend=nil psave=nil arms=0`, and the innermost frame is
  the attempt's `top`. The listing prints `end_mark ... absent no
  decline:force-failed` and the process exits normally. No field is
  stranded. (scratch/u2c2fix2/eol.gdb, eol_gdb2.txt)
- **W5 `eol` row (R-2's witness, under `--engine=vm`).** tests/core/alloc_check.c
  W5 has a second row. Every ARENA allocation made while `end_mark`'s
  sub-parse is open (`Ctx.psave != NULL`, the `sub_only` wrap) is failed in
  turn on `abc$` under `--engine=vm`, where no pass asks `end_mark`. Each
  trial must answer rc 0 with exactly one `decline:force-failed` row, on
  `end_mark`. Measured: 7 allocations, floor 3; all 7 green. Arena
  allocations are used rather than mallocs because the malloc sweep found
  no candidate (256 tried) whose block-opening landed inside that one
  derivation. That is a coin no fixed pattern keeps. `--w5-only` runs W5
  alone.

## Force-loop goto removed

DELETED: `FIT_FORCE_NEXT` (the FitAct verb and its case), `goto facts_force`
and the `facts_force:` label, the `forcing` fit row and the `FIT_L_FORCING`
label (labels are now SIZE, OVERFLOW, NOMEM, OTHER), the `forcing` term in
`fit_labels` and in `pcrec_fit_table_row`, `PatFacts.forcing` /
`force_next`, and `pcrec_facts_force_failed`. `compile_driver`'s handler no
longer resumes. Every arrival there tears down. The fallback table's
row-ordinal comments are renumbered (nomem = 0). The trace label table
shrank to 8 names. Consequences outside src:

- **`--list-axes`:** the `fallback` row `forcing` is gone and the 15 later
  `fallback` rows renumber by -1. After normalising the ordinal, every
  other line is byte-identical, and the other six `--list-*` surfaces are
  identical. No test pins these rows (grep). Spec hunk: facts_listing.md
  §5¶1 says the force loop receives the failure itself and it is not a
  `fallback` row.
- **Sabotage:** S646 re-aimed: the per-ask frame is not armed
  (facts.c, `pf_ask` instead of `pf_force_one`). S259/S627/S631 were
  re-anchored on the renumbered rows. Their plants are unchanged.
- **Design docs** carry dated r163 notes: dec_fallback.md (the label table,
  T1 row 0, S-F0), arena_scopes.md (three sites), checkers.md §3.11 (a new
  "receive table and the per-ask frame" paragraph, the FORCE-loop sentence
  and the precondition pointer), decisions.md D109 (an r163 addendum; the
  F-9 sentence marked RETIRED), fact_consumers_inventory.md, and
  facts_dump.c's comment. Historical call graphs and studies under docs/design
  are records and were left untouched.

## Fixes by id

- **R-1 (arena-top precondition into frame.c; POISON control):** the
  writers/checkers/readers proof now sits at the `arena-top` row in
  src/core/frame.c, and it names its control. The POISON variant is in
  Poison control below.
- **R-2 + R-7:** see Per-ask FAIL frame. The W5 `eol` row under
  `--engine=vm` is the ruled witness.
- **R-3 (the declined view):** `pcrec_build_dfa`'s decline landing sets
  `d->n = 0`, `d->s0 = -1` and every `s1u`/`s1g` to -1 (src/ir/dfa.c). The
  doc sentence is in checkers.md §3.11 "The partial view". Witness: a new
  product_check line builds each case's search product once more as an
  OPTIONAL machine under a one-state cap. It declines with one state
  interned, and after the landing the view must be empty. 50 of 50 cases
  pass, floor 25. PRODUCT_CHECK_PASS is re-pinned 311 -> 312. The k-family
  optional rows decline with 0 states interned, so they could not see this
  fix. Note: the decline trace's `interned=` now reads 0 on declines. No
  test pins it (grep).
- **R-4:** S3854 and S3855 now carry the two witness-row anchors S3834/S3838
  use (`a\{26\}b\)\|\)a.,.*CK_OPTDECLINE|1`, `a\{20\}b\)\|\)a.,.*CK_OPTDECLINE|1`)
  beside their code anchor.
- **R-5/R-6:** frame.c's head says "a save/restore pair around code that a
  RESUMING landing can reach is a row", with the 22-site census (the
  sub-parse-internal sites, the pipeline-only sites, and the two swaps now
  unified). The S3858/S3859/S3860 headers say "Witness: the frame.c unit
  only; no resuming landing reaches this window today". S3858 names R-2's
  path, which is now the `parse-context` row's (S3924).
- **New sabotage rows:**
  - S3924: the parse-context row restores nothing (drill (7)).
  - S3925: the facts-arms row restores nothing (drill (7b)).
  - S3926: the declined view is not emptied (product_check's one-state-cap
    line).
  - Re-aimed onto the receive table: S3835 (a DECLINE frame receives FAIL;
    drills (2)/(6), now in frame.c) and S3862 (a FAIL frame receives a
    decline; drill (3)).
  - S3856 re-aimed: `pcrec_ctx_fail` puts back `longjmp(cx->jb)`. Witnesses:
    drill (6b) and both W5 rows; suites core and resource.
  - S3927-S3933 unused. The poison block-fill plant has no matrix row
    (see Poison control).
- **Scope-check drills:**
  - (4p): POISON, the first allocation above a mark is in a block the
    release freed.
  - (6)/(6b): a nomem raised under a DECLINE frame is received by a per-ask
    FAIL frame on its own `jmp_buf`, and the attempt's frame below never
    sees it. These replace r160's arm-check drills.
  - (7): the parse-context row restores two nested sub-parses.
  - (7b): the facts-arms row.
  - scope_check now has 50 PASS (floor 24).
- **Deviations from the rulings' wording, for the manager:**
  1. R-2 asked for "a FAIL frame per forced ask", with the parse-context row
     as the fallback. Both were built, because frames restore ONLY rows.
     The per-ask frame owns the landing, and the shared parse-context row
     owns what it restores. Without that row, the per-ask frame would land
     with the sub-parse's context live. This is one mechanism (frames +
     rows), not two.
  2. The facts-arms row is new (R-7 "accumulators restorable").

## Poison control

`-DPCREC_ARENA_POISON` (src/core/arena.c, `const bool pcrec_arena_poison`).
Taking a mark (`pcrec_arena_top`) FILLS the newest block: `used = cap`,
while the mark keeps the real fill. Every byte allocated after the mark
therefore lives in a block opened after it, and `pcrec_arena_release_to`
FREES that block instead of cutting it back for reuse. ASan's quarantine
then reports any later read through a released pointer. Blocks held and
answers are unchanged; only block reuse differs. A first form that shrank
the block's `cap` was replaced by the fill, so the arena-held pin in drill
(4) holds unchanged. The variant is ON in every `make asan` tree
(Makefile `ASAN_CFLAGS`, also `SAN_CFLAGS`) and in run_growth.sh's ASan
driver (one build-asan tree, one flag set). Documented in docs/testing.md
"The setjmp-memory gate" steps 4-5.

- **Green:** the poison-ASan `scope_check` passes 50/50 with no report, and
  (4p) passes. The poison-ASan `product_check optdecline` passes 2/2 with no
  report (`detect_leaks=1`).
- **Red on a planted dangling read:** at `pcrec_build_dfa`'s decline
  landing, a read went through a pointer allocated (16 bytes) just before
  the body. Under the poison tree: `ERROR: AddressSanitizer:
  heap-use-after-free ... READ of size 1`, from `pcrec_build_min_dfa`
  (dfamemo.c:367), rc 1. Under a plain ASan tree, the same plant reads
  `product_check: 2 passed`, rc 0, with no report. That is the reason the
  variant exists.
- **Block-fill dropped (planted):** (4p) FAILs under the poison tree.
  There is no matrix row: no mech arm builds the core suite against the
  poison tree, so a row would read UNDETECTED. The owed `u2c2fix2-asan`
  (make asan) runs scope_check against it.

## Gates

| gate | result |
|---|---|
| make strict (after merging main) | clean |
| scope_check (plain) | 50 passed, 0 failed |
| product_check (plain, full) | 312 passed, 0 failed, 49 notes (pins 312/49/0) |
| R-2 gdb repro | no stranded field (Per-ask FAIL frame) |
| poison ASan control | green; red on the planted dangling read; silent without poison |
| valgrind, `product_check optdecline` (k = 26, 20) | 0 errors, 0 definitely/indirectly lost |
| valgrind, scope_check (parent + every drill child) | 0 errors, 0 lost |
| LSan (poison ASan) scope_check, `product_check optdecline` | no report |
| alloc_check W8 `--decline`, linked WITH the injector | W8a 20/20, W8b 94/94 diagnosed, nothing stranded |
| alloc_check default run, injector | 9/9: W1-W4, W6, W7, W7/W3, W5, W5 eol |
| emit sweep vs main (streams c-default, c-vm, emit-ir, composition, facts, emit-ir-auto, stderr; dumps by hand, above) | OWED as queue job `u2c2fix2-sweep`: the inline run takes the box lock and was YIELDING to queue jobs (u2e-mech, u2c3fix-*), stopped and queued, as the parent lane did |
| `--emit-facts` vs main | the sweep's `facts` stream (byte+utf8), in the same owed job; spot rows above (perf rows' `--emit-facts` listings) |
| `--list-*` dumps vs main | only `--list-axes`' `forcing` row gone + fallback ordinals -1 (above) |
| perf instructions:u (`-r 5`, nice 19) | worst +0.015%; within 1% (below) |
| m6read_check_sab_anchors.py | 1538 rows, 0 stale |
| each plant drilled red | S3924, S3925, S3835, S3862, S3856 (scope_check); S3926 (product_check); S646, S3856 (W5, both rows); poison fill (4p under poison ASan) |
| CLAUDE.md sizes | within limits (src/core/CLAUDE.md trimmed to 12,288) |

Perf (main built in scratch from `git archive` vs this branch, CLI
compile): nested-loop `((a|b)*c){3,6,12}` -0.001/+0.001/-0.000%;
`a(b|c)+d` +0.002%; context (`--features all`) `[\s\w]*$` +0.010%,
`\b(foo|bar)\w*\b` -0.003%, `(?i)\bab\w{6}\b` +0.007%, `\b\w*a\w{12}\b`
-0.023%, `(?<=x)[ab]*a[ab]{12}c` -0.023%; eol `abc$` (vm) +0.001%,
`(?m)a\Z` +0.010%; `--emit-facts` (the force loop) `abc$` vm +0.015%,
`(?:a?){700}` -0.004%, `((a|b)*c){6}` +0.011%; composition
(compose_delivers.rxt, `rc_bind`, `-r 10`) +0.014%; growth `(?:a?){2000}b`
-0.001%; state-cap declines `a{1,4200}` -0.071%, `[ab]*a[ab]{12}c`
-0.004%; utf8 `\w{40}` +0.001%. Script/log: scratch/u2c2fix2/perf.sh,
perf.log.

STOP RULE check: a second mechanism? No (frames + rows; the sub-parse swap
is now ONE shared push/pop). A default byte moved? Not by construction (no emitter touched; `--list-*` checked by hand); the sweep job proves it. Over 1%
compile time? No (worst +0.015%).

## STATE AT HANDOFF

- Branch lane/u2c2fix2, all work committed: WIP 1 6aba71c33, WIP 2
  d138e1bf2, WIP 3 111992e5a, main merged ca087c1ae, final commit (this
  report, the spec hunk, the W5 wording). Rulings file
  docs/dev/lanes/u2c2fix2_rulings.md was EMPTY at every checkpoint. Last
  R-n applied: none.
- Owed queue jobs: `u2c2fix2-test` (make test via perfrun),
  `u2c2fix2-mech` (S3834-S3838, S3854-S3862, S3924-S3926, S646, S259, S627,
  S631) and `u2c2fix2-asan` (make asan, which also runs the poison control's
  (4p)). Every stage runs under `nice -n 19`. Job scripts are in
  $PCREC_TMPDIR/scratch/u2c2fix2/jobs/. Queue keys: `213-u2c2fix2-test`,
  `214-u2c2fix2-mech`, `215-u2c2fix2-asan`, plus the extra
  `216-u2c2fix2-sweep` (the emit sweep vs main, the inline gate the box lock
  blocked). Not waited for.
- For the manager:
  1. The per-ask frame + the parse-context row: both were built (see
     Deviations).
  2. `--list-axes` fallback rows renumber. This is a caller-visible dump
     move, ruled by the deletion; spec hunk included.
  3. No matrix row for the poison fill (no poison core arm). It is covered
     by make asan's scope_check.
  4. The REACH_ONLY matrix pass was stopped (it was yielding to the box
     queue). Reach is checked by the owed mech job, and anchors were
     checked by hand (every new/re-aimed REACH_POP regex meets its MIN on
     the tree).
- No K-numbers filed. No abi bump.
