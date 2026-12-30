# simulate: findings

## Findings

Prototype: `unit1.patch` (table `ways_back.def`, `ways[]`, excuses, the check; traced build only), written from sections 3, 5 and 6 alone. `unit1_formb.patch` adds form (b), `unit1_forma.patch` form (a). Build: `build.sh NAME now|L0|L1 PATCH`; show: `w NAME [options] -- 'PATTERN'`. `LEFT` in the output is the design's "refused with a way back left". Sites: `refuse` = the final refusal (where the trace prints `refuse`); `before-late` = the walk chose the row `refuse`, but the late unroll ladder still follows (compile.c, `case FIT_REFUSE`, `late.armed && !late_on`). Sample: 100 random patterns on L0, 45 on L1 (`sample.py`, 1,277 compiles; `s_L0.txt`, `s_L1.txt`, `sum.py`), each at 400 bytes over its smallest other form ("tight") and at 0.9 of its smallest form ("nothing fits, the refusal is right").

**In one line.** The check does find K278, and at the final `refuse` it was silent on every right refusal of the sample. But that silence proves almost nothing: at a healthy refusal the parts are already gone, so the check looks at nothing, and most mistakes in the table cannot be seen.

### SIM-1. In a healthy compiler the check has almost nothing to look at, so the promised floors and sabotages do not work. CONFIRMED. Severity design; effort small; blast radius unit 1's check 3 and section 9.
- Observed (`s_L0.txt` + `s_L1.txt`): 456 final refusals for bytes. The check printed 18 lines about a part with a way back: the DFA engine 3 (excused, "nothing else can run it"), the premultiplied table 3 and the unroll factor 12 (both "off already"). The other 12 of 15 things were never seen present at `refuse`. That is by construction: a row that works has already removed its part.
- So "a floor on the number of refusals seen for each thing and kind" (section 6.3) is a floor of 0 for those things, or it counts refusals and not parts.
- A `present` function that always answers no, for any of those 12 things, gives byte-identical check output on all 456 refusals. Check 1 passes, check 2 is silent.
- "Make each excuse always true (8)" (section 9) changes no verdict while no hole exists. A count FLOOR cannot catch it either: an over-wide excuse raises the count. It needs a planted hole beside it, one per excuse.
- Change: ask the table at every row TAKEN as well: a row that fires must be the cell, for this kind, of a part that is present, not off and not excused. My prototype has it (`ways_converse`, 18 lines). On the same sample it confirmed 1,216 of 1,224 firings, 11 rows and 10 things, and it works at shipped limits with no lowered-limit section. The other 8 are a real mistake of mine: my `present` for the end mark asked for the DFA engine, and the row also fires on a filter with an end mark (`(a\n?)$`). The design's check 2 said nothing about it in 456 refusals. It also showed that `sel1-collapse` fires while the DFA is the engine, when "the exact count in the prefilter" is not present at all (section 3's cell). That is where thing-and-kind floors can stand.

### SIM-2. "At `refuse`" is not one place; the literal place misses a real hole and the other one cries on healthy compiles. CONFIRMED. Severity design (a missed wrong refusal); effort small; blast radius unit 1.
A refused compile can end in three ways: the final `refuse`; the K = 1 probe's own refusal (`st_phase == ST_PROBE` at the recovery point); a probe that succeeds and still refuses. The last two never reach the final `refuse`.
- **Missed.** `w w_L1 --features all --unroll=8 --max-emit-bytes=100000000 --max-emit-code-bytes=52000 -- '(?:(?:ab|b)*c){7}[a-z]{1,40}(?:(?:ab|b){3}d){7}z\b'`: refused at 55,009 bytes; with form (a) (`a_L1`) it compiles. This is section 4's bug. The final `refuse` is never reached, so a check there says nothing. Only `before-late` says `LEFT PREFILTER code`.
- **False alarm.** Checked at `before-late`, `LEFT UNROLL` appears on compiles that then succeed: `(x)?(?>ab|aa){9,}?[cd]` tight on L0 (rc 0); `(?:(?:(?:(?:(?:(?:(?:ab|c){7}){7}){7}){7}){7}){7}){7}` with the byte limits raised (rc 0). In the sample every loud line (4 patterns) was this one.
- Change: say where. The form that works: check at the walk's choice of `refuse`, before the late ladder, for every thing except the unroll factor; check the unroll factor at the final `refuse` only.

