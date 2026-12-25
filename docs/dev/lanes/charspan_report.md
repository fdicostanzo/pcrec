# charspan: a DFA over character kinds: where its gain comes from, and the table that would choose it

Study, 2026-12-24, lane charspan; crashed cells and timing, 2026-12-25, lane charrep. No compiler code changed.

**In plain words.**
Stepping by kind of character is faster in real time: two thirds of today's cycles (median), at the same number of instructions.
It helps most on text in one non-Latin script, and is about even when the script changes at every character.
It is slower in one place seen: searching for a capital letter in text that has none (3 times), in the study's own plain skip loop.
The nine crashes were old study programs with a broken decoder, never rebuilt. The compiler's own output showed no memory fault.
So the finding from counting holds. The first timing of one half of the cells was wrong and has been run again.
Next to design: how the new step sits behind the start searches the compiler already has.

## Summary

**For the owner.** Today a DFA steps one byte at a time, so a set such as `\p{L}` costs 298 states before the pattern has said anything. The new form decodes one character, asks once which *kind* it is (letter, `@`, anything else), and steps on the kind. `\p{L}+@` is then 3 states and 16 KB of C instead of 730 KB.

*What the gain is made of.*
- **Size.** The object is a tenth of today's (median) where the table picks the new form; 13 of 168 measured patterns grow, at worst to twice (one that can never match, more).
- **Work, only in places.** On the six test patterns the two forms execute about the same number of instructions (1.04 of today; 0.95 on texts with no word lists). Where today already steps by character (`\b` with `--ucp`) the new form does 0.29 of the work, and on negated sets (`\P{Lu}`) 0.6. Elsewhere it is equal.
- **State as code, not as a table row.** This is the largest single choice: a row per state costs 1.31 times as much. The span loop you asked about gives 5 %.
- The prototype's 0.82 is a time, and I count equal instructions, so that gain is cheaper instructions (no chain of table loads), not fewer. The timing confirms it (Timing, below).

*Why the paused trial costs 1.1 to 2.6 of today.* Two things: it reads a table row per state, and it finds a three-byte character by a binary search (Thai, Japanese). Putting its class test, rows and no span loop into my generator gives 1.58; the trial itself measures 1.59. Its paged table for two-byte characters is slightly better than the prototype's test (0.93) and is worth keeping.

*What does not fit.* Values of inner groups (`(\p{L}+)@` finds the span, not group 1). Patterns such as `\p{Lu}.{0,14}x`, which need too many states in any alphabet. Text that changes script at every character: 332 branch misses a KB against 114 today; whole words of mixed scripts are near today (124 against 101).

*The front is where it could be lost.* Behind a weaker first search the form was up to 490 times today's work. Behind today's searches it is not. So the start table stays, and the new form stands behind it.

## Timing

89 of 89 cells, 7 patterns, both text sets, pinned, best of 9 (`charspan_evidence/time.tsv`, read with `time_sum.py`, which leaves out pattern `e`, the byte-step case, and `onerun`). Cycles over today's, median:

| form | all | by text set | instructions, for comparison |
|---|---|---|---|
| character step, state as code (`utf8_code_span`) | 0.66 | 0.56 (Thai, Han) to 1.01 (script changes every character); Japanese 1.73 is pattern `g` alone, below | 1.02 |
| same, state as a table row | 0.75 | | 1.23 |
| same, no span loop | 0.76 | | 1.09 |
| code-point class test | 0.81 | | 1.41 |
| the paused trial | 1.01 | 2.79 over the new form on random Thai | 1.33 |

(The instructions column is my median over all 82 cells with `e` in and `onerun` out, so it is not on exactly the same cells.)

