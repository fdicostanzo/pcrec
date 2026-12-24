# limit

## Findings

### LIMIT-1 CONFIRMED (speed / doc, section 4 "What it costs"): "at most 2.3 times the instructions" is false
- Input: `\p{L}{1,200}x` `-e utf8`. `inst` 0.85 G (dfa 0.17, 2.3 M units), `wide` 2.92 G (dfa 2.04, 36.7 M units): 3.4 times. Same outcome both ways (refused by emitted size, 1,078,341 bytes). See LIMIT-2 for the mechanism and the larger cases.

### LIMIT-2 CONFIRMED (speed, sections 4 and 7): the cure moves patterns past the NFA cap into long DFA builds that end in the same VM or the same refusal, tens of times dearer than today
- Mechanism: today a reversed `\p{L}` has about 1,467 states, so some 90 copies pass PCREC_MAX_NFA_STATES (131,072) and the attempt ends in 0.2 G. With the cure up to about 290 copies fit; the doomed machine is then built until the state or cell cap stops it. The NFA cap was the cheap early exit, and the new limit (1.5 G units) is far above these builds.
- `(?:\p{L}?[0-9]?){200}x` `-e utf8`: `wide` 42.00 G (924.5 M units); `inst` 0.81 G (3.2 M units): 52 times. Same engine (vm), same collapsed prefilter.
- `[a-m](?:\p{L}?[0-9]?){150}[n-z]` `-e utf8`: `inst` 0.87 G, `wide` 14.79 G (17 times), `wlim` 14.80 G. Same refusal text (emitted size).
- `(?:\p{L}?[0-9]?){280}x` `-e utf8`: 0.81 G to 55.0 G (68 times), same engine and prefilter; `--engine=dfa`: refused after 0.16 G today, after 54.4 G with the cure (340 times).
- The whole design together (`wlim --max-auto-dfa-elems=48000000`), `(?:\p{L}?[0-9]?[a-f]?){280}x`: today 0.82 G, VM with a count-collapsed prefilter; then 70.5 G and `RX_VM_PREFILTER "none"`. A 29-character pattern becomes 86 times dearer to compile and gets a slower matcher.
- Goal 1's measure (nothing under 100 characters over 20 G; "with the cure it is 13.4 G") fails on each of these, and on the ASCII `(?:[a-h]?[e-l]?[ci-m]?[bdfhj]?){300}x`: 27.0 G today, 34.8 G with the proposal.
- The design's census has no counted repeat of a wide class near the cap, so section 4's "what it costs" cannot see the class.
- The text should say: the price is measured on families around the NFA cap, and either accept those numbers in "What it costs", or bound them by a limit nearer the work (it should name which).

### LIMIT-3 CONFIRMED (speed of the matcher, design; section 7 "Counts" and "When it fires"): one counter over the whole compile leaves nothing for the retry, so patterns that keep a prefilter today lose it
- Mechanism: after a decline the ladder retries with a small count-collapsed prefilter machine (`sel1-collapse`, src/core/compile.c `fit_rungs[]` row 3). That machine is MANDATORY on its attempt. With the counter already past its limit it is declined at its first transition, and `sel1-drop` ships a VM with no prefilter. The ladder's own note says that costs up to about 4x on sparse subjects.
- Input: `(?:[bit0]?[bit1]?[bit2]?[bit3]?){300}\x00` ([bitj] = the bytes whose number has bit j set; file R/limit/y4.pat). Today (`inst`): 50.0 G, `RX_VM_PREFILTER "hybrid"`, `RX_VM_PREFILTER_LANG "count-collapsed"`. `wlim --max-auto-dfa-elems=48000000` (the design as proposed): 61.0 G, 3 attempts, `RX_VM_PREFILTER "none"`.
- Same with eight classes (R/limit/y8.pat), default flags: `inst` hybrid, `wlim` none. Its trace shows attempt 2, a 53-state NFA, stopped after 1 transition by the limit.
- "Like the element count" is also not true: `Ctx.subset_elems` starts at 0 in every attempt (`memset(&cx, 0, ...)` in the attempt loop, src/core/compile.c:3085), whatever its comment says. The element budgets never starve a retry.
- Goal 3's measure (the engine is the same) cannot see this: both artifacts say `vm`. It should compare the prefilter stamps too.
- The text should say: the counter is per attempt like the element count, plus a bound on the number of attempts that may each spend it; or the retry gets a reserve of its own.

