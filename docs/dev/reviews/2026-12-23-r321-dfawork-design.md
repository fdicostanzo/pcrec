# r321 dfawork (design): what bounds the work of a DFA build

Subject: docs/design/dfa_engine/build_work.md at 0b0bc74ba (lane/dfawork), with its evidence and prototype patches. Build tree: main e15386a56; src is unchanged since the subject's base.
Critic texts and the coordinator's re-runs: `review/` (soundness.md, limit.md, general.md, verify.md).

**Proposed verdict: revise, then a short re-check; no build go on this text.** The new node kind is the right cure and the gain is real. But the text as written builds wrong answers, its limit takes the DFA from patterns that compile today in under 4 seconds, and the cure makes another family of short patterns 50 times dearer.

## Lenses

| lens | model | question | why chosen |
|---|---|---|---|
| soundness | opus | does the new node change an answer, a stamp or a derived fact? | answer identity is the owner's first rule |
| limit (complexity + contract) | opus | do the costs and the limit hold on patterns the author did not measure? | the unit and its number were fitted on the author's populations |
| general (general form, premise, goals, rulings) | opus | is a second node kind the right form? | the launcher's question; carries the two standing questions |

Caught by two lenses independently: the wrong answers (soundness, general). The coordinator found the NFA-cap family before the critics; limit found it independently and took it further. All else came from one lens.

## Findings

Ids are this review's; the critics' ids are in brackets. FIX-NOW means: in the design, before a build go.

**F1 (answer) [SOUND-1, GEN-3]. FIX-NOW.** The table of readers misses `land_char_from` (src/facts/kset.c), which steps every state to `t1`. On the new node `t1` is the class's exit, so one byte counts as a whole character, a false fact is granted, and the match start is wrong. `[éα]x|[èβ]` under UTF-8 on `éè`: (0,4), correct is (2,4), at default options. With the one line taught the cases are right and the artifacts are the same as today's.
The design should have one function "next state on byte b" and one that lists successors, make `t1` of the new kind unusable, and take its reader list from a grep of every `t1`, not from what the prototype met.

**F2 (evidence) [SOUND-3]. FIX-NOW.** The evidence could not have found F1: no population has a non-ASCII literal or narrow class beside a wide one, and the movers were compared with today's build only. The design's test list would have stayed green too. Add the failing patterns as rows, a population of mixed classes and literals checked against libpcre2, and one sabotage per taught reader.

**F3 (answer or memory, by reading) [SOUND-2]. FIX-NOW.** The text keeps the automaton in the compile's arena and lets the machine memo compare it. That arena is freed after every attempt and the memo lives across attempts. The memo must compare or own the content, or the automata must live as long as the memo.

**F4 (memory) [SOUND-4]. FIX-NOW.** Two walks in kset.c write successors into a buffer of one entry per state. With many successors that overflows: a real class writes 25 entries where there are 14. The prototype hides it with a factor of 70. Push each successor through the walk's marks directly.

**F5 (speed) [LIMIT-1, LIMIT-2, coordinator]. FIX-NOW: decide and state it.** The cure makes doomed builds long. Today the NFA state cap stops a counted wide class at once; with fewer states it passes, and the machine is built until a later cap stops it, for the same VM artifact. `(?:\p{L}?[0-9]?){200}x`: 0.81 to 42.0 G. `[^a]{8000}`: 0.14 to 10.3 G. With the whole design `(?:\p{L}?[0-9]?[a-f]?){280}x`: 0.82 to 70.5 G, and its prefilter is lost. "At most 2.3 times" is false and goal 1 is missed. The new limit is far above these builds. The design must measure families on both sides of the NFA cap, then either accept the price in the open or name what stops them early.