- **The counted finding holds, and is stronger in time than in instructions.** Equal instructions, fewer cycles: the gain is cheaper instructions. By pattern (cycles over today): `a` 0.66, `b` 0.76, `d` 0.58, `f` 0.72, `g` 0.85, `e` 1.00.
- State as code is worth less in cycles than counted: a row costs 1.10 times the code form (counted 1.31). The span loop 1.05. The class test is the large choice: code point 1.25, the trial's binary search 2.1 to 2.8 on Thai.
- Extra branch misses cost little: random script changes are at parity (1.01).
- Slower than today: 10 of 89 cells. Four are `\p{Lu}\p{L}+` on Thai, Han and Japanese text with no match (3.0 times: the study's skip is a plain byte loop, 10 instructions a byte against today's 6). Two are the same pattern on English-like text (1.3, 1.5). Four are within 16 % on mixed-script text.
- Quiet: the run followed a `make test` (1-minute load 2.0). On the second text set (555 cells, programs unchanged) it agrees with the 01:02 run within 2 % (5th to 95th percentile).
- **Next design question:** can the character step be entered behind today's own start searches without losing, for every one of them? Shown (by counts) for three, not for `run-pinned`, `handoff` or the bounded rows; the `g` cells show what a weaker skip costs.
- Not answered by this run: the lines of row 5 (all seven patterns but `e` are far over them).

## The nine crashed cells

- **Cause: stale study programs.** The first build of the generator never stored the decoded code point (`*cp=v` missing in `_dec`), so the `cp` and `trial` test forms indexed their tables with an uninitialised value. Thai and mixed text reach the decoder by its 3-byte `E0` lead; there `trial_code_flat` faulted in `trial_code_flat_seg` (AddressSanitizer). The generator was fixed before the first commit, and the second text set was built with the fix, but the first set's programs (`one/`, built 19:44) were never rebuilt, and `time.py` timed them.
- **The counting run did crash** on the same programs: its raw file there holds 522 of 1050 rows. `one.py` prints the return code and goes on. The committed `one_counts.tsv` has all 1050 rows with equal answers, so it came from a fixed build.
- **What it could have touched:** `cp_*` and `trial_*` forms of set `one` only. No committed count: rebuilt from today's `cs.py`, every form of both sets gives the committed answers, and `two_counts.tsv` is within 2 % everywhere. `one_counts.tsv` differed by over 2 % in 297 rows (it predated later front searches in `cs.py`, above all for `e`); it is replaced by the rebuilt counts and the figures quoted from it are updated. The 01:02 timing of set `one` is void (its `cp` forms also answered wrongly); it is replaced.
- **pcrec's own output** (`today.c`, `vm.c`, the trial's `trial.c`), built with AddressSanitizer, exact-size buffers, every text of both sets plus every prefix and suffix up to 600 bytes: no fault. Pattern `c` is too slow under the sanitizer for full texts: first 16 KB of each, and prefixes and suffixes, `today.c` (a VM there, which gives up with its step code on Japanese) and `trial.c`; its `vm.c` not run.
- **The repaired forms**, the same check: 12 forms, 7 patterns, 0 answers differ from today's (`c`: 16 KB cuts, and not compared where today gives up).
- `time.py` now takes the build directory, refuses a program older than `cs.py`, and fails a cell whose answers differ from today's.

## The table

Nothing chooses between a byte step and a character step today. This is the missing table, asked once, after the engine is chosen; the first row that holds wins.

| # | row | holds when | step | example | corpus / generated, `balanced` |
|---|---|---|---|---|---|
| 1 | `settled` | the start table already answered without walking characters (`empty`, `cover`) | byte | `[éèê]{3}` | 12 / 0 |
| 2 | `forced` | the pattern needs a set that has no byte form | character | `\b\p{L}+\b --ucp` | 132 / 6 |
| 3 | `start-anchored` | every match starts at the subject's or a line's start | byte | `^\p{L}+` | 26 / 29 |
| 4 | `declined` | the character machine crossed a state limit | byte | `@.{2,30}[à-ö]{0,8}\z` | 0 / 24 |
| 5 | `wide-class` | the byte states of the pattern's sets, summed, are over the dial's line | character | `\p{L}+@` | 418 / 255 |
| 6 | `byte-step` | always | byte | `[à-ö]+@` | 420 / 86 |

