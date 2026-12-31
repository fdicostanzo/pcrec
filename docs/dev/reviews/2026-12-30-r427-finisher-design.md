# r427: the design of one table for who finishes a match (critic round finisher-design)

Date: 2026-12-30. Mode: design. **RULED by main, 2026-12-30** (below).
Subject: `docs/design/dfa_engine/finisher_design.md` at 377bd9afc (branch lane/finisher), unit R of [STATE-CODE].
Build tree: af1d06e55, the tip of lane/capu4d4 and the design's own base. Main at the freeze: 92e71a73f.

## Verdict

**The table is right; the text is not yet enough to build from.** No input was found on which the table gives another answer, message or stamp than today's compiler.
One edit of the text is needed before a build go. No new design is.
Three things in that edit matter most:
- **The promise "a new way to finish is a row" is not yet true** (F1, F2). Two places still ask about one named row, or about the engines, instead of asking the table. Both cost a few lines now.
- **The gate misses two mistakes a builder could make from this text** (F3, F6).
- **One planted-error row stops compiling** with unit C, and the check the design used cannot see that (F4).

## Lenses

| lens | model | question | why |
|---|---|---|---|
| table | opus | where does the table, as written, differ from today? | a table replaces scattered writes; the gate is "nothing moves" |
| nextrow | opus | can the next ways to finish really be added as rows? rulings, goals, siblings | the owner's measure (D248) |
| units | opus | could A, B and C be built from this text alone? readers, planted-error rows, text against trial | a build proposal |
| gate | sonnet | which wrong table would pass the gate? | the evidence is one instrument |

Critics worked on the base tree and on the lane's trial, both built by the coordinator. Every finding that changes the design was run or quoted again by the coordinator (marked V).
Two arms of the design's gate were re-run before the briefing (all streams at default options; `-fprefilter-collapse`): 0 movers, same populations as `runs.txt`.

## Findings

