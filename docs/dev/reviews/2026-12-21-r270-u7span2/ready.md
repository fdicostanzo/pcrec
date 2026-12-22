# ready: critic round u7span2 (r270)

## Status by id

F11 FIXED : the 16,384 budget is gone, the general limits and the real numbers are in "Size and limits", and "tiny" is corrected. What the new section gets wrong is new: READY-1, READY-2.
F17 FIXED : both pins move as claimed (out/rev1/pins.txt; built/min, search then reverse). `(a+ & (aa)*)b`: 5/4 4/4; TEST keeps member 4/0; accept early 3/3; reverse pair dropped, reverse 3/3. `a+ & ~a`: 3/3 3/3; dead rows swapped 2/0. The sentence about rev 0's pin is true (2/2 under all four). The added "assertion removed" plant is new and cannot go red: READY-5.
F19 FIXED : "programs are also judged by the definition arm" is in `span_check`. That arm exists only in Python today; the text does not say who ports it.
F21 PARTLY : (b) is now a refusal-text test, right. (c) names its bypass. (a) moved to U7b, where no entry list exists: READY-4.
F22 PARTLY : own program, parallel, serial control, count lines, slice. Missing: counts pinned, serial output compared, a dead worker, and one listed family that is all refusals: READY-7.
F23 PARTLY : U7b builds the entry, takes text, returns the tree into the compile. Its home, its return and its reach are not said: READY-8.
F25 PARTLY : arms and non-size refusals are U7b's, altnf's check is a U7c family. Rows 9-12 are still decided by an engine row U7d builds: READY-4.
F29 PARTLY : unit, denominator, mode, floor and listed stacks are frozen. "Works" is not, and the size STOP has no realistic outcome: READY-9, READY-10.
F30 FIXED : cells.py has real classes and the 32,000 cap; calib 8 of 8. "Over" is a new problem: READY-2.
F31 FIXED : "before U7a", twice in the text.

U7a READY WITH TEXT FIXES : refactors 1-4 are answer-identical by reading and byte identity binds them; refactor 5 changes only refusal text, which byte identity does not read (READY-6).
U7b NOT READY : no outcome is stated for a program that passes rows 1-12, one plant has nothing to read, and the entry has no home or return (READY-4, READY-8).
U7c READY WITH TEXT FIXES : two plants cannot go red in this unit (READY-5) and `span_check` needs its counts pinned (READY-7).
U7d READY WITH TEXT FIXES : a limit is missing from the table and two messages are wrong (READY-1, READY-3).
U7e READY WITH TEXT FIXES : a placeholder that waits on `first-writer`; add limits.md's `--max-emit-code-bytes` to its page list.
CENSUS RULE NOT READY : see READY-9, READY-10.


## Findings

### READY-1  The limits table omits the one that binds an anchored `&` first: 500,000 bytes of emitted CODE
CONFIRMED (on plain patterns).  Severity: size.  Effort: S.  Unit: U7d.  From: new.
Where: "Size and limits", limits table and "The emitted-source limit is usually met first"; compile.c, the `emit_code > cap_code` refusal (`--max-emit-code-bytes`).
Evidence: a `^` outside the span takes the attempt machine, which is code, not a table. `R/ready/sz.sh byte PATTERN --engine=dfa`:
| pattern | attempt states x classes | result |
|---|---|---|
| `^.*a.{9}b` | 1,536 x 4 | builds, 289,184 code bytes |
| `^.*a.{10}b` | 3,072 x 4 | refused: "567714 bytes of emitted code (limit 500000)" |
| `^.*a.{12}b` | - | refused: ">10000 states" |
So at 4 classes about 2,700 states bind, not 10,000, and `--max-dfa-states-goto=N`, the "only advice", leads to the next refusal (tried with 100000: "4496259 bytes of emitted code (limit 500000)"). Today's code text also advises `--unroll=1`.
"Usually met first" also disagrees with the document's own list: of its 18 stacks two are refused, both for states, none for bytes.
Fix: add the row (500,000 code bytes, `--max-emit-code-bytes=N`, without `--unroll=1`), give it a test (`^` + a 3,072-state `&`), and say "states for counting filters, source bytes for many-class ones, code bytes behind a `^`".