- The fact in row 5 is D227 addendum 1's (states of one character's smallest byte machine). Lines used: 12, 12, 68, 227, none, from `min-size` to `max-speed`; the paused design's, not ruled. Row 5 takes 838 corpus patterns at the size dials, 247 at `speed`, 0 at `max-speed`.
- Dropped because nothing reached it: `excluded` (`\G`, a decoder that is missing); my parser refuses those patterns, so the build must recheck. `yields` (to the walk from the end, to the landmark walk) is not needed once the form has those two walks; without them it must come back above row 5.
- Population: 1408 patterns (1008 from the corpus and wild lists, 400 generated); 68 more were not parsed. 473 uses of a property my parser does not know were given a stand-in set: their class cost is real, their state counts are not.

**Is the pick the best measured form?** Not always. 239 patterns, five texts, 9 set aside (Checks run). Where both forms really walk and have the same first search:

| row | patterns | median, character over byte | the other form better by over 25 % |
|---|---|---|---|
| `forced` | 22 | 0.29 | none |
| `wide-class` | 43 | 0.88 (18 patterns under 0.8) | 10, e.g. `\p{Greek}{2,5}` 1.83, `\d{32} --ucp` 1.67 |
| `byte-step` | 25 | 1.00 | 8, e.g. `[^\p{Greek}]` 0.59, `\P{Pc}` 0.59 |

