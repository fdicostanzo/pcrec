# u2c2fix: review r160's FIX-NOW list on the U2c-2 recovery frame (lane report)

Lane u2c2fix (opus), 2026-12-03/04, branch lane/u2c2fix (cut from lane/u2c2 at
0acf42a46, main merged at d7af55666). Review: docs/dev/reviews/2026-12-03-r160-u2c2code.md
and its "Manager rulings". Build go: owner 2026-12-01, graph-build-go: "go"
(U1-U3); these are its review's fixes. All processes ran under `nice -n 19`.

## Premise test

- `git grep -n dfa_decline -- src/ir/dfa.c`: at the cut, `dfa_decline`
  (dfa.c:343-361) wrote `dfa_overflowed`, `dfa_overflow_is_budget` and the why
  text BEFORE reading `d->optional`. TRUE.
- `git grep -n unwind_rows -- src`: the table in src/core/frame.c with two
  rows (`arena-scopes`, `cand-eval` under PCREC_CAND_TRACE). TRUE.
- Both held; no STOP. The rulings file was empty at launch and stayed empty
  (re-read at each commit).

## Fixes by id

- **F-1 (FIX-NOW, done).** `dfa_decline` (src/ir/dfa.c) reads the
  optional/mandatory split FIRST; the [SEL-1] record (`dfa_overflowed`, the
  why text, `dfa_overflow_is_budget`) is written on the mandatory arm only,
  after it. compile.c's three hand save/restore blocks are deleted
  (`build_anchored_dfa`, `revend_build_one`, the `mark_prio` probe; grep
  `saved_overflowed` = 0), with rule 3 of `build_anchored_dfa`'s header, the
  `revend_build_one`/`lmwalk_build` headers, `intern`'s state-cap comment,
  internal.h's `overflowed`/`is_budget`/K53 notes, src/core/CLAUDE.md and
  src/ir/CLAUDE.md reworded; product_check's hand reset of the record is gone
  (nothing writes it now). S3838's header now states both consequences by
  route (refusal under `--engine=dfa`/the hook, a silent engine switch under
  auto before F-1). THE WITNESS: S3861 (r160's variant V2,
  `decline_kinds[DK_STATES].mandatory_only = true`) drilled red on a scratch
  export: `a{1,4200}` and `[a-c]{1,4200}` now refuse with "internal error: an
  optional machine met a mandatory-only cap (states)" (rc 1) where the review
  measured rc 0 + `RX_ENGINE "vm"`; its make-test detector is
  run_anchored_match.sh §4a (F-4).
- **F-2 (done).** scope_check's frame drills STOP when drill (2) leaves a
  frame above the FAIL frame (one FAIL line names it), so drill (3) can no
  longer re-enter drill (2)'s live `fx_jb2`; run_core_tests.sh runs
  scope_check under `"$TIMEOUT_BIN" 60` (GNU timeout signals the process
  group). S3836 (re-anchored) drilled: 2 FAIL lines, exits, no chain.
- **F-3 (done).** Drill (3) reads the refusal's MESSAGE ("no decline frame
  armed"), plus (3b) with NO frame at all. r160's V8 is now sabotage row
  S3862 (the kind test dropped): drilled red (drill (3) FAIL).
- **F-4 (done).** run_anchored_match.sh §4a's over-ceiling rows (`a{1,4200}`,
  `[a-c]{1,4200}`) ARE the state cap's optional decline reached by a default
  compile (trace: `site=match-here interned=4096 ... overflowed`); `ceil_case`
  now asserts `RX_ENGINE "dfa"` explicitly beside rc 0, `RX_DFA_SCAN
  "unanchored"` and the fallback form (the machine overflowed), and its
  header names the row as r160 F-4's. (The review's census missed §4a; it
  would have seen V2 through the scan stamp; now the engine is asserted by
  name.) Other caps: K7 stays product_check's two optional rows; the context
  and island caps have no default-reachable optional witness known to this
  lane (not added: listed for the manager).
