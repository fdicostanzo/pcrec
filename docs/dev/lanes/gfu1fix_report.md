# Lane gfu1fix: review r143's fix-ups to [GRAPH-FORM] U1

Branch `lane/gfu1fix` from `lane/gfu1` tip `4d5f7e45a`; base of U1 `139ec8a97`. Review:
`docs/dev/reviews/2026-12-02-r143-gfu1.md` (Manager rulings). Tier opus.

## STATE AT HANDOFF

STATE: delivered. Code tip `3dfe531ad` (`8b5da50f4` plus S3684's plant text; the sweeps ran on `8b5da50f4`, the mech
rows and make test on the trees named below; later commits are this report only).
Rulings file `docs/dev/lanes/gfu1fix_rulings.md`: empty at every read (launch, before the gates, before this
report): no R-n applied beyond r143's Manager rulings. U1's promise holds: no emitted, stamp or diagnostic byte moved
(GATES).
OWED: none (the cloud runs in CLOUD RUNS report their verdicts to the manager as CLOUD-DONE).

For the manager at landing (F12, not edited here): architecture.md register row 19's status cell should read:

> done for the three named sites (`pflw_walk`, `st_why_walk`, `pf_admit_walk`) and walks `engine_answer_rows[]` and
> `pcrec_look_rows[]` (lane gfu1, [GRAPH-FORM] U1); remaining hand first-match walkers, each a ride-along on its
> file's next edit (findings.c first): findings.c's walker (the macro's shape verbatim, testing its last row),
> emit_dfa.c `pcrec_revend_form` and `dfa_select`, emit_iter.c `iter_retry_rows`, compile.c `fit_walk`, entries.c's
> walker, and req.c's `RB_ROW_SCAN` (a second first-row macro differing in fallback policy: the general form is one
> walker parameterised by fallback policy, LAST-ROW-UNTESTED or NONE). Unlocks register row 46.