The 10 are mostly a counted or positive set that is rare in the text. The 8 are mostly negated small sets: a low byte cost, but nearly every character is a member. So the class cost predicts SIZE well (object 0.55 of today's at cost 6 to 12, 0.09 at 69 to 227) and WORK poorly: the median is 1.00 at 69 to 227 and 0.77 over 227. A row for negated sets is the one refinement the counts suggest; I did not add it, because the cycle run should confirm it first.

**Every choice, and the table that owns it.** Six of main's seven readings hold; the class test is in the other table of the two named.

| choice | table | what is added | fact it reads | order | deny / stamp |
|---|---|---|---|---|---|
| byte or character | NEW, above; it holds what `Ctx.island_route` decides today (compile.c:4031); RM-2 of wide_class_arch.md | six rows | above | above | one deny on `wide-class`; `RX_DFA_SCAN "char-step"` exists, add the row's name |
| class test | `TAB_ROWS[]` clskit.c:839, NOT `ROWS[]`: the kind question is about all sets of the artifact at once | `char-kinds` | the form steps by character; at most 8 large sets (all 1383 machines) | first, for that site | none (no other test exists) / the class table's stamp |
| a state's own loop | `dfa_edges[]` emit_dfa.c:14610 | `self-loop` | some kinds return to the state with one same action | after `scan-edge`, before `table-walk` | the scan-edge deny / `RX_DFA_SCAN_EDGE` |
| state as code or rows | `dfa_reprs[]` emit_dfa.c:7110 | `state-code` | states, both machines, at most the dial's line: 4, 4, 16, 16, 16 | first | test-only deny / `RX_DFA_TABLE` |
| how the start is found | `cand_rows[]`, RECOVER, emit_dfa.c:12512 | `one-start` | no state ever holds two starts | after `landing`, before `reverse-pass` | test-only deny / `RX_DFA_START` |
| the front searches | `cand_rows[]` emit_dfa.c:12042 | no row; see below | | | as today |
| too many states | `decline_kinds[]` dfa.c:418 and `fit_rungs[]` compile.c:1734 | the island route's rows serve; one rung `decline-char-step` | the build crossed a limit | beside `decline-product` | none / the engine-route stamp |
| lines by dial | `TUNE_TABLE[]` tune.c:74 | two cells: class cost, code states | | | |

- `state-code` line: rows/code instructions by states: 1 to 4 0.74, 5 to 16 0.82, 17 to 64 0.98 while the object is 25 KB against 9 KB. It is not about wide classes: `[a-z]+ [a-z]+` takes 16 instructions a byte as code, 34 today. It could land alone, first.
- Reached, of the 811 that step: `state-code` 648, rows 163; `landing` 299, `one-start` 267, `reverse-pass` 219, `pinned` 15, `end-minus-width` 11; `self-loop` 800, `table-walk` 11.

**The front.** All seven patterns take LOCATE `composite` and WINDOW `none` today. The other rows that fire (front_rows.txt):

| pattern | PRESENCE | NEXT | RECOVER |
|---|---|---|---|
| a `\p{L}+` | none | byte-class | landing |
| b `\p{L}+@`, c `(?:\p{L}+[ ,.]*){3,8}\?`, f `\p{L}{2,30}@` | emitted | byte-class | reverse-pass |
| d `\p{L}+[é.]`, g `\p{Lu}\p{L}+` | none | byte-class | reverse-pass |
| e `[à-ö]+@` | emitted (byte run) | memchr | reverse-pass |

- PRESENCE, WIDTH, NEXT hand over a byte position, and the form can start at any of them: it re-enters by the kind of the character before. Shown with the form's own copies of the searches (0 answers differ): `e` 0.11 against 0.11; `(?<!\p{L})foo...` 13.1 without, 2.4 with, today 2.9; `(?<!\p{L})é[^@]{0,8}` 23.5, 0.09, 0.10. Not shown for `run-pinned`, `handoff` and the bounded rows.
- **FINDING: two LOCATE rows would be lost if the form only walked forward:** `rev-end` (up to 490 times today's work; `\p{L}{2,30}$` 398) and `landmark-walk` (`\p{Ll}+@ --ucp` 107). Both work with the reverse kind machine alone: `\p{L}+\z` 0.00 as today; `\p{L}+@` 0.15 against today's 16.1, because today's size limit dropped that walk.

## Decisions

1. Stop rule not met. The prototype's answers hold with the changes below, and random texts give the same counts as word-list texts.
2. Changes the prototype needs (point 2, 56 patterns): two kinds for a broken byte, in no set, one byte long, and no match starts at a stray continuation byte, so `.` and `[^\p{L}]` refuse it; the match end is decided by the next kind (`\b`, `$`, lookahead); a "last newline" kind for `$` and `\Z`; the first state is chosen by the character before.

| group | verdict |
|---|---|
| `(?i)`, lazy, overlapping big sets, literals inside a set | works |
| negated sets and `.`, `\b` with `--ucp`, lookbehind, `$` | works with the change named above |
| capture | group 0 works; inner groups do not fit until [ENG-TDFA] |

3. State growth (point 3) is not caused by wide classes: `[A-Z].{0,n}x` has the same counts.
   - `\p{Lu}.{0,n}x` doubles with every step of n (8228 at n = 12) and stays so after merging. It declines and stays a VM behind a filter.
   - `(?:\p{Lu}\p{L}{1,n} ){2,4}\d` doubles while being built (514 at n = 5) but only 40 states are needed. It declines too. No cure designed.
4. For main to rule: the lines of row 5, which are a size choice (the cycle run does not speak to them); whether `state-code` goes first and alone (it is worth 10 % in cycles, measured on the character form, not the byte form); whether row 3 stays (I did not measure anchored patterns; today's C for them is as large as for the others).

## Checks run

| check | result |
|---|---|
| 56 patterns, 3 forms, every start, legal and broken text, 3,816,432 calls | 0 differ from today; 4 patterns differ from libpcre2 10.46 on broken text only, exactly as today does |
| planted fault (a broken byte made a member) | red on broken text: 4279, 5022, 1361. A first plant stayed green: a second guard hid it |
| one choice at a time, 6 patterns, first texts | code-point test 1.51, trial's test 1.00 (2.68 worst), table row 1.31, no span loop 1.05 |
| second text set (random letters, 7 scripts; one natural text), 48 cells | form over today 0.95, 0.83 to 1.07 by text; all answers equal but `vm`, which gives up once |
| fronts, 14 patterns, 6 texts | 0 answers differ |
| pick against best, 239 patterns | 9 patterns' counts set aside: 7 my parser reads wrongly (`(?i)[[:lower:]]`, a leading `(*UTF)`), 2 where today gives up at its step limit |

## State at handoff

- Nothing owed. Timing: queue job `200-main-charrep-time`, green, 89 of 89.
- Evidence: `charspan_evidence/` (README there). Rulings file: no entries for lane charrep.
- The programs are rebuilt by `one.py`; the timed build is in the charrep scratch directory and is not needed again.
- Limits: my generator is a model in Python; `state-code` counts for ASCII come from three patterns.