### LIMIT-4 CONFIRMED (speed / design; section 7 "Number", goal 3, the owner's order): 1.5 G units refuses a pattern that compiles today in 3.7 s and keeps its DFA
- Input: `[^b]{0,6600}b(?:[bit0]!|[bit1]"..|[bit2]..|[bit3]..)`, 2,080 characters, all ASCII/byte mode (file R/limit/t4x.pat; generator R/limit/gen.py `tail(4,"[^b]",6600)`). Default flags, `tree`: DFA artifact, 913,533 bytes, 3.67 s user time. `inst`: 66.0 G, 1,743 M units.
- `wlim`, default engine: a VM artifact, 56.7 G, and no prefilter (LIMIT-3). `wlim --engine=dfa`: refused after 56.7 G.
- Readable form, 52 characters: `[^b]{0,7700}b(?:[aceg]1|[cdgh]2|[e-h]3|[i-n]4|[km]5)`, default flags: today DFA, 68.1 G, 1,797 M units; `wlim` VM, no prefilter, 56.8 G.
- So for the caller the limit saves 14% of the compile and costs the DFA. The unit prices this family at 38 instructions, not 65: every byte class keeps every thread, so key cells carry the count and they are cheap.
- Near the limit already, default flags, DFA kept: the same with 6,000 (1,431 M units, 54 G) and three classes with 7,000 (1,085 M); `a{0,7400}b` beside the 8 alternatives of `bits8` (1,020 M, 70 G). "The dearest compile that must stay is 591 M" is true only of the population the author ran.
- With the emitted-size limits raised, six classes and 3,500 (R/limit/t62.pat, 1,723 M units, 66 G) also moves from DFA to VM.
- The dearest kept builds found, `inst`: default flags, the 52-character form with a sixth class `|[jlo]6`: 2,155 M units, 81.6 G, DFA. `--engine=dfa`, `[^b]{0,9200}b(?:` + the five classes: 2,539 M units, 96.1 G, DFA (975,676 bytes, under every cap). Both cross 1.5 G; I ran `wlim` on the 6,600 and the 7,700 five-class forms, not on these two.
- The cheapest runaway is 3,964 M, so no number has a factor of two on both sides. The text should say: the keep side is found by a search over counted repeats up to the state, cell, element and size caps, these patterns become keep rows, and either the number goes above 2.6 G or key cells get a smaller weight (about 38 instructions a unit where they dominate, against 65).

### LIMIT-5 CONFIRMED (speed, sections 4 and 7): the class automaton is work the unit does not count, 0.125 G per class in the prototype, and the "at most 0.08 to 0.19 G" price holds only for one class
- `[\p{L}\x{2190}]0|[\p{L}\x{2197}]1|...`, n alternatives, `-e utf8`: at 15, 30, 60 classes NFA building goes 0.03, 0.06, 0.12 G (`inst`) to 1.87, 3.74, 7.49 G (`wide`). At 60 the whole compile goes 5.81 to 11.41 G for the same VM artifact, with 4.6 M units counted. At 300 classes: 16.8 to 52.8 G, 0.0 M units.
- At 60 classes the attempt ends at the state cap and at 300 at the NFA cap, so the work is thrown away. The automaton is built for the forward and for the reverse direction.
- The text says the build should use a hash. It should make that a condition of building (with this family as the instruction-count row), not a remark, and say that class building stays outside the limit or is charged to it.
- NOTE (prototype only): past 64 automata its alphabet refinement runs once per NFA state again. 100 classes: 44.2 G of DFA time for 5.6 M units, 7,900 instructions a unit, 62.3 G against 5.8 G. The design's "once per automaton" needs a mark on the automaton, not a fixed list.