### READY-2  "More than 95,000 emitted cells" is not the point where the source limit binds; it counts a droppable machine
CONFIRMED (plain patterns); the JSONL conclusion is an estimate.  Severity: design.  Effort: S.  Unit: census.  From: new.
Where: "The emitted-source limit"; census term "over"; cells.py `run()` (`table` adds match-here).
Evidence: `sz.sh`, with `--max-emit-bytes` raised:
| pattern | cells (all machines) | source bytes | per cell |
|---|---|---|---|
| `[ab]*a[ab]{12}`, 3 classes | 36,906 | 401,968 | 10.9 |
| `[ab]*a[ab]{13}`, 3 classes | 73,773 | 558,882 | 7.6 |
| `[ab]*a[ab]{10}W`, 34 classes | 210,970 | 1,037,168 | 4.9 |
| `.*a.{6}W`, 35 classes | 124,075 | 918,464 | 7.4 |
| `.*a.{7}W`, 35 classes | 247,310 | 1,459,115 | 5.9 |
| `^.*a.{6}W`, attempt, 35 classes | 41,440 | 702,268 | 16.9 |
(W = `(?:bc|de|fg|hi|jk|lm|no|pq|rs|tu|vw|xy|z0|12|34|56)`.) The 4.7-11 range holds for tables and fails for the attempt machine.
The 124,075-cell machine builds under the default limit, yet is "over". JSONL with 4 filters (122,944 cells, 34 classes) has nearly its shape, so it probably builds too: "in the emitted-source range" is true and tells the reader little. 26,690 of its cells are match-here, which the size ladder drops before it refuses; the mandatory part is 96,254. In the other direction, "over" leaves out the attempt machine and the subset-element limits.
Fix: "over" = a mandatory machine refused by states or entries, or MANDATORY emitted cells past 135,000 (1,000,000 / 7.4); print the cells so a reader can apply another number.

### READY-3  Two limit messages are wrong as specified
CONFIRMED.  Severity: doc.  Effort: S.  Unit: U7d.  From: new.
Where: limits table, rows "table entries" and "subset elements"; dfa.c `build_dfa_body` (`d->maxstates = maxcells / ncell`), `refuse_k7`.
Evidence: (a) the entries limit has no refusal of its own; it lowers the state limit. A 73-class pattern `.*a.{11}(35 two-letter words)` prints ">27397 states". Entries "as the first row" would say "more than 32000 DFA states", which is false there. (b) "today's text, which is right": `a{40000}b --engine=dfa` prints "... 48000000 state-set elements; try --engine=vm, or raise with --max-subset-elems". The first advice is the wrong one for `&`.
Fix: print the number that bound; say K7's text loses its VM half through refactor 5. All limits have a reachable witness: states `.* & a.{15}`; entries as (a) with an `&`; attempt states `^` + a 2^13 filter; subset `.* & a{40000}`; NFA three `{65535}` pieces; source bytes a 35-class `{7}` shape.

### READY-4  U7b does not say what a program that passes every refusal does, and its first plant has nothing to read
CONFIRMED by reading.  Severity: design (answer, for the test entry).  Effort: S.  Unit: U7b.  From: F21, F25.
Where: "Build units", U7b row; nfa.c `nfa_chk` (the only writer of `Nfa.chks`), reached only from `nfa_look`.
Evidence: START, TEST and `CHK_SPAN` are U7c's. In U7b `/a+/ & /(?:aa)*/` passes rows 1-12, and the entry returns its tree into the ordinary compile. The kind row says erased, so the machine is the left operand's; nothing says this is refused rather than emitted. For the same reason no `A_BOOL` ever makes a checker entry in U7b, so "two filters of one node share an entry (a test reads the entry list)" cannot go red there. In U7c it can (model: keyed by body, 3,540 wrong of 82,560). Rows 9-12 are "decided in engine selection", but the row that makes `&` DFA-only is U7d's content.
Fix: U7b ends with an interim refusal after row 12 ("'&' is not built yet"), removed by U7c; move the entry-list plant to U7c; move the `span` engine row (not its size half) to U7b.

### READY-5  Two U7c plants stay green: "the assertion removed" and "the memo bypass narrowed"
CONFIRMED (C prototype, `R/ready/p/`, 15 programs, 303,813 comparisons each).  Severity: design.  Effort: S.  Unit: U7c.  From: new.
Where: U7c plants column.
Evidence, each plant put into the prototype's dfa.c or dfamemo.c:
| plant | result |
|---|---|
| none | bad=0, facts clean |
| `prod_open` left two-way | bad=0, facts BAD on 15 of 15: red, but only through the "no resolve phase" check |
| ACCEPT assertion removed | bad=0, facts clean: GREEN |
| TEST keeps its member | "internal error: span: member pending at ACCEPT": red |
| both of the last two | overflows, and 2,513 wrong: red |
| memo bypass narrowed | bad=0, `memo=hit` 0 times: GREEN |
An assertion of something that cannot occur is not seen by deleting it. The memo is only hit by a LATER ATTEMPT of one compile: five plain patterns gave 1 attempt and 0 hits, while `.*a.{7}W`, over 1,000,000 bytes, hit in attempts 1 and 2. U7c has no emission, so no retry, so "no `memo=hit` on a span build" passes whatever the bypass does. Different filters never meet in one memo either; freed storage is the real hazard.
Fix: pair the assertion plant with "TEST keeps its member" and expect the internal error by name; move the memo check and plant to U7d with a witness whose first attempt is over the source limit.

