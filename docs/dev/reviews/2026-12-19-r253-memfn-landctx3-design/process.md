# r253 process notes (coordinator)
- 16:38 freeze: subject 1e27bbf70 (rev 2), reviewed rev 1 b63117048, build tree 6c2473822 (main). origin/main ea27ee01c = +1 dev_journal line (R-57 answered), no code: freeze note.
- rulings at 6c2473822: decisions/plan/requests/responses identical at subject commit (diff empty).
- review worktree built gcc-16 -j4, rc 0, ~2 min. r252 kit reused + repointed; sanity M1 2216 runs 0 diff, nobound faults, R1 2270 runs 0 diff, probe 6/6.
- F1 evidence (landctx3_evidence) re-run: rev1sub plant built from git archive, f1_premise.sh output IDENTICAL to committed .out.
- suite lock taken 16:42 (owner crit-memfn-landctx3-design).
- staffing: 2 opus lenses (pfx = premise+fix-induced; checks) per launcher. No third lens: rev 2's other additions (F11, F13, F17-F19, Q-8..Q-10) are either covered by pfx's "every addition" or are quote/ruling items the coordinator maps inline (F11 kit-manager reading hand mapping).
- 16:44 launch pfx (opus), checks (opus).
- 16:44-16:56 pfx (opus): returned in launch turn, ~12.4 min, 90 tool uses, file complete, lanecheck sealed (pfx.done). Findings 8 (PFX-1..8), 225 compiles of 400.
- 16:44-16:55 checks (opus): returned in launch turn, ~11.4 min, 81 tool uses, file complete, lanecheck sealed (checks.done). Findings 8 (CHECKS-1..8, one SUSPECTED), ~29 compiles of 300.
- Both final replies undeliverable (expected for nested agents); files were the delivery.
- No resend, no nudge, no stall. No blinding leak observed. Overlap: 0 duplicate findings; F5 reached from two sides (PFX-1 decision, CHECKS-3 comparison).
- Verification inline (all CONFIRMED are quote/grep claims): precheck.c:270-274, window.h:489 + includes, precheck.c ids, g2_pres_gen.c:121, d27_frame.c, precheck.c:387, PFX-3 grep counts. No REFUTED. No verifier agent.
- Coordinator status items: F11 (kit-manager reading hand-mapped: agrees), F13, F17, F18 (freeze note: lean's record in denied kit journal), F19 — all FIXED.
- 16:57 freeze re-check: no drift (origin/main +1 journal line ea27ee01c, no code/ruling). Draft written ~17:05.

## Process observations
- The sized two-lens shape worked: ~12 min each, no duplicates, both delivered. The launcher's split (premise/fixind vs checks) kept plants with one lens.
- Leaving the quote/ruling status items to the coordinator (no third lens) cost ~5 inline greps; fine for a sized round where the previous round had a full ruling lens.
- Briefing the pfx lens with "run the reader's WHOLE population" (r252 lesson 1) produced the 93-site population census in one pass.
- First pfx brief draft allowed a critic `make` in scratch; withdrawn before launch in favour of coordinator-built plants (critics never make). Not needed in the end.
## Proposed changes
- SKILL.md §4 fix-induced row, append: "When a revision makes a render READ a recorded decision, list every writer on the same sink in emission order: a reader printed before its producer is a read cycle (r253 PFX-1)."
- SKILL.md §4 check adequacy row, append: "A check whose witness is comment text: check the generator's comment gate (`cmt_open`) first; a closed gate leaves it green on every witness (r253 CHECKS-3)."
- SKILL.md §4 "staffing" note: a SIZED re-check may leave the previous round's quote/ruling status items (FIXED/PARTLY of ruled text) to the coordinator inline, with the greps recorded, when no ruling changed since (r253).
## Framework notes
- A sized re-check (2 lenses, reused kit, re-run evidence) took ~30 min wall from launch message to draft, ~12 min of critic time. The coordinator's inline verification replaced a verifier; it fits when every CONFIRMED claim is a citation.