- **F-5 (DOC + now BUILT).** S3837's header names its witness as the frame.c
  unit (drills (1) and (4)) and says the production landing is observable
  since F-14. F-14's arena-top row IS the first row holding entries inside a
  DFA build, so the production-landing witness was added now: S3855 deletes
  the real `pcrec_frame_land(cx, &f)` in `pcrec_build_dfa`; drilled red
  (product_check's two optional rows FAIL on the arena pin). No PLAN row
  needed.
- **F-6 (done).** SAB_REACH_POP anchored on row text WITH kind: S3834 and
  S3838 on the k = 26 and k = 20 `CK_OPTDECLINE` lines (the k = 20 row is now
  one line so its kind sits on it); S3797 on the MANDATORY k = 26
  `CK_DECLINE` line and the k = 20 optional line; S3798 on the mandatory
  k = 26 line alone (its only detector). Each regex counts 1 on today's file
  and 0 with its row deleted (the old `CK_OPTDECLINE` / `a{25}` regexes
  matched the enum and every row).
- **F-7 (done).** W8 floors 10 and 47 (half of the measured 20 and 94,
  re-measured this lane: windows 125..144 and 626..719); docs/testing.md "The
  setjmp-memory gate" names the three steps (W8, valgrind, LSan) with their
  commands and PASS conditions; product_check.c cites that section.
- **F-8 (done, text option a).** frame.c's header, internal.h's frame block,
  the D109 addendum and checkers.md §3.11 say "every landing of a compile
  ATTEMPT" and declare the whole-Ctx doorways (syntax_dump.c x3, test
  drivers) outside by construction, carried row FRAME-DOORWAYS (named in the
  text; NOT filed in plan.md by this lane: `scripts/entry FRAME-DOORWAYS`
  finds nothing, the manager's to file). src/parse/CLAUDE.md's "the ONLY
  `setjmp`" sentence fixed; src/core/CLAUDE.md's.
- **F-9 (done: the check).** `pcrec_frame_arm` refuses a FAIL frame whose
  `jb != &cx->jb`: through the outer frame when one is armed (`cx->jb` is
  then live), an `abort()` when none is (no channel is armed yet: reg_fail's
  detached-arena rule; reachable only by a code change). Drill (6)/(6b);
  sabotage S3856 drilled red. The general form (one raise over a receive
  table, U1) stays PLAN with its trigger, unfiled here.
- **F-10 IN FULL (done; one pair reshaped, no STOP).** See "Registry rows".
  The false emit_dfa.c comment ("a fresh Ctx per attempt") is rewritten:
  FIT_FORCE_NEXT resumes the same Ctx, and the rows restore what it reads.
- **F-11 (done).** The owner's quote, verbatim and dated, is in the D109
  addendum ("Can we standardize the policy like (illustrative not
  proscribed) the target knows to unwrap the arenas to that point. I'd rather
  not have custom gotos everywhere", 2026-12-03), with the setjmp-memory
  quote; frame.c's header quotes it in full; internal.h and checkers.md cite
  the addendum.
- **F-12 (done).** "every successful attempt pops that frame" now reads "the
  EMITTING success exit pops that frame" (compile.c's two describe exits
  return 0 before it; their Ctx dies at the return) in the D109 addendum and
  checkers.md §3.11.
- **F-14 (done).** See "Arena-top row".
- Not in the FIX-NOW list, untouched: F-13, F-15, U1-U4 (NOTED).

## Arena-top row

**The row.** `unwind_rows[PCREC_UNWIND_ARENA_TOP]` ("arena-top", frame.c):
mark = `cx->arena`'s newest block and that block's fill
(`pcrec_arena_top`, arena.c); unwind = `pcrec_arena_release_to` (arena.c):
free every block opened after the mark and cut the mark's block back to its
fill (the next allocation zeroes the bytes again, `pcrec_arena_alloc`'s own
`memset`); a mark that is not a point of this arena is an internal error,
checked before anything is freed. It is row 0, unwound LAST (after the
scopes and window rows), and it applies to DECLINE frames ONLY (a new
`kinds` column on every row): a FAIL landing either tears the attempt down
(`job_cleanup` frees the arena) or RESUMES it (FIT_FORCE_NEXT), and the
resumed attempt's Job points into every byte above the FAIL frame's mark, so
for a FAIL frame the precondition is false by construction (drill (5) pins
that the FAIL landing keeps the arena; S3857, the column widened to every
kind, drilled red).

