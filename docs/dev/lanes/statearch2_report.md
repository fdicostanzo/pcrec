# Lane statearch2: the state-code note, revision 2
2026-12-29, opus. T = de928573817dbb2a65f7b1007476bd369ea967c3. Note: `docs/design/state_code_arch.md` (DRAFT; 232 lines, was 249). Evidence: `docs/dev/lanes/statearch_evidence/` (C-13 to C-19 new; census run again, 7,647 patterns). Nothing under `src/` changed, nothing timed.

**The shape for "who fills the groups": not a table.** Who finishes the match and where the groups stand leave one filler. The choice is WHO FINISHES, asked for each entry: six writes in two files today (C-13), one table after, with the way back as a column.

## Each finding

| finding | what changed |
|---|---|
| F1 | Holds. One table for WHO FINISHES, walked for each entry of each compile; what is known in selection and what only later stand in separate columns; a late "no" names its way back. compile.c:4460 is a site, and so is :4648 (a machine that admits no match), which the review did not name |
| F2 | Holds. The verdict stays a fact and its readers stay on it; the captures row's vote and the test that undoes it go |
| F3 | Holds. A row "refused"; the caller's request is a condition |
| F4 | Holds. The VM program that never goes back is named as the nearest unification, and declined for four reasons |
| F5 | Holds. Neutral records (the roadmap's X-0) first; until then a noted deviation |
| F6 | The simpler order: the group step's writer is the one; the attempt scan moves when its form may change |
| F7 | Holds. A stated value, no table until [JUMP-TABLE]'s first condition; machine or state is left to that design |
| F8 | The 2026-08-18 ruling is quoted beside D185 and his words; question `third-engine` |
| F9 | Both numbers, each with its arm |
| F10 | Two questions. Of 1,841 patterns at least 1,129 have a state that stays, 815 a run that counts, 126 both (sum 1,818; in 23 the text shows neither) |
| F11 | Holds, one detail REFUTED: the priming walk is not the split's. `(?<=ab)x\w+` has it by default (C-19). Two site rows |
| F12 | Holds. S4 corrected; S4 is no longer a row of a table |
| F13 | Holds. Site S26; `part_rows` moved in the appendix |
| F14 | R1 withdrawn; row 52 gets the group step's two places as readers |
| F15 | Site S25: 21 reads in 4 files; the goal now counts the places that write the finisher |
| F16 | "Unsettled", both sources with ranges. charspan_report.md labels its ratios "rows/code", but its evidence `pick.txt` prints CODE over rows: the gain of code shrinks with size |
| F17 | Binding rows taken from the anchor map (C-18), 11, plus S5441 and S5932; event T3's go |
| F18 | No second row for X-0; remodel and choice change are separate rows; row 2, A-SKIP, A-DFATOP disposed |
| F19 | D13's "revisit when" is met; D212 addendum 1 holds the unlocks; D153 cited only for R before T3 |
| F20 | S9 has both halves |
| F21 | The cells are corrected; the forecast column is gone |

Also corrected: the group step is in 433 patterns, not 426 (the old count missed the parts of a compound). Skill: the three lessons are in `.claude/skills/pcrec-architect/SKILL.md` at steps 3.2, 4.2 (`CHAIN->TABLE`) and 4.2's numbers rule.

## For the owner

**Would scan edges and the other add-ons benefit?** Not from the new writer: they are loops beside a table, and a machine written as code has its loops already. Three places ask "does the machine stay here on this byte?", and that should become one question. Loops that only count, as in `[a-z]{3,10};`, are a different thing and stay as they are.

**Is it a variation of the VM?** No, though it is closer than we first told you: the VM can already write a program that never goes back. But it saves every old group value, goes one way at each step and cannot write a group on a jump, so the DFA would have to be built inside it.

**Can it be unified, with no third architecture?** Yes: one way of writing DFA states as code, for the groups now and for the `^` search later. It should share labels and jumps with the VM, but those are written for the VM alone today and must first be made neutral, a step already on the stream's plan. Until then a small part is spelled twice.

**One central table or several?** Two questions. "Who finishes the match, the DFA or the VM" is decided in six places today and becomes one table; who fills the groups then follows by itself. "Jumps or a table" is chosen nowhere, and becomes a table when the study of jumps finds a first real rule.

Your decision, **`third-engine`**: on 18 August you ruled that DFAs written as code are "a third engine type", beside the table DFA and the VM. In November you agreed to one stream, and today you said you do not want a third architecture. May the August ruling be retired? Leaning: yes; states as code become a way of writing a DFA, not an engine.

Later, once the ties lane has delivered, **`ways-back-first`**: may "every choice says what happens when it gets too large" be built together with moving groups by default, instead of waiting for the character DFA? Leaning: yes.

## STATE AT HANDOFF
- Rulings applied: empty (the rulings file holds no R-n).
- For main: a critic re-checks F1 to F8; the register rows are proposed in the note, none entered.
- Not tested: the split could not be compiled with this binary, so its rows are by reading; "R moves no byte" is by reading.
- OWED: none
