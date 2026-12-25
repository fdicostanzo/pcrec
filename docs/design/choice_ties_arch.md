# A choice depends on the data it needs, not on the method that made it: architecture note
STATUS: DRAFT, revision 2, 2026-12-25, lane tiearch2, after review r370 (findings F1 to F11, all accepted). Not re-checked. No build go; nothing under `src/` was changed.
FORM: full   (trigger: 88 existing ties, 20 site-map rows; mechanisms added: none new in kind, see "The general form")
TREE: T = d44fb7398 (`src/` is unchanged at the branch's merge of main, 8df88f76e)
REQUIREMENTS: D234 and its addendum 1, D233, D208 addenda 9 and 10, D186, D158 (decisions.md); K262; [CHOICE-TIES]; `docs/dev/lanes/choiceties_report.md` and `choiceties_evidence/ties.tsv`; `lane/findwhy:docs/dev/lanes/findwhy_report.md`
REVIEW: `docs/dev/reviews/2026-12-25-r370-choiceties-arch.md`
REGISTER READ: `docs/dev/guide/architecture.md` register @T, `docs/design/stream/roadmap.md` areas @T

**The question.** A "tie" is a place where the compiler decides one thing by looking at which method was chosen for another. 88 are listed; the list is not complete (S19, S20).
What shape lets a choice depend on the data it needs, so that a new method that makes the same data is served without visiting every tie?

**The answer in short.**

1. **Three roads were put in their best form and scored by one rule. The score does not choose between them** (section 3). Of the 88, 47 ask for something the method alone decides, 29 for something the *pattern* decides, 12 stay with a written reason.
   No list of methods can hold the 29: every road needs a question there. 36 of the 47 are masks that repeat what the tree already says. So the roads differ on **11 conditions**.
2. **Where the owner's list and the join are the same thing:** a group named after what its members hand on ("finishers that take start and end") *is* the join. For those 11 it does not matter which one is written.
3. **What does differ** is where a method's answers stand, and what happens when one is forgotten (section 3).
4. **A tie can be judged fine and be wrong.** K262: a condition that our own list called needed and still true asks how a scan was made, not whether it finds too much. The search gives up where the answer is "no match".
5. **Allowed by data is not the same as built.** The window search in front of the VM is stopped in three places, not one (section 5).
6. **Leaning:** delete the masks that repeat, put the conditions in one kind of table, give each datum one question. A method states its answers in one row when a second finisher exists. Captures step 4 (U4d) waits for none of it.

Counts are judgments by reading, one per tie, by two readers; `forms.py` only adds them up. What was run and what was only read is said at each place.

## Corrections after the re-check of revision 2 (main, 2026-12-25; these win over the text below)

- N1. Lines 31 and 33 also ask `groups` (who fills the groups), and 33 also asks `widened`. A DFA that fills moving groups changes at least FOUR conditions, not three: line 31 too (`(?:(a)|b)c` takes `cover` with `--no-captures`). See `tdfa_arch.md` row 27.
- N2. Lines 25 and 26 ask what the PATTERN decides: 45 / 31 / 12, not 47 / 29 / 12. Lines 24 and 51 are not conditions. The roads differ on at most six conditions (5, 14, 16, 33, 37, 38); only 5 and 33 still name an engine.
- N3. 34 masks repeat what the tree says; `pred-memchr` and `all` differ and need a new word first.
- N4. The join's event is the START of the design of the DFA that fills moving groups, not "a second method gives the same fact" (true since captures unit U4c). The first datum built is "who fills the groups, and which kinds: none, fixed, moving"; lines 1, 2, 31, 33 and 42 ask it.
- N5. "17 against 13" compares lines with facts: no reading is shown to be saved. A group list that must name every method as in or out stops the build as an empty cell of the join does.

## Goals served

This note's goals, in priority order on conflict:

| # | goal | who benefits | measured by |
|---|---|---|---|
| G1 | a new method is judged by its data, not against every tie | the owner, the next engine lane | lines to read for a DFA with moving groups: 17 today, at most 13 after |
| G2 | every tie that stays says why | whoever reads the code next | ties with no stated reason: 32 today, 0 |
| G3 | no pattern gets slower or changes its answer because a tie was *restated* | users | emitted bytes moved by the restating steps: 0 |
| G4 | a new method tie cannot come in unseen | main | the check fails on each of its planted ties |

Non-goals: a faster search (untying permits one, a later step writes it); a general cost model (D186, pricing deferred); one engine.

Tier-1 goals: clear module lines and "one question, one primitive" (served), small units of focus (served), notice siblings of a decision family (served). Traded against: nothing.

## Requirements read

The owner's words, exact (D234): "Also, my concern with your description suggests deeper paths in the logic: A follows B follows C. So changing C means losing A.
Many of these components should be individually examined and not tied to some path."

Addendum 1: "For the tie work, I'd like to look for an architectural fix. I suspect a bunch of these are structured in procedural code. I don't want to specify method, but a data driven method might be better.
Even the ones that are ok today might not be good tomorrow. Also, the ones that depend on others should depend on that data, not that method. Dfa captures show it's not the method that produces the data (captured in this case)"

His option: "An option is to maintain a method tie but change it to many-to-many so if a new method satisfies, it can be added."

D233: "When timings show a loss for some method, study the artifact to learn exactly why the loss occurs." D208 addendum 9: captures step 4 is built switched off, then the search choice is mended for every pattern,
then the switching question; the mend has no build go. D208 addendum 10: only the backward pass's floor of the `^` design has a go.
K262 (open, lane k262): the worked example of this note, section 1.

Vocabulary. A **hand** is what a way of finding a start gives (`CT_*`: a lower bound, an upper bound, a candidate, a verdict, a hit of a needed word, a start, a set of ends). A **route** is
one of three hosts whose loop the text is written into (`DFA`, `ATTEMPT`, `VM`). A **finisher** is who confirms the match and reports it. A **row** is one method in a declared table.
A **datum** is one entry of the list in section 1; the stream roadmap has the same thing as a field of the seam's card (`accepts`, `offers`, `demands`, `proves`), which has no type in the tree at T.

REQ-OPEN: none. Whether an untied search needs a price first is answered: D186 asks evidence per regime for every choice change, and no regime may lose (the question `untie-price` is withdrawn).

Rulings crossed: none. Relied on: D124 (organize by the question; "the engine appears only as a ROW PREDICATE and a CONSUMER HOOK"; an engine-local copy of a shared decision is a defect),
D153 (remodel first), D156 (LOCATE x FINISH), D158 (an optimization never turns an answer into a give-up: the reason behind four ties), D185 (steps ride along), D186 (a choice change is a row with evidence; no regime loses),
D122 and D163 (one kit; a split is composed from parts). "Revisit when" triggers of D122, D124, D156, D163, D185 and D186 were read: none is met by this note. D156's (a result no typed hand can express) is not met: every position the ties ask for fits a hand that exists.

## 1. The data

The closed list: **15 data**. For 8 the method alone gives the answer; for 7 the pattern or the compile does.

| # | datum | decided by | who needs it (lines of `forms.tsv`) | stated today? |
|---|---|---|---|---|
| 1 | no match starts before here | method | 16 | typed hand `LOWER` |
| 2 | a place where a match may start | method | 23, 38, the 6 retry masks | typed hand `CAND` |
| 3 | the exact start | method | 33, 51 | typed hand `START` |
| 4 | start and exact end | method | 5, 31, 37, the RECOVER and FINISH masks | the start is typed; the end is **implied** by it |
| 5 | a set of possible ends | method | 41 | typed hand `ENDSET` |
| 6 | the place of a needed word | method | 14, 19, 26 | typed hand `HIT` |
| 7 | who is asking (the search, or a caller at a position) | method | 18 | typed, `CAND_ASK_*` (U4a) |
| 8 | text for this host is written | method | 24, 25, 33, the NEXT, LOCATE and BOUND masks | **twice**: the row's text hook, and the mask |
| 9 | **what was widened** | compile | 6, 7, 9, 10, 17, 18, 27, 31, 32, 43, 44 | recorded as bits (C-14); readers ask three other things instead |
| 10 | a call may give up, and where | pattern | 9, 12, 13, 47, 49 | half: `.contract` on 7 rows; of a finisher the code asks "is it the VM?" |
| 11 | one start tried, or many | pattern | 9, 19, 23, 29, 46, 49 | **yes**, a field (`.one`); line 46 compares the row's *name* |
| 12 | can match nothing | pattern | 6, 7, 20, 21 | an accessor |
| 13 | which machine exists | compile | 22, 32, 34, 39, 40 | flags (`anchored_ok`); line 40 builds by *who finishes* |
| 14 | who fills the groups | pattern | 1, 42 | **no**: read as "the engine is the VM" (U4c records whether the groups have fixed places) |
| 15 | what the search looks for, and what that proves | pattern | 10, 11, 12, 30, 50; the prices 35, 36 | fields; 35 is a list of row *names* |

Of the 40 conditions that carry a datum, 11 ask only for data 1 to 8 and 29 ask for one of 9 to 15.
The list can grow. One planned unit already wants "does every way to match pass a start anchor" (`caret_scan_design.md` RM-3, lane/caretdesign2), which feeds datum 11; the same design refuses "a look-behind that only the ordinary scan can host", which is datum 8. By reading.

**Datum 9 is a value, not a yes or no.** A scan put in front may be exact, or made to find more than the pattern: a repeat **count** was loosened, an **atomic group** was opened, a **lookaround** was left out (or a callout: a fourth bit exists). The tree records which.
Its readers ask three different things: `pcrec_cand_lang_exact` (nothing at all was widened), `fit.prefilter_collapsed` (a count was), or "is it the DFA". They differ on every scan that lost a lookaround or an atomic group.

**K262, a tie judged fine that was not** (line 9; run on the compiler at T). `^(?=([a-z]+)+@)a(?=(@))` on `a` repeated:

| text | 10 to 26 `a` | 30 `a` |
|---|---|---|
| with `^` | no match, but the time grows 12 to 16 times for 4 more letters: 13 ms at 22, 210 ms at 26 | **gives up (-2)** |
| without `^` | no match, under 0.01 ms | no match, under 0.01 ms |

The test "is there an `@` in the text at all?" answers at once. It is dropped where one start is tried and the scan in front is trusted as the proof of no match. The condition asks "was a count widened?". None was; a lookaround was left out, so the scan proves nothing about the `@`.
Our list had this line as *needed for a right answer* and *still true*. The reason was right. What it asked for was not.

**All readers must not move to one accessor.** Line 17 would lose a first jump that such scans have today (`REQ_HANDOFF 0` on the pattern without `^`). Each reader asks for the kind of widening it cannot stand. Lane k262 repairs line 9 with a sharper question still: does the scan's own language need the word?

**What the route word hides.** `CAND_ROUTE_VM` answers four questions: whose loop hosts the text, which machine exists, who finishes, who fills the groups. A DFA that fills moving groups, and captures step 4, each separate two of the four.

## 2. Three roads, each in its best form

All three start with the same two steps: the masks that repeat something are deleted, and every condition stands in one kind of table with its class (*soundness*, *fit*, *profit*) and its reason.

**(a) The owner's list, with named groups.** A choice lists what it works with, by groups: `window search: finishers that take start and end; because it reports both`. A group's members are listed once, beside the group. A single method can still be named, with its reason. Where the pattern decides, a test stands beside the pair, and it asks for the datum.
Strength: it reads as he put it, and it holds any reason, a price too. Weakness: a method missing from a group is silently not in it.

**(b) The join by data.** Each method states in its own row what it gives. Each choice states what it needs. The pairs are derived and printed. A pair named by hand is an exception with its reason.
Strength: a method's answers stand together, and an empty one can stop the build. Weakness: new columns on every giver, worth it only when there is more than one giver to tell apart.

**(c) One named question for each datum.** `takes_start_and_end()`, `may_give_up()`, `what_was_widened()`: one function each, called by every condition that needs it. No columns, no derived pairs.
Strength: the smallest step; most of the functions exist in part. Weakness: a question can go on giving its old answer about a new method, and the list of pairs is not printed.

**Where (a) and (b) are the same thing.** Data 1 to 8 depend on the method alone. A group named after one of them holds exactly the methods that state it. The list beside the group and the cell in the method's row are one fact, written on one side or the other.
A group called "the DFA and the backtracking engine" is not that: it names methods and says nothing of why.
Where they part: data 9 to 15. "Scans that find too much" is no set of methods, since the same scan is exact for one pattern and not for the next. There (a) needs a test beside the pair, and that test is (c).

**(c) is the first part of (b).** The questions are the same; (b) adds that the answer is read from the method's row.

## 3. The score

One rule for all three: what does the line have to ask?

| what the line asks | ties | of them conditions | (a) | (b) | (c) |
|---|---|---|---|---|---|
| something the method alone decides | 47 | 11 | a group | a cell in the method's row | a question |
| something the pattern decides | 29 | 29 | a test beside the pair, asking the datum | a question | a question |
| a reason that is not data | 12 | 11 | a pair with its reason | an exception with its reason | a condition with its reason |

Revision 1 printed 64, 77 and 41 "carried". That compared unlike things: (a) was charged for a test beside the pair and (b) was not, and (c) was charged for masks that need no join to go.

**Both readers**, on "can this line ask for its data?":

| | data | exception | only a price |
|---|---|---|---|
| this reader, revision 2 | 76 | 7 | 5 |
| second reader (r370, blind) | 74 | 4 | 10 |

They differ on 12 lines: 1, 2, 8, 12, 15, 17, 25, 26, 28, 43, 49, 57 (`forms.out`). None changes a road's score by more than its own line. Line 12, left open by r370, is settled by a run (section 5).
The 12 with a reason: 2 a step not switched on; 3, 4 the caller named an engine; 8 a callout with a scan in front; 17, 28 a ruling on where a call gives up; 57 a stamp's spelling; and the prices 15, 35, 36, 45, 48.
Of the 47 ties found needed for a right answer, 43 ask for data and 4 are exceptions with a rule behind them; none is a mere price.

**Four methods to come.** READ: lines someone must open and judge. EDIT: places that state something about the method (its own text, the same in every road, is not counted). PROVE: facts about the method that must be true, or an answer is wrong or a call gives up.

| new method | READ today | READ, any road | EDIT today | EDIT (a) | EDIT (b) | EDIT (c) | PROVE, any road |
|---|---|---|---|---|---|---|---|
| a DFA that fills moving groups | 17 | 13 | 3 (lines 1, 2, 42) | 1: it joins "fills groups" | 1 row, 10 cells | 1 answer | 10 |
| captures step 4 | 17 | 13 | 2 (2, 43), and at least 5 places that are no ties | the same | the same | the same | 10 |
| the window search, then the VM | 5 | 5 | 3 (31, 40, and the writer's refusal) | 1: "no price yet" goes | 1, the same | 1, the same | 4, and the price |
| an engine nobody planned | 59 | 16 | up to 59 | up to 12 groups | 1 row, 12 cells | 12 answers | 12 |

- READ after a road = the data those lines ask for, and the exceptions among them (10 + 3; 12 + 4; for the window search 4 and the writer's refusal). It is the same number in all three, because the questions are the same.
- The first row is small today because that DFA is a DFA artifact in its accepted note (`tdfa_arch.md`, "Stage 1's route": `fit.chosen` stays the DFA). 14 of the 17 lines keep a true answer, but somebody must check that they do.
- Captures step 4 has done its reading: `fixcap_design.md` §4.2 sorts every reader by who asks. No road saves it work. The five places are the accessor, two memo keys and the two writers of the `rev-end` tie.
- **PROVE is the same everywhere.** No road makes a new engine cheaper to prove.
- The EDIT columns are by reading and count places, not lines of code.

**What differs is the forgotten answer:**

| | a forgotten answer |
|---|---|
| (a) | the method is not in the group. For "may use" that is safe and slow. For a warning ("may give up") it is a wrong answer |
| (b) | an empty cell; the build can refuse it |
| (c) | the question gives its old answer. If it is a `switch` over the engines with no default, `gcc -Wall` warns and `make strict` stops, for a new *engine*; for a new method on an old engine nothing does |

So (b) pays from the second giver on. Today two finishers exist, and which one is asked is settled by U4a's argument.

## 4. Prices

Restating a tie moves nothing. *Removing* one lets a search compete where it never did, and today many win by being first. D186 asks evidence in every regime.

| kept apart today by | the choice that would need a price | what exists |
|---|---|---|
| who finishes | window search (`cover`) against the forward pass | findwhy, by counting, after the kit's loop mend: over 96 patterns 0.77 of the work on no match (16 of the 96 slower), about 0.83 on natural text (8 to 10 slower). Its timing is owed |
| who finishes | landmark walk | not a price: its text for a VM is **not written** (class *fit*); its margin's 10 bytes a hit are marked UNMEASURED |
| the loop | word, pair and byte searches in the VM's own loop | not written; one old figure against (0.6 of the speed where 80 % of the text is the byte) |
| the loop | the VM's start table; the DFA's narrowed start set | none, both marked UNMEASURED |
| widened scan | the clamped retry | one figure, another machine, mixed |
| can match nothing | a scan in front of such a pattern | **growth, not only a price** (below) |
| the test in front | the first jump | none; the re-jump has one |
| the backward search | `rev-end` against anything | none; serves a VM already |
| the engine | the DFA over the VM | none; D208 addendum 9 owns the question |
| BOUND's row | `one-attempt`, no test in front | none |

**Line 6 is also about growth.** With its condition opened, find-all over `n` letters `a`, millions of user instructions, the test program included:

| pattern | | n = 4,000 | 8,000 | 16,000 |
|---|---|---|---|---|
| `(?:(?>(a)\|a[^z]*)z)?`, scan widened | today | 21 | 43 | 84 |
| | opened | 69 | 234 | 855 |
| `(b)?`, scan exact | today / opened | 20 / 20 | 39 / 39 | 81 / 78 |

The widened scan reads to the end of the text at every step. Asking for datum 9 on line 6 keeps it out; the exact one stays linear.

Priced and calibrated: `adaptive-dense` and the kit's own window and presence choices. Until a figure exists the condition stays, in class *profit*, with the words "no price yet".
The kit's loop is mended before `cover` is untied (findwhy): untied first, 18 more searches would take the slow loop.

## 5. Allowed is not written

By the declared hands every way to locate has a taker on the DFA and on the VM (`join.py`). That says only that nothing is refused *by its positions*. Each pair was then opened in a borrowed compiler (`open.diff`, a lever for each condition) and its answers compared with today's artifact and with libpcre2: groups, eight starts a text, find-all.

| pair | opened | what happened |
|---|---|---|
| window search, then the VM | yes, 3 levers | **three conditions** say no. Line 31 opened: nothing moves, the machine it reads is not built (40). Both opened: the compiler refuses, because the writer asks for the row `report` by name (`emit_cover`, S19). All three opened: 6 patterns moved, 4,430 checks each, no difference |
| the same on a widened scan | yes, a 4th lever | answers equal, but `(?=([a-z]+)+@)a(?=(@))` gives up at 30 `a`, 42 ms at 22; today under 0.01 ms. Only half of cover's condition C4 (`erased`) holds it back |
| backward search, then the VM | used today | `(ab)$`, `(a)\z`: 2,909 checks each, no difference |
| a scan in front of a pattern that can match nothing | yes | 3 patterns, 2,909 checks each, no difference; growth, section 4 |
| landmark walk, then the VM | yes, 2 levers | **the compiler crashes** (signal 11) on both patterns: the text is not written |
| the DFA's search rows in the VM's own loop | yes | **the compiler crashes** on 4 of 4 patterns: the text is not written |
| a split with a VM part | yes, 2 levers | refused with an internal error: the parts are compiled for the DFA by name |
| a callout with a scan in front | yes | 2 patterns, with a function that passes and one that fails at odd places: 2,909 checks each, no difference from today. So "not built yet" is one condition. What a widened scan costs there was not tried |
| the VM's own start table stands for the test (line 12) | shown by leaving the test out | `(a)([a-z]+)+@\1` on 30 `a`: no match at once with the test, gives up without it. Safe only where the table's set *is* the needed byte. The source says so too (`pcrec_emit_vm_start_seek`) |
| back reference with a scan in front | no pair | refused by its own rule; such a pattern does jump to a needed word, in its loop too (`(a+)x\1`: `REQ_HANDOFF "unbounded"`, probe) |

By reading only: lines 15, 45 and 48; any effect of these pairs on `rx_match`.

So "allowed", "written" and "not slower" are three facts. The text hook states the second, and a mask is a second copy of it. Opening a *profit* line must be safe; landmark walk's line 33 is therefore class *fit*.

## 6. The check that keeps new method ties out

**Reads:** (i) every function under `src/` that names an engine, a route, a mask, a loop or a finisher, or picks a row out by its name or its function pointer; (ii) that every condition in a declared table names its datum, class and reason; (iii) where pairs are derived, the printed list, pinned, so a change shows in review.
Revision 1's pattern sees 188 lines and misses `s->route != CAND_ROUTE_VM`, which is tie 23's own line. The wider one sees **483 lines in 163 functions** (C-10), 57 of them the mask column, and three pointer compares (C-11) that no word list sees.

**The list is by function, with a reason and a count of lines. Additions are allowed, with a reason,** and show as a diff: U4d itself will add some. Writing text for a host is a reason; a decision is not. Model for the scan: `tests/core/flag_access_check.py` (it has no list; this one needs it).

**Cannot see:** an engine test behind an honest name (`fills_groups()` that returns "is it the VM"); a fact stored earlier from an engine test (`product.dfa`); a wrong value; an untrue reason. **It would not have seen K262:** that line reads a real fact, the wrong one. Only a run finds those.
Partial answer to the first: over the test patterns, print each question whose answer never differs from one engine's identity. It is a report to read, not a pass or fail.

**Shown to fail** by planting, in a borrowed copy: an engine test in a condition; `s->route ==` in a condition; a row-name compare; a function-pointer compare; a mask that differs from its hook; a condition with no datum; an addition with no reason. And a floor on the functions seen, so that a scan which read nothing fails (K35).

## Site map

Commands: `sh docs/dev/lanes/tiearch_evidence/sites.sh REPO`; output `sites.out`. Counts from a list of names are floors.

| # | site | command | today | class | rule |
|---|---|---|---|---|---|
| S1 | `cand_rows[]`, `cand_nodes[]`, emit_dfa.c | C-4, `join.py` | positions and machines declared; data 9 to 15 partly | WIDEN, on the trigger only | a shape states the inputs it covers |
| S2 | `.routes` of 57 rows | `masks.py`, C-12 | 20 all routes; 28 repeat a hook or take cell; 6 repeat their slot's own routes (RETRY); 2 differ; 1 is a stamp | SHARED | one question, one primitive |
| S3 | `pred-memchr`, `all`, and `composite` on the VM | `masks.tsv` | text written by the loop, not through the row's hook | WIDEN | act through the row |
| S4 | `cover_conj[]` known.c | C-4, C-8 | 14 conditions, private type; one asks who finishes | SHARED | declared tables |
| S5 | `lmwalk_conj[]`, `lm_next_declines[]` lmwalk.c | C-3, C-4 | 10 conditions; a list of row names | SHARED | act through the row |
| S6 | `split_conj[]` compound.c | C-3, C-4 | 6 conditions, private type; one compares a row's name | SHARED | act through the row |
| S7 | `revend_forms[]` emit_dfa.c | C-4 | 5 rows, private type | SHARED | declared tables |
| S8 | `cand_route_of`, `cand_finish_of`, `pcrec_cand_finisher_dfa` | C-1 | one word for four questions | ACCESSOR | an accessor answers a question the caller has |
| S9 | presence, first and next conditions, emit_dfa.c | forms.tsv 9-26 | hand-written functions, method names among them | ACCESSOR | one question, one primitive |
| S10 | readers of "widened" | forms.tsv, C-14 | three different questions for one recorded value | ACCESSOR | same |
| S11 | `analyses[]`, `pf_admits[]` select_engine.c | C-4 | tables already; `pf_admits` asks "can match empty" for "would not narrow" | ROW | declared tables |
| S12 | the engine verdict's 39 readers | C-2 | `fit.chosen` read for its by-products | ACCESSOR | register row 2 |
| S13 | `build_anchored_dfa` compile.c | C-7 | built when a *finisher* needs it; two searches read it too | WIDEN | S1's `needs` covers finishers only |
| S14 | lowering picks, compile.c | forms.tsv 43-45 | "exact" asked as "is it the DFA" | ACCESSOR | one question, one primitive |
| S15 | `iter_retry_rows[]` emit_iter.c | C-2, C-4 | keyed on the engine; means "who fills the groups" | ACCESSOR | roadmap A-ENTRY, X15 |
| S16 | `site_kinds[]` emit_dfa.c | C-4 | a table; it translates into the kit's own words | AS-IS | changing them is a kit event |
| S17 | the table self-check (trace build) | by reading | checks hands, cycles, takes | ROW | the masks' rule joins it |
| S18 | the memo keys of S4 and S5 | C-2 | keyed on the engine chosen | AS-IS here: U4d moves them | must key on what the conditions read |
| S19 | refusals inside the writers: `emit_cover`, the landmark walk, `emit_rev_end`, the handoff asserts, `pcrec_cand_finish_vm` and others | `missed.tsv`, by reading | at least 15 read; each forbids a pair, some by naming a row (`report`, `verify-at`). One is the third condition of section 5 | ACCESSOR for `emit_cover`'s two; the rest AS-IS, on the check's list | one question, one primitive |
| S20 | a row picked out by function pointer: emit_dfa.c:16341, :17233, :18664; and two passes run for one engine only (`run_possessify`, `run_revdet`) | C-11, C-13 | "is it the backward search", "is it the landmark walk", "is it the window search"; the wanted data are 5, 15 and 6. The two passes ask for datum 13 | ACCESSOR | act through the row |

**Not in the 88.** r370's second reader lists 47 more candidates (`missed.tsv`). Read and accepted here: S19 and S20. Its 12 rows on the size ladder mostly undo what a method did and are not claimed as ties. The others were not judged.
**The list itself, corrected:** line 11 is at emit_dfa.c:10291 (it named line 10's test); line 24 restates the masks 58 to 69 and is no condition of its own; line 51 is at known.c:748.

## Register rows looked up

| row | why it matches | verdict |
|---|---|---|
| 1 rows carry their recover/finish act | S1, S19 | NOT CARRIED: no new act. WHERE has drifted: `cand_rows[]` :12205, `unanch_scan` :15951, `emit_rev_end` :17061, `emit_landmark_walk` :17272 |
| 2 engine identity asked one way | S8, S12, S6 | this note is its shape: "one way" becomes "the question it stands for". RIDES reader by reader. WHERE: the name compare is compound.c:274 |
| 12 the stream's areas | A-SEAM (S1), A-READS (S4-S7), A-ENTRY (S15), A-VERDICT (S12) | A-SEAM's agreed end state gives the seam a card with `accepts`, `offers`, `demands`, `proves`: road (b). NOT CARRIED now; on the trigger below |
| 19 one first-row walker | S4-S7 | used, already satisfied |
| 30 NOTED: landmark-move emitters re-test through a predicate | beside S9 | NOT CARRIED: no text is touched |
| 46 reach from declared tables | S2, S17 | NOT CARRIED |
| 54 analyses' recorded-value column | S11 | built; the pattern for how a datum is recorded |
| [ROWCONJ] | S4-S7 | it IS step T2; its trigger fired and it is carried on touch |

Rows PROPOSED (main writes them, if accepted):

| remodel | shape (rule) | where | event | size, gate | deletes |
|---|---|---|---|---|---|
| route masks derived from the text hooks, take cells and slot routes | one question, one primitive | S2, S3 | on this note's go, or the next new start-table row | S, no-mover | 36 hand-kept masks |
| one question for each datum | one question, one primitive | S8-S10, S14, S15, S20 | after U4d | M, no-mover | engine and name tests, reader by reader |
| the giver states its answers in its row | a shape states the inputs it covers | S1 | **a second finisher**: the moving-groups DFA's design, or the split of the start table in A-SEAM | M, no-mover | the bodies of the questions on data 1 to 8 |
| a machine is built for whoever reads it | same | S13 | untying `cover` | S, moves artifacts on a VM | "built because the DFA finishes" |

Noted deviations proposed: none.

## Remodels that land first

All are answer- and byte-identical, and land without any feature. Gate for each: byte identity over the corpus and the realistic list, both encodings, plus the start-table dump unchanged. No cell moves, so there is no timing gate. Lines of new code are estimates.

| step | changes | size | binds it | deletes |
|---|---|---|---|---|
| T1 masks from what the tree says | S2, S3: 57 rows, one derivation, one word for "the loop writes this text" | S, about 40 new lines | the self-check, the axes listing, the stamp-absence rule; 28 sabotage rows are anchored inside the table, 7 files under tests/mech name `.routes` | 36 masks, and with them the chance of a mask that has no text |
| T2 one condition type | S4-S7: 35 rows in 4 tables, with class, datum and reason | M | about 12 sabotage rows; the `why` texts, which are observable | 3 of 4 private types; ratchet row R19 |
| T3 one question for each datum | 15 conditions (`forms.out`), S20's three compares, `emit_cover`'s two checks: 20 places; at most 15 questions, most of them there in part | M; one datum at a time, S each | at least 28 sabotage rows are anchored in the functions it edits | the engine or name test in each of the 20; `lm_next_declines[]`; the name compare |
| T4 the check | section 6 | S, about 200 lines and its list | one source scan in `make test` | nothing; it starts with what T1 and T3 left |
| T5 the giver states it | S1: 6 LOCATE and 5 FINISH rows, data 1 to 8 first; a build stop on an empty cell | M | the self-check | the questions' bodies for those data; the hand-kept answers |

T3's rule: a condition with a reason is restated as its datum, asking the *same bit it reads today*. One with none (31, 35, 45) is restated as class *profit*, "no price yet", and stays in force; 33 as class *fit*. That keeps T3 byte-identical and apart from untying.
The one line whose repair moves bytes, 9, is K262 and lands on its own first.

## 7. The order

| when | what | why there |
|---|---|---|
| now, alone | K262 | a bug; it waits for nothing |
| any time | T1 | touches no reader of the engine verdict |
| next in its own line | **captures step 4 (U4d)** | **does not wait for the ties.** Its readers got their "who asks" argument in U4a, on main. What is left changes the accessor's answer, the memo keys and a few sites |
| after U4d | T2 and T3 together on the four condition tables, then T3 datum by datum | both edit `cc_finisher` and `lc_finisher`; together each is opened once. T3 is a pass of its own: **captures gives it no ride**. Before U4d it would restate lines whose engine U4d is about to split |
| after T3 | T4 | its list is then short |
| with the moving-groups DFA's design, not before | T5 | the first time two givers of one datum must be told apart |
| last, one choice at a time, each its own go | untying: first `cover` in front of a VM (after the kit's loop mend and findwhy's timing; S13; `emit_cover`'s check; C4's `erased` half stays) | D186 |

**The `^` design:** its floor unit touches none of this. Its RM-1 writes the verdict record that T3 reads: whichever comes second rebases. Its RM-3 removes the name compare of tie 46, so it is a piece of T3 done early.

## The general form and its siblings

General form: *a condition asks for a datum by one named question; the answer comes from whoever makes the datum; a condition that is not about data carries its reason.* Family today: LOCATE to FINISH and to RECOVER (joined by hands), `reads`/`kfields` between slots (declared reads, no values), `cover_conj[]`,
`lmwalk_conj[]`, `split_conj[]`, `revend_forms[]`, `pf_admits[]`, `analyses[]`, `site_kinds[]`, `iter_retry_rows[]` (C-4). `src/` holds at least 170 declared tables (C-9); the others were not judged.

Planned rows shown to fit: captures step 4 (datum 14 from the finisher, 9 from the search: two givers); moving groups (one giver, never gives up); a landmark walk before a VM (hands fit, datum 8 says *not written*); a predicate checker as finisher (takes a span, fills no groups). None needs a new kind of datum.

Unlocks, each with its trigger: a printed list of pairs that data allow and no text serves (T1 landed); stopping the build on an engine with an unanswered question (T5; for a new engine alone, T3's `switch` already).

## Seams

| seam | writer | readers | facts down | facts up | new calls | text round trip |
|---|---|---|---|---|---|---|
| start search to finisher | the LOCATE row | FINISH, RECOVER, find-all | hand; datum 9 beside it | none | within gen/ | no |
| engine verdict to its readers | select_engine.c | lowering, gen/ | the questions, asked beside the verdict | none | opt/ and gen/ read core/'s record: the direction of today | no |
| pcrec to kit | `site_kinds[]` | the kit | unchanged | unchanged | none | no |

## What is deleted

T1: 36 masks. T2: 3 condition types. T3: 20 engine, kind or name tests, one list of row names, one name compare, three pointer compares. T4: nothing. T5: the bodies of the questions on data 1 to 8. Untying: the conditions marked "no price yet", one at a time.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** Relevant to section 4 only. This lane's own figures are instruction counts (growth) and daytime single runs of a give-up (order of magnitude only); prices would need match and no-match text, and first-match and find-all, since `cover` differs by them.
2. **Independent control.** The 88 come from another lane; two readers judged them, the second without this note; they differ on 12. The answers in section 5 are checked against libpcre2 and against today's artifact, and each opened artifact was shown to have moved. The check's control is planted ties.
3. **What moves on regeneration.** Nothing emitted. A pinned pair list, if one is derived, moves whenever a row is added; that is its purpose.

## What the design step must decide

1. S10: the question on datum 9: one function returning the bits, or one per kind of widening; and what each of its 11 readers cannot stand.
2. S10, S14: "gives up" needs a *where*, not a yes or no.
3. S1: whether the exact end becomes its own hand bit, or `report` keeps implying it.
4. S8: where the questions live so that lowering (before the start table) can ask them, and who answers when the verdict is rewritten late.
5. S2, S3: how a row says "the loop writes this text" and "no text, by design".
6. S13: whether the match-here machine is built for a search that only reads it for its proof. Cover's condition C4 holds two facts: the machine exists, and nothing was widened. **Only the first may be dropped.**
7. S4-S7: the order of conditions, since the first failing one is the reason printed.
8. Section 6: where the list of allowed readers lives.
9. S19: which of the writers' refusals become questions and which stay as asserts.
10. Whether "no price yet" expires, and what makes someone look again.

## Open questions for the owner

- **tie-form.** Which road: (a) your list, with groups named by what they hand on and a reason on each pair; (b) the join, each method states its answers once; (c) one named question for each fact, and (b) only when a second finisher comes? TODAY: positions are joined by data, most other conditions ask for a method. EXAMPLE: K262, section 1. LEANING: (c).
  What would change it: the moving-groups DFA gets a date (then (b) at once, its answers belong in one row); or, once the questions are written, most conditions turn out to be preferences with no datum behind them (then (a): a pair with its reason is all there is to say).

## Commands and probes

- C-1 to C-14: `tiearch_evidence/sites.sh`, `sites.out`. Masks: `masks.py`, `masks.tsv`. Hands: `join.py`, `join.tsv`. Score: `forms.py`, `forms.tsv`, `forms.out`; second reader `reader2.tsv`; candidates not in the 88 `missed.tsv` (both r370's).
- Opened compiler: `scripts/borrowtree --lane NAME --patch open.diff --build --keep WORD`, then `TIE_PCREC=... TIE_SCRATCH=... python3 -B open.py`, `grow.py`, `sh crash.sh`; all output in `open.out`. `probe.sh`, `probe.out`: the compiler at T, unopened.
- r370's soundness critic ran the first lifts on 23 more patterns for the window search and 23 for patterns that can match nothing, with no wrong answer; this lane repeated a sample, not all.
- By reading only: every verdict in forms.tsv; the EDIT and PROVE columns; S17, S19; the caret design's needs.