**The precondition, proved by reading (nothing outside the declined build
points above the mark at the decline).** The mark is taken at
`pcrec_frame_arm` in `pcrec_build_dfa` (src/ir/dfa.c:3081), i.e. after
`pcrec_build_min_dfa` built every checker machine (src/opt/dfamemo.c:363,
copied into the arena BELOW the mark) and set `cx->build_site`
(dfamemo.c:366, a static string). Between the arm and the decline the only
code that runs is `build_dfa_body` and its callees.
1. Writers OUTSIDE the Dfa: dfa.c writes exactly one non-local location
   between arm and decline, `cx->subset_elems` (dfa.c:1138, a scalar). The
   overflow record (now mandatory arm only) is not written on an optional
   decline. No write to `nfa->` (grep of assignments to `nfa->...` in dfa.c:
   0), none to `cx->job` (0 references in dfa.c), no static or thread-local
   object (0). External calls from dfa.c are reads (`pcrec_enc_by_id`,
   `pcrec_limit_value`, the `pcrec_dview_*`/`pcrec_dfa_view_*` accessors)
   plus `pcrec_arena_alloc` and the frame calls.
2. Arena data INSIDE the build: the closure scratch, `Prod` tables, the
   interning `Tab`s and memos (dfa.c:2886 `sc.memo.ar = sc.ks.ar =
   &cx->arena`, dfa.c:1085 the memo keys) are locals of `build_dfa_body`,
   dead at the jump. The Dfa's own fields that point into the arena: each
   state's `up`/`tr` (dfa.c:2329, 2356), `seg_lo`/`seg_atom` (dfa.c:681),
   held in `d->st` (heap) and `d`.
3. Readers of a DECLINED Dfa (every reader of `adfa`, `xdfa`, `xrdfa`,
   `xadfa`, `xprio`, `lmdfa`, by grep): `pcrec_build_min_dfa` reads
   `d->overflowed`/`d->n` (scalars) for its trace and returns before minimize
   and memo (dfamemo.c:371); `build_anchored_dfa` returns on `overflowed`
   leaving `anchored_ok` false (compile.c:409); `revend_build_one` returns
   false (compile.c:457), so `revend_fit` is never set (compile.c:496) and the
   tagged swap of `revend_choose_form` (which needs `revend_fit`,
   emit_dfa.c:14315) never moves a declined machine into the Job's live
   slots; `mark_prio` reads `xprio.overflowed`/`prio_seen`, scalars
   (compile.c:519); `lmwalk_build` leaves `lm_built` false (compile.c:552);
   the member machines MA/ML enter a path only through `anchored_ok`/`lm_built`
   (emit_dfa.c:12703-12704), and known.c:262 / lmwalk.c:136 test
   `anchored_ok` first; the known.c/lmwalk.c cache keys compare `adfa.st` as a
   POINTER (heap, never dereferenced there); `job_cleanup` frees `d->st`/`d->tab`
   (heap, compile.c:290-313) without following a state's arena pointers.
4. Memo/caches: an overflowed machine is never memoized (dfamemo.c:371); the
   memo has its own arena (`DfaMemo.arena`), untouched by the build. Interned
   tables are build-local (2). No Job field is written by the build (1).
So at a decline nothing outside the build points above the mark; the row
holds. No site failed it: no STOP.

**The pin.** product_check's two in-process optional decline rows measure
the arena's block bytes across `pcrec_build_min_dfa` and require at most
`OPT_ARENA_MAX_GROWTH` (4 x 64 KiB): measured +65,536 bytes on both rows (the
checker machines, built before the frame); with the row's release deleted
(S3854, drilled) +184,811,520 (k = 20) and +236,482,560 (k = 26); with the
production landing deleted (S3855) red likewise. scope_check drill (4) pins
the primitive exactly (blocks freed, the mark's block cut back, held bytes
equal). The declined build's ~427 MB of allocation (valgrind's total) is now
released at the landing instead of held to compile end; the PEAK is the
build's own and does not move (232-236 MB max RSS both ways).

## Registry rows

`unwind_rows[]` after this lane (src/core/frame.c), one row per state a jump
can strand, each `{name, kinds, mark, unwind}`, mark = two words:

