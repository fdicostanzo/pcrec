# The join on data, in phases that each pay: plan
STATUS: DRAFT, 2026-12-25, lane joinplan. Not reviewed. NO BUILD GO; nothing under `src/` was changed.
TREE: c099031a8. K262's branch was read and probed at 47f5f30aa; it is not merged.
REQUIREMENTS: D234 and addenda 1 and 2, D186, D158, D203 (decisions.md); `choice_ties_arch.md` with its corrections N1 to N5; review r370; `dfa_engine/fixcap_design.md` section 4
EVIDENCE: `docs/dev/lanes/joinplan_evidence/`; section 9 says what each file is

**The owner's order (D234 addendum 2):** "The join on data is the gold standard and the others are concessions to coding efficiency. But I don't want to spend a month refactoring before anything comes of it. Perhaps there is a plan where this comes in phases and each phase provides value."

**The answer in short**

1. **Six phases, each lands alone.** The first is "what does the scan prove". It can start when K262's fix is merged.
2. **The choice is made slot by slot, among what is possible.** Main leaned to comparing whole paths. The measurement does not support building that: over 489 patterns, slot by slot lost more than 10 % against the best whole path on 2.
3. **Today's order is not a ranking of whole paths.** 18 options say yes only once another option is taken away. Those answers have to become data before any algorithm can be trusted with them.
4. **What costs speed is today's fixed order, not the algorithm.** On 33 of the 489, another path that exists today is over 10 % cheaper. That is pricing work under D186, and no phase here does it.
5. **The plan is not a bug cure.** Of 34 bugs of the month about a search, a choice or a refusal, the phases would have prevented 3, shown 6 and done nothing for 25.

Numbers are RUN unless "by reading" stands beside them. Line counts of code to come are estimates by reading.

## 1. Goals

In priority order on conflict.

| # | goal | who benefits | measured by |
|---|---|---|---|
| G1 | no answer, give-up or speed changes because a choice was restated | users | artifacts moved by a phase: 0, over the corpus in both encodings; any phase that moves text says so here |
| G2 | each phase is worth having if the next one never comes | the owner | each phase names a bug class closed, code deleted, or a listing; one that can name none is dropped |
| G3 | an option that does not answer a question cannot be built | the next engine lane | a planted missing answer: does not compile (section 2) |
| G4 | a reader who asks the wrong question is seen | the next engine lane | for each reader moved, a planted wrong question goes red; readers with no such test: 0 |

Non-goals: untying a choice; new prices; a faster search; a new engine; comparing whole paths.

## 2. The form

A table has one line for each option and one cell for each question. A cell is one of four things:

| cell | meaning | example |
|---|---|---|
| `YES`, `NO` | true for every pattern | the backtracking engine may give up: yes |
| `ASK(f)` | `f` looks at the pattern | which groups does the DFA fill: none, or those at a fixed place |
| `ONCE(machine, f)` | not known until that machine is built; then `f` | does the scan prove the needed text: once the search machine is built |

- **Who answers:** the function in the cell. It is the only place that knows how that option comes by the datum.
- **Where it is recorded:** in the attempt's record (`Job`), beside the engine verdict, so a retry starts clean. The value set has a zero that means "not asked yet"; `EngineFit.caps_verdict` already does this, and a reader that finds zero stops with an internal error.
- **Not known yet:** a reader that asks before the machine stands gets an internal error naming the machine, never a guess.
- **An empty cell stops the build.** The table is written as `OPTION(name, cell, cell, ...)` with a fixed number of arguments. Tried with gcc (`form.c`): a new option with a cell left out, a new question the old options do not answer, and a cell left blank all fail to compile.

What it cannot stop: a cell with a wrong answer. Only a run finds that.

**The machinery is only used for questions on which options really differ.** Two of the 15 data need the table at once (what the scan proves, who fills the groups). The others keep the forms they have (section 5).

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

489 patterns, at most 24 paths each, 3,634 programs built and run. Cost: instructions for find-all on three generated texts of 8 KB; the figure is the geometric mean against today's path. Slot by slot means: take the slots in order, and in each keep the row whose cheapest-known completion, today's, costs least.

| | over 2 % | over 10 % | worst |
|---|---|---|---|
| slot by slot loses to the best whole path | 7 | 2 | 1.79 times |
| today's order loses to the best whole path | 76 | 33 | below |

