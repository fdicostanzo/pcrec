# r419: architecture round on "DFA states written as code" (filed 2026-12-29)

**Subject.** docs/design/state_code_arch.md at d2bcf20c0 (lane/statearch), describing T = de9285738. Frozen against main dc07c21d2; `src`, `cli`, `lib`, `memfn`, `tests` are identical at T and there.

**Proposed verdict.** The direction holds: not a VM program, no third architecture, two questions and not one, groups first. The note is NOT ready to be ACCEPTED: 0 blockers, 12 major, 7 minor, 2 nits. All are corrections of the note; none touches code. The largest: its table 1 (unit R2) cannot be asked where the note asks it, and two of its reasons to the owner are wrong while their conclusions stand. One revision by a fresh architect, then a re-check of F1 to F8 by one critic.

## Dispositions (main, 2026-12-29)

Every proposed disposition is ACCEPTED as written; the note goes to a fresh architect (lane statearch2), then one critic re-checks F1 to F8. Beyond the proposals:

- **F6:** the simpler order is ADOPTED: the group step's writer is the one writer; the attempt scan moves to it when [JUMP-TABLE]'s timing lets its form change.
- **F8:** the row is not amended by main alone. "RULED A THIRD ENGINE TYPE" (2026-08-18) is the owner's; only he retires it. The note quotes it beside D185 and his words of 2026-12-29, and the question goes to him with the note.
- **F14:** R1 is withdrawn as a unit; register row 52 gets the group step as a reader.
- **F18, F19:** rows and rulings go in with the revision; nothing in the register changes before the note is ACCEPTED.
- **`two-tables`:** told, not asked. **`ways-back-first`:** asked, once lane tieback has delivered.
- **Lessons:** all three accepted, into the pcrec-architect skill, by lane statearch2.

## Lenses as run

| lens | model | question | raw findings |
|---|---|---|---|
| shape (aggregation, goals, seams, standing questions) | opus | is one writer on records shared with the VM, plus two tables, the right shape? | 10 |
| sites (site map, register) | sonnet | which site is missing, or classed or described wrongly? | 10 |
| units (first units, rulings, evidence, ties) | opus | do R1, R2 and what they lean on hold? | 13 |

Three critics by the launcher's size limit, so lenses were folded. The coordinator verified inline: the quoted code read, the examples run again (commands under "Verification").
Found by more than one lens: F1, F9, F14 and F16.

## Findings

### Major

**F1. Table 1 cannot be asked once an artifact, in selection.** (SHAPE-4, UNITS-1, UNITS-3) CONFIRMED.
- More than one filler: `(?:^|,)(\w*)(;*)$` with `--engine=dfa` has three group steps in one artifact (`rx__f__groups`, `rx__q__groups`, `rx__groups`). In the split the DFA serves the search and the VM the match-here.
- Known too late: `(a+)b(c+)(?=de)` and `\G(a+)b(c+)` pass selection and are refused after the build started. `(a+)b(?!)` has no group step only because the built machine turned out empty (`PF_NEVER_MACHINE`, mark_finish.c:166).
- The split's real decision is compile.c:4460. The note does not name it.
- So the seam's "up: nothing" is false.
- PROPOSED FIX-NOW: key the table by machine that finds a match (whole, part, retry; per entry in the split). For each condition say when it is known. A late "no" is the row's way back, as a column.

**F2. R2 deletes a fact that others read.** (UNITS-2, SHAPE-6) CONFIRMED.
- S11's value says where the groups stand, not who fills them: `(a+)b(c+)` by default is "moving" and filled by the VM.
- `ir_refusals[]` tells "no groups" from "groups that can never be set"; table 1's row "nobody" joins them, so texts would change against R2's own gate.
- The `captures` row of `analyses[]` votes for the VM and S12 undoes the vote; R2 leaves both.
- PROPOSED FIX-NOW: the verdict stays a fact, table 1 reads it, S16 stays on it; say what becomes of the vote.

