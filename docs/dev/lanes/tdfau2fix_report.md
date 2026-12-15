# tdfau2fix — review r233's FIX-NOW set on [ENG-TDFA] U2 (one DFA success writer)

Lane tdfau2fix (opus), 2026-12-14. Branch lane/tdfau2fix, cut from lane/tdfau2 83469ce3e. Rulings applied: the r233
"Manager rulings (2026-12-14)" block (docs/dev/reviews/2026-12-14-r233-tdfau2.md). Rulings file tdfau2fix_rulings.md:
empty at every checkpoint.

PREMISE TEST (as briefed): on the branch, src/gen/emit_dfa.c's `pcrec_emit_dfa_success` GUARD_FILL arm was
`emit_group0_lines(c, s, ind);` then `emit_dead_group_fill(cx, c, s, ind);` — the second statement is the fill V1 removes.
After F3 the arm reads `emit_group0(cx, c, s, ind, false);` then the same fill call, and S4538 removes that call.

## Fixes by id

- **F1** (answer, latent): two cells appended to tests/findall/cells.tsv, `(x){0}(?:|a)` over "aa" in byte AND utf8
  (with a comment naming the row). The coordinator's utf8 twin `(*UCP)(x){0}\b(?:|\w+)` could not be used: the
  differential compiles every group on the `vm` arm too, and `--engine=vm` REFUSES a Unicode `\b` (a refusal fails the
  section); a multibyte twin `(x){0}(?:|é)` was tried and is NOT detected by V1 (its retry is not the deciding path), so
  the utf8 cell is the same pattern under the utf8 encoding, which is. Expectations are the driver's live libpcre2 10.46
  global loop (`G`), i.e. oracle-verified per run: group 1 unset (-1,-1) on every match, matching the clean build
  (`ok=9`, PASS on a 5-cell scratch file). New sabotage row **S4538** (tests/mech/sabotages/S4538_retry_writer_fill_omitted.sh):
  V1's text (the GUARD_FILL arm's `emit_dead_group_fill` call removed), suite `findall`, REACH = the default build of the
  witness stamps `RX_ITER_RETRY "retry"` and `rx__retry`'s body holds the fill loop; REACH_POP floors the two cells.
  Default-route reach after the lookaround flip: REAL — on this branch (main's lookaround default included), the
  default compile of `(x){0}(?:|a)` has `RX_DFA_START "pinned"`, `RX_ITER_RETRY "retry"` and the fill loop inside
  `rx__retry`, and the plant's DIFF appears on the `auto` arm (default route), not only `--engine=dfa`.
  The second GUARD_FILL caller (the island retry, emit_dfa.c's second retry writer) shares the arm, so the row binds
  it by construction; no cell reaches it specifically (none of the review's witnesses do either).
- **F2** (doc): the writer comment no longer says "no site can write group 0 without the fill": it says the fill is the
  caller's gate's (SEARCH skips it on the VM prefilter and at NCAPS 1) and that "every site calls this" is an unenforced
  convention whose census gate is planned on U4. PLAN: the census gate on [ENG-TDFA]'s U4 (plan.md, "U4 CARRIES").
- **F3** (byte-identical): one group-0 helper `emit_group0(cx, c, s, ind, one_line)` replaces `emit_group0_lines` AND
  the EACH arm's own printf; both assignment texts are now spelled once. STRUCT-5 folded: `pcrec_emit_dfa_success` reads
  `s->ind` once into `ind` and every helper takes that one indent (`a` local dropped). Identity: 0 movers (Identity).
- **F4**: S510's plant now lands under `guarded` only (a separate `if (guarded)` printf before the loop, anchored on the
  `in` line), so the anchored `_match_caps` delegate (no `subject`) is not planted. Header says why.
- **F5**: S221's SAB_REACH requires `^#define RX_DFA_START "pinned"` AND the search site's one-line spelling
  `if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)search_from;`; the retry writer's unguarded line no longer
  satisfies it (checked: `-fno-start-pinned 'a*'` is "reverse-pass" and has only the retry's line).
- **F7** (doc): PcrecSuccess's `start`/`end` field comment says they are spliced unparenthesised after `(ptrdiff_t)`
  (a single operand, or a sum whose first operand's type makes it ptrdiff_t; parenthesising would move bytes).
- **F8** (doc): the struct comment says `guard` sets both line shape and the fill's own guard, and lists the three legal
  guard x fill combinations (EACH+SEARCH, FILL+SEARCH, BLOCK+ALWAYS). The NULL-`ret` branch and the renames: NOTED, untouched.
- **F9** (doc): S190's header (the emit_search_head "at entry" sentence and the "preceding line" anchor note) rewritten
  for the conditional plant; `dfa_select` -> `DFA_SELECT` walker in src/dump/axes_dump.c, src/core/internal.h and
  docs/spec/registry.md §6¶4; architecture.md row 19 "six machine-form lists" -> five arrays, six walks (`dfa_reprs`
  twice); `emit_dead_group_fill`'s comment names the `cand_finish_of(cx) == CAND_ROUTE_VM` test (not `fit.chosen`) and
  its caller list is the one writer's three shapes; emit_comb.c's two-writer contrast rewritten; emit_dfa.c's
  `dfa_artifact_ncaps` and search-head comments name the one success writer as the fill's writer.
- **F6** (PLAN): register row 19 (architecture.md) carries the fallback-row check with its trigger.
- **F10** (PLAN): [ENG-TDFA]'s U4 carries "the tag-table fill names emit_compound.c's part-group fill" (plan.md).
- Also: **S788 re-anchored** on `emit_group0(cx, c, s, ind, true);` (F3 moved its anchor line); same arm, same plant.

## Identity

`scripts/emit_sweep.py --ref 9f7a82230` (main's merge-base of this branch) `--bin worktrees/tdfau2fix/build/pcrec`
(built from bc8134b68, the only src commit; later commits touch tests/docs only):
- default: self-check passed; every stream movers=0 asymmetric=0 (argv 8,088, composition 488/39, dumps 7);
  `emit_sweep: DONE rc=0` (log $PCREC_TMPDIR/scratch/tdfau2fix/sweep_default.log).
- `--extra=-fcomments`: every stream movers=0 asymmetric=0; DONE rc=0 (sweep_cmts.log).
- `--arms start --no-self-check` (carries `-fcomments` at byte and utf8 among its 46 arms): all 96 arm cells equal on both sides (differ/stamp/refusal a == b in every cell, 6,227 distinct patterns), so 0 movers; the default streams it repeats are also 0 movers. Its `emit_sweep: DONE rc=1` is exactly the FOUR known-stale floor cells, equal on both sides, owned by lane u3floor and not re-pinned here: `-fno-hyb-reseed` c-default byte 357 < 403 and utf8 355 < 420, `--memfn=no-fd-pres-g1` c-default byte 859 < 944 and utf8 762 < 873 (sweep_arms.log; table build-emitsweep/arms.tsv). Gate met.

## Sabotage

- S4538 (new, id from the U2 range S4538-S4545): plant applied to a `git archive` copy of bc8134b68 and built;
  `run_iter_diff.sh` over the new cells: clean build PASS (`ok=9`), planted build **DIFF on 4 cells** (byte and utf8 x
  `auto` and `dfa`, `FAIL= N2 N3 N64 GN`: `_next_n` fresh slots get group 1 unwritten), the `vm` arm OK. DETECTED by the
  new cells. REACH: REACHED (pop 2 of want 2; probe ok).
- S788 re-anchored, S510 (F4), S221 (F5), S190 (comments only) edited; `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh S4538 S221 S510 S788` at e66df3a13: all four REACHED (S221 pop 79 >= 50 with the narrowed probe; log $PCREC_TMPDIR/scratch/tdfau2fix/reach_only.log).
- Canonical matrix verdicts for S4538 and the U2 binding rows: in the cloud (Cloud runs).

## Spec hunks

docs/spec/registry.md §6¶4: `dfa_select`'s lists -> the first-row walker's (`DFA_SELECT`) lists. An internal name only;
no contract change (D80 hunk in the same change as the rename it follows).

## Checks run

- emit_sweep default, `-fcomments`, `--arms start` (Identity).
- `make -s test-plan-lint`: PASS (plan.md lints clean, selftest 45 plants).
- `python3 scripts/m6read_check_sab_anchors.py`: rc 0 (all anchors resolve, runner twins equal).
- `python3 scripts/check_sab_reach_arms.py --selftest` and plain: green. `python3 scripts/check_sab_after_idents.py`: 1,718 rows read, no failure.
- `make cloud-reweight KIND=mech` (shards rewritten, committed); `bash tests/ci/cloud_population.sh`: PASS for mech (90 shards hold the 1,718 ids once), axes, ubsan, asan.
- `run_iter_diff.sh` on the F1 cells, clean and V1-planted (Sabotage).
- `make strict`: clean ("whole tree compiles clean with -Werror -Wshadow").

## Cloud runs

Dispatched from the worktree at this report's commit as my last act (the bench window had ended early, so the runs could have gone local, but the brief named the cloud):
- `scripts/cloudrun --owner tdfau2fix --kind test --name tdfau2fix`: branch `cloud/tdfau2fix/test/tdfau2fix`.
- `scripts/cloudrun --owner tdfau2fix --kind mechrows --rows S4538,S510,S221,S788,S439,S3031,S1135,S1144,S190,S235,S82 --name tdfau2fix`: branch `cloud/tdfau2fix/mechrows/tdfau2fix.rows.S4538_S510_S221_S788_S439_S3031_S1135_S1144_S190_S235_S82`; each row must read DETECTED and REACHED.
The `git ls-remote origin 'refs/heads/cloud/tdfau2fix/*'` lines are in the handback message.

## Owed runs

None on the box queue. The cloud runs above are dispatched as my last act; their verdicts reach the manager as CLOUD-DONE.

## STATE AT HANDOFF

STATE: done (cloud validation owed). Last ruling applied: r233 manager rulings (2026-12-14); tdfau2fix_rulings.md empty
(no R-n). Tip: lane/tdfau2fix (this report's commit).
OWED: none (box queue); the cloud test + mechrows runs are in their own section.