| id | finding | from | proposed |
|---|---|---|---|
| **F1** | **The group step is asked for by the name of one row, so the next row needs a hand edit.** Section 6: the attach "asks 'does `group-step` stand?'". V: T3's row added alone to the trial (search only, moving groups, `strike`): `(a+)b(c+)d` compiles today and then fails with "internal error: group 1 moves and the artifact has no walk to find it". It does not fall back either, because `decline-split` does not take internal errors. With the attach widened by hand it works. Goal G3 ("hand tests to edit for it: 0", S14 included) is false as written. | NEXTROW-1, 6, 8, 10 | **FIX-NOW** (text). A column of the row says how the groups are filled: none, by addition, by the walk. The attach and row 4 read it, for either entry. Not "a DFA stands and groups move", as the critic first proposed: after row 4 a DFA stands over moving groups and no walk may be built |
| **F2** | **The size term still decides by hand whether a split may be dropped.** Section 6 keeps `pcrec_fit_split` at compile.c:4801, while `decline-split` reads `back`. V: T3's row with `back = refuse`, `(\w+)=((?:ab?\|c+d){2,60});`: "internal error: compile attempts exhausted (80)"; with `strike` it falls back. Not reachable with today's ten rows. | NEXTROW-2 | **FIX-NOW** (text). The size term asks "does the search's row say strike?", and dropping with nothing to strike is an internal error at once |
| **F3** | **The offset printed in a refusal would move, and nothing would notice.** Section 4 says the undoing in S12 "did nothing else" than clear the reason. It also sets the place to 0. V: `--engine=dfa -fprefilter`, pattern `xx(a)`: today and the trial say "(pattern offset 0)"; without that line, 2. V: the design's `--engine=dfa` arm cannot see it; an arm with `-fprefilter --engine=dfa` shows 395 changed messages. By reading, no standing suite pins it. | TABLE-1, GATE-2, UNITS-6.4 | **FIX-NOW**: the rule in section 4, and a reject row that pins the offset. An added sweep arm is the poorer form: with `-fprefilter` it ended with exit 1 on the unchanged trial too (0 and 3,204 patterns of 9,633 compile there) |
| **F4** | **Planted-error rows.** (a) V: S5988 is in neither list. Its anchor survives, but its planted text names `split_denied`, which unit C deletes; it no longer compiles. The plain mode of the anchor check cannot see that; its `--compile` mode is the one to name. (b) V: S40 as "delete row 5" changes meaning: `--engine=dfa abc` is then refused, and `a&a` and a UTF-8 word boundary end in an internal error. Today's plant touches only `auto`. (c) The two new rows name no plant, no pattern that reaches them and no suite. | UNITS-2, 3, 4 | **FIX-NOW** (text) |
| **F5** | **The check "one function writes the answer" is not specified, and the obvious form misses a second writer.** The trial has two writers, `fit.chosen =` and `f->chosen =`; a search for the first spelling counts one. | UNITS-5 | **FIX-NOW** (text): the pattern, the two expected lines, the unrelated writes excused by name, and a plant through another pointer |
| **F6** | **The gate's text.** (a) The row for lowered limits cannot run as written: V, `--variant` needs `--ref` and `--tree-rev`, not `--bin`. (b) The `&` row names no file; the critic's run without the feature option treated `&` as a letter and still ended green. (c) V: rows 1 and 2 swapped pass every arm of the gate; `\b(?:a&a)` with `--features all,bool-ops --engine=vm --ucp -e utf8` shows it. `tests/bool_ops/refusals.tsv` does hold that text. (d) The lost `-fprefilter` condition of row 4 is seen only by the full first arm, so the short form is not a substitute. | GATE-1, 3, 4, 5 | **FIX-NOW** (text): whole commands; the `&` file committed, with the number of patterns that must reach `and-refused`; one `&` arm with `-e utf8 --ucp` |
| **F7** | **Unit B cannot be written as described.** Its third row reads the hosts, a field of unit C; before C the record needs today's `mask` and the verdict. "A and B are independent" holds once that is said: the critic built each alone and one default sweep showed 0 movers (weak evidence for B, whose texts need `-e utf8 --ucp`). | UNITS-1 | **FIX-NOW** (text) |
| **F8** | **Order rules the trial follows and the text does not state:** hosts, verdict, `dfa_over_limit` and `island_route` are written before the first ask; the prefilter's language is asked only where there is a forward scan, after the job's copy of the fit is written; the settle runs before the attach. | UNITS-6 | **FIX-NOW** (text) |
| **F9** | **The `back` column says more than is true, and only `strike` is read.** V: with `auto`, `[ab]*a[ab]{20}&.*b` and `\b[ab]*a[ab]{20}\b` (UTF-8, ucp) stand on `no-groups` (`ladder`) and are refused, because no VM can run them. `ways_back.txt` shows the DFA withdrawn from `vm` too (36 + 11 patterns), against "only from `no-groups`". Rows 1, 2, 4, 9 are blank although "0 is never an answer". | TABLE-2, 3; NEXTROW-3; UNITS-7 | **FIX-NOW** (text). Leaning: keep the one thing that is read (may this row be struck?) as the column, and move the rest to the paragraph below it, corrected. The other way is a check that holds the column to the trace; that is F10's subject |
| **F10** | **A ruled carry is not mentioned.** `choice_ways_back.md` and r420 say that table comes back with the first option whose late refusal has another form to go to, "or the finisher's table of STATE-CODE if it is built first. Its design then takes F4 to F9 and F11." V, quoted. The design says only that parts belong there. | NEXTROW-9 | **FIX-NOW** (one paragraph). Leaning: R adds no late refusal, so F4 to F9 and F11 stay with T3 or [CHAR-DFA]; that moves a ruled trigger, so main says it |
| F11 | "Two rows that can be struck need two retries" is false for T3: `split` needs fixed groups, T3's row moving ones, and a pattern has one verdict. The critic's run: 1,000 corpus patterns, 8 struck, none twice. | NEXTROW-5 | DOC, same edit |
| F12 | "Can a VM run it?" keeps hand copies: `fit_sel1_eligible` (compile.c:1800) asks `!island_route && !span`, and two rows of `pattern_declines[]` ask the same. They agree today and stop agreeing when a character-stepped DFA takes a pattern the VM can run. | NEXTROW-4 | PLAN, trigger [CHAR-DFA]. Not in R: a compile that fails before selection has no `hosts` yet, and the ladder is asked then too |
| F13 | What this table does not take: an automaton for VM programs with one frame ([ENG-DIRECT]; the frame count is known only while the VM is written), and "part DFA, part VM" ([CAPS-KNOWN]; that is who fills the groups, not who finishes). By reading, not built. | NEXTROW-7, 10 | DOC, two sentences; the rest NOTED |
| F14 | Files and comments the units leave out: `island_refuse` is named in internal.h, two test scripts and S5413; the comment at compile.c:1837 becomes untrue; "Added" and "Deleted" are not divided by unit. `fit.prefilter` is not written by "this table's one writer" (section 5, K278); the conclusion there holds. | UNITS-8, TABLE-4 | DOC, same edit |
| F15 | Some orders and conditions protect nothing today, for example row 3 above row 4, and clearing the prefilter in the settle. By reading, with one plant that moved nothing. | GATE-6 | NOTED; the sentence "so a VM that was asked for is never replaced" may stay as intent |
| F16 | Two plants the critic left undecided, swept by the coordinator with `--engine=dfa`: `group-step` without "G is moving", and `dfa_over_limit` always false. 0 movers each, at the shipped limits only. By reading, the refusal text is the same either way. | GATE-7 | NOTED |

