# Review r420: every choice names its way back (docs/design/choice_ways_back.md), design round

Filed 2026-12-29 by main. **RULED: the proposed verdict is accepted, every disposition as proposed.** F1, F3, F7, F10, F12: corrected in a block at the head of the design. F2: a lane builds the test after K278's fix is delivered (it needs that fix to be green). F4 to F6, F8, F9, F11: taken by the design that brings the table back. Critic texts and scripts: docs/dev/reviews/r420_waysback/.

- **Subject:** docs/design/choice_ways_back.md, revision 0, lane/tieback at 7d1e754cb. A build would land on main c1a3982e8 (src/, cli/, lib/ the same bytes as the design's 0810ca3b0).
- **Not reviewed:** the form of unit 0's fix (K278, lane k278).
- **Critics:** three, opus, blinded; the coordinator verified inline (`review/verify.md`).

## Proposed verdict

**Do not build unit 1 now. Build a small comparison test in its place, beside K278's fix, and keep the table for the first build that needs it.** Units 2 and 3 wait, as the design says.

1. **The check at `refuse` would not have caught the old bugs.** It is silent on K177, K179 and both halves of K207. It reports K278 only if nobody had entered the false premise as an excuse, and that premise was written down as a decision on the day the row landed.
2. **A comparison without a table does.** Compile a pattern by default and in three other forms; report where another form fits and the default is refused. On the compilers from the day before each fix it flags K177, K179, K207 (both halves) and K278. A sample of 130 patterns, 641 compiles, finds K278 in 11 cells; with the trial fix, in none. About 60 lines, 10 to 60 seconds of one process.
3. **The design itself found K278 this way.** `ways.py` has no table.
4. **Units 0 and 1 as recommended contradict each other.** With form (b) the check cries on every pattern that form (b) rescues.

What holds: the bug is real; the plan's own form of phase 3 would not have found it; the moving-groups step is no reason to build; `fit_seq_legal[]` stays hand-written; nothing emitted moves. The table's real gain is that the build stops when an option has no answer. That gain comes with the next option, so it belongs in that build.

## Lenses

| lens | question | why | findings |
|---|---|---|---|
| premise (opus) | would unit 1 have caught the four bugs, on the day before? | the launcher's main question | 7 |
| simulate (opus) | built from the text and run: silent where right, loud where wrong? | a table and a check | 7 |
| worth (opus) | does it earn its place now, or does something smaller? With goals, rulings, overlap and the two standing questions | a build proposal | 7 |

Found by two or three lenses independently: F2 (all three), F1, F3, F5, F6, F10 (two each).

## Findings

Severity: no answer or speed finding. Four that decide the build (F1 to F4), five on the table's design (F5 to F9), three on the text (F10 to F12).

| id | finding | from | proposed |
|---|---|---|---|
| **F1** | **Check 2 is silent on K177, K179 and K207, and finds K278 only with hindsight.** K177's cell had no row, and check 2 reads only cells that name one. K179 and seven-deep K207 arrive as "other", where every cell is a `NOT`. For five-deep K207 it names the filter, the wrong part. For K278 the author of the row had written the premise down as a decision (`pfdrop_report.md` 31), so he would have entered it as an excuse. Section 8's "would have found this bug on the day" is not shown. | PREM-1, 2, 5; WORTH-4 | FIX-NOW (text: the claims of the opening, sections 6 and 8) |
| **F2** | **The comparison needs no table and finds all of them, once two gaps are mended.** `ways.py` never uses its list of unroll forms (`UNR`), and drops a pattern whose default is refused with the byte limits raised (`NODEFAULT`): exactly K179 and seven-deep K207. It also has no rule for red: it prints 1,299 cells today. | WORTH-2, 4; PREM-3, 4; SIM-5, 6 | FIX-NOW: unit 1 becomes this test (below) |
| **F3** | **Unit 1 has no go, and the design does not say so.** D234 addendum 3: "Not granted: phases 3, 4 and 6 ... Phase 3 is asked for with that DFA." The plan's ORDER block says the same. The one hole goes with unit 0, without a table. | WORTH-1 | FIX-NOW (text) |
| **F4** | **Under form (b) the check cries on compiles that succeed.** Run: three "way back left" lines for `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}`, then it compiles. The excuse that would silence it is the one section 5 says must not exist. | SIM-3, WORTH-5 | PLAN (the table's design: judge the refusal that ends the compile) |
| F5 | **"At `refuse`" is not one place.** A refusal can also end in the K = 1 probe: a hole of K278's kind was missed there. One step earlier the check cries about the unroll factor on compiles that succeed. | SIM-2 | PLAN |
| F6 | **In a healthy compiler the check looks at almost nothing.** 456 refusals: 12 of 15 things never seen present, since a row that works has removed its part. A wrong "present" or a too wide excuse stays unseen, so the promised floors and sabotages do not work. The reverse question does work: "is the row that fires the cell of a present part?" 1,216 of 1,224 firings confirmed, the other 8 a real mistake of the prototype, at 18 lines. | SIM-1 | PLAN (the reverse question goes into the table's design) |
| F7 | **Unit 1 alone states each condition twice and deletes nothing,** until unit 2, which has no date. The plan's R6: "every phase deletes what it replaces in the same change"; D124: one table for one question. The accepted STATE-CODE note already places "a late no goes to" in the finisher's table, which would hold the DFA engine, the split and the moving-groups step; the design does not mention that note. Lane k278 and that table would both rewrite lines unit 1 restates. | WORTH-3 | FIX-NOW (a paragraph: which table holds which thing); the rest PLAN |
| F8 | **Cells and excuses are not right yet.** Missing excuse: the tables alone are over the limit (false alarm shown). Three things need two rows in one cell. "Would not shrink" is three functions. The filter's cells for product and slots are rows, not `NOT`. The end mark for states is "built only if it fits". The moving-groups line can never fire. | SIM-4, PREM-6 | PLAN; the end-mark cell of section 3 DOC |
| F9 | **A new row or engine without any line in the table is not noticed.** Check 1 looks from the table to the rows only. That is the case goal G2 is about. | WORTH-6 | PLAN (each row of `fit_rungs[]` must be named by a cell) |
| F10 | **Size and time.** The prototype adds 222 lines without a test section, prints and the reverse question included; with the test, 300 or more against 190. The sweep as run takes 30 minutes of one core for one of its two compilers (measured), and the design states no sample. | SIM-7, WORTH-7 | DOC |
| F11 | **Lowered byte limits reach two of the seven kinds** (code, source) and one of eight excuses. Nodes, product, copies and slots need about ten written witnesses. | SIM-5 | PLAN |
| F12 | The false premise stands in a fourth place that acts, `fit_seq_legal[]`. The trial has it; section 4's count does not. | PREM-7 | DOC |

## What to build in place of unit 1 (proposal)

One section in `tests/codegen/run_fallback_table.sh`, which already builds lowered-limit compilers. It is K278's class guard (D203), not a piece of phase 3.

- **Asks:** default against `-fno-prefilter`, `--engine=vm`, `--unroll=1`; the limit 400 bytes above the smallest. A default refused for a limit is asked too.
- **Patterns:** the bugs' own patterns by name, and 130 patterns with a counted repeat, from a fixed list.
- **Red:** any refused default that another form fits. One exception: the smallest form is `--unroll=1` and the run did take `unroll-rescue` (limits.md §8a¶5). Do not write it as "the refusal names the option": that would have hidden K207.
- **Floor:** the number of limits asked (121 in the sample).

**What it leaves open.** It sees the forms and patterns it is given; a cell nobody filled is seen by a run, not by the build. The sample has counted repeats only; with lookarounds it meets the 975 cells that are by design and would need one more exception. 45 patterns of the whole population gave no other hole.

**When the table comes back:** with the first option whose late refusal has another form to go to and no row for it. Today that is the character-stepping DFA, or the finisher's table of STATE-CODE if it is built first. Its design then takes F4 to F9 and F11.

## Standing questions

- **Sibling of a family:** yes. `fit_rungs[]` is keyed by row and this by thing, so one column is not the whole answer, but a field "what this row removes" on its 18 rows would give the grid by derivation.
- **General form and unlock:** each option states, in its own row, where the pattern goes when it fails late. It unlocks an engine that arrives without an edit to the driver. Trigger: as above.

## Probed and held

- The hole is real: refused at 1,275,719 bytes, 55,308 with `-fno-prefilter`.
- The plan's phase 3 would not have found it: both cells were filled, and it has no check at `refuse`.
- Unit 3's witness for "every way of compiling meets this limit" would have caught K179 and seven-deep K207.
- Counts of section 2 (18 rows, 86 limits), the silent "other" of `fit_labels`, and most cells of section 3 that were checked.
- No false alarm at the final `refuse`: 456 refusals, 137 pattern-and-limit pairs where nothing fits.
- D84, D135 and goal G4: no conflict.

## Limits of this round

- The test was run on the old bugs with patterns given by hand. Whether the corpus of those days held such a pattern was not checked, except for K177 (3 cells in a sample of 61).
- The prototype and its form (b) are the critic's; lane k278's may differ. The false alarm follows from offering the row in a further run, however that is written.
- Not probed: a compound's part refused for size; slots and copies refusals.
- The design's sweep was re-run for the lowered byte limits only: the same five groups and counts (24, 47, 240, 13, 975). The run with the small DFA budget was not repeated.

## Freeze

- Main moved during the round to d7c374bdd: the kit's walk macro, D248, guide texts. src/, cli/ and lib/ did not move. D248 retires the "third engine" ruling; its measure is "well organized decision making", and no finding changes.

## Lessons for the guide

- A check that claims to catch old bugs is run on the compilers from the day before each fix, with the table filled as that day's text believed. Three old compilers took minutes and decided this round.
- A check placed where the healthy case has already removed what it looks for proves nothing by its silence. Ask it where the thing is still there.
- Ask first whether the script that found the bug is already the test.