The `PCREC_FIRST_ROW` comment no longer calls itself "THE ONE FIRST-ROW WALKER" (it names the remaining walkers as
row 19's ride-alongs).

Not applied, by ruling: F13 (optional, not in the FIX-NOW list), F15 (NOTED; the "since [GRAPH-FORM] U1" phrasings
in comments this lane touched were rewritten as invariants), F16/F17 (PLAN), F18 (its two answer-moving points went
with F3's strip; the rest is PLAN: `look_reach`'s `!behind` and ONE arms and `pcrec_bot_node`'s island caller still
have no row). D67 addendum for "the stamp is name and offset only for A_LOOK" (F6): the manager's call; not written.

## FINDINGS APPLIED

- F1 + F2 (accessor; loud at the first reader): `pcrec_look_row_of(cx, a)` (src/parse/ctxnode.c, declared in
  internal.h) is the ONE read of the node's row; it fails with "internal error: a lookaround's lowering row was read
  from a node that has none" on a NULL row or a non-A_LOOK. Every reader goes through it: the reach column
  (`pcrec_look_reach_chars(cx, a)`, now taking the Ctx), the engine verdict's `ear_row`, nfa.c's `nfa_look`. G2's
  grep `git grep -nE 'u\.look\.row\b' -- src` lists ctxnode.c only (the accessor and the two row actions that write
  it). The first reader in pass order is the `lookaround` row action's own reach raise, so a skipped writer fails
  there (S3686, re-described). nfa.c's two dead internal errors are gone. Design note on pointer-vs-index added to
  graph_form.md §1.2 ("As built").
- F4 (VM_ONLY a real single source): `engine_answer_rows[]`' `stamp` row is now `ear_stamp`, which refuses an A_LOOK
  ("internal error: a lookaround reached the engine verdict's stamp row"), so deleting `look-row` is loud. Deletion
  plant S3718 (new).
- F5: kindrow.def's A_LOOK ERASE cell restored to `NFA_ERASED_LOOK`, commented "no reader asks it for A_LOOK; kept
  as the SOUND default". S1638's anchor returns to its base text.
- F6: `forces_registry` (where `why_of_node` was folded back) fails loudly on a DFA-excluding node with no stamp
  ("internal error: a DFA-excluding node carries no registry stamp to name it"); the comments now say the stamp is
  name and offset only for an A_LOOK: internal.h's `Ast.reg` block, `pcrec_ast_engines`' comment,
  src/parse/NOTES.md's stamp line. New row S3719 anchors the A_LOOK stamp call (none did).
- F7: S3683 re-described: the shared macro plant makes `engine_answer_rows[]` (walked per node) send every node to
  `look-row`, whose accessor refuses a non-lookaround, so every compile is a named internal error (was a SIGSEGV).
  A per-table plant would need a per-site walker, which is what the one walker removed.
- F8: S342 re-planted in the unsound class: the denied `ctx-node` row ADMITS every lookaround with an erased
  (any-byte) context set; header, DESC re-written. Its DOC_FIGURE (`(?<=a|b)x` on "cx" matches) holds again.
- F9: S1640 RETIRED (file deleted; the reason is in S746's header): nothing reads the kind row's cell for A_LOOK, and
  its re-aim planted S746's mutation a second time. S746's stale "6 of 53" figure is annotated with r143's by-hand
  figure (1 pattern, 4 cells) and its anchor history.
- F10: S126 (line 1 now names the mask column; the `(?=a)b` witness dropped from DOC_FIGURE, its header's stale
  parts named, the per-spelling plant pointed at S3689); S3685 (DESC/header: refuses through a downstream internal
  error, not "compiles"); `pcrec_bot_node`'s comment (two callers: `pcrec_nfa_has_bot` and `start_anchor_visit`;
  no `attempt-look` client).
- F11: moot after F3 (the table is two rows again, so tuning.md §2.32¶1's "a first-match table of two rows" is
  true; `--list-axes` unchanged byte for byte, axes_dump.c is back at its base text).
- F12: see STATE AT HANDOFF (row 19's text for the manager) and the macro comment.
- F14: select_engine.c's COMBINING RULE comment says what `forces_registry` does (the earliest excluding node's
  mask, which is the AND because every excluding mask is ENGM_VM today).

## STRIPPED AND WHERE IT GOES

Per r143 F3 (STRIP) and graph_form.md's units table:

| removed from U1 | where it was | re-added by |
|---|---|---|
| `analyses[]`' `attempt-look` row: `forces_attempt_look`, `attempt_look_walk`, `AttemptLookFacts` | select_engine.c | U2 (units table U2 row, "§3.10 ... `analyses[]`'s `attempt-look` row [r133 SEEDS-3]"), with a failable plant there |
| `carries_checker_row` and `earliest_dfa_excluding`'s `checker` parameter (the ONE WHY walk's checker term) | select_engine.c | U2, with the `attempt-look` row |
| `why_of_node` as a separate function (folded back into `forces_registry`) | select_engine.c | U2, if `attempt-look` needs the shared WHY text |
| the `product` row (`LOOK_DFA_CHECKER`, `LOOK_REACH_CWMAX`, its raise through `pcrec_lb_raise`) | ctxnode.c, internal.h | U2 (present behind its test-only lever), U3 (default admission) |
| the `end-mark` row (`LOOK_DFA_ENDMARK`, `LOOK_VM_ENDMARK`, `LOOK_REACH_NONE`) | ctxnode.c, internal.h | U4 |
| `look_row_admits`' `!r->applies` exit (rows nothing admits) | ctxnode.c | not needed: a row lands with its test |
| axes_dump.c's skip-and-renumber of rows nothing admits | src/dump/axes_dump.c | U2 (its declared `--list-axes` delta adds the `product` row) |
| nfa.c's "DFA host is a checker" internal error | nfa.c | U2 (the PRODUCT branch of `pcrec_look_erased(row, lower)`); `pcrec_look_erased` is now an exhaustive switch over the DFA-host column with no `default:`, so U2's checker host is a -Wswitch decision |
| `look_reach`'s `body` parameter (only `cwmax` read it) | ctxnode.c | U2, with `LOOK_REACH_CWMAX` |