### SIM-3. With form (b), the check is loud on every compile that form (b) rescues, and the only cure is the excuse section 5 forbids. CONFIRMED. Severity design; effort small; blast radius units 0 and 1 together.
- `w b_now -e utf8 --features all -- '\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}'`: three runs (the asked position, two of the dial's), each `LEFT PREFILTER source`; the fourth run drops the filter; rc 0. The same for `(\p{L}{1,64})\p{N}{1,64}@(\p{L}{1,64})` and for `[\x80-\xbf]{32}` on `b_L1` at 26,000 bytes.
- So G1's measure ("refusals with an unexcused part: 0") cannot be 0 with the design's own two recommendations together. It needs an excuse "a DFA overflow, and this is not the last run". Section 5 says "never after an overflow" is not on the list and could not be written without a reviewer noticing; form (b) makes it the first line somebody must add.
- Also seen: a refusal that stands by §8a¶5 (`ab|b` in seven `{7}`, default options) stays loud for the filter under my form (b), since the dial is not asked there and no last run follows. Where exactly the last run is offered decides this; the text does not say.
- Change: either form (a), where all of the above is silent (`a_now`, `a_L1`), or define the check on the whole compile (`compile_fitted`'s final answer: loud only if the LAST run refused), or write the excuse and its sentence into the design now.

### SIM-4. The closed list of excuses is not closed, and cells of the table are wrong or cannot be written. CONFIRMED (the product cell: by reading). Severity design; effort small; blast radius `ways_back.def`.
- **A missing excuse, with a false alarm on a right refusal.** The tables alone are over the source limit, so no factor helps (`unroll_could_fit`, last line). `w w_L0 -e utf8 --features all -fprefilter --max-emit-bytes=30000 --max-emit-code-bytes=100000000 -- '(\p{L}{1,8})\p{N}{2,5}x'`: `LEFT UNROLL source`, three times. At `--unroll=1` it is still 841,055 bytes. The same line appears beside the filter's on section 4's patterns at shipped limits.
- **`ROW(act)` takes one row; three things have two** for states: end mark, DFA engine, filter (`sel1-collapse`, `sel1-drop`).
- **"Would not shrink" is one excuse with "one function"**, but the walk, the anchored machine and the exact count each need their own test. "The count stays the same" needs two. My 8 excuses became 11 functions.
- **The product cell.** Section 5's example has `NOT(COUNT_SAME)` for the filter at product and slots. The row's own test (`size_same_nodes_can_help`) treats product and slots exactly as nodes: once a factor of the ladder got past that limit, the row is offered. A `NOT` that is wrong is never asked by checks 1 to 3; only the converse of SIM-1 asks it.
- **The moving-groups line can never fire.** Both refusals of section 7 arrive as kind "other", and the length its presence could be read from (`Job.finish_len`) is not yet set. `w w_now --engine=dfa --features all -- '(a|b)*a(?:a|b){11}'` prints other parts and not this one.

### SIM-5. Lowered byte limits reach two kinds of the seven. CONFIRMED. Severity design; effort medium; blast radius check 3.
- `ways.py` lowers only the two byte limits and never passes an option in its tight run. In the sample every final refusal of a tight or nothing-fits run was code, source or "other" (a syntax or module refusal, or a refused part of a compound). Nodes, product, copies, slots: 0. States: 0, because each state overflow is taken by a row.
- A pattern refused with raised byte limits is thrown away as NODEFAULT before it is looked at. 200 of the population's 211 patterns with large or nested counts: 42 refused, all "other", none for nodes, product, copies or slots. So the population has no such witness to keep.
- Excuses reached: 1 of 8. "Engine named", "filter forced", "the caller's own factor" and `--size-cap=refuse` need the option in the tight run. I reached each of these four with one hand-made command (`targets.sh`).
- Change: about ten written witnesses (option, pattern, expected line) cover the four other kinds and the named excuses in about ten compiles. The population adds nothing there.

### SIM-6. The independent control has no pass rule. CONFIRMED from the design's own figures and the sample. Severity design; effort small.
Section 12 rests independence on the size comparison. Today it reports 1,299 cells with L0 (24 of them the bug) and 472 with L1. After the fix 1,275 and 338 remain, all accepted. The check at `refuse` was SILENT on the accepted groups I ran (`(?<=ab)c+`, `(?<=a)(?=a)`, `(?<=ab)c|\Ad`, `(*UCP)\bx`, and all 14 refused tight runs of the L0 sample): the part was given up earlier, so it is not in the last attempt. So section 6's verdict "excuse 'would not shrink'" for the 240 cells is wrong: no excuse is asked there. Two checks that disagree on 1,275 cells need a written rule which cells are red. Without one, a new hole hides among them. Proposed rule: red only where the retry rows of the refused run contain no give-up of the DFA or the lookaround's DFA, plus a ceiling for "all rows used" and "the anchored machine kept".

### SIM-7. Size. CONFIRMED by count. Severity maintenance.
Table file 61 lines; excuses, presence, kinds and check 131; driver 14; about 206 without any test section. The converse is 18 more. The evidence scripts the section would come from are 95 lines, before floors, a pass rule and a CI entry. Unit 1 as described is about 300 to 330 lines, not 190.

## PROBED-AND-HELD

- **K278 is found.** Loud at every run of the refusal at shipped limits for the two patterns tried, on L0 (`(?:\p{Lu}\p{L}{1,20} ){2,4}\d`) and on L1 (`[\x80-\xbf]{32}`). With form (a) those I re-ran are silent: the text pattern at shipped limits and the `ab|b` nest.
- **No false alarm at the final `refuse` in the sample:** 456 byte refusals, 137 pattern-and-limit pairs where nothing fits: 0 loud.
- **The dial's positions:** each run is judged by itself, and the sample's runs at other positions gave the same verdict as the first.
- **One-pass runs:** `(?<=ab)c|\Ad` ends its first run by a row, and the second run is judged normally. No run of mine ended a one-pass run AT `refuse`, so `RUN(..)` cells were never used at the check.
- **Trial attempts of the ladder** never reach the check (`size-term-trial` takes them). Silent, right.
- **Named choices:** `--engine=dfa` (states and source), `-fprefilter` (states and source), `--size-cap=refuse`, `--unroll=N`, `-fno-size-term`: the listed excuse held each time, apart from SIM-4's first item.
- **Syntax and module refusals** are kind "other" and silent.
- **A refused part of a compound:** `(?m)^a|\B` reaches `refuse` for its part inside a compile that succeeds; kind "other", silent. A part refused for its size was not met.
- **Not probed:** a compound part refused for size; slots and copies refusals (three hand-made patterns for copies did not raise it).
- **Places where the text left me a choice:** where the check sits (SIM-2); one row or two in a cell; what "off already" means for the unroll factor (the ladder ran, or the factor is 1; I took either); the kind when an overflow and a size refusal are both set (I took states; never seen); whether islands have a row at slots; how the check learns of §8a¶5 (a local of the driver, passed in).

Compiles used: about 1,700.

## End
CRITIC COMPLETE