### LIMIT-6 CONFIRMED (speed of the matcher, section 4): the cure alone takes the prefilter from ordinary patterns, and the engine column cannot show it
- `\p{L}{30}[0-9]` `-e utf8`: today the DFA passes the state cap, and the overflow retry ships VM + count-collapsed prefilter (`ENGINE_SEL "collapsed-prefilter"`, `VM_PREFILTER "hybrid"`). With the cure the DFA fits the caps, is 11 MB of text, is declined for size, and row `decline-dfa-size` ships a VM with no prefilter (`"size-cap-retry"`, `"none"`). Same for `\P{L}{30}x` and `(?:\P{L}){40}x` (12 and 16 MB).
- Matcher cost: `\p{L}{30}[0-9]`, artifacts of `tree` and `wide` built with gcc -O2, one search over 100,000 bytes, whole process, no match in either: word text with numbers 1.64 M against 18.3 M instructions (11 times); letters only 1.63 M against 107.7 M (66 times). Files R/limit/m/.
- The compile spends 9.3 to 13 G rendering that text; no counter sees it, so 24.5 M units stand for 11.4 G (464 instructions a unit).
- The design's "one regression" (a prefilter that now fits, then a refusal by size) is the same class seen once. The fix it names, dropping the prefilter, is the opposite of what these need. The text should say: `decline-dfa-size` retries with the collapsed prefilter as `sel1-collapse` does, or the cure is not finished; and the census compares prefilter stamps.

### LIMIT-7 CONFIRMED on a lowered limit (design, section 7 "Counts"): over the whole compile, a retry that rebuilds is charged again, so a pattern can be refused on its third attempt
- `\w+&~\w*qaaa\w*` `--features all,bool-ops -e utf8 --ucp`: builds with lookaround or filter checkers skip the DFA memo (src/opt/dfamemo.c, "CHECKER-BEARING machine bypasses it"), so the three attempts of the size ladder spend 8.3, 7.7 and 7.7 M units. With `DW=20000000` each attempt fits alone and the compile is refused on the third, with the work limit's text; at the default limit the same pattern is refused by the size cap, so only the diagnostic changes here. I did not find a natural pattern at 1.5 G; the element cap (48 M, per attempt) usually stops such builds first.
- For builds the memo does serve, the text does not say what a hit costs. The element count is charged again on a hit and is part of the memo's key (`subset_before`, `subset_charge`). A whole-compile counter treated the same way would charge work not done, and in the key it would make every later attempt miss.
- The text should name the scope (attempt or compile), what a memo hit charges, and whether the memo key holds the counter.

### LIMIT-8 CONFIRMED (doc, section 3): the unit reads low by 3 to 4 times on lookaround and filter builds
- `(?:(?!aab)a){4000}` `--engine=dfa --max-lookaround-dfa-cells=4000000`: 13.4 G for 56.8 M units, 236 instructions a unit. `(?:(?!aab)(?!aac)(?!aad)a){800}`: 3.04 G for 14.5 M, 210. `\w+&~\w*qaaa\w*` (`wide`): 4.64 G for 23.6 M, 197.
- The text gives 158 as the one outlier. None of mine is dangerous today, because the element cap stops them near 13 to 17 G; the note should say that this cap, not the new limit, bounds them, so it may not be raised or dropped on the new limit's account.

### LIMIT-9 CONFIRMED (doc, sections 1, 7 and 11): "without it no engine choice moved" is not true in general
- `[^b]{0,9000}b(?:[ac]1|[cd]2)`: today VM (automatic budget, 27.7 G); `inst --max-auto-dfa-elems=48000000`: DFA, 37.6 G, 703,737 bytes. The move is in the caller's favour, but it is an engine move, and it belongs in the owner's question.
- The price of removal held: 1.2 to 1.6 times on four patterns (below). With LIMIT-3 the removal also costs a prefilter: at 30 M elements y4 stops at 1,227 M units and retries well; without the budget it runs into the work limit.

## PROBED-AND-HELD
- Removing the automatic budget, 4 patterns that it stops and that stay VM: 27.0 to 34.8 G, 50.0 to 61.0 G, 9.7 to 15.4 G, 14.1 to 22.9 G. None over the design's 1.7 times.
- The cure's NFA size, 12 classes (small non-ASCII, negated, script, plane-crossing) at 40 copies, forward and reverse: never larger than today's, 24 of 24 machines. `[é-ü]{1,1000}`: no change in cost.
- `[^é]{20000}`: 0.15 to 0.31 G, 2.1 times, all NFA building before the cap.
- Below the limit, `wlim` and `wide` gave the same engine and the same units on 4 patterns checked in both.
- Optional machines: read only (`decline_arrival`, src/ir/dfa.c): an optional machine is dropped without a refusal. Not run at the limit.
- NOT MEASURED: src/facts/kset.c walks apart from the rest of "other", island machines, `--max-nfa-states` raised.

## End
CRITIC COMPLETE