Kept: the record (`row` on A_LOOK, the action record, the evidence struct, `PcrecLookIn`, the per-host columns for
today's two rows, the mask and CHARACTERS reach columns), `engine_answer_rows[]` (`splice`, `look-row`, `stamp`),
`PCREC_FIRST_ROW` and its three walkers, `pcrec_bot_node` (two existing callers), the 18-row registry tie.

## GATES

All box-queue jobs, owner gfu1fix; logs under `worktrees/.boxqueue/done/`.

| gate | job / command | result |
|---|---|---|
| emit sweep, default | `200-gfu1fix-b202612020155143871950.sweep1`: `emit_sweep.py --ref 139ec8a97 --patterns-file` (corpus + 56 witness lines: gfu1's 43 + r143's) on `8b5da50f4` | GREEN: argv 7,655 both_ok, **0 movers**, 0 asymmetric on every stream; composition 468 files (38 producing, 88 artifacts) 0 movers; dumps 7/7 identical; `emit_sweep: DONE rc=0` (152 s) |
| emit sweep, `--no-captures` | `201-...sweep2`: same, `--extra=--no-captures --streams c-default,c-vm,emit-ir,dumps,facts,emit-ir-auto,stderr` (no composition stream: its DELIVER witness is known-broken under `--no-captures`) | GREEN: 7,655 both_ok, **0 movers** on every stream; `emit_sweep: DONE rc=0` (165 s) |
| make strict | by hand on `46c216913` (code unchanged since but for comments and one plant text) | clean (`strict: whole tree compiles clean with -Werror -Wshadow`) |
| anchors | `python3 -I scripts/m6read_check_sab_anchors.py` | 1,449 sabotages, 1,511 anchor sites, all anchors resolve; 81 runner plants apply |
| REACH | `REACH_ONLY=1` over the 14 rows | 12 reached, 2 no-probe (S126, S3689, as declared) |
| mech | `202-...mech` (13 rows) + `200-gfu1fix-b202612020328123035644.mech` (S3684 re-run) | all 14 **DETECTED**: S3683 (prefilter), S3684 (startset/codegen/recdiff), S3685 (reject 2 fail), S3686 (corpus 39 fail), S3687 (utfcheck 73), S3688 (corpus 2,175 + lookaround 9), S3689 (registry 4 + compliance), S3718 (corpus 39), S3719 (corpus 39), S342 (ctxnode), S126, S413 (utfcheck 934), S746, S1638 |
| make test | `201-gfu1fix-b202612020328123035644.test`, `scripts/perfrun` on `3dfe531ad` | GREEN: 0 `*** [test-` lines, `perfrun: DONE rc=0 wall 2685s ... section-errors=0 class=green contaminated=no` |

The first mech job was RED for one row: S3684 BUILD-FAILED. Its plant swapped the `splice` row's answer for
`pcrec_ast_engines`, whose type no longer fits once the mask column takes the Ctx (my re-anchor miss, not a
detection miss). Re-aimed onto `ear_stamp` (the stamp's answer, the same mutation) and re-run: DETECTED. The first
make test job was CANCELLED behind that red (never ran), and was re-run green above.

New plants checked in the failing direction by these runs: S3718 (deleting `look-row`: before r143, 0 of 14
compares differed, coordinator plant V1; now every A_LOOK refuses) and S3719 (unstamped A_LOOK: a named refusal, no
NULL read).

## CLOUD RUNS

- First dispatch, on `e2c192036`, owner gfu1fix: kinds `test`, `mech`, `axes`, branches
  `cloud/gfu1fix/{test,mech,axes}/gfu1fix-final`. The test and axes runs stand. The mech run is superseded, because
  that commit's `tests/ci/cloud_mech_shards.tsv` lacked S3683-S3689 and S3718/S3719 and still listed the retired S1640.
- The mech shard table was regenerated (`make cloud-reweight KIND=mech`, from the committed `measured_mech.tsv`):
  `cloud_mech_check.sh` PASS, 90 shards holding the 1,449 sabotage ids exactly once. `make cloud-check`: 16 passed and
  1 failed. The failure is kind axes' population check: DROPPED plan jobs and passes for the memfn `span-vector` kit row.
  It is not this lane's: `cloud_axes_shards.tsv` is byte-identical to U1's base `139ec8a97` (neither U1 nor this
  fix-up touches it). The already-dispatched axes run may read that.
- Mech re-dispatched on the commit carrying this text, owner main, name `gfu1fix-mech`, branch
  `cloud/main/mech/gfu1fix-mech`. Proof is `git ls-remote origin` in the hand-back message. Verdict as CLOUD-DONE via
  queuewatch.
