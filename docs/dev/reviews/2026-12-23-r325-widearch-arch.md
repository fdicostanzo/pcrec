# r325 widearch: architecture review of docs/design/wide_class_arch.md ([WIDE-CLASS-STEP], D227)

STATUS: RULED (main, 2026-12-23); rulings at the end.
Subject: the note at 6331bb6bd75ca2570ab1707d4dd9215e7ee4fa28 (lane/widearch); its tree T = e7f76c7d2b6604e08e92d5bc28e5753b354b1945.
Freeze: main 3356367d9, origin/main 9846f44e6. FREEZE DRIFT: none in src, cli, lib, decisions.md, plan.md, docs/design or docs/spec; architecture.md register row 15 was closed after T, which settles the note's "drift, for the manager" line.
Critic texts and the verification: 2026-12-23-r325-widearch-arch/.

## Outcome in short

The main shape holds: a form choice of its own, two remodels first, one optional row with a way back, today's bytes kept elsewhere. A prototype of RM-1 + RM-2 was byte-identical to today over 334 rows, 209 of which take the changed code. The note is NOT ready to accept. Four things need a revision first:

1. The new form loses walks whose cost does not grow with the text. For `\p{L}+$` today walks back from the end; the stepped form scans the whole text (about 19 instructions a byte where today's figure stays flat). The note lists no such site and tonight's timing has no such pattern.
2. RM-1 and RM-2 each put one question in the wrong place. Both mistakes are silent until the feature lands.
3. The choice over the VM hybrid, which D134 wants as a measured row, has no table that can hold it; and for `\p{L}` itself D227 already settled the default.
4. The new table was already designed and ruled (T4, D130), with a row for this very feature. The note departs from it without saying so.

## Lenses as run

| lens | model | question | why chosen |
|---|---|---|---|
| aggregation | opus | does building it add a branch, a second mechanism or a private copy? | always; carried the two standing questions |
| sitemap (+ register) | sonnet | which site does a fresh grep find that the note lacks? is each register row disposed? | always; register folded in, the note cites few rows |
| first-unit | opus | are RM-1 and RM-2 answer-identical, separable, needed? | two remodels listed first; built a prototype |
| ruling (+ goals) | opus | does each ruling say what the note says, consequences drawn? owner questions, altitude | many rulings cited, ends in owner questions |

Which caught what: the end-pinned loss by aggregation and sitemap independently; the `--emit-ir` reader by aggregation and first-unit independently; the missing home for D134's row by aggregation and ruling; the split exclusion list by aggregation, first-unit and sitemap. Only first-unit found the `--engine=vm` hole (by running a toy row), only aggregation the compound, only ruling the T4 departures and the uncited engine-composition note.

## Findings (consolidated)

Severity order. "Verified" = re-run or re-read by the coordinator (verify.md).

| id | finding | from | verified | proposed |
|---|---|---|---|---|
| W1 | **Speed, grows with the text.** The preferred row takes the LOCATE slot from `rev-end` (and `cover`, `landmark-walk`). `\p{L}+$`: today `rev-end`, stepped `char-step`; 200 searches at 10k/20k/40k bytes: 0.55M/0.75M/1.19M instructions today (start-up and filling the text), 38.6M/76.8M/153.2M stepped. `cand_rows[]` puts `char-step` first because it was "alone on its population", a premise this feature ends. D164 is listed "no consequence". No probe, site row or design item names it | AGG-9, SITEMAP-1 | yes | FIX-NOW: site row, probe, D164 moved to "crossed", a design item (does the preferred row yield where the byte form has a whole-answer LOCATE row?) |
| W2 | **Speed, the compound.** For `^a\|\p{L}$` (today `RX_COMPOUND "split"`) the end-pinned part is a compile of its own and would take the stepped form; conjunct A5 then fails (no end-seeded walk) and the compound is dropped. After a ladder decline, A4 fails too, since any fired row marks a part `degraded`. The appendix says compound has "no contact" | AGG-1, AGG-2 (i) | today's half run; the rest read | FIX-NOW: compound.c as a site |
| W3 | **RM-2 asks too early.** "Once, after the engine mask is final" is before `--engine=vm` is applied: that switch sets `fit.chosen` later and never enters the mask. With a toy preferred row, `--engine=vm -fprefilter '\p{L}+'` gave a VM artifact stamped `DFA_SCAN "char-step"`; its answers were not tested | FU-2 | yes, re-run | FIX-NOW: ask after `fit.chosen`, with "chosen is the DFA" as input; `island_refuse` stays where it is |
| W4 | **RM-1 assigns `irr_island` to the wrong half.** Its text is about "the VM cannot read this". On the form half a preferred `\p{L}+` prints a false reason; on the VM half it falls to `irr_none`, which stays true. S17's "needs its own row" and part of item 8 follow from the slip | FU-1, AGG-5 | yes | FIX-NOW |
| W5 | **A third reader with the double meaning:** `decline_arrival` (dfa.c) picks its advice from `Dfa.island`; its question is whether a VM can run the pattern. So "[UCP] U4: only RM-1's second fact changes" is false | AGG-6 | yes | FIX-NOW: RM-1 lists it |
| W6 | **RM-1's second fact already has a home:** `EngineFit.engines`, written once, read by nobody. Reading `engines & ENGM_VM` also replaces the `span` term in `fit_sel1_eligible`. A variant built that way was identical over 283 rows. It is zero until selection finishes, so the reader also tests that a job exists | FU-3 | yes | FIX-NOW: RM-1 adds one field (the form), not two; S5086 needs a new edit |
| W7 | **RM-2's `forced` row reads an engine verdict.** It should read the fact (the node `pcrec_island_needed` found). Otherwise, once U4 lets the VM read the set, the record says "both engines" and `forced` stops firing though no byte form exists | FU-4 | by reading only | FIX-NOW (wording) |
| W8 | **T4 is ruled, and the note departs from it unmarked.** D130 accepted ucp_design.md, whose T4 has the dial inside the predicate, "summed byte-automaton states" as the unit, two levers, and a row `island` for "some consuming non-ASCII set exists", which is this feature. The note has the dial as a deny cell, one key, the unit open | RULING-5 | yes | FIX-NOW: a "differs from T4 as ruled, because" list. The reasons may be good (no state count exists before lowering) |
| W9 | **D134's measured row has no home.** S5 puts it in S1's table, whose results are ANDed masks; the form table starts from "the DFA runs this pattern". The hybrid of PROBE 3 is made by the ladder after an overflow, so no selection row sees it as an alternative. The trigger is also misread: in this shape the `island` row's mask does not change; the other clause ("the D134 timing measurement") may be what fires, and the note does not say. The method card (arm `cs`) is unmeasured | AGG-4, RULING-6 | yes | FIX-NOW: say so, and give the design the place |
| W10 | **The default over the hybrid is ruled for `\p{L}`.** D227 answered an account that named `\p{L}{2,30}@` "as a VM with a DFA pre-check" and "1.35 to 2.8 times slower than the VM". Item 2 calls it unsettled. Still open: other classes, and the measured row as evidence | RULING-1 | yes | FIX-NOW |
| W11 | **"Where it is slower" is dropped,** and `--tune=2` does not always give a byte DFA: `\p{L}{2,30}@` there is a VM with a collapsed pre-filter (768,949 bytes). The note should say what `max-speed` does where the stepped form is not slower, and where today's form is a hybrid | RULING-2 | yes | FIX-NOW; lean: at `--tune=2`, today's compile whole for every covered class, marked as a reading for the manager to confirm |
| W12 | **One OR-only key cannot carry item 5's first option.** At `--tune=2` the dial has already set the key and a deny write never clears, so "take char-step when the byte form crossed a limit" is a second mechanism. Its second option, changing the spec sentence, is a D103 ruled diff, not the design's choice. The other home is the dial as the row's condition, as T4 had it | AGG-3, RULING-13 | yes | FIX-NOW: item 5 restated |
| W13 | **"One preferred row plus one key" undersells the feature.** `island_excls[]` is not the one list of what the form cannot take: `&` is in `span_refusals[]`, captures and `--engine=vm` in `island_refuse`, the encoding nowhere, and its walk sits behind the forced test. S4 and S10 are not rows either | FU-5, AGG-10, SITEMAP-3 | yes | FIX-NOW: RM-2 also splits out one accessor, "the first exclusion that applies", with `&` and the encoding (no mover); the summary says what is not a row |
| W14 | **The form already has a record:** `NfaLower` (erase, product, island), chosen by several `?:` in the driver. The note never names it, so a form table would sit beside those choices | AGG-7 | yes | FIX-NOW: the table's rows carry the record as their action, S11 becomes WIDEN; or a stated reason not to |
| W15 | **docs/design/eng_compose_arch.md is ACCEPTED and not cited.** It has a member row for this form (fallback "none", lever "none"), both of which change; proposed row PR-K (one accessor for the three spellings of the fact); and the owner's answer `optional-spend-cap` = no | RULING-7 | yes | FIX-NOW: cite, dispose PR-K, update the member row at the build |
| W16 | **What survives a declined attempt** is not the three latches the note names (those are safe) but `fit_fired`, `find_union`, `meas_union` | AGG-2 | yes | FIX-NOW: list them; the test is "identical to a compile with the key set from the start" |
| W17 | **The walk's set test is a ruled shape:** D129 item 4 (binary search, page table or bitmap "as the dial picks") and D139 item 2 (a DFA test asks the general class table and uses the VM's emitter). D131/D138/D139 are listed "no consequence", and P-1 as a new idea | RULING-3 | yes | FIX-NOW |
| W18 | **Match-here grows with the distance to the next match.** `rx_match` for `\p{L}+` on a text of spaces with letters at the end: flat today, about 16 instructions a byte stepped. The timing covers find-all only | RULING-12 (second half) | yes | FIX-NOW: item 4 states it with this figure, and that such a loss goes to the owner |
| W19 | **Bindings.** Stale by RM-2: S4022, S4428, named nowhere. RM-1 names run_ir_listing.sh, which binds nothing; the real pin is the "F3" row of tests/core/run_core_tests.sh. Item 10's hand list misses S4954, S5104, S5105, S4022, S4428, S40, S4390 and the `fit_rungs[]` rows | FU-6, FU-7 | S4022, S4428, F3, run_ir_listing yes; the rest not. S4538 stays on the list (its header names the island retry) | FIX-NOW: the anchor_map.py command replaces the list |
| W20 | **The gate can be empty for this route:** only an `-e utf8` arm reaches it, and the refusals are compared only by the `stderr` and `emit-ir-auto` streams | FU-8 | no | FIX-NOW: name the arm, the streams, and floors on stepped artifacts and route refusals |
| W21 | Prototype notes: dropping the pointer test drops a `continue` (safe today, say why); take both halves of register row 54; name the form's home | FU-9 | no | FIX-NOW (one line each) |
| W22 | A declined-form stamp cannot be only a ROW: the attribution walk allows one row that outranks it. The ladder row also owes `fit_seq_legal[]` pairs, the attempt count and two switches | AGG-8 | the check line yes, the rest no | FIX-NOW: S6 and S15 name them |
| W23 | `hybrid-prefilter` is asked too broadly: "no for now" as worded would undo the ruling for `\p{L}{2,30}@`, which is also a VM with a DFA in front | RULING-12 (first half) | yes | FIX-NOW: limit it to patterns the form cannot take |
| W24 | `which-classes` leaves out the owner's own words (D206 addendum 3: "perhaps we need one for \w and similar large classes"), the slowdown a yes accepts, and that the timing has no `\w` under `--ucp` | RULING-11 | yes | FIX-NOW |
| W25 | The speed gate has a hole for covered classes that are not `\p{L}`: "waits on `which-classes`", in the goals and the D186 row | RULING-10 | read | FIX-NOW |
| W26 | The public off switch is "answered" in one place and open in two. D195 owes a public deny for a mechanism that can be slower; spelling and bit are the design's | RULING-9 | read | FIX-NOW |
| W27 | Rulings table: D119 items 4-5 and D111 are relied on; D219 settles the `&` size limit; D212's main decision and D109 are uncited; [DFA-TABLE-DIAL] is answered in part only (its trigger is met) | RULING-4, 15, 17 | D119 yes | DOC |
| W28 | Register: quote and dispose H-LADDER's trigger ("Any new droppable row"), add H-ABI ("Every byte-moving change"); P-2 lacks its gate and sites | SITEMAP-2, 4c | partly: H-LADDER is named, its trigger is not | DOC |
| W29 | K67 is FIXED, so "K67 and K200 stand" is half wrong; PROBE 6 gives no pattern; the code does name "T4 row 1", and `st_whys[]` is also called T4; limits.md §8.4 is missing from item 11; the D135 classification goes to the design with its precedent; goal 2's CHECK is not answered | RULING-8, 14, 16; SITEMAP-4 | K67 yes | DOC |
| W30 | Notes: ask for a witness before widening `island_ascii_only` (none found); the limits table omits the context-set limits (same exit); `nonascii_part` in dfa.c already cuts a set's non-ASCII part | AGG N1-N3, SITEMAP note | no | NOTED |