**F3. Table 1 has no answer "refused".** (SHAPE-5) CONFIRMED. "The VM, otherwise" is wrong with `--engine=dfa`, with `&` and for character-stepped sets. PROPOSED FIX-NOW: a row, or the caller's request as a condition.

**F4. The reason given against "unify it into vm" is wrong; the conclusion stands.** (SHAPE-3) CONFIRMED.
- The note: a VM program "would carry a resume stack and a budget that nothing uses". `(ab)c --engine=vm` is stamped `RX_VM_FRAMELESS 1`; its matcher has no push, no step test, and fails with `return -1`. Only the run-state struct still has the fields.
- What does separate them: every group write saves the old value (`RX_SET` calls `RX_TRAIL`), one cursor, no step by class, no write on a jump.
- Table (b) omits the stay loop, which the VM has too (`VK_SPAN`).
- PROPOSED FIX-NOW: he asked this question himself. Name the frameless program as the nearest unification and say why it is declined.

**F5. The VM's label, jump, branch and `switch` records cannot be shared as they stand.** (SHAPE-2) CONFIRMED.
- They print `<p>_L<n>`, test `scan_position`, allow one `goto` an arm with no default and no write, and go to the VM body's one buffer, whose size is charged to the VM.
- "Shared, not copied" and "not new" describe an aim. The four KINDS are common, the records are not.
- PROPOSED FIX-NOW: target-neutral records (the roadmap's A-REC, X-0) come first; say so in answer 2, (b) and the proposed row.

**F6. "One writer for the group step and the attempt scan: yes, same per-state parts" is too strong.** (SHAPE-1, SHAPE-9) CONFIRMED by reading.
- They share the struct and the step table. What a state says about its end, its entry and its writes is in different fields; mark_regs.c:663-665 empties the other set.
- Byte-identical first means both spellings inside one writer, and almost nothing deleted.
- A simpler shape: the group step's writer is THE writer; the attempt scan moves to it when [JUMP-TABLE]'s timing lets its form change, and its printer goes then.
- PROPOSED FIX-NOW: adopt the simpler order, or argue against it.

**F7. Table 2 decides nothing yet.** (SHAPE-7, UNITS-12) CONFIRMED.
- Its conditions are the names of its two customers. The one such choice made today, the VM's word tree against a chain, is not in it.
- [JUMP-TABLE] asks per STATE, table 2 per machine; a scan edge already mixes the two in one machine.
- "As code" holds two forms with different evidence: an indirect jump a byte (D13 timed it) and a `switch` with loops (jumptab).
- PROPOSED FIX-NOW: a stated value now; the table opens with [JUMP-TABLE]'s first real condition.

**F8. A ruling of the owner that says the opposite is not reported.** (UNITS-4) CONFIRMED. [ENG-DIRECT] in plan.md: "RULED A THIRD ENGINE TYPE (Frank, 2026-08-18 ...)", table-DFA / DIRECT-DFA / VM, with its own engine member and stamp. D185 and his words of 2026-12-29 point the other way, but nothing retires it, and the note says "Crossed: none". PROPOSED FIX-NOW: quote it in the note; the manager amends the row, telling him in one line.

**F9. The jumptab numbers answer another question than table 2 asks.** (UNITS-5) CONFIRMED. "120 of 153, up to 3.9 times, no rule told them apart" is jumps against TODAY'S code. Jumps against the same steps as a table: 114 of 149, and the frozen rule "surprise <= 0.7732" PASSED (jumptab_report.md lines 19 and 31; D13's note). The note tells the reader the reverse. PROPOSED FIX-NOW: give both.

**F10. The add-ons are two questions, not one.** (UNITS-7) CONFIRMED. A bounded scan edge (`[a-z]{3,10};`, stamp `range`) is a run of states that only count; none of them stays (scanedge.c:16-26). Only stay skips, unbounded scan edges and the group step's loops ask "does it stay". PROPOSED FIX-NOW: answer 3 is his first question; split it and the 1,841.

