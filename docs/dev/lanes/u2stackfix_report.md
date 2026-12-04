# u2stackfix report — review r165's FIX-NOW list on the merged U2 stack (lane u2stackfix, opus, 2026-12-04)

Branch `lane/u2stackfix`, cut from `lane/u2efix` at e6703aced, `main` (d47c64a5f, docs only) merged in before the
first gate. Inputs: docs/dev/reviews/2026-12-04-r165-u2stack.md (findings + Manager rulings) and its dir (the
critics' repros, verify.md). Rulings file `u2stackfix_rulings.md`: empty at every checkpoint. No abi bump: no
default byte moves (emit spot and the dumps stream below).

## Premise test

`git grep -n pf_force_one -- src` hits `src/facts/facts.c` (the definition and the force loop's call) and its FAIL
landing set `pf->have |= bit; pf->why[f] = {ABSENT, FORCE_FAILED}` with no `pf_store_empty`: TRUE, as expected.

## Fixes by id

- **R-1** (proof enumeration + gate filter). `src/core/frame.c`'s arena-top precondition now names the DECLINE frame
  as `decline_framed`'s, armed around EITHER body (`build_dfa_body` via `pcrec_build_dfa`, `prime_walk_body` via
  `pcrec_prime_walk` under its host's frame), states clause (1) for the walk (`pt`/`near_table` are arena above the
  mark; `nfa->prime` is written only when `prime_call` assigns the body's RETURN value) and lists `chk_reads` beside
  `subset_elems`; the resuming-landings sentence (frame.c header) and internal.h's DECLINE comment name
  `decline_framed` too. `product_check optdecline` now runs CK_OPTDECLINE AND CK_PRIMEDECLINE (3 PASS: k = 26,
  k = 20, the priming row); docs/testing.md's memory-gate step 2 says so.
- **R-2** (class level). ONE writer of a not-derived cache entry, `pf_cache_empty(pf, f, why)` (facts.c): `have`,
  then `pf_store_empty`, then `why`. All three writers go through it (route-unsealed `absent`, deny, and the
  per-ask FAIL landing, which now stores the empty value instead of keeping the failed derivation's partial one).
  The ruling's `pcrec_pf_store_empty` is the existing static `pf_store_empty`; no new export was needed. WITNESS:
  alloc_check W5 `eol` (every sub-parse arena allocation of `abc$ --engine=vm --emit-facts` failed in turn) now
  also runs a second identical driver compile in the child with a facts hook that reads `end_mark` after the force
  loop; code 24 if it is not the empty value. Green on the fix (7 of 7); PLANT S3966 (the pre-fix landing: no
  empty store) RED on all 7 ("kept the failed derivation's PARTIAL end_mark value", code 24).
- **R-3** (a landing never re-enters itself). `pcrec_frame_land` runs its rows with its frame already POPPED
  (`cx->frame = f->outer`), so a raising row (scopes / arena-top) goes OUTWARD and never reads a skipped frame on a
  dead stack; `PcrecFrame.landing` marks a landing under way, so the attempt's frame (which shares `cx.jb` with the
  no-frame fallback) skips its rows when its own raise comes back: one refusal, the internal error. The review's
  unit repro is the pin as scope_check drills **(8)** (attempt frame on `Ctx.jb`, a scope its frame marked closed
  inside the window: handler reached at most twice, the landing completed once, the registry's internal error
  reported, frame innermost) and **(8b)** (a per-ask FAIL frame on its own jmp_buf: the raise lands in the attempt
  frame, the per-ask landing never completes), each in a forked child under `alarm(10)`. Plants: S3964 (rows run
  with the own frame innermost) RED in (8b); S3965 (no re-entry guard) RED in (8) (the sixth arrival). Docs:
  checkers.md §3.11 "Stale frames" gets the no-re-entry sentence; internal.h's frame comment.
- **R-4** (`gone` KEY@ORDER). `scripts/emit_sweep.py` `dumps_declared_delta`: a declared gone row may be
  `KEY@ORDER` (the `new` form's mirror): matched once in REF by its key and second field, judged absent from HEAD by
  its LINE, and that key's later REF rows are RENUMBERED down by one before the line compare (every other byte must
  match); a plain key is judged as before; `--dumps-declared-gone` help updated. Control on the real dumps (main
  8d5ea09b5's binary vs this branch, a copy imported with `python3 -I`): the stack's delta declared -> clean;
  gone undeclared -> `line count 279 -> 278`; plain `fallback` -> "listed 16 times"; wrong ordinal `fallback@2` ->
  undeclared row moved; a renumbered row's text changed -> undeclared row moved (`fallback 14 drop-islands`); the
  gone row still in HEAD -> red. The real tool, `--streams dumps` with
  `--dumps-declared-gone=--list-axes:fallback@1 --dumps-declared-new=--list-axes:ctx-node@2
  --dumps-declared-rows=--list-axes:ctx-node@2`: rc 0, 3 rows declared; without the gone declaration rc 1
  (`line count 279 -> 278`). NOTE the `=` spelling: argparse refuses a value starting with `--` otherwise.
- **R-5** (the start readers check by member and call site). `tests/core/start_readers.tsv` gets a READS column:
  the exact start members each function reads plus the `+NAME` accessor calls its disposition rests on, once per
  needed call (the pair proof: `s0 +pcrec_dfa_interior_dead +pcrec_dfa_interior_dead`; 9 rested-on calls in 8
  rows). `start_readers_check.py` compares the members both ways, requires each call count, and attributes a
  MACRO whose body reads a start member to every function naming it. Drilled on a git copy of src: S3967 (THE r164
  R-1 REVERT, `pcrec_dfa_pair_matches_nothing` restored to its u2e text) RED twice (reads s0,s1u; calls
  interior_dead 0 of 2); INSIDE (`s1u` read added to START0 `collect`) RED; MACRO (file-scope `SR_START`) RED;
  CALLDEL (only the reverse half's `interior_dead` call dropped) RED (1 of 2). Clean: rc 0 (39 functions, 77
  member reads, 9 calls). Not seen, stated in the docstring: a local alias's later uses, `offsetof`, a call in
  dead code.
- **R-6** (`product_check counts`). The two floor rows' guard is `!only_opt && !only_counts && !one.pat` (counts
  runs no case). `product_check counts`: rc 0, 11 PASS, 1 NOTE, 0 FAIL (was 11/2 FAIL).
- **R-7** (option (b) as ruled; (a) NOTED). The READ ratio pin's scope is stated in product_check.c and
  checkers.md: it covers reads through `slot_live`, where the counter is bumped. start_readers_check.py fact (3):
  the slot stamp `cqstamp` is READ in `slot_live` alone (written by `gchk_expand`, allocated by `prod_open`).
  Plant S3968 (the critic's variant: S3904's linear read done inline on `cqstamp`, x4.00 green in product_check)
  RED in fact (3) ("gchk_get (1 read(s))"). The counter stays in `slot_live`: the structural fact is what makes
  that one site complete; an independent instruction count is NOTED, not built.
- **R-8** (reach). The eight rows now aim SAB_REACH_POP at the witness itself: S3904 the `reads[]` case;
  S3908 the `>32000 states` count row AND the CK_PRIMEDECLINE row; S3924 drill (7)'s `pcrec_parse_sub_enter(&fx,
  "(?=` statement; S3856 drill (6)'s per-ask `pcrec_frame_arm`; S3934 run_core_tests.sh's `exec "$BINX" collide`;
  S3952 start_readers_check.py's `CALL = re.compile(...)` AND the runner line; S3953 axes_registry_check.sh's
  `harness-only:*)` branch; S3926 the `cap1_bad++` assertion. Each regex matches exactly the one witness line
  (listed by `grep -n`), so deleting the witness unreaches the row. `REACH_ONLY=1` over these + every new/moved row
  (14): 14 reached, 0 unreached. The lint the review suggests (comment-stripped REACH_POP) is not built here.
- **R-9**. `src/opt/dfamemo.c`'s priming rows say the walk takes the HOST's kind (r161 IDENTITY-1) and their
  `optional`/`next` columns are unread.
- **R-10**. S3857's header and SAB_DESC name the per-ask FAIL frame (`pf_force_one`) that resumes, not the deleted
  FIT_FORCE_NEXT.
- **R-11**: NOTED (left, as briefed), including checkers.md §3.11's "no landing site carries cleanup code of its
  own" sentence, which the review lists under it.
- Moved anchors: S3836 and S3837 (frame.c's landing body, re-indented by R-3) re-anchored, intent kept (S3836 now
  drops both frame writes, so the skipped frame stays innermost as before); drilled RED in scope_check (S3836:
  drill (2) + the stop line + (8b); S3837: 8 drills). `m6read_check_sab_anchors.py`: all anchors resolve.

Sabotage ids used: S3964-S3968 (S3969-S3973 unused). No K filed.

## Gates

All under `nice -n 19`, on this branch's build (make -j16 rc 0).
- `make strict`: rc 0 ("whole tree compiles clean with -Werror -Wshadow").
- `make test-registry`: rc 0, no `*** [` line ("checks passed: 217, checks failed: 0" in its summary).
- `make test-codegen`: rc 0, no `*** [` line, "run_group: 22/22 scripts passed".
- product_check (built as run_core_tests.sh builds it, `ulimit -v 2000000`): normal rc 0 724 PASS / 66 NOTE /
  0 FAIL; collide rc 0 704 / 66 / 0; counts rc 0 11 / 1 / 0; optdecline rc 0 3 / 1 / 0. Pins unchanged.
- scope_check: rc 0, 52 PASS (50 + drills (8)/(8b)).
- start_readers_check.py: rc 0 (three facts); RED on the R-1 revert plant S3967 (above).
- valgrind `--leak-check=full --errors-for-leak-kinds=definite,indirect --error-exitcode=9`: product_check
  optdecline (k = 20, k = 26, the priming row) rc 0, 0 errors, 0 definitely / 0 indirectly lost; scope_check rc 0,
  0 errors, 0 lost (incl. the forked drills). LSan: in the owed `make asan` job (it builds the POISON tree).
- alloc W5 (`build-alloc`, `ALLOC_ARGS=--w5-only`): rc 0, both rows PASS (eol: 7 of 7 with the empty value).
- perf `instructions:u`, `taskset -c 7`, median of 5 interleaved, main 8d5ea09b5 (the review's base build) vs
  this branch: a{1,4200} 1.0081, a{1,4200} --emit-facts 1.0084, ((a|b)*c){20} 1.0004, (((a|b)*c)*d){6} 1.0006,
  (?:(?=a{3}b)|){6}x 1.0006, (?=(?:ab){5})\w+(?<=c{3})d 1.0006, (?<=a{1,8})b{2,40}(?!c{3}) 1.0007 (lookaround rows
  with `--features all`), abc$ --engine=vm --emit-facts 1.0000. Max 0.84%, the review's subject figure: the fixes
  add nothing measurable; within 1%.
- Emit spot vs main (base build): 15 patterns x {default, vm, dfa, utf8} and 14 lookaround patterns x the same
  under `--features all`, each the emitted C (`-o -`) and `--emit-facts`: 232 comparisons, 0 diffs (22 equal base
  refusals). Dumps: only the declared `--list-axes` delta (R-4's run above).
- Every new/moved plant drilled red: S3964, S3965, S3966, S3967, S3968, S3836, S3837 (above).

## STATE AT HANDOFF

STATE: delivered. Last ruling applied: none (the rulings file was empty at every checkpoint).
OWED (queued, the FINAL merged-tree gate on this branch; keys): `u2stackfix-test` (make test via perfrun),
`u2stackfix-mech` (mech over S71 S3797 S3798 S3834-S3968 present on the branch, plus S646, 75 rows),
`u2stackfix-sweep` (full emit sweep vs main incl. facts and dumps, the `--list-axes` delta declared through R-4's
form), `u2stackfix-asan` (make asan, the POISON arena included). Their logs are under
worktrees/.boxqueue (done/ or failed/) by job name; the verdicts are the manager's to read.
