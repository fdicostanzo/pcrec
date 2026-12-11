# r215 engcomp4 — coordinator process record
- Setup 18:02-18:04. Subject 45613a3fd (rev 3) on lane/engcomp (tip 2caeeecd8 = lane report only). T=537d1af22. main 8811adb41.
- Rulings freeze: decisions.md/plan.md last at 8b4bf4569 (ancestor of 2dee6ea3a which the note read): no drift.
- Tree export reused from crit-engcomp3 (same T), copied (cp -a) into R/tree; anchor map reused (1,787 rows).
- S37 sites present at T (emit_dfa.c:12986, 15662) and main (12808, 15450): not moved in kind.
- Census-first order enforced by files: general_form_only.md (lines 251-329) for step 1; r213 AGG excerpt to open after census.
18:03:26
- 18:04 launched aggregation critic (opus, unnamed, foreground). 18:10:32 file complete, lanecheck .done present; final reply lost (expected).
- Findings: 9 (AGG-1..9). Coordinator verified inline (quotes at T): AGG-1,2,4,5,7,8 HOLD; AGG-3 by reading; AGG-6 (a) HOLDS, (b) PARTLY (S18 row does give a disposition); AGG-9 a proposal.
- Disposition check RULING-1..8, REGISTER-1..7 by coordinator: all real; quotes grepped in frozen decisions.md/plan.md/roadmap.md/checkers.md.
- Draft written ~18:16. No worktree to prune (arch mode).

## Process observations
- File-enforced census order (general_form_only.md first, excerpt flagged "open after census") worked: the critic's census was its own and found 3 TEXT misclasses the appendix and r213 both missed.
- A one-lens round took ~6.5 min critic time; reusing the previous round's T export avoided any build.
- The brief listed RULING-1..7/REGISTER-1..6 (the FIX-NOW set); the note's table also carries RULING-8/REGISTER-7 (DOC); checked too.

## Proposed changes
- Aggregation lens row: "an array of another table's row NAMES/TOKENS (strcmp, by-name gate) is a column home, never TEXT; grep each TEXT item's readers for a gating strcmp/loop" (AGG-4/5/6).
- Arch mode: when a census-first order matters, hand the critic ONLY the general-form section for step 1 (a file), not the whole note minus appendix (the header/by-finding table name the homes).

## Framework notes
- One-lens re-check under a coordinator: the coordinator's own disposition check replaced the ruling/register lenses at near-zero cost because every item was a quote claim; fits any re-check whose remaining items are textual.