| row | state | kinds | replaces / covers |
|---|---|---|---|
| arena-top | `cx->arena` newest block + fill | DECLINE | F-14 |
| arena-scopes | `Arena.open` | both | (u2c2) |
| opt | `Ctx.opt` | both | F-10 (iii) the world swap, emit_dfa.c `pcrec_cand_lmwalk_next_cf` |
| build-site | `Ctx.build_site` | both | F-10 (iii) dfamemo.c's set/restore |
| facts-quiet | `PatFacts.quiet` | both | F-10 (iii) the four `pf.used` pairs, reshaped (below) |
| cand-eval (trace) | predicate stack depth+base, AND `pcrec_cand_trace_quiet` | both | F-10 (i) the 6 quiet pairs with `cand_eval_base` |
| comp-reading (trace) | `pcrec_comp_reading` | both | F-10 (ii) compound.c's set/clear |

Mark-at-arm is the right restore point for a WINDOW value: one that is at its
outside value whenever no window is open, so the value at any frame's arm is
the value that frame's continuation expects (the FAIL frame's continuation
under FIT_FORCE_NEXT is the force loop, outside every window). Each pair's
own restore stays the normal exit; the row is the jump's.

**The one pair that was NOT a window value: `pf.used`.** It ACCUMULATES (one
bit per fact asked by a pass, read by the `--emit-facts` listing,
src/dump/facts_dump.c:178), and the four pairs restored it to its value at
the walk's START. A mark-at-arm row would restore the FAIL frame's mark (0,
a fresh Job) on a FORCE resume and erase the attempt's whole record: wrong.
So I did not make it a row and did not argue it away: the pairs' MEANING
("a quiet walk's asks mark no `used` bit") is now a window value,
`PatFacts.quiet` (facts.h), a depth raised/lowered around the four walks
(emit_dfa.c), and `pf_enter` marks `used` only at depth 0 (facts.c). That is
equivalent on every normal path (the restore discarded exactly the bits the
walk added; nothing reads `used` inside a walk: its one reader is
facts_dump.c) and the depth is a correct row. Manager: this is a reshape of a
ruled pair rather than a STOP; flag it if you read the ruling otherwise.

**Census of save/restore pairs NOT in the ruled list** (grep of
`cx->opt =`, Ctx save/restore around calls): src/parse/definitions.c's
whole parse-context swap around `pcrec_parse_info` (13 Ctx fields incl.
`cx->opt`), and `revend_build_marked`/`lmwalk_build`'s `subset_elems`
restore. Neither runs inside a frame a RESUMING landing returns into (parse
time and the machine builds, both before emission; a decline inside them
lands in `pcrec_build_dfa`, which returns normally to the restore). Not
changed; listed for the manager's ruling.

Drills: scope_check frame drill (4) (opt, build site, facts quiet restored
at a decline landing) with plants S3858/S3859/S3860 (one per row, each
drilled red). The trace rows compile under `-DPCREC_CAND_TRACE` (emit_dfa.c,
compound.c, frame.c, facts.c, -Werror) and ride `make test`'s
test-cand-oracle trace build.

## Memory gate re-run

All under nice, log $PCREC_TMPDIR/scratch/u2c2fix/memgate.log
(script memgate.sh beside it), on WIP 2 (724cbd3b6):
- W8 (`build-alloc`, `ALLOC_ARGS=--decline`): W8a window 125..144 of 5,509
  (dfa.c:2209 x7, dfa.c:2309 x7, arena.c:293 x6), 20/20 forced failures
  diagnosed, no stranded heap; W8b window 626..719 of 770 (arena.c:293 x94),
  94/94 diagnosed, no stranded heap; at the new floors 10/47. rc 0.
- valgrind `--leak-check=full --errors-for-leak-kinds=definite,indirect` on
  product_check optdecline (k = 26, k = 20): 2/2 PASS, 0 errors, 0 bytes
  definitely/indirectly lost (1,508 B still reachable, libc); total heap
  426,822,165 bytes in 1,738 allocs. scope_check under valgrind: 47 checks
  passed, 0 failed, 0 errors and 0 lost in the parent and every forked drill
  child (47, not 48: stale drill 6's address-reuse arm runs only when the
  allocator reuses the address; it does not under valgrind or ASan).
- LSan (`build-asan/libpcrec.a`, `-fsanitize=address,leak`, product_check
  with `-DGROWTH_HEAPCAP` and the malloc wraps, `detect_leaks=1`):
  product_check optdecline 2/2 PASS, no report; scope_check 47/0, no report.

## Gates

