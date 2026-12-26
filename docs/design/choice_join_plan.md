# The join on data, in phases that each pay: plan
STATUS: DRAFT, revision 2, 2026-12-25, lane joinplan2, after review r375 (F1 to F9 and F11 applied, F10 rejected there). Not re-checked. NO BUILD GO; nothing under `src/` was changed.
TREE: section 3 and phase 4: c099031a8. Phase 1 and section 2: K262's branch at 4debcc6e8, not merged.
REQUIREMENTS: D234 and addenda 1 and 2, D235, D186, D158, D203 (decisions.md); `choice_ties_arch.md` with its corrections N1 to N5; reviews r370 and r375; `dfa_engine/fixcap_design.md` section 4
EVIDENCE: `docs/dev/lanes/joinplan_evidence/`; section 9 says what each file is

**The owner's order (D234 addendum 2):** "The join on data is the gold standard and the others are concessions to coding efficiency. But I don't want to spend a month refactoring before anything comes of it. Perhaps there is a plan where this comes in phases and each phase provides value."

**The answer in short**

1. **Two phases to build, one that waits for a reason, one at the end.** Phase 1: what does the scan prove. Phase 3: every choice names its way back. Phase 4 waits until a tie is to be cut. Phase 6 deletes the hand-kept lists. The old phase 5 is inside phase 1; what was left of phase 2 goes with captures step 4.
2. **Phase 1 goes first** (main, 2026-12-25), once K262 is merged. Phase 3 mends nothing today; it lands before or with the character DFA's build, its first customer, never after.
3. **The choice is made slot by slot, in today's order, among what is possible.** The SHAPE of the choice costs little; the PRICES decide, and simple prices are worse than today's order (3.3).
4. **What costs speed is today's fixed order.** On 33 of 489 patterns, another path that exists today is over 10 % cheaper. That is pricing work under D186, and no phase here does it.
5. **A forgotten answer can stop the build on our real table.** Tried in a borrowed copy: 57 rows tied, nine kinds of forgetting, each stops a plain `make`; the compiler built from it writes the same C (section 2).
6. **The plan is not a bug cure.** Of 34 bugs of the month about a search, a choice or a refusal, it would have prevented 1, shown 7 and done nothing for 26.

Numbers are RUN unless "by reading" stands beside them. Line counts of code to come are estimates by reading, unless a trial is named.