**F11. The character-stepped table walk is missing.** (SITES-1, SITES-6) CONFIRMED. `\bfoo\w+ -e utf8 --ucp` gets `char-step`, two walk loops printed by `emit_island` / `isl_forward` (emit_dfa.c:17147, 17230), not by `emit_scan_loop`. So the table side has a second writer, on the machine [CHAR-DFA] will change. The split's priming walk (`prime_walk_emit`) is a third, small. (The shape lens held "one table writer"; the code says otherwise.) PROPOSED FIX-NOW: site rows and a class.

**F12. S4 and table 2's second row name the wrong thing.** (SITES-2) CONFIRMED. `vm_rev_emit` has one outside caller, `vm_revdet_rep`: the walk back over a repeat whose rounds are found from the right. It is not a lookbehind; that steps with `<p>_back_step`. PROPOSED FIX-NOW.

### Minor

**F13. The switch writer tells the layout "do not copy me".** (SITES-4, lowered from major) `emit_attempt` sets `pl.uncopyable` (emit_dfa.c:18157), read by `part_rows` P2. The appendix files `part_rows` under "no states in them". A second fact written back by an emitter (register row 6c), and one that any writer with an address table must state. PROPOSED FIX-NOW.

**F14. R1 has no event and an incomplete list.** (UNITS-8, UNITS-10, SITES-7, SITES-8) It is register row 52, whose trigger has not come. Four spellings in scanedge.c, one of which (:613) asks "back to the head"; `one_way` (emit_finish.c:335) is missed; row 52's other readers are not disposed; size M there, S here. PROPOSED FIX-NOW: leave it in the register with the group step added as a reader.

**F15. Readers of the filler are missing.** (SITES-5, lowered from major: they read a result) `job->finish` in emit_dfa.c, emit_comb.c and compile.c, `pcrec_fit_split` in emit_vm.c, emit_dfa.c and compile.c. "0 hand tests after" is not what R2 gives. PROPOSED FIX-NOW: one site row; restate the goal.

