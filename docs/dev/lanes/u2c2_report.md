# u2c2 report -- [CHECKERS] U2c-2: the decline frame (R-1's recovery frame) and the memory gate; DARK, byte-identical

Lane u2c2 (opus), branch lane/u2c2, 2026-12-03. Commits 949986615 (WIP 1) .. the report commit. Rulings applied: R-1 (the only ruling in the file).

Delivered: steps 1, 2 (in R-1's shape), 3 and 5 for what was built. NOT delivered: step 4 (priming, emission, the lever row, machine facts,
gchk projection); see "Priming and emission". No default emitted byte moved (identity sweep below); no abi bump; no spec hunk (nothing a
caller can observe moved: the optional build declines where it did, with the same record).

## Premise test

- `subset_charge` was `static bool` with 4 callers, the optional path tested only at `intern`: HELD.
- "The product has no caller": literally FALSE, in substance HELD. `git grep pcrec_nfa_lower_product -- src` shows compile.c:3170
  (`exact_lo` when `fit.chosen == ENGM_DFA`) besides nfa.c and the declaration; but no `pcrec_look_rows` row has `dfa_host
  LOOK_DFA_CHECKER` (`LOOK_DFA_CHECKER` appears only in the internal.h enum and `pcrec_look_erased`), so no N_CHK is ever lowered and the
  product is reachable only through product_check.c's compose hook. Not a STOP.
- r159's numbers reproduced on the built frame: k = 26 charged 48,117,988 and k = 20 charged 49,018,990 (both in (K7, 2 x K7));
  before, k = 20 charged 116,389,636 (2.42 x K7) and k = 26 ran out of memory near 1.8 GB.

## Design text fixes

- checkers.md §3.11 "The ONE decline exit, mandatory and optional" rewritten with r159 U-1..U-8 and the build-catch ruling (WIP 1), then
  for R-1 (WIP 3): ONE recovery-frame mechanism (`PcrecFrame`, `Ctx.frame` stack, `unwind_rows[]`, `pcrec_frame_land`), U-1's
  `decline_jb` named as the DECLINE frame's buffer, the stale-frame paragraph restated on the landing/pop mechanism. The carried row
  CHARGE-UNTESTED (optional half) updated; a new carried row FRAME-DOORWAYS (PLAN, trigger stated, below).
- decisions.md: D109 addendum ([CHECKERS] U2c-2, 2026-12-03) answers its "sixth setjmp" revisit trigger: a fifth src `setjmp` that
  receives declines only (never a refusal or an allocation failure, so the K60 class is excluded and no `failed_nomem` test is needed),
  plus R-1's one frame mechanism.
- r159 SITES-5 "one/only setjmp" texts corrected: src (compile.c x9, cpset.c, internal.h x2 + `Dfa.overflowed` + `PCREC_DFA_DEAD`,
  dfamemo.c, select_engine.c x3, parse.c, subst_template.c), tests (scratch_builder_check.py, size_term.rxt), src/core/CLAUDE.md and
  src/ir/CLAUDE.md (the `optional`/overflow rules now name `dfa_decline` and the frame), docs (arena_scopes.md D-4's handler text, the
  handler table gains the DECLINE frame row, the `pcrec_scope_unwind_to` API line; decision_families_survey.md, patfacts/design.md,
  stream/arev.md). known_issues.md entries are records and were left as written.
- src/core/CLAUDE.md went over 12 KB: the `varexp.c` bullet moved verbatim to src/core/NOTES.md.

## Decline frame

- src/core/frame.c (new): `PcrecFrame { jb, kind FAIL|DECLINE, outer, mark[PCREC_UNWIND_N] }`; `unwind_rows[]` is the ONE table of
  unwindable registries (arena scopes via the new `pcrec_scope_unwind_to(Arena*, const LEnt *mark)`, replacing `pcrec_scope_unwind`; in a
  -DPCREC_CAND_TRACE build the candidate predicate stack via `pcrec_cand_eval_mark`/`_unwind_to`, replacing `pcrec_cand_eval_reset`).
  `pcrec_frame_arm` takes the marks, `pcrec_frame_land` unwinds every row (newest first) and makes its frame innermost (discarding any
  stale frame above it), `pcrec_frame_pop` refuses (internal error) unless the frame is innermost, `pcrec_frame_decline` jumps to the
  innermost frame only if it is a DECLINE frame (internal error otherwise).
- compile_driver arms its FAIL frame before `setjmp(cx.jb)`, its handler top is ONE call `pcrec_frame_land(&cx, &top)` (no landing
  site carries cleanup code), the success path pops it. A fresh Ctx's marks are empty, so the landing closes every scope as before.