- The two patterns where slot by slot loses over 10 %: `(?>(?<*a|bc)z)` and `ab\d?c(?=de)`.
- Today's worst on a pattern that can match: `(?<=(?>ab))c`, 6 to 22 times the instructions of a path with the simplest retry. The largest ratio of all is on `((?=(a))z)`, which can never match; it says nothing.
- On 28 patterns a path that is over 10 % cheaper loses on none of the three texts.
- **These are leads, not decisions.** Instructions are not time, and a library `memchr` counts few of them. The texts are generated. D186 asks evidence in each regime.
- All paths of a pattern gave the same answers, with one exception that is a give-up: `((?<=(?2)))(a(?=(?1)))` gives up on `a` when the VM's start table is struck, and answers "no match" today. The table keeps a give-up away, and no condition says so. The same class as K262.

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
- **Can go (by reading):** nine hand-written tests of the kind "did the failed attempt use this, and is it not off already?" (137 lines with the rest of the `fit_*_applies` family; about 60 of them), and the separate record of the last size drop. Each choice that can be dropped would name its own way back.

### 3.6 Recommendation

1. **Strike what is impossible.** Impossible means: the option cannot give what the next one needs, the text is not written, or the machine does not exist. Slower is never a reason here.
2. **Walk the slots in the table's order and take the first row left.** That is today's choice, so nothing moves.
3. **A late "no" strikes one option and the attempt starts again,** as today.
4. **Whole paths are listed for people and tests, not compared by the compiler.**

This departs from main's leaning on one point: whole paths are not compared. It would need a price for every pair of rows, and 3.3 shows it would gain over slot by slot on about one pattern in 70.
**Reopen it when** measured prices exist and slot by slot loses over 10 % on a pattern and text someone runs; or for the choice of the *engine*, which 3.3 did not price.

## 4. The phases

| | phase | what it gives by itself | new / deleted lines, about | sabotage rows that name its code | output moves? |
|---|---|---|---|---|---|
| 1 | what does the scan prove | one owner for K262's and K249's question; two false sentences in listings corrected; a line that says what was asked | 150 / 50 | 28 | listing text only |
| 2 | who fills the groups | captures step 4 gets its seat, and a test that sees a wrong asker | 120 / 40 | 31 | no |
| 3 | every choice names its way back | closes the class of K177, K179, K244: a legal pattern refused because nobody wrote the retry | 100 / 80 | 16 | no, unless it finds a hole |
| 4 | pairs that cannot stand together | a listing of every path with the reason against each; the sweep that finds such clashes | 250 / 30 | 13 | no |
| 5 | not known yet | a fact asked before its machine exists stops the compile | 100 / 40 | 15 | no |
| 6 | the masks go, and the check that keeps new ties out | 34 hand-kept masks deleted | 240 / 60 | 28 | no |

Sabotage rows were counted by function name (phase 6: anchored inside the table, from the ties note). They are floors; a phase re-aims those whose text it moves.
For scale: the code of K262's fix, 142 added lines, was written and tried by its lane in 26 minutes today. The test suites and critic rounds come on top and are not estimated here.

### Phase 1: what does the scan prove

**The datum** is two facts, found by lane k262: (A) the scan's span is the match's; (B) the scan refuses every text that lacks the needed text. How the scan was made decides neither. Over the 1,394 patterns with a scan in front of the backtracking engine:

| loosened? | span is the match's | proves the needed text | patterns |
|---|---|---|---|
| no | yes | yes | 816 |
| yes | no | **yes** | 561 |
| yes | no | **no** | 17 |

- **All readers:** the test dropped for one attempt and for a search that "stands for" it; the first jump; the clamped and exact retries; the end marks; the window search's and the landmark walk's conditions; the memo; both writers of the listing (`choice_ties_arch.md` lines 6, 7, 9, 10, 17, 18, 27, 31, 32, 43, 44). Three of them ask "was a count loosened?" on purpose (the size retry twice, and the jump by a ruling). They keep that question, under that name.
- **K249's question joins as a third cell:** which bytes does this way of searching look for? `req_proving_scan` answers it today for the landmark and character walks.
- **Deleted:** the direct reads of the two flags outside the owner; K262's helper becomes the cell.
- **The listing** `--emit-ir` says "exact" of a scan that lost a lookaround. It then prints both facts. That is caller-visible text, so the spec changes with it.
- **Check:** see section 7. Here it matters most: with B answered "yes" everywhere, which is K262's bug, **0 of the 6,232 artifacts move** (that lane's own new tests are not in the corpus counted). Swapping A for B moves 42, and B for A 508.
- **Starts after** K262 is merged. **Stop here and:** the class of K262 has one owner. The table exists, with a few lines and three cells.