**F16. "Size: not supported" should read "unsettled".** (UNITS-6, SHAPE-8; lowered from major: D13's note says the same as the note) The correlations are over machines of 2 to 65 states. charspan_report.md, which the note cites, has instruction ratios 0.74 / 0.82 / 0.98 by size. PROPOSED FIX-NOW: cite both with their ranges.

**F17. The "Binds" lists miss the rows that bind.** (UNITS-9) From `scripts/anchor_map.py`: R1 S4610, S5855; R2 S5445, S5918, S5601, S5602, S5605, S5604, S5441, S5932. R2 has a real event, T3's go; write it. PROPOSED FIX-NOW.

**F18. The register rows.** (SITES-9, SITES-10) The first proposed row is the roadmap's A-REC step X-0 under another name; its event "T3's build" adds no writer; it mixes a remodel with a choice change. Row 2 (engine identity) is uncited; A-SKIP and A-DFATOP are named without a disposition. PROPOSED FIX-NOW.

**F19. Rulings around the edge.** (UNITS-11) D13's "revisit when" IS met (caretwhy_report.md; [JUMP-TABLE] is its answer). D212 addendum 1's hold on new optimizations covers the "Unlocks" and is not mentioned. D153 does not say what question 1 cites it for. PROPOSED DOC, same revision.

### Nits

**F20. S9 reads two ways.** (SITES-3, lowered from major: PARTLY) The leap to a possible first byte is a start-table row, as the note says. The entry into a scan edge at the start state is a hand test (`seedhead`, emit_dfa.c:15867). PROPOSED DOC: one more clause.

**F21. Small cells.** (SHAPE-10, UNITS-13) The word tree does push and charge at its ends; states inside a literal run have no label; a part's way back is "then the plain form is asked, and may be refused"; the split's column is a forecast. PROPOSED DOC.

## His questions, after the round

| he asked | the note | after the round |
|---|---|---|
| would scan edges and the add-ons benefit? | share the question, not the writer | right for stay loops; counted runs are a second question (F10) |
| is it a variation of the VM? | no | no, for other reasons (F4) |
| unify, no third architecture | share the VM's records | the right aim; needs neutral records first (F5); until then one writer of states as code (F6); the 2026-08-18 ruling must be retired (F8) |
| one central table or several? | two | two questions, yes; the first is asked a machine and finished after the build (F1), the second is not a table yet (F7) |

Both owner questions of the note have true TODAYs and examples that reproduce. `two-tables` confirms a known rule: tell him, do not ask. `ways-back-first` is a real question.

## Probed and held

- The two printers S1 and S2, the 29 VM kinds with one user, 8 calls of `emit_scan_loop`, 18 `fit_rungs` rows, 6 rows naming the attempt scan, 102 tables, 12 kit sites, the census script's columns.
- "No row anywhere" for jumps or table. `dfa_reprs[]` is the wrong home for "as code".
- R1's true stays can be byte-identical and sit below both callers' layers.
- The ties: phase 3 can take the group step first; the plan itself says it "owes phase 3 its two ways back"; its list of 12 lacks the split and the group step.
- D124, D146, D182, D185, D186, D234, D243, D247 say what the note uses them for.

**Not tested.** No prototype and no byte sweep (`make` was forbidden): "answer-identical" for R1 and R2 is by reading. The split could not be compiled with this binary. Nothing was timed.

## Completeness by id

SHAPE-1 F6, -2 F5, -3 F4, -4 F1, -5 F3, -6 F2, -7 F7, -8 F16, -9 F6, -10 F21. SITES-1 F11, -2 F12, -3 F20, -4 F13, -5 F15, -6 F11, -7 F14, -8 F14, -9 F18, -10 F18. UNITS-1 F1, -2 F2, -3 F1, -4 F8, -5 F9, -6 F16, -7 F10, -8 F14 and F17, -9 F17, -10 F14, -11 F19, -12 F7, -13 F21.

## Verification

Run again with build/pcrec (0.2.0-beta, abi 121, newer than the last source commit): `(ab)c --engine=vm`; `(a+)b(c+)(?=de)`, `\G(a+)b(c+)`, `(a+)b(?!)`, `(?:^|,)(\w*)(;*)$` and `(?:^|,)((a)|ab){0,2047}c$` with `--engine=dfa`; `(a+)b(c+)(?=de)`, `[a-z]{3,10};` and `\d{3}[a-z]*` by default; `\bfoo\w+ -e utf8 --ucp`; the note's two examples. Each gave what the critic reported. Read at T: every file:line above, the callers of `vm_rev_emit` and `emit_island`, the readers of `job->finish` and `pcrec_fit_split`, [ENG-DIRECT]'s row, D13's note, jumptab_report.md, the anchor map's output.

## Lessons for the guide

- A note that proposes one table for tests found at several places states, for each condition, WHEN it is known and for WHICH machine. (F1)
- A measured number is quoted with the arm it was measured against. (F9)
- An older ruling is looked for in the plan rows the note cites as siblings, not only in decisions.md. (F8)

## Re-check of revision 2 (one critic, 5d82df1aa, 2026-12-29)

ACCEPT WITH LISTED TEXT FIXES: 0 blockers, 3 major (N1 to N3), 6 minor (N4 to N9), all text; the shape, unit R and the seams hold. Six writes of who
finishes, no seventh; one filler for each group. F1, F3, F15, F17 partly answered, the rest yes. Main accepts all nine; lane statearch3 makes them, and
the note is then ACCEPTED. The findings: `docs/dev/lanes/statearch3_findings.txt`.