### READY-6  U7a's gate does not bind refactor 5
CONFIRMED by grep.  Severity: maintenance.  Effort: S.  Unit: U7a.  From: new.
Where: U7a gate; dfa.c `refuse_list`, `refuse_states`, `refuse_k7`.
Evidence: refactor 5 moves refusal wording; byte identity compares emitted C. The suites pin the states text (tests/vm, tests/prefilter) and the character-step texts (tests/reject), but a grep of tests/ finds no pin of the K7 text's advice ("raise with --max-subset-elems", "try --engine=vm, or").
Fix: add to the gate "every refusal of `decline_kinds[]` prints the same text before and after", one witness per row.

### READY-7  `span_check` can pass on programs it never ran
CONFIRMED (text).  Severity: design.  Effort: S.  Unit: U7c.  From: F22.
Where: "`span_check`".
Evidence: its families are "the model's six". One of them, `nest` (2,000 programs, 86,000 cases), is an `&` inside a filter, which row 2 refuses, so in the build it contributes 2,000 refusals and no answers. The text prints the counts but pins none, does not say the parallel output must equal the serial one, and does not say what a dead worker does. product_check's runner pins its PASS count; this one has no such line.
Fix: pin programs, refused and cases per family; `nest` moves to the refusal tests; "JOBS=1 and JOBS=n print the same lines, compared in the full run; a worker that exits non-zero or a missing count line is red".

### READY-8  The test-only entry has no home, no return value and too small a notation for goal 3
CONFIRMED (text).  Severity: design.  Effort: S/M.  Unit: U7b, U7d.  From: F23.
Where: "Test-only entry (U7b)"; Goals 3 and 4.
Evidence: (a) The text says what the entry takes and where the tree goes, not which file or binary holds it, how a test asks for the emitted C, a refusal's text or the entry list, or that `libpcrec.a` and `build/pcrec` do not contain it. The tree already has both parts: `build/pcrec-harness` for end-to-end tests, and the compose hook of `pcrec_compile_driver`, whose position (after the parse, before `pcrec_altcls`) is exactly the resolver's.
(b) Goal 3 wants 10 census programs "written as text". The notation is `/../`, `${..}`, `&`, `~`. Of the 20 counted as working, 6 can be written in it as they stand (core.md 233, 2154, 2975, 2151, 2554, 2556); the rest use `..`, `$0:`, `<20`, `range()`, bindings or file options.
(c) The erased-checker plant needs "a tree built below the refusals": a second way in, not described.
Fix: "a harness lever `--harness=span-text` in `pcrec-harness` (output, refusal text and exit code as the CLI's); in-process checks use the compose hook, which also serves (c); a test greps `libpcrec.a` for the parser's symbol." Goal 3: "after a listed hand translation".

### READY-9  "Works" is not defined, and the reach verdict flips on two readings of the document's own rows
CONFIRMED (listing and hand check; no resolve count was run).  Severity: design.  Effort: S.  Unit: census.  From: F29.
Where: census "Frozen terms" and "What is already known"; `r266/trial.py` (table `H`), `r266/extract.py`.
Evidence: the verdict per program is a hand-written table of core.md LINE NUMBERS in trial.py, which the frozen terms do not name (the named instrument, cells.py, reads none of these programs). 17 of 37 refused is two short of STOP (19 of 37 = 51%). Programs counted as working that the refusal table, read literally, refuses:
| program | core.md | row |
|---|---|---|
| `/id-${/[a-z]+/ & /b.*/}/` under `sys.options.on("case-insensitive")` | 2811 | 3, "a case-insensitive flag in force around the `&` ... or the whole-pattern option" |
| `/id-${C}/`, C bound, same option | 2810, 2812 | 3 |
| `/\d+/ & neither`, neither := `~/7\d*/ & ~/8\d*/` | 2173 | 2 (an `&` inside a filter), unless the writer flattens, which the text never says |
Any two of the three give 19 of 37: **STOP**. core.md's own meaning (a file default reaches each literal) says the first two should work, so row 3's wording is what is off; but two people will differ.
Also: lines 2810 and 2812 are ONE unit under "(program text, definitions)", though they answer differently on `id-BLAH`, because extract.py drops the clause about options. Three of the 13 prose programs (2974, 3449, 2571) are core.md's own compile errors, so refusing them is right, yet they count as refused; without them it is 14 of 34 = 41%. And "at the census's commit" lets a core.md edit move the line-keyed table.
Fix: commit the 37 as a list with a verdict and the refusal row for each; drop the three compile errors; let row 3 say "a file default counts as `(?i)` inside each operand"; say whether `A & (~B & ~C)` is flattened.