> ORDER, main (2026-12-25; wins over the text below): phase 1 first, once K262 is merged; phase 3 rides with the character DFA (D235), its first customer, since it mends nothing today (D77: build at a need); 4 when a tie is to be cut; 6 last.
>
> BEFORE A BUILDER STARTS PHASE 1, main (2026-12-25, after the re-check; wins over the text below):
> 1. Facts A and B stay ONE ACCESSOR in `emit_dfa.c`: both read a choice's result, which the facts record's rule ("a pure function of the tree and `cx->opt`") excludes. Only the machine's half (`pcrec_nfa_needs_run`) may become a fact.
> 2. The record already has a machine step, `PF_E3_MACHINE`, and asked too early, or on the attempt scan, it answers a quiet "absent" (`pf_route_unsealed`). The builder adds a step sealed on BOTH branches, and where there is no scan, outside that rule, and shows with a planted early question that the compile STOPS.
> 3. The list of machine forms and the 48 `island` lines are OUT of phase 1: they wait for D235's design (D77). The estimate 260 / 170 is made again without them.
> 4. The listing is IN: for K199, K249 and K262 "visible" means the listing. Its spec moves with it, `--emit-facts` as well as `--emit-ir`; the builder settles whether that is an abi event.
> 5. Still not noticed by the build, to be closed or stated: a row with the macro and nothing else (only the trace build's self-check sees it), and a new question added as a plain field.
> 6. The order of the steps inside the phase and the home of the forced-answer test build are written first. The start table's file is changed by lane/landstack10 and lane/k262: the phase starts after both.

## 1. Goals

In priority order on conflict.

| # | goal | who benefits | measured by |
|---|---|---|---|
| G1 | no answer, give-up or speed changes because a choice was restated | users | artifacts moved by a phase: 0, over the corpus in both encodings; any phase that moves text says so here |
| G2 | each phase is worth having if the next one never comes | the owner | each phase names a bug class closed, code deleted, or a listing; one that can name none is dropped |
| G3 | an option that does not answer a question cannot be built | the next engine lane | a planted missing answer stops a plain `make`, on the real table (section 2) |
| G4 | a reader who asks the wrong question is seen | the next engine lane | for each reader moved, a planted wrong question goes red; a reader that can have no such test is named, with the reason |

Non-goals: untying a choice; new prices; a faster search; a new engine; comparing whole paths.

## 2. The form

### 2.1 Two homes, both there today

An answer is decided either by the option alone or by the pattern. Each kind has a home already; no third mechanism is built.

| who decides | home | a forgotten answer | asked too early |
|---|---|---|---|
| **the option** ("this walk looks for nothing", "this form steps by character") | an argument of the option's own row | stops the build (2.3) | cannot be |
| **the pattern** ("does this scan refuse a text without the word") | a fact in the facts record (`src/facts/`), derived once for each attempt | there is one derivation, which asks the machine and not the option | an internal error that names the fact: the record's guard, which checks how far the compile has come |

Revision 1 proposed a cell with four values, "yes, no, ask, once that machine is built". The last two are what the record does: it keeps the answer, starts clean on a retry, and refuses an early question.
Its steps ("epochs") end before the machines are built, so one is added: *the search machine is built*. Two hand-written guards of the same kind (`facts.c`, the needed run; `kset.c`, "can never match") move onto it.

### 2.2 The options

"Option" was left open in revision 1. There are four lists, and only these answer questions:

| list | what is on it | how many today | asked in |
|---|---|---|---|
| **rows of the start table**, `cand_rows[]` | each way to find, test, skip, bound, recover and finish | 57 rows in 10 slots; a question is asked of ONE slot's rows | phase 1: what does this search look for (6 ways to locate, 14 ways to find the next start) |
| **forms of a machine** (new list) | how a walk steps: by byte, by character | 2 | phase 1: who can show what a scan of this form needs |
| **things that can be dropped** (new list) | the 12 things the retry list drops or replaces today | 12 | phase 3: the way back when there are too many states, and when the text is too large |
| **limits**, `limits.def` | every limit | 85 | phase 3: which kind of refusal is it |

- **A way of lowering the scan is on no list, on purpose.** What a scan proves is asked of the finished machine (`pcrec_nfa_needs_run`), so a lowering written later is covered without an answer of its own. K262's lane built it so. What the lowering must still record is *that* it loosened something (`Nfa.erased`), and that has no build stop: a lowering that forgets it makes both facts wrong. Today's guard is its row (`erase`) and the answer tests.
- **Finishers** (who confirms a match) are rows of the slot FINISH. Their question, "who fills the groups", belongs to captures unit U4d-iii.

### 2.3 What ties a row to its answers

**Today nothing does.** A row added to the real table with three fields compiles without a warning; gcc fills the rest with zero. And zero already means something: a way to locate that leaves out `.presence` says "the next-start search stands for the test", which was K249's mistake.

**The tie:** the row's slot can only be written through a macro that has one argument for each question asked of that slot, and that counts itself. Below the table the build compares the number of rows with that count.

    { .c = { "cover", 0, locate_cover_applies }, SAYS_LOCATE(CLP_SELF, NULL, FORM_NONE), .routes = CR_DFA, ..

Tried on the real `cand_rows[]` of K262's branch in a borrowed copy (`realtable.py`), with a plain `make`'s flags, so that a warning would not have counted:

| forgotten | the build |
|---|---|
| (today's table) a new row with three fields | **compiles** |
| a new row, no answers | stops, and says which macro to write |
| a new row without even a slot | stops, the same words |
| one answer left out | stops |
| one answer left blank | stops |
| the answers of another slot | stops |
| a new question to a slot, no row answers it | stops |
| a new form of machine without its answer; one with a blank | stops; stops |
| an old row put back to the bare form | stops |

- The compiler built from the tied table has no warnings and writes the same C on 6,232 of 6,232 patterns.
- The trial changed 132 lines in and 103 out, nearly all of them rows rewritten in place. No row moves, so sabotage rows anchored on a row's other fields keep their place; 12 name a field that moves.
- It needs `__COUNTER__`, which gcc and clang have. It cannot stop a row that answers for a slot with the same number of questions; the table's own self-check does (order of slots, trace build).
- The other three lists are written as one macro line per option with fixed arguments, as `limits.def` is today.

**What none of this can stop:** a wrong answer. Only a run finds that (R1).

**The machinery is only used for questions on which options really differ.** The others keep the forms they have (section 5).

### 2.4 The two DFAs to come, walked through

**The DFA that steps by kind of character (D235).** By reading; its design is written on this. It is not a new engine and not a new finisher. It is a **form of machine**, under the DFA engine, and a way to locate exists already (`char-step`).

| what its author does | where | if forgotten |
|---|---|---|
| adds a line to the forms of a machine, or gives today's line "by character" its new work | the list of forms, phase 1 | stops the build |
| says who can show what its scan needs. Today "not shown": safe, the test stays in front. A proof over kinds of character is a later gain | the same line | stops the build |
| says for each row of LOCATE which form it walks | the row's argument, phase 1 | stops the build |
| says the way back when it has too many states, or too much text | things that can be dropped, phase 3 | stops the build |
| chooses between byte and character | its own table, six rows, in charspan's report | its own design |
| puts today's start searches in front of it | the NEXT rows; today `char-step` asks none of them | **nothing stops**: this is design work |
| goes through the readers of the mark "steps by character" | 48 code lines in 8 files read a yes/no (`island`, `island_route`) | **nothing stops** for a third form, which would be read as "by byte". So the yes/no becomes the form's name in phase 1 (same answers), and a reader that needs more than two answers is a `switch` without a default: `make strict` stops it, a plain `make` warns |

The fourth line is the one that would bite. Today the character form may not go back to anything (`fit_sel1_eligible`), and for its patterns that is true: they need a set that has no byte form. D235 brings patterns such as `\p{L}+@`, which DO have one. With that rule left as it stands, a large one would be refused although the byte form compiles it: K177 again.

**The DFA that fills moving groups.** Also under the DFA engine. It answers "moving" to "who fills the groups" (its own fact, captures work), and edits the captures row of `select_engine.c`, `group_fill_rows[]`, and lines 1, 2, 31, 33 and 42 of the ties. A forgotten fill is today an internal error when a pattern is compiled, and stays that: the build does not stop. As a new thing that can be dropped it owes phase 3 its two ways back, and that does stop the build.

## 3. The algorithm

### 3.1 How many paths there are

The probe strikes one row of the start table after another and records each search the compiler then writes. 6,760 distinct patterns (the test corpus and pcrec-bench), 6,232 compile, 90,030 compiles.

| per pattern | median | 95 % | worst |
|---|---|---|---|
| different artifacts | 6 | 18 | 34 |
| the same, leaving the choice for match-here alone | 3 | 11 | 21 |

782 patterns have one path. These are paths inside one engine. Asked for five ways (default, DFA, backtracking alone, with a scan, with a loosened scan), 1,356 of 1,562 sampled patterns give two artifacts or more. The two counts were not multiplied out, and prices across engines were not taken.

### 3.2 Today's order as the only ranking

The test: rank rows as they stand in the table, take the least whole path, compare with today's choice.

| | patterns that differ, of 6,232 |
|---|---|
| best of the 720 orders of the six slots that vary | 203 |
| worst | 1,372 |
| best, when an option's answer is the one it gives with nothing struck | 1: `(\p{L}+)$` in utf8, where the "least" path is one with an empty slot |

So no order of the slots reproduces today's choice from the rows alone. The reason: on 1,312 patterns striking one row turns a *better* row to yes, for 18 different rows. The largest are the jump to the needed byte (960), its repeat (585) and the retry that starts dense (305).
Example: `(?:a||b)c`. Strike the search for `c` and the landmark walk, a higher row, now says yes, because its condition reads "the next step does not already start from a landmark".
Some of these are true needs (no jump without the test that finds the byte). Others are preferences written as conditions. In both cases the compiler's first choice is right only because the table is walked with everything present.

The third line holds nearly by construction, and it proves only that: with nothing struck, today's walk takes the first row that says yes.
The probe itself does not disturb the compiler: with nothing struck it wrote main's bytes on 1,690 of 1,690 patterns.

### 3.3 Slot by slot against whole paths

489 patterns, at most 24 paths each, 3,634 programs built and run. Cost: instructions for find-all on three generated texts of 8 KB; the figure is the geometric mean against today's path.

Three rules, each against the best whole path (`prices.py`; the third is r375's, run again):

| slot by slot, taking in each slot | over 10 % behind the best, of 489 | against today's path, over 10 % |
|---|---|---|
| the row whose finished program costs least. **It reads the cost of all 3,630 finished paths** | 2 | 32 better, 0 worse |
| the first row: today's order | 33 | |
| the row with the best average price, learned from the other patterns | 79 | 14 better, 58 worse |

**So the shape of the choice costs little, and the prices decide.** With perfect prices slot by slot is as good as comparing whole paths. With simple prices either is worse than what we have. The compiler has no prices today, so for it the choice is between the second line and the third.

| | over 2 % | over 10 % | worst |
|---|---|---|---|
| slot by slot, finished costs known, loses to the best whole path | 7 | 2 | 1.79 times |
| today's order loses to the best whole path | 76 | 33 | below |

- The two patterns where slot by slot loses over 10 %: `(?>(?<*a|bc)z)` and `ab\d?c(?=de)`.
- Today's worst on a pattern that can match: `(?<=(?>ab))c`, 6 to 22 times the instructions of a path with the simplest retry. The largest ratio of all is on `((?=(a))z)`, which can never match; it says nothing.
- On 28 patterns a path that is over 10 % cheaper loses on none of the three texts.
- **These are leads, not decisions.** Instructions are not time, and a library `memchr` counts few of them. The texts are generated. D186 asks evidence in each regime.
- All paths of a pattern gave the same answers, with one exception that is a give-up: `((?<=(?2)))(a(?=(?1)))` gives up on `a` when the VM's start table is struck, and answers "no match" today. Known since the axes triage of 2026-10-23 (the public flag `-fno-start-set` gives up on `a` and `ba`); r375 F10 found no bug in it.
- **Across engines** (r375, 69 patterns with a group, five ways to ask, texts of 64 KB and 1,500 short calls): slot by slot with known costs loses on 1 or 2 of 69 in every regime, today's order on 11 to 22. `(cat)` with the DFA asked for by name takes 0.55 to 0.75 of today's instructions where the text has matches; that is captures step 4's own question.

### 3.4 What is known late, and what it costs

| known only after | which facts | CPU time of the build, median / 95 % / worst |
|---|---|---|
| the search machine | what a start search may look for, whether the scan proves the needed text, never matches | 25 µs / 0.49 ms / 934 ms |
| the backward machine | how the start is found, the end-pinned forms | 15 µs / 0.41 ms / 171 ms |
| the match-here machine | the window search, the landmark walk's check | 15 µs / 0.34 ms / 6 ms |
| the marked backward machines | whether two ends can tie | about 17 µs each, 67 patterns |
| the landmark machine | whether the walk fits | 13 µs, 193 patterns |
| the text | the size limits | the whole compile: 2.4 ms median, 8.2 ms at 95 % |

All machine builds together are 17 % of compile time in the sample. So building a machine to answer a question is cheap for nearly every pattern, and very dear for a few. That argues for asking late facts late, and only when an option that needs them is still standing.

### 3.5 What the retry list does with a late "no"

`fit_rungs[]` in compile.c has 17 rows. A refusal (too many states, too much text) picks a row; the row turns one thing off and the whole attempt starts again. This already *is* "a late fact strikes one path and the next is taken". It fired on 51 of the 6,232 patterns, at most five times on one.

- **Stays:** the list, its order, the restart, the unroll trials, the carried reasons. The order is a statement of which loss is cheapest, and no fact replaces it.
- **Can go (by reading):** of the nine hand-written tests of the kind "did the failed attempt use this, and is it not off already?" (137 lines with the rest of the `fit_*_applies` family), the half "is it not off already", about 60 lines, and the separate record of the last size drop.

### 3.6 Recommendation

1. **Strike what is impossible.** Impossible means: the option cannot give what the next one needs, the text is not written, or the machine does not exist. Slower is never a reason here.
2. **Walk the slots in the table's order and take the first row left.** That is today's choice, so nothing moves.
3. **A late "no" strikes one option and the attempt starts again,** as today.
4. **Whole paths are listed for people and tests, not compared by the compiler.**

This departs from main's leaning on one point: whole paths are not compared. Comparing them needs the same prices as slot by slot does, for more work, and gains on about one pattern in 70 over it.
It keeps today's order, so nothing gets faster or slower. The 33 patterns are mended by better prices or by nothing.
**Reopen it when** measured prices exist and slot by slot loses over 10 % on a pattern and text someone runs.

## 4. The phases

| | phase | what it gives by itself | can a user feel it | waits for | new / deleted lines, about | sabotage rows that name its code |
|---|---|---|---|---|---|---|
| **3** | every choice names its way back, for each kind of refusal | closes the class of K177: a legal pattern refused because nobody wrote the retry | **only if a way back is missing.** None that is not already known was found today; it guards the next engine | nothing | 220 / 160, of which 85 are limit rows rewritten in place | 16 |
| **1** | what does the scan prove, and what machine is it | one owner for K262's and K249's question; the tie of 2.3 on the real table; a question asked too early stops the compile; the forms of a machine for D235 | no. One listing tells the truth | K262 merged | 260 / 170, of which 132 / 103 were tried | 22, and 12 on fields of the rows |
| **4** | pairs that cannot stand together | a listing of every path with the reason against each; the sweep that finds such clashes | no | **the day someone wants to cut a tie** | 250 / 30 | 13 |
| **6** | the masks go, and the check that keeps new ties out | 34 hand-kept masks deleted | no | 1 and 3 | 240 / 60 | 28 |

Phases keep their old numbers. **2 is gone:** the value, its table and the wrong-asker test are built or designed with the captures work (`caps_verdict`, `group_fill_rows[]`, U4d-ii, U4d-iii). What is left, tie lines 1, 31 and 33 and the readers of `tdfa_arch.md` row 27, goes with unit U4d-iii. **5 is part of 1:** fact B is not known until the search machine is built, so phase 1 needs the guard from its first day. K262's own lane read a slot too early, and 24 patterns aborted the traced compiler.

Sabotage rows were counted by function name; they are floors, and a phase re-aims those whose text it moves.
For scale: the code of K262's fix, 142 added lines, was written and tried by its lane in 26 minutes. Suites and critic rounds come on top and are not estimated.

**Which goes first: 1** (main, 2026-12-25). It serves the open class (K249, K262, K199). Phase 3 lands before or with the character DFA's build (`fit_sel1_eligible` refuses a way back to every `island_route`, so that DFA's first large pattern would be refused); it has no date, because D235 is a design go only.

### Phase 3: every choice names its way back

**What was wrong in revision 1.** It had one cell for each choice: the retry row that drops it, or "never". K177 and K179 would have passed. The DFA HAD a way back, for too many states; the refusal that came was another kind.

**The datum has two halves.**

1. **For each thing that can be dropped, and each kind of refusal: the retry row, or "cannot be the cause" with a reason.** Things (12): the end mark, the landmark walk, the anchored machine, the premultiplied table, the DFA engine, the hand-off to the VM, the prefilter, the collapsed count, the islands, the compound, the lookaround's DFA, the unroll factor. Kinds: too many states, and the six labels of a size refusal (code, source, nodes, product, copies, slots).
2. **Every limit says which kind it raises.** A required column in `limits.def` (85 rows: 46 compile budgets, 13 name lengths, 6 run-time capacities, 17 tuning lines, 3 size caps). The value is one of: a kind of refusal the retry list knows; "declines a choice, never refuses"; or "every way of compiling meets it".

Today only two places give a refusal its label (`dfa.c`, the build's limits; `size_refusal` in `compile.c`). Any other falls without a word into "a refusal no rung rescues".

**The third value needs a proof,** or it is the easy way out: a witness pattern that is refused under the other engine and at the smallest unroll factor too. That test would have failed for K179 (the VM compiles it) and K207 (`--unroll=1` compiles it).

- **Deleted:** the half "is it not off already" of nine tests, the separate record of the last size drop, the fall-through label.
- **Limit:** K244's root, the class forms, is open and is not this phase's. A dial position is not a thing on the list; `TUNE_RETURN` handles it today.
- **If it finds a hole,** that is a bug with its own number and its own change.
- **Is there a hole today? None that is new** (`holes.py`). Every pattern refused by default for a limit was asked again in nine other ways (engine, unroll factor, prefilter, dial).

  | patterns | refused for a limit | another choice compiles it |
  |---|---|---|
  | corpus and pcrec-bench, 6,760 | 7 | 0 |
  | made up to be large, 143 | 7 | 2: `[ab]c?` in six and in eight nested `{7}` |

  Both compile with `--unroll=1`. This is the part K207 left on purpose: at the default factor the first artifact has no limit on the length of the text, at a smaller one it has, and the compiler may not lower that by itself (limits.md §8a¶5; checked for the first of the two). The refusal names the factor that works. Such a cell reads "no way back, by §8a¶5".
  So the value of the phase today is for whoever builds next, not for a user.
- **Stop here and:** the retry list is complete by construction, and the next engine cannot be built without its ways back.

### Phase 1: what does the scan prove, and what machine is it

**The data,** each with one owner:

| question | home | today |
|---|---|---|
| A: is the scan's span the match's? | facts record | `pcrec_cand_lang_exact` |
| B: does the scan refuse every text that lacks the needed text? | facts record, known once the search machine is built | `scan_proves_needed`, from K262 |
| C: was a count loosened? | facts record, under that name | read raw as `prefilter_collapsed` |
| whose search stands for the test in front? | argument of the LOCATE and NEXT rows | `req_proving_scan`, K249; a forgotten field says "NEXT's" |
| what form is the machine? | the list of forms | a yes/no, `island` |

Over the 1,394 corpus patterns with a scan in front of the backtracking engine: A yes, B yes 816; A no, **B yes** 561; A no, B no 17. How the scan was made decides neither.

**What K262's branch did already:** B with its owner, asked of the machine; A; the bug; where the test stands; four sabotage rows, a test file and a sweep. **Left for this phase:** the tie of 2.3, the step "search machine built" in the record with the two hand-written guards moved onto it, C by name, K249's question in the same place, the forms, the listing, and a test for each reader.

**2026-12-26 (lane joinphase1, R-1):** the table below was taken on lane/k262, which was set aside. On main no choice asks B; asked where the table has it, 42 corpus patterns would move. B is built for the two listings alone.

**The readers.** A wrong answer was planted in one reader at a time on 4debcc6e8 (`readers.out`). "Corpus": 6,232 patterns that compile. "Hunt": 1,540 patterns made up for this. Shown is the plant that a wrong asker would really make: the other fact.

| reader | asks | planted | corpus | K262's 13 | hunt | a witness |
|---|---|---|---|---|---|---|
| one attempt drops the test | B | A | 42 | 2 | 354 | `^(?=(a))*a$` |
| `dominated` drops the test | B | A | **0** | **0** | 62 | `(?>(ab)\|a)c$` (new) |
| where the test stands | B | A | 0 | 0 | 0 | **none can exist**: see below. With "always yes" planted: 10 of the 13 |
| the VM's window end | A | B | 561 | 2 | 1,046 | `a++a` |
| `cand_project` | A | B | 561 | 2 | 1,046 | `a++a` |
| first jump, the `\G` line | A | B | 2 | 0 | 112 | `(?>\Ga\|b)c` |
| cover's condition C4 | A | always yes | **0** | **0** | **0** | **none found**: see below |
| end marks | C | anything loosened | **0** | **0** | 36 | `(?>(a)\|b\n?)$` (new) |
| size retry of the collapse | C | anything loosened | 1 | 0 | 0 | one long date pattern of the corpus |
| first jump | C | anything loosened | 64 | 1 | 183 | `z(?=(a))` |
| where the test stands, second line | C | anything loosened | 0 | 7 | 126 | `^([a-z]+)+@(?=(@))` |
| whose search stands for the test | K249's | always "yes" | 414 | 0 | 47 | `x\G` |

- **Where the test stands, asked with A:** where B says yes, the test has already been dropped, and there is nothing to place. So this wrong question cannot show, and the builder says so in the test.
- **Cover's C4:** another condition of the same row (a DFA finisher) stands in front of it and implies it. It can be seen only with that tie cut. The builder reports it, or deletes C4 with that reason.
- **Seven DFA patterns also record a loosening,** e.g. `(?>a\b)c` (`seven.out`). A reader that takes "loosened" for "a VM artifact" is wrong on them.
- **They read text only:** the `--emit-ir` listing, the size warning, the stamp `RX_VM_PREFILTER_LANG`. The listing says "exact" of a scan that lost a lookaround; it will print A and B. The stamp's own spec text speaks of the count only, so it is true and does **not** change; changing it would be an abi step.
- **About another machine, not readers of these facts** (by reading): `dfamemo.c`, a checker's body; `lmwalk.c`, the walk's prefix.
- **Output:** compiled patterns do not move. The listing's text does, and the spec with it.
- **Stop here and:** the class of K262 and K249 has one owner, and a new row that does not answer does not build.

### Phase 4: pairs that cannot stand together. Trigger: a tie is to be cut

Striking rows made the compiler refuse with an internal error on 2,073 patterns (the match-here row left alone). Four clashes account for nearly all:

| clash | patterns |
|---|---|
| a window search that needs its landing state set, with a next step that does not set it | 826 |
| the test in front, kept, with a kit reply that verifies nothing in it | 1,099 |
| the same, ahead of the window or backward search | 907 |
| a one-byte proof on a row that is not a byte search | 63 |

None is reachable today, as far as was tried: 60 of these patterns, every pair of 14 public flags, 6,300 compiles, no internal error. K186 was one of the first kind, reached by a test lever. Until a tie is cut the phase protects against nothing that can happen, so it waits.

- **Does:** each side states what it needs and what it leaves. The writers' refusals stay as the last guard.
- **Gives:** a test-build listing, `pattern, path, why not`, and the strike sweep as a check that runs on a sample. This is the owner's "find all possible paths", for people to read.
- **Stop here and:** cutting a tie is a change with a list of what it lets in.

### Phase 6: the masks and the check

Steps T1 and T4 of the ties note as they stand, with N3: 34 of the 57 `.routes` masks are derived; `pred-memchr` and `all` wait for a word. The three compares by row pointer and the one by row name go too. The check reads every function that names an engine and wants a reason.
It comes last because before phases 1 and 3 its list would hold what they delete.

## 5. What of the join is never built

The owner called the join on data the gold standard. **At the end of this plan five of the 15 data are answers in one place. The other ten stay as they are.** The end state is smaller than its name:

- **No engine is chosen by matching needs against gives.** `select_engine.c` keeps its rows. The groups value lets one more engine take a seat; nothing computes the seat.
- **For what the pattern decides, no pairs of "needs" and "gives" are derived.** A row still asks its question in its own condition; what changes is that the question has one owner.
- **Whole paths are not compared, and nothing is priced** (3.6).

| datum | what happens |
|---|---|
| 9 what was widened, 15 what the search proves, 13 which machine exists | phase 1 |
| 14 who fills the groups | captures units U4c to U4d-iii |
| 8 text for this host is written | phase 6 |
| 1 to 6 lower bound, candidate, start, start and end, set of ends, place of the word | stay: already typed in the table (`.hands`), and the table checks itself |
| 7 who asks | stays: done by captures unit U4a |
| 10 a call may give up | stays until a second engine can give up |
| 11 one start or many | stays: a field exists; its one compare by name goes in phase 6 |
| 12 can match nothing | stays: one accessor, and its readers want growth measured, not a new form |
| the prices in 15 (lines 35, 36) | not a refactor: D186 |

I think that is right: the ten have one owner each today, and rewriting them would move no pattern and stop no bug of section 6. **What would reopen it:** a bug or a new engine that has to touch the same one of them in three places.
Phases 3 and 4 are about no single datum of the list. They came out of the measurements.

## 6. What it would have caught

The month's bugs are K164 to K262, 99 entries. 65 are about compile time and memory, the analyzer, readers of files, limits and figures, or tools: not listed. The other 34 are in `bugs.tsv`, judged by reading their entries; ten were judged again by r375, whose verdicts are taken over here.

| verdict | bugs |
|---|---|
| **prevented** (1) | K177 (phase 3): the cell "DFA engine, text too large" would have been empty |
| **shown** (7) | K179, K207 (phase 3): the proof asked of a limit that "every way of compiling meets" fails. K244 (phase 3), in part. K262, K249 (phase 1): the listing says "proves the needed text: no" beside "test dropped". K199 (phase 1): the attempt scan was taken to prove absence. K186 (phase 4): the sweep reaches it |
| **neither** (26) | K175, K176, K178, K180, K181, K182, K184, K188, K189, K190, K192, K195, K201, K202, K214, K224, K228, K233, K235, K237, K238, K242, K243, K245, K258, K261 |

- Revision 1 said 3, 6 and 25. K177 and K179 were credited to a cell that would have been filled. K188 is shown by the groups value, which now belongs to the captures work, so it is not counted here. K180 was asked of the wrong attempt.
- K262 is "shown" and not "prevented": its line read a real fact, the wrong one. A person had to see that there are two facts. Phase 1 prevents the *next* reader from having only one to ask for.
- K261 is "neither": its fact counted states that no text can reach.
- Every wrong answer in the list (K182, K214, K242, K243, K245, K258) is "neither". They are in the emitted code or in where a start may lie, not in how one choice depends on another.

## 7. Risks, and how each phase is shown safe

**R1. Byte identity cannot see a wrong asker** (r356 F7). Shown in section 4: `dominated` asked with the wrong fact, and the end marks, move no artifact of the corpus.
So each phase adds a test build in which the new fact can be forced to the other answer, one reader at a time. For each reader the test holds a pattern whose artifact or answer must move. **A reader for which no such pattern exists is named with the reason, not passed.** Phase 1 has its witnesses in the table above; two readers have none.

| risk | what holds it |
|---|---|
| R2. A restated condition asks a slightly different bit | one reader at a time; before the old question is deleted, both are asked over the corpus and any difference stops the lane |
| R3. An answer is filled in with a guess to make it compile | an answer that is a function has a sabotage row; a plain yes or no carries a reason; "every way meets it" carries a witness; the critic round reads them |
| R4. Sabotage rows lose their place and stay silent | the anchor check at commit, and the matrix run for the rows re-aimed |
| R5. The table grows into a second mechanism beside `cand_rows[]` | the answers are arguments of the rows there (2.3), and facts of the record there is; no second walk is written |
| R6. The refactor stalls half done | every phase deletes what it replaces in the same change; the readers left are the ones listed here |
| R7. It collides with K262, captures step 4 or the `^` work | phase 1 waits for K262 and rewrites one line of each row, so it lands alone; phase 3 touches neither's lines |
| R8. A lowering forgets to record that it loosened something | no build stop (2.2); its row `erase` and the answer tests, as today |

For every phase: byte identity over the corpus and the realistic list in both encodings, the wrong-asker test, a critic round before the build and before landing. No timing, because no choice moves. If phase 3 finds a hole, only patterns refused today change.

## 8. Standing questions

1. **Measurement regime.** Instructions of find-all on three generated 8 KB texts, gcc -O2, this box, scalar code; r375 added 64 KB texts and short calls for 69 patterns. Compile times are CPU time of one build each. Another regime can change *which* path is cheapest, and so the 33; it does not touch the recommendation, which moves no choice.
2. **Independent control.** Paths are the compiler's own output, so the path count has no outside control; a path the strikes cannot reach is not counted, which makes it a floor. Answers were compared between paths, not with libpcre2. The population is `recount.py`'s, counted by itself (6,760). The reader plants ran on K262's branch, not on main; "no witness found" is a search of 7,785 patterns, not a proof, except where a reason is given.
3. **What moves on regeneration.** No table is generated and no number here is read by the compiler. Phase 1 changes listing text, so the spec moves with it; whether that is an abi event is the design's to settle.

## 9. Evidence

| file | what |
|---|---|
| `probe.diff`, `paths.py`, `stats.out` | rows struck; paths, build times, retries. **Build the compiler with `PCREC_CAND_TRACE` defined**; without it every pattern shows one path, and no error |
| `order.py`, `order.out` | today's order as a ranking of whole paths |
| `price.py`, `drv.c`, `steps.py`, `steps.out` | paths built and run; slot by slot against whole |
| `prices.py`, `prices.out` | the three rules of 3.3 |
| `plans.py`, `plans.out` | the probe equals main; five ways to ask for an engine; compile time |
| `facts.diff`, `facts.py`, `facts.out` | the scan's two facts, who fills the groups (on 47f5f30aa) |
| `readers.diff`, `readers.py`, `readers.out`, `seven.out` | a wrong answer in one reader at a time (on 4debcc6e8); the tied table writes the same C |
| `realtable.py`, `realtable.out` | the answers tied to the real `cand_rows[]`, and what forgetting does |
| `holes.py`, `holes.out` | patterns refused for a limit that another choice compiles |
| `pairs.py`, `pairs.out` | the clashes of phase 4 |
| `form.c`, `form.out` | revision 1's model; `realtable.py` replaces it |
| `bugs.tsv` | the 34 bugs |

Each script's first lines give its command. The per-pattern files (about 20 MB) are not committed. The public-flag try of phase 4 was a one-off and is not kept.
