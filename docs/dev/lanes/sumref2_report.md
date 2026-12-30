# sumref2 — two drifting summaries refreshed (sonnet)

Checked against main 76e9441b4. Premise test: `summary_lint.py --drift` listed exactly the two summaries.

## Changed
- checkers_lookaround.md: added that step T1 of the moving groups (the [CHECKERS] U5 tag edges plus an analysis,
  tag_design.md §7) landed dark, with marks in the finish walk only; and that U6 must also cover groups inside a
  lookahead that overlap or sit on one branch only (plan [CHECKERS], 2026-12-29 line).
- pred_mapping.md: "the start and stop at a label do not (tag edges)" now says the marks built so far (T1, dark,
  D247) are only in the finish walk, not the search or a product (tag_design.md §10); "needs tag edges" is now
  "needs tag edges in the product". T1 made the bare wording misleading.
- To stay under the 4 KB cap: cut the merge sha of the flip, the census figures (pointer to span_row.md kept), r232's
  corpus and mover counts, a repeated "off", and reworded a few sentences with the same claim.

## Checked
- [CHECKERS]: moved by "U7a to U7e landed" (already said) and the U6 line (added).
- tuning.md §2.32 row 2: only the attempt-scan exclusion was reworded (now §2.64¶2); the admitted-body statement holds.
- [CLASS-RUN-SKIP]: only a D231 ref was added; "(E) is its first consumer" holds.
- [LOOK-LOCATE]: PAIR landed, SPAN next; the summary only points at search_kit.md, which holds.
- D208: addenda 8 to 11 are new (measure first; build step 4 dark; the backward-search floor; moving groups design);
  the parts pred_mapping rests on ((1), (3), add. 1) are unchanged.
- docs/dev/pred/ has no commit since 19a0b9fa9, so the M-23/24/26 "no reply yet" sentence holds.
- `make -s test-doc-lint` PASS (one pre-existing L7 size WARN on predicates/parked.md).

## STATE AT HANDOFF
- Rulings applied: empty.
- Open, not mine to edit: plan [CHECKERS] `next:` still reads "next U5, tag edges (owner question
  `tag-edges-next`)", though D208 add. 8 to 11 and D247 answered it and T1 is built. Nothing in the tree says
  whether the U5 row of checkers.md is complete (tag_design.md §9 keeps marks outside the state identity).
- OWED: none
