# checkersname: rename [GRAPH-FORM] to [CHECKERS] (2026-12-03, sonnet)

## Summary
Owner ruling 2026-12-03 ("checkers-tag: That's fine"): the work is named by its mechanism, checkers. Tag, doc paths and live prose renamed; comments, docs and sabotage headers only, no code behaviour. `git grep -n -iE 'graph.form|GRAPH-FORM'`: 1205 lines before (premise >= 150 holds), 943 after. The 943 are all in the LEAVE-ALONE trees (reviews, history, lanes, pred, predicates, journal, plan_completed) plus the 42 kept lines listed under "Left alone". Local gates: `make -j8` rc 0, `make strict` rc 0, test-plan-lint, test-doc-lint, check_claudemd_size --all green.

## Renamed
- `git mv`: docs/design/graph_form.md -> checkers.md, graph_form_arch.md -> checkers_arch.md, graph_form_model/ -> checkers_model/ (all file names inside kept, e.g. gfmodel.py). No script reads these paths by name beyond the cites sed-fixed, so no model was re-run (none needed).
- `[GRAPH-FORM]` -> `[CHECKERS]` and the three doc paths in 91 live files: plan.md, docs/design/*, plan_row_bodies (path cites only), architecture.md register rows, known_issues.md, CLAUDE.md/NOTES.md files, the architect skill, src/ comments (internal.h, dfa.c, dfamemo.c, nfa.c, compile.c, kset.c, limits.c, minimize.c, select_engine.c, lmwalk.c, parse/*), tests/ scripts and 49 sabotage rows' header/SAB_DOC_FIGURE/SAB_DESC text.
- Prose: plan.md row text, checkers.md and checkers_arch.md titles, min_fast.md ("checkers U5", "the checker mechanism's equivalence tool").

## Left alone
- Per brief: docs/dev/reviews/**, dev_journal.md, lanes/**, history/**, plan_completed.md, decisions.md (its D164 add. 6 and D193 add. 6 text still name docs/design/graph_form_arch.md and "graph form": dangling path in a record).
- predicate session's trees (hits for the manager to relay; they cite the OLD paths docs/design/graph_form*.md and the old tag): docs/dev/pred/ (CLAUDE.md 2, building_blocks.md 5, from_main.md 2, graph_form_findings.md 17, journal.md 19, literature.md 26, to_main.md 30), docs/design/predicates/ (core.md 2, core_details.md 4).
- plan_row_bodies/COND-FAMILY.md prose ("graph form" in owner's verbatim words and entry titles, kept as record; only the one path cite changed).
- Kept on purpose: `docs/dev/pred/graph_form_findings.md` and review-dir path cites (files not renamed); `graph_form_rev3.md` in checkers_model/predmodel.py (a saved historical copy's name); a grep literal "graph form" in checkers_arch.md line 12; false hits "paragraph form"/"trigraph-forming".
- **EMITTED-TEXT HIT (STOP RULE), NOT renamed:** src/ir/nfa.c:1255 is a diagnostic string, `pcrec_ctx_fail(... "internal error: a lowering record with end-mark tails and look = PRODUCT (graph_form.md §3.1)")`, an unreachable internal-error message. Left as is; its cite now points at a renamed file. Manager decides: rename it (no test quotes it) or accept. src/core/internal.h:2676 is a comment and was renamed.

## Anchors
`python3 -I scripts/m6read_check_sab_anchors.py` before and after: rc 0, "all anchors resolve", 1521 sabotages / 1590 anchor sites. No SAB_BEFORE/SAB_AFTER was edited (none quoted a renamed text); the 49 rows touched changed header comments, SAB_DOC_FIGURE or SAB_DESC only: S126 S189 S342 S3683-S3689 S3718 S3719 S3728 S3781-S3802 S3815-S3822 S3825-S3827 S413 S746 S889.

## Gates
Local: make -j8, make strict, make -s test-plan-lint, make -s test-doc-lint, check_claudemd_size --all, anchor checker: all green.
Queued (OWED, lift-gated): see STATE AT HANDOFF.

## STATE AT HANDOFF
Rulings file: none (last R-n: none).
OWED: none
Queued keys (batch b20261203190733560289, lift /home/pcrec/projects/pcrec/worktrees/.mgr/lift-checkersname, prio 130): 130-main-b20261203190733560289.sweep1, 131-...sweep2 (emit identity vs 9cb687abd, 0 movers expected), 132-...mech1 and 133-...mech2 (the 49 edited sabotage rows), 134-...test (make test via perfrun).
