# r133 graphform3 process record
- freeze: subject 87ea6a295 (graph_form.md rev 2), build tree main f6dc74ad4 (src/tests identical); rulings frozen at f6dc74ad4 (decisions.md/plan.md last touched f6dc74ad4).
- setup 12:00-12:10: R/subject copies, rev1->rev2 diff, git-archive export tree/ (graphdesign* lane files, r134 removed), build/pcrec built (-j2, rc 0), boracle built.
- evidence re-run (12:03-12:10): all 5 rev2 pools 0 wrong (631,101), plants 228/28/521 reproduce, unminimized 0, growth identical; byte-identical to committed out/.
- box: emit_sweep (minbuild) held boxlock during setup; model re-run niced.
- 12:04 launched SEEDS (opus) and BOUNDS (opus), unnamed, background; both returned in the launch turn (~12 min each), files complete with CRITIC COMPLETE, lanecheck .done present; final replies undeliverable as expected.
- verify: inline (quote claims + one-call repros), .coord/verify.md; no REFUTED.
- hand-back drift: main f6dc74ad4 -> cceb23004; no change to src/cli/lib/memfn/src/tests, decisions.md, plan.md or the subject. r134 landed (denied, not read).
- per lens: SEEDS 4 findings (2 answer, 1 design, 1 doc) + nit; BOUNDS 11 (2 answer-level reader/site, 5 design/size, 4 doc/standing). No overlap.

## Process observations
- The committed model's driver seeds only the search start; rev 2's PRIME sites (adfa, nedfa) and the projection were unexercised by 631,101 cases. Briefing the critic to check the GENERATOR's reach first was what found SEEDS-1/-2.
- Two critics were enough for a light re-check; neither ran past 13 min.
- Coordinator hook: `cd` in a compound command blocked twice (use subshells); the critics hit none reported.

## Proposed changes
- Skill §4 simulate row (or COMMON template, design mode with a literal model): "list every site where the design ENTERS a machine and every mode the model's case generator drives; one lens drives each site the generator misses (r133: SEEDS-1/-2 sat at adfa/nedfa, which no committed run seeds)."
- Skill §4 complexity row: "a 'binds at' figure is checked against the count the CAP counts (built, per machine, per engine-mode budget), printed by the model, never a minimized count (r133 BOUNDS-1/-2)."

## Framework notes
- Coordinator + 2 critics + inline verify took ~20 min wall from launch to draft; the evidence re-run before briefing (~1 min on 9 processes) gave the critics a trusted baseline and kept them from re-deriving it.