REJECTED: none. PLAN: none proposed; nothing here is work outside this feature.

## For the manager, outside the note

- The timing at 01:00 has nine patterns and find-all only: no end-pinned pattern (W1), no `rx_match` (W18), no `\w` under `--ucp` (W24). It cannot show the two losses that grow with the text. The coordinator changed nothing there. Those cells could be a later run.
- W1 and W18 are losses of the kind D227 returns to the owner ("an extreme one goes back to him").

## PROBED-AND-HELD

- All commands C-1 to C-18 reproduce. PROBES 1-5 and 7-9 reproduce in route and size on both compilers; 6 in route.
- RM-1 + RM-2 as worded: 334 rows (123 patterns), 97 stepped artifacts and 112 route refusals, identical in emitted text, exit code, stdout and stderr. Not covered: running any emitted C, `make strict`, test suites, `--source`.
- No stamp moves, so no abi event for either remodel. "A shape to refuse" is right.
- Every table and size limit of a stepped build sets the overflow or size arrival, so a ladder row sees them all; the ladder's latches do not leak.
- `forced` stays untouched at `--tune=2`. No fact for a class's non-ASCII size exists.
- Owner quotes match word for word. Both owner questions are unanswered in decisions.md.

## Not checked

- The note says owner.md's answered lists were searched. That file was on the denylist, so nobody verified it.
- The critics' use of the stepped form is through the timing patch, which has no line between large and small classes.