## Tried, and it held

- Base against trial: 1,476 pattern and option pairs, 0 differ (critic table: `-fprefilter`, `--no-captures`, `--tune`, `&`, UTF-8 without ucp, `--emit-ir`, `--emit-facts`, compounds). Not covered: a build with lowered limits, `--search`/`--entry` style options.
- V: six arms the gate lacks, 9,633 patterns each, 0 movers: `-fprefilter` alone, with `--engine=dfa`, and with `-e utf8 --ucp`; `--no-captures`; `-e utf8`; `--tune=-2`.
- "Rows 1 and 2 settle every case with no VM": held by reading and on 36 patterns.
- The prefilter's language can be asked in selection: its facts are sealed before it.
- T3's row, once the attach knew it: S12, S13, S24, the driver and the retry list needed no edit; 45 artifacts against the VM's groups, search only, 60 texts each, 0 differ.
- Eleven rows of unit C and one of unit B lose their anchor, exactly the design's lists; the twelve said to keep theirs do. Every line cite the critic checked was right.
- No deny bit, no abi bump, no spec change: confirmed.
- D124, D153, D186, D234 and addenda, D248: the direction agrees; F1, F2 and F12 are the leftovers.

Every finding id is placed: TABLE-1 to 4 (F3, F9, F9, F14); NEXTROW-1 to 10 (F1, F2, F9, F12, F11, F1, F13, F1, F10, F1/F13); UNITS-1 to 8 (F7, F4, F4, F4, F5, F8/F3, F9, F14); GATE-1 to 7 (F6, F3, F6, F6, F6, F15, F16). UNITS-7.3 (one writer in the text, two in the trial) is F5's reason.

## Freeze drift

- Main moved from 92e71a73f to d5577aa47: no change under src, cli, lib or tests; one new ruling (D251, the window search), unrelated.
- lane/k283 (the crash fix) changes the listing function in `mark_finish.c`, not the attach or `pattern_declines[]`. No overlap with the design's lines there; the unit's base may contain it.

## For the guide

- A design whose promise is "the next one is a row" gets a critic who adds the next row. It found F1 and F2; reading alone had missed both.
- "The anchors hold" does not mean "the plants compile".

## Rulings (main, 2026-12-30)

- F1 to F8: FIX-NOW as proposed (F3 by the rule and a reject row, not by an arm). Lane finisher2, text only.
- F9: the first way. The column holds the one thing that is read: may this row be struck? The rest becomes a corrected paragraph.
- F10: main's trigger of r420 is MOVED: this table adds no late refusal, so r420's F4 to F9 and F11 wait for T3 or [CHAR-DFA], whichever is built first. The design says so.
- F11, F13, F14: DOC in the same edit. F12: PLAN, trigger [CHAR-DFA], recorded at [STATE-CODE]. F15, F16: NOTED.
- Process: the three proposed changes are taken (SIM-48, CHECK-3, BR-30).
- No build go: the owner is asked once the text is corrected.

Files: critic texts, patches and `verify_sweeps.txt` in docs/dev/reviews/r427_finisher/.
