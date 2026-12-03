# r151 predfold1202h — coordinator process notes
- Freeze: lane/pred-rev28 = 800952eec (fold merge fa8694bf9, cut c66447a16); main ef30dacf0. Record unchanged cut..freeze; folded range = last 6 entries (15309..15373).
- Evidence re-run at freeze in shared clone: predfold1202h_model: 12 checks, 0 failed (identical to committed .out). pred_doc_lint failed 0.
- Branch refs by name: predfold1123_model reads lane/pred-rev28 (historical, not reached by chain); created lane/pred-rev28 at freeze in clone anyway.
- Denied files removed from clone via find -delete on absolute clone paths; main tree verified intact.
- Kit: pcre2h.py reused from the r150 round dir (copied; critics denied the old round dir).
- 20:03 launch 3 critics: ruling (opus), examples (sonnet), genform (sonnet).
- 20:11 all three critics returned in the launch turn (ruling 6.7 min, examples 3.7, genform 5.0), each CRITIC COMPLETE + .done; final replies undeliverable (expected).
- Findings raised: RULING 7, EXAMPLES 3, GENFORM 8 (incl. standing) -> 12 consolidated. Overlaps: 4 two-lens. Verification inline (oracle + quotes): all CONFIRMED hold; one REFUTED held-line in GENFORM (duplicate-name call).
- Draft written; no review worktree built (design mode, docs only), nothing to prune. Clone R/clone stays in scratch.

## Process observations
- Light round, 3 lenses, ~7 min wall for critics; the reclassification census (predicate_rounds.md) found the headline (F1), which the ruling lens's by-tag collision search missed because the shorthand piece is tagged under core/labels/paths, not the folded tags.
- Reusing the r150 kit (pcre2h.py) by copy saved setup; COMMON denied the old round dir.
## Proposed changes
- predicate_rounds.md: EXPANSIONS line (see draft Lessons).
- Ruling lens brief: "for each folded ruling, also grep the record for earlier rulings whose EXAMPLES use the reclassified construct, not only those sharing tags" (F1's partner ruling shorthand-is-callers carries no lib/builtin/pattern tag).
## Framework notes
- Critics returning inside the launch turn made monitoring unnecessary; the pre-created files + .done markers were the only delivery that worked (final replies all lost).
