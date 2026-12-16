# tdfau3fix — review r240's fixes to [ENG-TDFA] U3 (the `group_offsets` fact, dark)

## Summary

Lane tdfau3fix (opus), branch lane/tdfau3fix off lane/tdfau3 0895b55ed. Applied every FIX-NOW and DOC item of
review r240's "Manager's rulings" (docs/dev/reviews/2026-12-15-r240-tdfau3.md): F1, F2, F3, F4, F5, F6, F7, F8, F9,
F10/F11 as plan notes, F12's register row. No emitted byte moved: the identity sweep against the lane's parent reads
0 movers on every stream, the facts stream included. Build go: "fixcap3: go" (Frank, 2026-12-12). No abi bump.

What changed, in one line each:
- src/facts/groups.c: `go_visit` takes every descent decision from `pcrec_live_arm` (one switch; F4); `go_cat`'s
  element arrays come from the compile's arena, no allocator call per spine (F6).
- src/facts/facts.h: the reason-order comment states the RULED order and why (F1); `LIVE_CAPTURE`'s source names
  `pcrec_group_offsets_live` (F9 RULINGS-5).
- tests/codegen/group_offsets_check.py + run_facts_checks.sh: pinned manifest counts (`--expect`, literals in the
  runner) and a reason-coverage line off facts.h's `PF_GO_REASON_ROWS` (F5); REFUSED rows held to rc 1 and a message
  prefix, the named count held to len(NAMED) + len(REFUSED) (F9 CHECKS-4); two order hand rows (F1); a hand row's
  refusal prints the compile's first stderr line (F9 CHECKS-5).
- Sabotage: new S4552 (row (9)), S4553 (row (10), pruning-walk clause), S4554 (the `pcrec_live_arm` DELIVERS arm,
  r240's V1), S4555 (a deleted manifest row, F5's plant); S4547, S4548, S4550, S4551 re-anchored; S174's suites gain
  `facts` (F9 CHECKS-5). Cloud mech shards reweighed (1728 ids).
- tests/core/alloc_check.c: W6 re-pinned 1160 -> 1136, the comment records every W row BASE -> U3 -> now (F6).
- docs/spec/facts_listing.md §4.1.2¶5b: the per-endpoint `width` gloss, the `\K` sentence, the `kinds` reader, the
  `--no-captures` `dead` (F2).
- docs/design/dfa_engine/fixcap_design.md: section 12, a dated rev 3 addendum (F7, F8), with pointers from STATUS,
  §2.1, §4.5 and §9.
- docs/dev/plan.md [ENG-TDFA]: the R-2 carry text corrected (rows (9)/(10) now exist and assert on routes), F10 and
  F11 as one PLAN line with their triggers. docs/dev/guide/architecture.md: register row 55 (F12).

## Premise test

