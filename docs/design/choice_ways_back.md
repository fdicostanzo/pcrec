# Every choice names its way back

**Status: reviewed (r420, 2026-12-29); NOT to be built now.** Phase 3 of `choice_join_plan.md` ([CHOICE-TIES]) has no go: D234 addendum 3, "Not granted: phases 3, 4 and 6 ... Phase 3 is asked for with that DFA" (the character DFA's). Unit 0 (K278) is a bug and goes ahead by itself. Unit 1 is replaced by a comparison test beside K278's fix (r420, "What to build in place of unit 1"). Evidence: `docs/dev/lanes/tieback_evidence/`. Line numbers are commit 0810ca3b0's; `compile.c` is `src/core/compile.c`.

**Corrected by r420; read these before the sections below, whose text is revision 0's:**

- The check at `refuse` would NOT have caught the earlier bugs: it is silent on K177, K179 and K207, and it finds K278 only if nobody had entered the false premise as an excuse (sections 6 and 8 claim more).
- The comparison (default against three other forms) finds all of them without a table, once the script asks its unroll forms and keeps a default that is refused (`ways.py` drops both).
- With form (b) of unit 0 the check cries on compiles that succeed; a table must judge only the refusal that ends the compile.
- "A late no goes to" is also a column of the table "who finishes the match" (docs/design/state_code_arch.md, unit R). Things that finish a match (the DFA engine, the split, the moving groups' step) belong there; this table would hold the rest. Neither may restate the other's conditions.
- The false premise stands in a fourth place that acts, `fit_seq_legal[]`; the end mark for states is built only if it fits (section 3 calls it absent). Unit 1 is 300 lines or more with its test, not 190.
- THE TABLE COMES BACK with the first option whose late refusal has another form to go to and no row for it: the character DFA, or unit R if it is built first. Its design then takes r420's F4 to F9 and F11.

**In short.** The plan said phase 3 mends nothing today. That is no longer true: one way back is missing, and legal patterns are refused for it at the shipped limits (section 4). It is a bug and gets its own change, now, without this table. The plan's form of phase 3 would **not** have caught it, because its cell is filled and a condition empties it. So the check moves: from "is the cell filled" to "when a compile is refused, is every part still in it excused by a written reason" (section 6). Build unit 1 with or right after the bug fix; the rest with the character-stepping DFA. The step that finds moving groups is no reason to build it (section 7).

## 1. Goals

| | goal | who gains | measured by |
|---|---|---|---|
| G1 | no legal pattern is refused for a limit while a form pcrec can build fits, unless a listed reason says so | users with large patterns | refusals at the final `refuse` row with an unexcused part: 0, on the corpus, pcrec-bench and the lowered-limit runs of section 9 |
| G2 | whoever adds a choice must say what happens when it is too large | the builder of the next engine | a thing without a cell for one kind of refusal: a plain `make` stops, 8 kinds of 8 |
| G3 | a new limit says what its crossing means | the same | a limit row without the column: `make` stops, 86 rows of 86 |
| G4 | what compiles today does not change | everybody | emitted bytes that move: 0 over the corpus (the bug fix is measured by itself) |

Where they conflict: G4, G1, G2, G3. **Not goals:** a better order of the retries; pricing them; the class forms of K244's root; lowering the unroll factor against `limits.md` §8a¶5; any change to `--engine=dfa`, which promises to refuse.

## 2. What differs from the plan

The premise "the retry list drops or replaces 12 things" holds; the 12 are all there. New since:

| | plan | today | command |
|---|---|---|---|
| retry rows | 17 | 18: `decline-split` | `build/pcrec --list-axes`, axis `fallback` |
| columns of a row | | `ends_one_pass`: does the row end a one-pass run | compile.c:2144 |
| things | 12 | 15: the split, the one-pass search, the step that finds moving groups | section 3 |
| limits | 85 | 86: the one-pass work budget. 47 compile budgets, 13 name lengths, 6 run-time capacities, 17 tuning lines, 3 size caps | `build/pcrec --list-limits` |
| ways back that are no row | the dial (`TUNE_RETURN`) | also a whole new run without the one-pass search | compile.c:5191 |
| holes at shipped limits | 0 | **1** | section 4 |

Sites new since the architecture note's map: `decline-split` (compile.c:1832), `ends_one_pass` and `compile_fitted`'s second run, the finish's two machine builds (`src/opt/dfamemo.c:124`, `:127`), its refusals (`src/opt/mark_finish.c:157`, `src/gen/emit_finish.c:468`). All sit on S12 (readers of the engine verdict) or S19 (refusals inside writers). No other site is needed.

## 3. The things and their ways back, today

Kinds of refusal: **states** (any limit of a DFA build, label OVERFLOW); six of size: **code**, **source** bytes, **nodes**, **product**, **copies**, **slots**; **other** (no label).

"b" is code or source. A row's name is its way back. "-" means the thing cannot be the cause.

| thing | its condition, compile.c | states | b | nodes | product, copies, slots |
|---|---|---|---|---|---|
| compound | 1744 | - (a part's own compile) | `drop-compound` | - | - |
| end mark | 1596 | `sel1-*` | `drop-end-mark` | - | - |
| landmark walk | 1605 | built only if it fits | `drop-landmark-walk` | - | - |
| anchored machine | 1634 | built only if it fits (:790) | `drop-anchored` | - | - |
| premultiplied table | 1692 | - | `drop-premul` | - | - |
| DFA engine | 1808, 1840, 1847 | `sel1-collapse`, `sel1-drop` | `decline-dfa-size` | - | - |
| lookaround's DFA | 1823 | `decline-product` | `decline-product` | `decline-product` | same |
| split | 1832 | `decline-split` | same | same | same, and "other" |
| one-pass search | 2144 | a new run | a new run after the rows it keeps | a new run | a new run |
| exact count in the prefilter | 1537 | `sel1-collapse` | `prefilter-collapse` | only after a smaller unroll factor | - |
| prefilter | 1730 | `sel1-drop` | `drop-prefilter`, **empty after "too many states"** | as above | - |
| hand-off | 1711 | - | `drop-handoff` | as above | - |
| islands | 1617 | - | `drop-islands` | `drop-islands` | product: only after the unroll ladder |
| unroll factor | 2840, 2852 | - | `unroll-rescue` | `unroll-rescue` | `unroll-rescue`; copies: the caller's own factor |
| moving-groups step | none | **refused**, `--engine=dfa` only | **refused**, same | - | - |

Cells with no way back that are right, each with its reason:

- **The engine was named.** `--engine=dfa`, `--engine=vm` and `-fprefilter` promise to refuse. This covers both cells of the moving-groups step (`limits.md` §8.4¶1g).
- **`limits.md` §8a¶5.** `(?:(?:(?:(?:(?:(?:(?:ab|b)*){7}){7}){7}){7}){7}){7}z` is refused; `--unroll=1` compiles it (34,213 bytes) and the refusal says so.
- **Dropping would not shrink the artifact.** The anchored machine, where a search would then need another one (§8.4¶2a).
- **Nothing else can run it.** The character-stepping DFA and `&` programs (`fit_sel1_eligible`, :1792). True today; wrong the day D235's DFA takes a pattern that the backtracking engine can also run.

## 4. The cell that is wrong today: a bug

**What happens.** The DFA has too many states. `sel1-collapse` keeps a smaller filter machine in front of the backtracking engine. That machine then makes the text too large. `drop-prefilter` is the way back, and the table has it. But its condition says "not after a DFA overflow" (`!s->dfa_disabled`, :1730), so the pattern is refused.

| pattern (`-e utf8 --features all`) | today | without the filter |
|---|---|---|
| `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}` | refused, 1,275,810 bytes | 57,043 bytes |
| `(\p{L}{1,80})\p{P}? (\p{Lu}\p{L}{1,80})` | refused, 1,332,259 | 60,588 |
| `(\p{L}{1,64})\p{N}{1,64}@(\p{L}{1,64})` | refused, 1,170,832 | 63,823 |
| a byte pattern of five long branches (`overflow_prefilter.py`) | refused, 1,673,986 | 54,471 |

**Class.** K177's: a way back whose condition rests on a premise nobody proved. The premise, "a drop and a DFA overflow never share a compile", is written in three places: compile.c:1730, `src/opt/select_engine.c:1655` (which would raise an internal error if it were false) and `src/core/internal.h` at `SDR_NO_PREFILTER`. It also contradicts `limits.md` §8.4, whose table gives the row no such exclusion.

**The fix has one choice in it.** `trial.diff` is three lines, and all the patterns above compile with it. But the rows run before the dial positions, so four patterns that compile today, at `--tune=min-size` and with the filter, would lose the filter. Instructions for all matches in 60,000 bytes (`overflow_prefilter.txt`; machine-made text, counts not times):

| pattern | text | today | with `trial.diff` |
|---|---|---|---|
| `(\p{L}{1,160}) \p{Lu}` | words, some capitals | 1.6 M | 18.7 M |
| `(?:\p{L}{1,80} ){2}\p{Lu}` | small letters only | 1.1 M | 38.5 M |
| `\b\p{L}{1,160}\b\p{P}` | words | 2.6 M | 10.5 M |
| `(?:\p{L}{1,50} ){3}` | small letters only | 2,475 M | 3.5 M |

- **(a) As the trial:** the row is offered like any other. Smallest change, one rule for all rows; those four artifacts move.
- **(b) Last:** the row is offered after an overflow only in one further run, after every dial position was refused. Nothing that compiles today moves. Not tried; it needs one more field in `CompileRun`.

**Recommended: (b).** A bug fix that turns refusals into compiles should not make other patterns 4 to 35 times slower. The fourth line shows today's artifact is not always the better one; that is a separate question.

## 5. The table

One declared list, `src/core/ways_back.def`, one line for each thing, read the way `limits.def` is: a macro with a fixed number of arguments, so a line with a cell missing does not compile.

```c
/*        thing       present in the refused attempt   off already     */
WAY_BACK( PREFILTER,  way_has_prefilter,               way_no_prefilter,
/*        states            code                 source               nodes                */
          ROW(SEL1_DROP),   ROW(DROP_PREFILTER), ROW(DROP_PREFILTER), ROW(DROP_PREFILTER),
/*        product           copies               slots                other                */
          NOT(COUNT_SAME),  NOT(COUNT_SAME),     NOT(COUNT_SAME),     NOT(NEVER_RAISED),
/*        excused, though present                                                          */
          EXC(FILTER_FORCED) | EXC(NODES_SAME) )
```

- **A cell** is `ROW(act)`, `RUN(why)` for the two ways back that are a whole run, or `NOT(reason)`. No default and no blank: a missing argument is a compile error.
- **An excuse** is a condition under which a filled cell gives nothing. Excuses are a closed list, each with one function and one sentence: engine named; filter forced; nothing else can run it; would not shrink; the count stays the same; the caller's own factor; §8a¶5; `--size-cap=refuse`. "Never after an overflow" is not on the list and could not be written without adding a line that a reviewer reads.
- **Limits.** `limits.def` gets a required column, one of: a kind above; `DECLINES` (gives up a choice, never refuses: the 17 tuning lines and the machines built only if they fit); `NOT_COMPILE` (run-time capacities); `EVERY_WAY` (nesting depth, name lengths, the pattern's own text). `EVERY_WAY` needs a witness that is refused under the other engine and at the smallest unroll factor too, or it becomes the easy way out.

### Who reads it, and what each stops doing by hand

| reader | today | then |
|---|---|---|
| the conditions of the rows (compile.c:1537 to 1849) | each tests presence, "not off already" and its exclusions in its own words | presence and "off already" come from the table; an exclusion must be an excuse. The order and the state cells of `fit_rungs[]` stay |
| `fit_labels` (:2192) | anything unlabelled falls into OTHER without a word | the limit's column gives the kind; OTHER stays for refusals that are not about a limit |
| `size_drop_rung` | remembers the last drop, read as "never twice" | goes for that use; the stamps keep reading it |
| `esel_of`'s premise (select_engine.c:1655) | an internal error on an unproved premise | goes |
| `--list-axes` | the rows | also the things with their cells, so the specification's table is checked against it |

`fit_seq_legal[]` (:2598) **stays written by hand**. It could be derived, but it is the only statement of the legal orders that does not come from the rows. Derived, it would agree with any mistake in them.

## 6. The checks

1. **Shape: a plain `make` stops** on a thing without a cell, a cell naming no row, a limit without a kind.
2. **Meaning: at `refuse`.** The traced compiler walks the table once more. For each thing present in the refused attempt whose cell for this kind is a row: is one excuse true? If none, it reports "refused with a way back left: PREFILTER, code". **This is the check that finds section 4**: the prefilter is present, the cell names a row, no excuse holds. It runs on every refusal of every traced run, and costs one walk.
3. **Reach.** At shipped limits the corpus has almost no refusal (the plan counted 7 of 6,760), so check 2 would rest on nothing. `ways.sh` builds the compiler with lowered limits, and sets the limit 400 bytes above the smallest other form of each pattern. That gives thousands of refusals. It becomes a test section with a floor on the number of refusals seen for each thing and kind.

**What the lowered limits show today** (7,647 patterns; `ways_summary.txt`). Five groups were still refused although another form fits:

| group | refused cells, byte limits lowered | also with a small DFA budget | verdict |
|---|---|---|---|
| after `sel1-collapse` | 24 | 134 | **the bug.** With `trial.diff`: 0 and 0 |
| the lookaround's DFA, `decline-product` first | 975 | 72 | by design (§8.4¶1b). Unseen at shipped limits |
| the DFA given up while dropping the anchored machine would do | 240 | 219 | excuse "would not shrink" (§8.4¶2a), or two parts dropped at once |
| the backtracking engine alone, all rows used | 47 | 47 | the best form is 419 to 1,090 bytes smaller, mostly the hand-off's leftovers. Too little to matter at shipped limits |
| the anchored machine kept, no row asked for it | 13 | 0 | eight patterns, at limits under 24 KB. Not traced one by one |

Groups two and three exist only because the engine's fixed text (14 to 20 KB) is larger than such small limits. At 1,000,000 bytes they would need a backtracking program larger than the whole DFA. Twelve word lists of 300 to 2,000 words (`big_drops.txt`): in all eight where dropping the anchored machine saves text, a row found a form that fits.

## 7. Is the step that finds moving groups a first customer?

It has two ways to be too large, both seen (`--engine=dfa --features all`):

| pattern | what is too large | with `--engine=dfa` | default |
|---|---|---|---|
| `(a\|b)*a(?:a\|b){13}` | its machine: over 4,096 states | refused | compiles, 573,868 bytes |
| `(?:^\|,)(a\|b)*a(?:a\|b){12}` | its machine: over the set budget | refused | compiles |
| `(a\|b)*a(?:a\|b){11}` | its text: over 500,000 bytes of code | refused, "pass --no-captures" | compiles, 219,782 bytes |

- **Today both refusals are right.** The step runs only under `--engine=dfa`, and the groups are part of the answer.
- **If it becomes the default** (not ruled), the way back for both is the same: today's artifact, where the backtracking engine writes the groups. The row for that exists. `decline-split` is asked on every kind of refusal except a broken compile, "other" included, so even the text refusal, which has no label today, would be answered.
- **So it is not a reason to build phase 3.** It needs one line of the table and no new row.

**The character-stepping DFA is the reason.** `fit_sel1_eligible` refuses any way back to it, for every kind at once. With D235's build, `\p{L}+@` could take that DFA, and a large relative of it would be refused although the byte form compiles. Its ways back: too many states, the byte-stepped DFA, then the backtracking engine; too much text, the same. That is one new row before the `sel1` rows and one before `drop-end-mark`.

## 8. Build units

Line counts are estimates by reading.

| unit | what | new / deleted | when |
|---|---|---|---|
| 0 | the bug of section 4, form (b): condition, premise check, one legal order, `limits.md` §8.4, three test patterns, two sabotage rows | 40 / 10 | **now, its own change** |
| 1 | `ways_back.def`, the excuses, the check at `refuse`, the lowered-limit test section. The rows' own conditions stay | 190 / 0 | with unit 0 or right after it |
| 2 | the rows read presence and "off already" from the table; `esel_of`'s premise and one use of `size_drop_rung` go | 40 / 90 | with the character DFA |
| 3 | the column in `limits.def` (86 rows rewritten in place), kinds from it, the `EVERY_WAY` witnesses | 90 / 15 | with the character DFA |

Each stands alone. Units 1 to 3 move no emitted byte; `--list-axes` and `--list-limits` gain lines, so `docs/spec/` moves with them. Total without the bug: about 320 new, 105 deleted; the plan said 220 and 160. The difference is the test section and that unit 1 deletes nothing.

**Why unit 1 early.** It would have found this bug on the day `sel1-collapse` could end too large, and it guards the tie work already going on. If only one thing is wanted, take unit 0 alone.

## 9. Tests and sabotage

- **Tests.** Answers of the patterns of section 4 against libpcre2, with which form shipped; the refusals of section 7; the lowered-limit section with its floors; what every compile ships today, byte for byte.
- **Sabotage shapes, about 14:** put "never after an overflow" back; make each excuse always true (8); give a limit the wrong kind; label the text refusal of `emit_finish.c` as size; drop a thing from the table's walk; make the check at `refuse` report nothing; set a floor to 0.
- **Rows that name this code today** (found by function name, so a floor): `fit_sel1_collapse_applies` 3, `fit_premul_applies` 2, five other conditions 1 each, and **0** for the end mark, the landmark walk, the hand-off and the prefilter. Unit 2 writes those four.

## 10. What is not built

A search over combinations of drops; retries ordered by price; a way back for a named engine; a lower unroll factor against §8a¶5; a second try of the anchored machine after `decline-product`; anything for the 6 run-time capacities.

## 11. Risks

- **An excuse as the easy way out.** Whoever is in a hurry adds one. Each excuse has a count floor in the test section, and its sentence is printed in `--list-axes`.
- **The check at `refuse` sees only the last attempt.** A part dropped earlier than needed is not seen. That is a question of order, not of a missing way back.
- **"Present" may be unknown** where an attempt was stopped early (`fit_islands_applies`, :1617, treats it as present). The table keeps that rule and says it in one place.

## 12. Standing questions

- **Measurement regime: relevant to section 4 only.** Instruction counts, all matches in 60,000 bytes of machine-made text, gcc 15.2 `-O2`, dependent calls. Other text can turn a line round, as the fourth line shows. The choice of (b) rests on "nothing that compiles today moves", not on a figure.
- **Independent control: relevant.** Check 2 shares the table with the rows, so a wrong "present" would blind both. The lowered-limit section does not share it: it compiles the other forms by options and compares sizes. `fit_seq_legal[]` stays hand-written for the same reason.
- **What moves on regeneration: not relevant.** No generated or measured data; the floors are counts of a test run.