**F6 (speed, the owner's order) [LIMIT-4]. FIX-NOW.** The limit's number is wrong. `[^b]{0,7700}b(?:[aceg]1|[cdgh]2|[e-h]3|[i-n]4|[km]5)`, 52 characters, keeps its DFA today at 68 G and 1,797 M units; with the limit it becomes a VM without a prefilter after 57 G, and `--engine=dfa` refuses it. A 2,080-character relative takes 3.67 s today. The dearest kept build found has 2,539 M units; the cheapest runaway has 3,964 M, so no number has a factor of two on both sides in this unit. These patterns cost about 38 instructions a unit, not 65, because key cells are cheap. Reweighing key cells should widen the gap; if not, the number goes above 2.6 G. Either way these patterns become keep rows.

**F7 (matcher speed) [LIMIT-3, LIMIT-7]. FIX-NOW.** The counter runs over the whole compile, so after it fires the retry's small prefilter machine is refused at its first step and the VM ships without a prefilter. "Like the element count" is not true: that count starts at zero in each attempt. Count per attempt and state the bound as attempts times the limit, or reserve a share for the retry. Also say what a memo hit charges and that the memo key does not hold the counter.

**F8 (matcher speed) [LIMIT-6]. FIX-NOW.** The cure alone takes the prefilter from ordinary patterns. `\p{L}{30}[0-9]`: the DFA now fits the state cap, is then too large as text, and that retry row ships no prefilter. One search over 100,000 letters: 1.8 M instructions today, 107 M with the cure. The design saw this class once and proposes the opposite fix (drop the prefilter). The size decline should retry with the collapsed prefilter, as the overflow decline does. The census must compare prefilter stamps, since the engine column says `vm` on both sides.

**F9 (speed) [LIMIT-5]. FIX-NOW.** Building the class automaton is not counted and costs 0.125 G per different class in the prototype: 60 classes take the compile from 5.8 to 11.4 G. The hash is a condition of building, with this family as its test, and the shared-automaton mark must hold for any number of classes.

**F10 (ruling) [GEN-1]. FIX-NOW, owner question.** D129 item 4 dropped this very piece ("S5, minimal-automaton splice", cls_tree_design.md section 3.2) because it buys compile time only and the character-stepped machine was to remove the cost. The design does not mention it. The case for reopening is good: K200's witnesses are new, and ordinary `\p{L}` patterns still expand into bytes. It must be put to the owner before the build.

**F11 (design) [GEN-2 and the rivals]. FIX-NOW (text).** The choice of a new kind HOLDS, and the text should argue it. The character-stepped node cannot carry this: in a byte-stepped machine a thread must remember where it is inside the character, which is exactly the new node's number. The same automaton in ordinary states needs no reader changes, but costs 9.4 against 2.8 G on the 86-character witness and 682 against 240 G on 70 generated patterns, with one pattern at 172 G.

**F12 (design) [GEN-4]. FIX-NOW.** The part left on the old lowering is wider than stated: it covers every `&` pattern, and those have no VM to fall back on. Teaching the checker product took 5 changed lines in a scratch build; the 42-character witness with `&~.*xx.*` then compiles, where the proposal refuses it. Until taught, `near_table` and the end-mark copy must refuse the new kind by an internal error (SOUND-6).

**F13 (design, suspected) [GEN-5]. PLAN.** Marked tails keep the old lowering because a copy's states must be contiguous. A successor list per state would lift that and delete the second lowering. Name it as the step that ends the two lowerings, with a trigger.

**F14 (speed, design) [GEN-7, LIMIT-9]. FIX-NOW.** Removing the automatic budget was not measured on `&` patterns: `\p{L}{1,8}&~.*xx.*` goes from 7.3 to 20.9 G and is refused both times; the text says at worst 1.7 times. "No engine choice moved" is also false in general (`[^b]{0,9000}b(?:[ac]1|[cd]2)` gains a DFA). Order the removal after F12 and add that population.

**F15 (doc) [GEN-8]. FIX-NOW.** The removal's list is short: a public field in lib/pcrec.h, six spec places (limits.md four, cli.md, match_api.md), the memo key, the decline table, and 18 test files, some of which use the budget as their lever. No ruling stands against it; cite [LIM-2].

**F16 (doc) [GEN-9, GEN-10, LIMIT-8, SOUND-5]. DOC.** The three witnesses of [REFUSE-EARLY] stay unanswered, so the row stays open; so does K204. Correctness is not among the goals and the goals are not in priority order. Lookaround builds cost 200 to 236 instructions a unit and are bounded by the element cap, not the new limit. The class map can get coarser with class merging off, so the identity gate must include the deny axes.

**F17 (design) [GEN-6]. NOTED.** The general form is a byte switch, and a word list could use it: 3.6 to 1.6 G for 300 words in a loop, no gain or a loss for flat lists. Name the kind that way; do not build the second use. Trigger: a real pattern with a word list in a loop over 1 G.

## Probed and held

- The gain: 16.4 to 1.28 G and 142.8 to 2.78 G reproduce, same artifacts.
- "Branches are disjoint, so order carries nothing": held for caseless, negated, `.` and \N classes, both directions.
- Soundness runs: 121 patterns, 91,829 answers at every start offset, a third of the subjects ill-formed; the only wrong answers are F1's. 107 of the 121 artifacts are byte-identical, so the independent evidence is the 14 that moved.
- The VM emitter reads no NFA. The new node never made an NFA larger (24 machines).
- Not run: \X (not implemented), set operations in classes, marked tails with the new node, optional machines at the limit.

## By-id completeness

SOUND-1 F1; 2 F3; 3 F2; 4 F4; 5 F16; 6 F1 and F12. LIMIT-1, 2 F5; 3, 7 F7; 4 F6; 5 F9; 6 F8; 8 F16; 9 F14. GEN-1 F10; 2 F11; 3 F1; 4 F12; 5 F13; 6 F17; 7 F14; 8 F15; 9, 10 F16.

## Freeze

main moved once during the round (69e1b6cd9, r320 filed): no change in src, cli, lib, memfn/src, tests, decisions, plan or known issues.

## Lessons for the guide

1. A change that makes an object SMALLER is measured on families around every cap on that object: a cap is also an early exit, and passing it can cost more than it saves.
2. "The engine did not change" is not "the matcher did not change": compare the prefilter stamps too.
3. A new node kind takes its reader list from a grep of the FIELDS it reinterprets, not of the kind names.

## Rulings (main, 2026-12-23)
Verdict accepted: REVISE, no build go on this text.
- **F10 comes first.** The owner dropped this piece on 2026-09-28 (D129 item 4). The revision starts only if he reopens it (question `wide-class-cure`). If he does not, F6, F7, F12, F14 and F15 are read again for a limit without the cure.
- **F1 to F9, F11, F12, F14, F15: FIX-NOW as proposed**, in the revision. On F5 the revision names what stops the doomed builds early; accepting the price in the open is not enough, since goal 1 is that a short pattern does not take seconds. On F6, reweigh the unit first; the number is raised only if that fails.
- **F13: PLAN**, as a named step in the design with its trigger; no plan row before a go. **F16: DOC**, in the revision. **F17: NOTED.**
- The auto-budget question waits for F12 and F14 and is not put to the owner now.
- After the revision: a re-check by one soundness and one cost critic.
- Process changes 1 to 4: accepted (CPLX-14, SIM-47, GEN-4, SD-28).
