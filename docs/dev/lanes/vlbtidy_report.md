# vlbtidy report

## Summary
Applies review r156's manager rulings F1-F4 after lookbehind stage 2 and graph-form U2b landed (base c221eec49), and files K170 and K171. Code commits 7bd40c42f and the one after it (S413/S3687 figures, K170/K171). No emitted byte is meant to move (no abi bump); the identity sweep is queued, not yet read. `make -j8` and `make strict` are clean in this worktree.
The stop rule did not fire: the premise grep showed `PcrecLookIn.widths` had one writer, `pcrec_look_lower`'s only caller (`mod_lookaround.c`), which passed NULL.

## F1
- `PcrecLookIn` loses `widths` (src/core/internal.h; the struct keeps `nbranch`); the one initializer in `mod_lookaround.c` drops its NULL.
- `look_build_look` (src/parse/ctxnode.c) writes `widths = NULL` explicitly and no longer calls `pcrec_lb_raise(cx, pcrec_look_reach_chars(cx, a))`: that raise read a pending table, so it always raised 0. I dropped it rather than keeping it as a loud check.
- `look_build_ctx` still raises the ctx-node's 1, through `look_reach(r, behind, NULL, nbranch)`.
- Comments restated: internal.h `PcrecLookIn`, ctxnode.c `look_reach`, `pcrec_look_reach_chars`, `look_build_ctx`, `look_build_look` headers, mod_lookaround.c's two port comments (the "settled" paragraph and the "U1 THE LOWERING ROW" paragraph), src/parse/NOTES.md's lookbehind-max line. That is the 5 named by r156 plus the port's second paragraph.
- S413's main-era shape is gone as an equivalent mutant (S413 now plants the walk, see F3).
- Gate: emit_sweep identity vs c221eec49, 0 movers expected: QUEUED, see Gates.

## F2
- docs/design/graph_form.md §2.1: the `lookaround` row's reach cell and the "two timings" bullet no longer name `la_lb_raise`/`pcrec_lookaround_fix_widths`. The bullet is restated from the merged code: the lowering row raises only width-independent reach (`ctx-node`'s 1); every lookbehind A_LOOK is pending at lowering; `lj_walk` is the one writer, at parse (outermost close, call-free and reference-free body) or after the call graph (`pcrec_lookaround_judge_pending`).
- The `product` premise is replaced: its action is not a raiser. It builds a pending A_LOOK, so the walk raises through its row's column and that column must evaluate from the settled table. The old premise (a product action raising `cwmax`) is dropped with the reason (it would read a NULL table).
- The U1 re-anchor line (S413, S3687) names the new plants.
- docs/design/vlookbehind.md:1542 names the walk, not `la_lb_raise`. The other `la_lb_raise`/`fix_widths` mentions in vlookbehind.md (lines 398-399, 2145, 2177, 3188, 3749-3754, 3862, 3924) are stage-plan history for rows that moved; I left them and say so here. Likewise docs/design/graph_form_arch.md (S36 row, C-68, line 426) is the pre-merge architecture note and was not edited.

## F3
- S413 now plants `if (j->tab) pcrec_lb_raise(...)  /* SABOTAGE S413: the parse-time raise skipped */`, the parse-time mirror of S3687's `if (!j->tab)`. Header: the stale `pcrec_laport_group` site name replaced with `lj_walk`'s JF_LOOK arm.
- Measured with tools/review/plant.sh then tests/utfcheck/run_utfcheck.sh on the planted compiler, 2026-12-03:
  - S413: 3 pass, 934 fail; none of the failures is S3687's witness `(?<=x(?&n))b(?<n>ab)` (0 matches).
  - S3687: 3 pass, 73 fail; every failure is on that witness (`rx_VALID_LB is 0, libpcre2 10.46's MAXLOOKBEHIND is 3`; the only other line is the summary).
- Both rows' SAB_DOC_FIGURE carry these figures; the matrix figure for S413 stays marked owed. The mech job over both is queued.

## F4
Header note only, no new sabotage id (S3811-S3814 unused): S1985, S1986, S1987 say the deferred timing has no witness in lookbehind_variable_witness.rxt. S1985's note records that its plant at the deferred timing is a loud internal error (`[PATFACTS]` mask 0x30 vs 0x38 on `(?<=(a|ab)(b|)(?&e))x(?<e>)`); S1986's records its effective-but-unwitnessed case (`(?<=(?&e)a{1,2})a(?<e>)` on aaa: plant 2 3, clean 1 2). A witness needs rxt cases whose expectations are oracle-verified, so I did not fold it into a tidy lane.

## K170 K171
- K171 (harness arm has no clean-tree baseline): class is a check scored on an absolute count with no measured control; 410 harness rows, 10 expected UNDETECTED; fix shape is the encoding arm's mechanism (clean-tree failing keys) with one shared baseline home.
- K170 (probes against internals do not compile): class is out-of-tree probes linked to internals that no gate builds; 13 of 13 `.c` probes including `core/internal.h` fail to compile today (grep and compile attempt in the entry); fix shape is a "built against REV" marker first, an opt-in compile-only target only for probes a plan row re-runs.
Both entries sit at the top of docs/dev/known_issues.md (newest first). Neither is fixed.

## Gates
Queued as ONE box-queue batch `b202612031403552161411` (owner main, prio 110, tree = this worktree). Not read by this lane.
- `110-main-b202612031403552161411.sweep`: emit_sweep identity vs c221eec49, expect 0 movers (`sweep.movers.tsv` under `/var/tmp/pcrec-pcrec/scratch/vlbtidy/`).
- `111-main-b202612031403552161411.mech`: S413 S3687 S1985 S1986 S1987.
- `112-main-b202612031403552161411.test`: `make test` via perfrun (label vlbtidy-test).
Inline and green: `make -j8`, `make strict`, the pre-commit staged checks (52 passed).

## STATE AT HANDOFF
Rulings file docs/dev/lanes/vlbtidy_rulings.md was empty throughout; last R-n applied: none.
Branch lane/vlbtidy; everything committed.
OWED: none
The queued keys above are read by the manager. If the sweep shows movers, F1 is the first suspect (the only src/ change); stop and report per the brief's stop rule.