- `nice -n 19 make strict`: clean (whole tree, -Werror -Wshadow), on WIP 1
  and again on the final tree (see STATE AT HANDOFF).
- product_check optdecline (plain build): 2/2 PASS, arena +65,536 bytes.
  scope_check: 48 PASS, 0 FAIL. The full product_check (all 311+49 lines) and
  run_core_tests.sh ride the owed `make test`.
- Plants drilled red on a scratch export (`git archive HEAD`, plant through
  tests/mech/lib/replace.py, rebuild, run the witness; script
  scratch/u2c2fix/drill.sh): S3854 (scope 1, product 2 FAIL), S3855
  (product 2), S3856 (scope 2), S3857 (scope 1), S3858/S3859/S3860 (scope 1
  each), S3862 (scope 1: drill (3)), S3861 (both §4a witnesses refuse,
  rc 1), re-anchored S3836 (scope 2, exits: no fork chain) and S3837
  (scope 4, product 2).
- `python3 scripts/m6read_check_sab_anchors.py`: every runner plant applies;
  no stale row.
- `perf stat -e instructions:u -r 5` (nice 19, untasked), main (a82269ef7) built
  in scratch (`git archive main`) vs this branch, the CLI compile of each
  pattern (`-p rx -o`), 20 rows: nested-loop family `((a|b)*c){3,6,12}`
  +0.001/+0.002/-0.001%, `a(b|c)+d` +0.003%; context family (`--features all`)
  `[\s\w]*$` -0.003%, `\b(foo|bar)\w*\b` -0.003%, `(?i)\bab\w{6}\b` +0.003%,
  `\b\w*a\w{12}\b` -0.024%, `(?<=x)[ab]*a[ab]{12}c` -0.024%; `-e utf8 \w{40}`
  +0.001%; growth `(?:a?){2000,4800}b` -0.001% each (4 G / 15 G); the two
  state-cap optional declines `a{1,4200}` -0.071% and `[ab]*a[ab]{12}c` -0.005%
  (the release returns blocks earlier); DFA `(a|b|c|d)*abcd(a|b)*` +0.001%;
  lookahead `x(?=ab)..` +0.005%, k = 14 optional family +0.000%. Worst +0.005%:
  within 1%. (Rows that failed to compile without `--features all`, ~0.3 M
  instructions, are a refusal's cost and are not counted.) Script and log:
  scratch/u2c2fix/perf.sh, perf2.sh, perf.log.
- **Emit sweep vs main: NOT RUN INLINE.** The box lock was held by
  `queue:200-u2c3-test` for the whole window (my `emit_sweep` sat WAITING
  behind it and behind lane u2d's sweep); I killed my waiting copy by PID
  (safekill) and QUEUED it as job `153-u2c2fix-sweep`, 0 movers expected
  (the change moves no emission: the only src/gen edits are the four
  `pf.used` pairs and comments, and `used` feeds `--emit-facts` only). The
  manager reads its verdict before merging; a mover is a STOP.
- REACH-only check of the moved/new rows likewise waited on the box lock
  (stopped); the anchors were checked by `m6read_check_sab_anchors.py` and
  each regex by hand (F-6), and the mech job re-checks reach per row.

## STATE AT HANDOFF

- Branch lane/u2c2fix, every fix committed (WIP 1 6eebaf833, WIP 2
  724cbd3b6, S3862 6b6562728, WIP 3 efe54e76d, this report). Rulings file
  docs/dev/lanes/u2c2fix_rulings.md: EMPTY at every checkpoint; last R-n
  applied: none.
- Owed queue jobs (stages under `nice -n 19`, job scripts in
  $PCREC_TMPDIR/scratch/u2c2fix/jobs/): `150-u2c2fix-test` (make test via
  perfrun), `151-u2c2fix-mech` (S71 S3596 S3797 S3798 S3834-S3838
  S3854-S3862), `152-u2c2fix-asan` (make asan), and the extra
  `153-u2c2fix-sweep` (emit sweep vs main, the inline gate the box lock
  blocked). Not waited for.
- For the manager's ruling: (1) the `pf.used` reshape (Registry rows);
  (2) FRAME-DOORWAYS not filed (no row found); (3) the two unlisted
  save/restore sites (census); (4) no default-reachable optional witness
  for the context/island caps; (5) S3863 unused.
- No K-numbers filed (no out-of-scope bug found). No abi bump.