### READY-10  As written the census has one realistic outcome, "GO, with a condition", and that verdict stops nothing
CONFIRMED for the reach half; SUSPECTED for the 20 stacks (judged by reading, not run).  Severity: design.  Effort: S.  Unit: census.  From: F29.
Where: the verdict table.
Evidence, row by row, taking the document's 20 of 37:
| row | an outcome that reaches it | still open? |
|---|---|---|
| none | `calib` differs | already run: 8 of 8 equal |
| STOP, fewer than 10 work | 9 of 37 | no: 20 work |
| STOP, more than half refused | 19 of 37 | no by the document's count (but READY-9) |
| STOP, 7 of 20 stacks over | 7 | only this one |
| GO, with a condition | 46% refused | already true |
| GO | under a quarter refused and at most 2 over | no: 46% |
So the hour can teach one thing: whether 7 stacks are over. By the document's own reason ("filters that count or remember unrelated things") four of the 20 lines can be large: `{32}|{40}`, `{4,63}`, `{12,64}`, `{1,100}`. Every line has exactly three filters and at most two "contains", and the table's own two-contains row emits 1,392 cells. Seven looks out of reach.
The list avoids the owner's worry ("the result of many intersections"). My own programs, in cells.py (host `.+`, SEARCHED):
| filters | search states built | outcome |
|---|---|---|
| 3 contains, 1 not-contains | 913 | builds |
| 4 contains, 1 not | 5,850 | builds |
| 5 contains, 1 not | past 32,000 | refused |
| length <= 30, 2 contains, 1 not | past 32,000 | refused |
The programs that do stack more (JSONL k = 4 to 8) are "reported, no verdict". The thresholds 10, half, 7 and a quarter are given without a reason. The condition itself only asks the go request to NAME a reason, so nothing waits on it. The order hides no STOP behind a GO; the first STOP does hide a second one.
Fix, the smallest that can fail: (1) record the reach half now as decided, with its condition made real: "row 3's meaning (M-23) is answered, or the owner accepts it refused, before U7a". (2) Add a second verdict group, frozen before the run: ten stacks of 4 to 6 filters plus JSONL k = 4, 5, 6; STOP if more than half are over. (3) For the 20, STOP at 5 (a quarter, the fraction the reach half uses). (4) One sentence of reason per number.


## PROBED-AND-HELD

- Reach of the pins: all five claims about which plant moves which pin hold (saved pins.txt, 4 plants x 5 programs x 3 machines).
- The C prototype rebuilt from `R/kit/proto`: 0 wrong of 303,813 with the end-of-subject row on; subjects up to 10 characters. `prod_open` left two-way changes no answer, so U7c is right to gate on the facts.
- U7a: key (node, index 0) equals today's node key in `chk_find`; the two accessors have one record today; `prod_open` by name equals `!cons` with two sides. No machine can move.
- The erased-checker witness is real: `(?>a|ab)` rejects `ab` as a whole text, its erased form accepts it.
- Refusal row 10's way out works on a plain pattern: `(a)b` is "vm", with `--no-captures` "dfa".
- Order: no unit before U7d needs emission, except READY-5's memo plant. The unit order serves D212 add. 1: `&` programs compile at U7d, with no optimization work ahead of it.
- "Four JSONL filters" as a cell count (122,944) follows from its own row: (1,907 + 924 + 785) x 34.
- "Before U7a" now agrees with D191 add. 2. "About an hour" is generous: my largest program took 23 s.
- The denominator's sensitivity on the document's own verdicts: 33% to 50% refused over the ways I tried of counting the 13 prose programs; the verdict row does not move until a READY-9 reading is added.
- Disclosure: I ran `r266/extract.py` (it lists worked lines and judges nothing) into my own directory to check which lines merge. I did not run trial.py, `cells.py census` or any of the 20 stacks.
- Used: about 50 pcrec compiles, 6 prototype builds of 15 programs, 7 cells.py programs of my own. Not probed: run times, tuning.md's hunk, code-site lists, answer rules.


## End

CRITIC COMPLETE