### Phase 2: who fills the groups

**The datum:** none, fixed or moving; and by whom, for the search and for a caller at a position. The recorded verdict says today: of the 2,349 artifacts the VM finishes, 1,211 have moving groups, 581 only fixed ones, 72 dead ones and 485 none.

- **Readers:** lines 1, 2, 31, 33 and 42 of the ties, and the places `tdfa_arch.md` row 27 found reading "it is the DFA" as "no live groups": the lowering, the listing's reason, the group count handed to the entries, the compound's part, `cand_finish_of`, and two in the find-all table. 31 also asks phase 1's datum.
- **What it gives captures step 4:** its value has a place, and the wrong asker is seen before the split is built. It does **not** save step 4 any reading (N5).
- **Deleted:** the engine test in those places.
- **Order:** just before captures step U4d-ii, or inside it. If step 4 is ready first, it does not wait.
- **Stop here and:** a DFA that fills moving groups adds one line to one table, and the compiler names what it has not answered.

### Phase 3: every choice names its way back

**The datum:** for each thing the compiler may choose and may drop, the row of the retry list that drops it, or the word "never the cause of a refusal" with a reason.

- **Gives:** K177, K179, K207 and K244 were all legal patterns refused because a way back was missing. D158 calls that a defect. An option without the cell no longer compiles.
- **Touches** the 17 rows and nine tests of 3.5. The ties 7 and 45 are among them.
- **Limit:** it covers what is chosen in a table. A refusal raised before the list is reached (half of K207) needs its own rule: every size refusal names its label. K244's root, the class forms, is open and is not this phase's.
- **If it finds a hole,** that is a bug with its own number and its own change.
- **Stop here and:** the retry list is shorter and complete by construction.

### Phase 4: pairs that cannot stand together

Striking rows made the compiler refuse with an internal error on 2,073 patterns (the match-here row left alone). Four clashes account for nearly all:

| clash | patterns |
|---|---|
| a window search that needs its landing state set, with a next step that does not set it | 826 |
| the test in front, kept, with a kit reply that verifies nothing in it | 1,099 |
| the same, ahead of the window or backward search | 907 |
| a one-byte proof on a row that is not a byte search | 63 |

None is reachable today, as far as was tried: 60 of these patterns, every pair of 14 public flags, 6,300 compiles, no internal error. K186 was one of the first kind, reached by a test lever. They matter the day a tie is cut.

- **Does:** each side states what it needs and what it leaves. The writers' refusals stay as the last guard.
- **Gives:** a test-build listing, `pattern, path, why not`, and the strike sweep as a check that runs on a sample. This is the owner's "find all possible paths", for people to read.
- **Stop here and:** cutting a tie is a change with a list of what it lets in.

### Phase 5: not known yet

- **The datum:** which machine stands (tie lines 22, 32, 34, 39, 40), and at which step a fact is settled.
- **Gives:** the two hand-written "refuse until the machines are known" guards become the general one (register row 58), and an order mistake stops at the first compile. K261's second cause, and r356 F1 in the captures design, were such mistakes.
- **Weakest of the six.** If only five are built, leave this one out until a third fact needs a guard.

### Phase 6: the masks and the check

Steps T1 and T4 of the ties note as they stand, with N3: 34 of the 57 `.routes` masks are derived; `pred-memchr` and `all` wait for a word. The three compares by row pointer and the one by row name go too. The check reads every function that names an engine and wants a reason.
It comes last because before phases 1 to 3 its list would hold what they delete.

## 5. The 15 data: which are worth it

| datum | verdict |
|---|---|
| 9 what was widened, 15 what the search proves | phase 1 |
| 14 who fills the groups | phase 2 |
| 13 which machine exists | phase 5 |
| 8 text for this host is written | phase 6 |
| 1 to 6 lower bound, candidate, start, start and end, set of ends, place of the word | **not worth a phase.** Already typed in the table (`.hands`), and the table checks itself |
| 7 who asks | **done** by captures unit U4a; phase 2 adds the test that can see it wrong |
| 10 a call may give up | **not now.** One engine gives up. When a second one can, it is a cell |
| 11 one start or many | **not worth it.** A field exists; its one compare by name goes in phase 6 |
| 12 can match nothing | **not worth it.** One accessor, and its readers want growth measured, not a new form |
| the prices in 15 (lines 35, 36) | **not a refactor.** D186 |

Phases 3 and 4 are about no single datum of the list. They came out of the measurements.

## 6. What it would have caught