- src/ir/dfa.c: ONE decline exit `dfa_decline(cx, d, kind, arg)` over ONE declared table `decline_kinds[]` (rows: ctx sets, ctx atoms,
  island sets, island atoms, states, K7, auto budget; columns name, budget, mandatory_only, why, refuse; the four why/diagnostic formats
  byte-for-byte). It writes [SEL-1]'s record once, reads optional/mandatory once: mandatory refuses as today, optional jumps to the
  frame. `subset_charge` is void; every bool return/`overflowed` test on the optional path deleted (ctx_collect, ctx_atoms, island_atoms,
  isl_set_index, the worklist). `pcrec_build_dfa` is a thin wrapper that arms the DECLINE frame for an optional build only, lands, pops
  and sets `d->overflowed`.
- The three syntax_dump.c doorways were NOT moved onto the frame: each tears down its whole arena and never resumes, so a landing adds
  nothing. Recorded as checkers.md carried row FRAME-DOORWAYS (trigger: the first doorway that resumes after a refusal or arms a frame of
  its own, or a registry `pcrec_arena_free` does not release).
- Compile cost (`perf stat -e instructions:u -r 5`, main's build vs lane): `[ab]*a[ab]{12}c` 460.63M/460.60M; `(?:a|b)*a(?:a|b){14}`
  214.29M/214.18M; `(?:(?:a+)+b)+c(?:(?:d*)*e)+` 45.567M/45.568M; `(?:(?:(?:x+y)*z)+w)*v` 39.452M/39.452M;
  `(?:(?:a{1,6}b?){1,6}c?){1,8}` 455.55M/455.53M; `(?:(?:(?:a{2,5}b)*c){1,6}d)*` 12.169M/12.169M; alternation-repeat 171.35M/171.35M;
  context family (`--features=all`): `(?m)^\w+\b(?:foo|bar)\B\d{3}$` 6.808M/6.809M, `\b(?:[a-z]+\s){3,9}\w+\b` 38.612M/38.612M,
  `(?<=ab|^)c(?=d|$)(?:x|y){8}` 122.757M/122.758M, `(?m)(?:^|\b)(?:[a-z]\B){6}(?=\d|$)` 10.833M/10.834M. All within 0.06%.

## Memory gate

- (a) optional decline rows in-process: product_check `optdecline` (k = 26, k = 20) under valgrind --leak-check=full: definitely 0,
  indirectly 0, possibly 0, still reachable 1,508 B in 4 blocks, ERROR SUMMARY 0. Under `build-asan` (ASan + LSan, GROWTH_HEAPCAP wrap):
  2 passed, rc 0. scope_check under valgrind (every forked child) 0 lost / 0 errors; under ASan 40 passed. The mandatory row keeps its
  forked child.
- (b) fail-at-N over the decline window: `alloc_check --decline` (new W8, not in the default run; window = the call counter around the
  last optional `pcrec_build_dfa` that returned `overflowed`, read through a link-time `--wrap=pcrec_build_dfa`, no src edit).
  W8a checker-free optional decline (`[ab]*a[ab]{12}c`, match-here machine over its 4,096-state cap): window 125..144 of 5,508, 20 of 20
  diagnosed, nothing stranded. W8b product kind (k = 20, K7 crossed mid-closure): window 626..719 of 770, 94 of 94 diagnosed, nothing
  stranded. Both machine kinds reached.
- Every allocation on the path (between the frame's arming and the decline), with its owner: dfa.c:2204 (`d->st` grow in `intern`,
  Dfa-owned, freed by `job_cleanup` or the hook's caller) x7; dfa.c:2307 (`d->tab` in `tab_grow`, Dfa-owned) x7; arena.c:293 (arena
  block, arena-owned, freed with the attempt arena) x6 (W8a) and x94 (W8b: IdTab/memo/closure buffers are all arena). No heap block is
  owned by a scope or a local across the jump.
- (c) the stale arm is PINNED, not proved impossible: tests/core/scope_check.c's frame drill (2) arms a DECLINE frame, fails
  (`pcrec_ctx_nomem`) inside it, and checks the failure lands in the FAIL frame (never the decline frame: the K60 twin), every scope is
  closed, and the decline frame is discarded; drill (1) proves a scope OPENED inside the frame is closed at the decline (R-1's witness),
  drill (3) a decline with no frame refuses. compile_driver's landing makes its FAIL frame innermost on every arrival (the FORCE loop
  resumes the same Ctx) and the success path's pop refuses an unbalanced arm.

## Priming and emission

NOT STARTED. Steps 1-3 grew under R-1 (the general frame, its table, the doorway question, the SITES-5 sweep over ~30 sites) and the
memory gate; the emission half (accept recording reads `adist`; the priming table per direction with its start-index column and seed 1
`primed`; the priming walk's build-site row with `cap` and `cells`; the machine-fact record `primed`/`resolves`/`dist_accepts`; the gchk
projection and sparse gchk) is a separate engine build. Recommend a fresh lane U2c-3 off this branch's merge. EDGE-EMIT and
ACCEPT-UNIFORM: their triggers did NOT fire (nothing was emitted).

## Lever row

NOT STARTED (the `product` row in `--list-axes` behind a `--harness=` arm in run_axes.sh INTERNAL_ARMS, ADMISSION-COPY, and
`(?<=a|^)b` declining rather than internal-erroring are all U2c-3). No dump delta was produced, so the two declared dump deltas are not
claimed.

## Carried rows

- CHARGE-UNTESTED optional half: BUILT (this lane); checkers.md row updated.
- FRAME-DOORWAYS: new PLAN row (above).
- PAYLOADS-COLUMN, RAISE-ONLY-FAMILY, MAXCELLS-HAND-ARG: not touched (their sites were not edited; limits.c untouched).
- Known issues: none filed (no K172+).

## Gates

- `nice -n 19 make strict`: clean (after the last code change).
- product_check: 311 passed, 0 failed, 49 notes (pin 309 -> 311, the two optional rows).
- scope_check: 42 passed (floor 16).
- tests/core/run_core_tests.sh: see STATE AT HANDOFF.
- Identity: `scripts/emit_sweep.py --ref main --bin build/pcrec` (after WIP 2): every stream movers=0 asymmetric=0, self-check passed,
  all tag floors held, population 7,902 argv + 471 composition files. The later commits touched no src emission path.
- Compile cost within 1%: yes (Decline frame section).
- Growth family to the budget boundary: the K7 boundary (value unchanged) driven by the k = 20 and k = 26 rows on both trees (main 2.42 x
  K7 / out of memory; lane inside (K7, 2 x K7)); W8a drives the 4,096-state optional boundary. No budget was added or moved.
- COMPLEXITY: no new walk (the frame is O(registries) per arm/land; `unwind_rows[]` has 1 row, 2 in a trace build).
- lookaround_diff under the lever and the utf8 `(?<=éé)x` witness: NOT RUN (no lever row exists; U2c-3).

## Sabotage

Drilled on a scratch export of the branch (each plant applied, library rebuilt, witness run, restored):
- S3797 re-aimed (the charge tests only when called from `intern`): RED, product_check k = 26 mandatory "no K7 refusal" + optional rows.
- S3798 re-aimed (K7 tested for optional machines only): RED, product_check k = 26 mandatory "no K7 refusal".
- S3834 optional charge unchecked: RED, optional rows (k = 26 out of memory, k = 20 charged 164,624,312 >= 2 x K7).
- S3835 THE K60 TWIN (pcrec_ctx_fail lands in the innermost frame; bound-independent): RED, scope_check frame (2) "never received by it".
- S3836 stale frame survives the landing: RED, scope_check frame (2).
- S3837 landing unwinds no registry: RED, scope_check frame (1).
- S3838 optional decline refuses: RED, product_check optional rows (refused).
- U-4's `charged < 2 x cap` at k = 20 is the optional row's own pin (product_check).
- S71 re-anchored (ctx_collect is void; the trailing `return true;` gone), S3596's REACH re-aimed at `pcrec_scope_unwind_to(&a, NULL);`.
- `scripts/m6read_check_sab_anchors.py`: no stale anchors.
- Priming start-index and adist accept-recording plants: not written (nothing built; U2c-3).
- REACH: each row's SAB_REACH_POP names its witness line; the proof is u2c2-mech.
- IDs used: S3834-S3838 (S3839-S3853 unused).

## STATE AT HANDOFF

- Branch lane/u2c2, last commit = this report's commit. Rulings applied through R-1.
- Owed jobs queued (box queue, every stage under nice -n 19): `main-u2c2-test` (make test via perfrun), `main-u2c2-mech` (S71 S3596
  S3797 S3798 S3834 S3835 S3836 S3837 S3838), `main-u2c2-asan` (make asan). Not waited on.
- Next: U2c-3 (fresh lane): priming, emission, machine facts, the lever row, gchk projection, their plants.