- `grep -n 'scope_malloc' src/facts/groups.c` at 0895b55ed: 2 hits, lines 294-295, both in `go_cat` (the element
  array and the to-E offsets): as the brief said. (The brief's path `src/core/groups.c` is `src/facts/groups.c`.)
- Identity baseline before any edit: `scripts/emit_sweep.py --ref a244b66ae` (BASE, lane/tdfau3's parent) vs the
  worktree's build at 0895b55ed, log `$PCREC_TMPDIR/scratch/tdfau3fix/sweep0.log`: self-check PASSED; movers 0 and
  asymmetric 0 on c-default, c-vm, emit-ir, composition (489 files, 40 producing), dumps, emit-ir-auto x4, stderr;
  the facts stream 7,436 movers, each the added `group_offsets` row (r240's coordinator figure exactly). Population:
  argv 8,088, composition artifacts 94.

## Fix by finding

- F1 (reason order): the code's order kept and ruled; facts.h's `PF_GO_REASON_ROWS` comment now says so and why (a
  lookaround body's boundaries are never fixed, so 2.1's order could never list `lookaround`); hand rows
  `(?=(a|bc))x` and `(?=(a)|b)x`, each `g1=tracked(lookaround)` (measured; the runner's floor 21 -> 23); the design
  addendum §12 item 4 states the order and the outer-construct rule.
- F2 (spec): §4.1.2¶5b's four sentences: `width` is per endpoint (`x*(a)` `g1=E-1..E-0`, `(a)y*` `g1=S+0..S+1`);
  `start-reset` answers only where no earlier row does (`a\K(?:(b)){0}c` `g1=dead`, `(a)|b\K`
  `tracked(unset-path)`); the `kinds` row's `live_capture` bit is the fact's one reader besides the listing; under
  `--no-captures` every group is `dead`. Every example measured with this tree's `build/pcrec`.
- F3 (rows (9), (10), DELIVERS arm): S4552 = row (9), the delivered row never answers; S4553 = row (10)'s second
  clause, D collected outside the pruning walk (`if (live)` dropped); S4554 = the `pcrec_live_arm` DELIVERS arm
  answers NONE (r240's V1). Each caught by [facts-groups] (c)'s routes. Row (10)'s first clause (`deliver_from`
  keying) moves no route and waits for U4's composition listing: plan text and design §12 item 5 say so. The plan's
  R-2 carry line no longer says the rows exist when they did not.
- F4 (one switch): `go_visit` switches on `pcrec_live_arm(a)` only: NONE stops (after `go_note`, a leaf's
  pattern-level reasons), DELIVERS stops (after `go_deliver` where live), GROUP records and goes to `a->l`, PRUNE
  sets `live = false` and goes to `a->l`, BODY goes to `a->l`, SPINE visits the elements. The kind is read only in
  `go_body` (offset/path arithmetic of LOOK and REP) and in the spine arm (CAT offsets vs ALT path). The header and
  the function comment state it; atomic.c's "One function, never a copy" is now true of the descent. STOP RULE not
  triggered: identity 0 movers (below), [facts-groups] green.
- F5 (independent count source): `GO_EXPECT="census=820,gate=43,unread=13,selftest=19,witness=8"` in
  run_facts_checks.sh, passed as `--expect`; every arm's count must equal its literal. Reason coverage: each name of
  facts.h's `PF_GO_REASON_ROWS` has >= 1 witness row, minus NO_PRODUCER {`repeated`, `read:delivered`}, each with its
  why; a NO_PRODUCER name that gains a witness or leaves facts.h fails. Deleted-row plant S4555 (the start-reset
  witness row turned into a comment): DETECTED ("witness 7 rows, pinned 8" and "reason start-reset has no witness
  row"). Same result by hand on a scratch root before the row existed.
- F6 (allocator traffic): `go_cat`'s two arrays are `pcrec_arena_alloc(&cx->arena, ...)` (L3: an outer level;
  retention <= 16 bytes per AST node per derivation, stated in the comment). Every W row re-read: next section.
- F7 + F8 (design addendum): fixcap_design.md §12: R-1 (lever row to U4), R-2 (composition listing to U4, a NEW
  surface that re-sizes U4), the vacuous regen_pins premise, the reason order, the sabotage rows as landed, the F4
  claim, and U3's one-time numbers with their commands: WHY movers 914 = 105 (a) + 26 (b) + 783 unchanged
  (re-measured at this tip: identical to lane tdfau3's), and the ASSERTED floor re-measured at this tree: 446 rows,
  std1 236 compile / 210 refuse, `--features all` 443 / 3: 236 holds. Both commands in §12 were run from the text
  as committed (extracted from the file) and print those numbers.
- F9: RULINGS-5 (facts.h source name), CHECKS-5 (S174 `facts` suite; (b)'s stderr), CHECKS-4 (i)(ii) (REFUSED rc +
  message prefix; named count). CHECKS-4 (iii) NOTED as ruled.
- F10, F11: one PLAN line on [ENG-TDFA] with both triggers and fix shapes; `make -s test-plan-lint` green.
- F12: architecture.md register row 55, one per-group E1 record, trigger [GROUP-DEMAND]'s build, WHERE verified by
  grep (`pcrec_bref_mark` src/opt/atomic.c, `br_strip_caps` src/parse/mod_backrefs.c, `Ctx.grouptab`).

## Alloc rows before and after

`make test-alloc` (each side its own injected library, same injector header). BASE = a244b66ae (r240's coordinator
log, `scratch/crit-tdfau3/alloc_logs/base.log`); U3 = lane/tdfau3 0895b55ed (`scratch/tdfau3/alloc.log`); NOW =
this lane (`scratch/tdfau3fix/alloc.log`, then `alloc2.log` after the re-pin).

| row | BASE | U3 as built | NOW | absorbed NOW |
|---|---|---|---|---|
| W1 (DFA) | 2605 | 2623 | 2623 | 0 |
| W2 (VM cursor rung) | 31 | 49 | 49 | 0 |
| W3 (unicode-props/utf8) | 2729 | 4063 | 2748 | 0 |
| W4 (size-term ladder) | 457 | 639 | 583 | 0 |
| W5 (force loop calls) | 411 | 429 | 429 | PASS |
| W6 (compound split) | 1166 / 1100 absorbed | 1260 / 1160 | 1220 / 1136 | 1136 (pin) |
| W7/W3 | (not read) | 529 | 693 | 0 |

W3's +1,334 at U3 is gone (+19 over BASE now). W6: +54 over BASE, 36 absorbed (2 parts x E1+E2 x 9, down from 15)
and 18 diagnosed; the pin 1160 -> 1136 and its comment record all of the above. Sustained 0 on every row.
VERDICT of the re-pinned run (`alloc2.log`): `PASS: alloc_check: 14 witness(es)`, checks failed 0, no make Error line.

## Identity

`scripts/emit_sweep.py --ref 0895b55ed --no-self-check` (the lane's parent) vs this lane's build after the F4/F6
code edit (the later commits touch comments, tests and docs only), log `scratch/tdfau3fix/sweep1.log`,
`emit_sweep: DONE rc=0`: movers 0, asymmetric 0 on c-default (7,418 both-ok), c-vm (7,418), emit-ir (7,442), facts
(7,436: the `group_offsets` row itself unchanged, so the F4 walk lists exactly what the U3 walk listed), emit-ir-auto
x4 (8,088 each), stderr (8,088), composition (489 files, 40 producing), dumps (7). Every changed emitted byte would
have been a STOP: none.

Other quick checks at this tip: `make strict` clean; `bash tests/codegen/run_facts_checks.sh` 21 passed, 0 failed
([facts-groups] manifest: census 820, gate 43 (13 unread), selftest 19, witness 8; named 8; reasons 8, 6 witnessed,
2 no producer; 23 hand rows; 5 routes); `scripts/m6read_check_sab_anchors.py` all anchors resolve (1,724 rows before
the 4 new ones; re-run at the tip: 1,728 rows, 1,808 anchor sites, all resolve); `tests/ci/cloud_population.sh` green after `make cloud-reweight KIND=mech` (1,728 ids
in 90 shards); `check_sab_reach_arms.py --selftest` green; `make -s test-plan-lint` green;
`check_claudemd_size.sh --all` green; `make test-codegen` (log `scratch/tdfau3fix/codegen.log`, under the box lock):
`run_group: 23/23 scripts passed`, no make Error line. All local runs finished before 19:00 (the 20:00 hold untouched).

Local mech (`run_sabotage_matrix.sh`, one row each, log `scratch/tdfau3fix/mech1.log`): S4552 facts 1fail/20pass
DETECTED; S4553 1/20 DETECTED; S4554 1/20 DETECTED; S4555 1/20 DETECTED; S4546 2/19, S4547 2/19, S4548 2/19, S4549
3/18, S4550 2/19, S4551 2/19, all DETECTED. S174 was not run locally (its selector ran no row in my chain); it is in
the cloud mechrows run below.

## Cloud runs

Both dispatched at c4e45cb02 (code and checks final; only this report changes after it), not waited for:
- `scripts/cloudrun --owner main --kind test --ref c4e45cb02... --name tdfau3fix`:
  `cloudrun: DONE rc=0 pushed c4e45cb02 -> cloud/main/test/tdfau3fix owner=main kind=test`.
- `scripts/cloudrun --owner main --kind mechrows --rows S174,S4546,S4547,S4548,S4549,S4550,S4551,S4552,S4553,S4554,S4555 --ref c4e45cb02... --name tdfau3fix`:
  `cloudrun: DONE rc=0 pushed c4e45cb02 -> cloud/main/mechrows/tdfau3fix.rows.S174_S4546_..._S4555 owner=main kind=mechrows`.

Proof, `git ls-remote origin 'refs/heads/cloud/main/*/tdfau3fix*'`:

    c4e45cb02ec9cfeb56f98332105840e9eb327bb0	refs/heads/cloud/main/mechrows/tdfau3fix.rows.S174_S4546_S4547_S4548_S4549_S4550_S4551_S4552_S4553_S4554_S4555
    c4e45cb02ec9cfeb56f98332105840e9eb327bb0	refs/heads/cloud/main/test/tdfau3fix

Verdicts arrive as CLOUD-DONE via queuewatch; they are the manager's to read.

## STATE AT HANDOFF

STATE: delivered. Every r240 FIX-NOW and DOC item applied as ruled; no ruling had to be redesigned; STOP rule not
hit (0 emitted-byte and 0 listing movers vs lane/tdfau3). Rulings file `tdfau3fix_rulings.md` read at every
checkpoint: empty, last ruling applied: none. Sabotage ids used: S4552-S4555 (last used S4555; next free in the
tdfau3 range: S4556).
OWED: none (the two cloud runs above are dispatched; their verdicts are the manager's to read at merge). Not done here, as ruled:
CHECKS-4 (iii) NOTED; F10/F11 are plan notes; row (10)'s `deliver_from` clause and the composition listing are
U4's; U4's re-sizing and r240's guide lessons are the manager's.