The month's bugs are K164 to K262, 99 entries. 65 are about compile time and memory, the analyzer, readers of files, limits and figures, or tools: neither, and not listed. The other 34 are in `bugs.tsv`, judged by reading their entries.

| verdict | bugs |
|---|---|
| **prevented** (3) | K177, K179 (phase 3): a size refusal with no way back to the other engine. K188 (phase 2): a text that named a cause from the engine |
| **shown** (6) | K262, K249 (phase 1): the listing would say "proves the needed text: no" beside "test dropped". K186 (phase 4): the sweep reaches it. K207, K244 (phase 3): the missing way back is an empty cell, for part of each. K180 (phase 2): one half of it is K188 |
| **neither** (25) | K175, K176, K178, K181, K182, K184, K189, K190, K192, K195, K199, K201, K202, K214, K224, K228, K233, K235, K237, K238, K242, K243, K245, K258, K261 |

- K262 is "shown" and not "prevented": its line read a real fact, the wrong one. A person had to see that there are two facts. Phase 1 prevents the *next* reader from having only one to ask for.
- K261 is "neither": its fact counted states that no text can reach. Phase 5 touches only its second cause.
- Every wrong answer in the list (K182, K214, K242, K243, K245, K258) is "neither". They are in the emitted code or in where a start may lie, not in how one choice depends on another.

## 7. Risks, and how each phase is shown safe

**R1. Byte identity cannot see a wrong asker** (r356 F7). Shown in section 4: K262's own mistake, put back on its fixed branch, moves no artifact of the corpus.
So each phase adds a test build in which the new fact can be forced to the other answer, one reader at a time. For each reader the test holds a pattern whose artifact or answer must move. **A reader for which no such pattern can be found is reported, not passed.** For phase 1 the 17 patterns, and those of K262's tests, are the start.

| risk | what holds it |
|---|---|
| R2. A restated condition asks a slightly different bit | one reader at a time; before the old question is deleted, both are asked over the corpus and any difference stops the lane |
| R3. A cell is filled in with a guess to make it compile | a cell's function has a sabotage row; `YES` and `NO` carry a reason in the table; the critic round reads the cells |
| R4. Sabotage rows lose their place and stay silent | the anchor check at commit, and the matrix run for the rows re-aimed |
| R5. The table grows into a second mechanism beside `cand_rows[]` | its cells hang on the rows there; no second walk is written |
| R6. The refactor stalls half done | every phase deletes what it replaces in the same change; the readers left are the ones listed here |
| R7. It collides with K262, captures step 4 or the `^` work | phase 1 waits for K262; phase 2 is timed with step 4; the others touch neither's lines except `cand_rows[]` |

For every phase: byte identity over the corpus and the realistic list in both encodings, the wrong-asker test, a critic round before the build and before landing. No timing, because no choice moves.

## 8. Standing questions

1. **Measurement regime.** Instructions of find-all on three generated 8 KB texts, gcc -O2, this box, scalar code; compile times are CPU time of one build each. Another regime can change *which* path is cheapest, and so the 33. It would flip the recommendation of 3.6 only if rows began to depend on each other's cost, which short calls (latency) might do: not measured.
2. **Independent control.** Paths are the compiler's own output, so the path count has no outside control; a path the strikes cannot reach is not counted, which makes it a floor. Answers were compared between paths, not with libpcre2. The population is `recount.py`'s, counted by itself (6,760). The wrong-question swaps were run on K262's branch, not on main.
3. **What moves on regeneration.** No table is generated and no number here is read by the compiler. Phase 1 changes listing text, so the spec moves with it; whether that is an abi event is the design's to settle.

## 9. Evidence

| file | what |
|---|---|
| `probe.diff`, `paths.py`, `stats.out` | rows struck; paths, build times, retries |
| `order.py`, `order.out` | today's order as a ranking of whole paths |
| `price.py`, `drv.c`, `steps.py`, `steps.out` | paths built and run; slot by slot against whole |
| `plans.py`, `plans.out` | the probe equals main; five ways to ask for an engine; compile time |
| `facts.diff`, `facts.py`, `facts.out` | the scan's two facts, who fills the groups, the swaps (on lane/k262) |
| `pairs.py`, `pairs.out` | the clashes of phase 4 |
| `form.c`, `form.out` | an empty cell stops the build |
| `bugs.tsv` | the 34 bugs |

Each script's first lines give its command. The per-pattern files (about 20 MB) are not committed. The public-flag try of phase 4 was a one-off and is not kept.