## Completeness by id

AGG-1 W2; AGG-2 W2, W16; AGG-3 W12; AGG-4 W9; AGG-5 W4; AGG-6 W5; AGG-7 W14; AGG-8 W22; AGG-9 W1; AGG-10 W13; N1-N3 W30. SITEMAP-1 W1; -2 W28; -3 W13; -4 W28, W29; note W30. FU-1 W4; FU-2 W3; FU-3 W6; FU-4 W7; FU-5 W13; FU-6, FU-7 W19; FU-8 W20; FU-9 W21. RULING-1 W10; -2 W11; -3 W17; -4 W27; -5 W8; -6 W9; -7 W15; -8 W29; -9 W26; -10 W25; -11 W24; -12 W18, W23; -13 W12; -14 W29; -15 W27; -16 W29; -17 W27.

## Recommendation

A fresh architect revises the note; then a short re-check of the two units, the form table against T4, and the new site rows (aggregation and first-unit; ruling only for the changed owner questions).

## Lessons for the guide

- A feature that WIDENS the population of a row placed first because it was "alone on its population" must list every row it now outranks. (W1)
- A remodel that splits a double-meaning field states, per reader, the reader's QUESTION quoted from its own text, not its name. (W4, W5)
- A toy row on the prototype, applied to patterns the feature will take, finds misplaced questions that an identity sweep cannot. (W3, W4)

