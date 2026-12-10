# process.md — round r152 crit-predfold1203 (design, light)
Coordinator: opus. Setup start ~01:40 2026-12-03.
FREEZE: subject lane/pred-rev28 tip 3563fd4db692cccfed7720e278e47a37a5e06606 (git rev-parse, worktrees/pred); last-reviewed base 1c4f3a57d.
Docs commit (git log -1 -- docs/design/predicates) = 3563fd4db. Build tree: n/a (design only; predicate language not built). main HEAD at freeze adec08455; main decisions/plan last commit 1c48a1507.
Record: COND-FAMILY.md at 3563fd4db lines 15478-end: FOUR entries (NGB ruling, NGB discussion, one-label-rule, bare-name-in-hole). Launcher said "last FIVE" -> FREEZE NOTE (count mismatch; scope taken = from NGB to end, which is 4).
Evidence re-run (shared clone R tree at 3563fd4db, before denied files removed): last line "predfold1203_model: 9 checks, 0 failed" (rc=0). Committed .out agrees.
Denied removed from clone via git rm: lane report, pred journal/to_main/wake (deliver, rulings, owner.md absent at freeze).
Coordinator suspicion (blind to critics): core/operators/bindings/label-variables + label-needs-mark: a body with a MARKED symbol `->l` sets `[l = v]`, l a parameter; the lane's reading (2) says "a body's parameter (in scope over the whole body, so a label the body sets of its name is the one-label-rule error)" -> would make the ruled marked-symbol line ("The mark written") a compile error. Check whether any critic reaches it; name grid scope includes symbol/reference parameters as a spelling kind.

## Agents
| agent | model | launch | end | state |
|---|---|---|---|---|
| rul | opus | 01:50 | ~01:54 | file complete, lanecheck .done present; final reply undelivered (expected) |
| grid | opus | 01:50 | ~01:54 | file complete, .done present |
| gen | opus | 01:50 | ~01:56 | file complete, .done present |
No verifier agent: every CONFIRMED item a quote claim or lifted-logic repro; coordinator verified inline (quotes re-grepped in R/subject; grid/spell_probe.py re-run; model l.174/185/340/458/459 read).
Per lens raised/verified: rul 7/7 (1 answer, 1 answer-doc, 1 design, 4 doc); grid 7/7 (1 answer/design, 2 design, 2 evidence, 2 doc); gen 10 (8 findings verified, 2 proposals).
Overlaps: A1 x3 (rul, grid, gen) — the coordinator's pre-launch suspicion; A2 x2 (rul, gen); A4 three angles from two lenses.
Blinding: no leaks noticed; denied files removed from the clone; no critic cited a denied path.
Time to draft: launch 01:50, all files 01:56, draft ~02:05.

## Process observations
- All three critics returned in the launch turn (4-6 min each) with CRITIC COMPLETE; pre-created files + one-question briefs worked again.
- The launcher's "last FIVE" entries was four at the freeze (FREEZE NOTE); a count in a brief should be re-derived, not trusted.
- The answer-level item (A1) was found by every lens because each brief named "a macro's parameter / symbol" in its scope list; the evidence's own sweep encoded the OPPOSITE reading of the documents' reading (2) — a model whose exclusion list contradicts the reading it supports.
- Fold census by record tags missed seven stale sites in untagged pieces (parked, binding-prefix, binding-list, occurrences).

## Proposed changes
- predicate_rounds.md, new line: "DIAGNOSTIC CENSUS: when a fold moves an error's or warning's population, the change-table lens greps the diagnostic's OLD trigger words and prose synonyms over all six files, parked included, not only the record's tags (r152 A2/A3: seven stale untagged sites)."
- predicate_rounds.md, new line: "KIND ROWS: a name-grid brief lists every name kind the documents distinguish (unmarked / symbol / reference parameter, spread, named import, declared before/after, the binding itself) as its own row; and the grid lens diffs the evidence sweep's EXCLUSIONS against the readings it supports (r152 A1: heads_of subtracted every parameter while reading (2) made parameters the error)."

## Framework notes
- Light round (3 opus, ~6 min wall) produced one answer-level and one answer-doc item plus a census; coordinator inline verification sufficed (24 items, quote claims). The pattern scales down well when the evidence re-run and R/subject copy are prepared before briefing (~10 min setup).