## Rulings (main, 2026-12-23)
The shape stands; the note is revised by a fresh architect, then a short re-check (aggregation, first-unit; the ruling lens only for the owner questions). All dispositions accepted as proposed, with these directions:
- **W1, W2, W18: the losses that grow with the text are not covered by D227.** The owner accepted a slower walk, not a walk over text that today is never read. Architecture direction: the preferred row yields wherever today's form answers without reading the whole text (`rev-end`, `cover`, `landmark-walk`, an end-pinned compound part), and match-here must stop at the first failing character as today's does. A pattern where neither holds keeps today's form, or goes to the owner with its figure. The note states this as a condition on the row; how it is computed is the design's.
- **W3, W4, W5, W6, W7: as proposed.** RM-1 adds one field, the form; the VM question reads `EngineFit.engines`.
- **W8: differ from T4 only with a reason written beside each difference.**
- **W10: agreed;** for `\p{L}` the default over the hybrid is ruled. **W9:** the measured row is still owed as evidence and gets its place.
- **W11: confirmed as the manager's reading, not the owner's ruling:** `--tune=2` is today's compile, whole, for every covered class. Where the stepped form is not slower, `max-speed` still keeps today's form: the owner named the setting, and a per-pattern exception at the top of the dial would need a speed model.
- **W12: no dial position changes what is refused.** The architect names the home that keeps this true (the dial as the row's condition with the stepped form as the ladder's rescue, or another), not a change of the spec sentence.
- **W13, W14: as proposed;** the table's rows carry the lowering record as their action unless a reason against is written down.
- **W23, W24: both owner questions are reworded and go to the owner after the re-check.**
- **Timing at 01:00:** unchanged. W1 and W18 are settled by instruction counts and need no clock. `\w` under `--ucp` is a later run if the owner's answer to which-classes needs it.
- **The odd directories in the main checkout** came from another round (r324's probe) and are removed there.
- Process changes: FIRST-6, AGG-8 and the slot wrapper in BR-14 accepted.
