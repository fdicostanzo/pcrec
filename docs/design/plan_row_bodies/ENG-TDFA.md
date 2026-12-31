# [ENG-TDFA]: long form

Moved verbatim from docs/dev/plan.md, 2026-12-29 (charter over its line limit).

NOTE (2026-11-12, lane capspike, studies/dfacap_spike/): a priority-ordered tagged DFA matched PCRE2 capture offsets exactly: 70 hard cases (incl. re2c's lazy doubt (a*)|(a*?), K18 empty iterations, last-iteration restore) and 730 of the 815 captures-only census patterns over ~752k subjects, 0 mismatches; copy-free after fixed-offset tags + union-find register colouring (all 730 anchored; 695 unanchored). Chained to [COND-FAMILY]'s plan (Frank 2026-11-12). Proposed Stage 1 admission: copy-free after fixed offsets.

## Before step T4 of tag_design.md

2026-12-29 (r413 C1 to C3, before step T4 of tag_design.md, before any data): the bar where matches are rare is "not slower" (manager); a regime with fewer than 10 ratios is printed NOT JUDGED; text and drill.py agree on the control; add `^(.+),..,(.+)$` with 8 and 12 fields on `,,,` and `a,a,a,`.

## Carried from review r416 (2026-12-29)

- T2: record pcrec's own instructions and memory for its largest finishes beside gcc's cost (F12: 576 MB at the cap against 222 MB for a search); pin the register copies run for the 28 and keep or drop the two orderings in `colour` on that (F14); the forced VM as second witness, and the groups of declined patterns under the default (F18); the walk's plants `before` and `loopend`.
- Before T3: a work limit on the finish's rows, as K271 has (F10); the finish is built again in each attempt, up to 7 times (F11).

## Carried from review r418 (2026-12-29), before T3

- F3: gcc's work on a walk of n states grows with the square and more: `(a|b)*a(?:a|b){9}` costs 149 times the artifact without groups, past the design's own mark of 10. A bound needs a ruling and the sizes of the 28.
- F4: `(a*)(b*)..`: the walk's C grows with the cube of the groups (8, 37, 202 KB at 8, 16, 32), held only by the code limit.
- F10: `rx_next(it, NULL)` runs the walk though nobody reads the groups (+9 and +24 % on two patterns).
- Fields split by a byte they can hold (`^(.+)\W(.+)..$`): C with the square of the fields, 20 are over the code limit. pcrec's own work on comma fields grows with the cube (lane tagt2's report; r416 F10, F12).
- A case for T3's table: match-here of `(\s+){2}$` on n spaces and an `x`: today a square in the text (2,888, 11,545, 43,005 M instructions at 8, 16, 32 KB), linear on the DFA.

## The owner's notes on the "work for gcc" criterion (2026-12-29, for the review and before T3)

Verbatim, asked to be kept until then: "Save these notes for when we get there: I'm not sure about the "it's a lot of work for gcc" criteria. Our current criteria are hard numbers like state or code size. This one feels more soft and squishy. I'm curious about why it's slow because jumps are bread and butter for compilers. Also, I'm not sure how important a criteria it is as precompiling is a factor to be optimized with a certain effort but ultimately a cost we accept as the nature of the project. I'd otherwise be interested to know the objective limit and how it could be turned up by a user." (OBSERVATIONS and questions; no ruling.)

- WHY IT IS SLOW, measured the same evening (gcc 15.2, x86-64, `(a|b)*a(?:a|b){9}`, `--features all --engine=dfa`, 1,024 states in the walk; user instructions of gcc): -O2 72,776 M; -O1 5,267 M; -O2 without FRE 31,033 M; without PRE 72,775 M (no change); without groups 486 M. `-ftime-report`: FRE and PRE take 82 % of the time. Those passes look for values already computed. Refuted: a second read of the byte (each state reads it once), the place of `at++` (68,163 M).
- LIKELY, not proved: at -O2 the pass goes round a loop until nothing changes, at -O1 it goes once; here all 1,024 states form one knot of loops in which every state can be entered from several others.
- A CURE WITHOUT A CRITERION, tried by hand: `__attribute__((optimize("O1")))` on that one function: 5,466 M under -O2, machine code 65,980 to 82,922 bytes. The walk's speed under it is not measured; clang ignores the attribute (it took 1.5 s, gcc 4.75 to 8 s).
- THE HARD NUMBERS TODAY: the walk's states (10,000, `--max-dfa-states-goto`; 4,096 where match-here has its own machine, no option), its C text (500,000 bytes, `--max-emit-code-bytes`).

### Answered (2026-12-29, lane gccwork; docs/dev/lanes/gccwork_report.md). It replaces LIKELY and A CURE above

- WHY: jumping back into the middle of code gcc has already read. At -O2 value numbering starts again at each state entered from behind: 287 visits a block, one at -O1. What counts is the size of ONE knot of states, not of the function. A second cause, long chains (`(?:(a{1,1000})b)*c`), is not cured by -O1.
- THE ATTRIBUTE IS OUT: gcc's manual, "should be used for debugging purposes only. It is not suitable in production code."
- THE WAY TO WRITE IT, for T3's design: ONE function, as today (docs/dev/lanes/growth_report.md, 2026-12-31). WITHDRAWN: the entry `switch` of gccwork_report.md (72,778 to 10,302 M on one pattern): on loops nested in loops it doubles gcc's work with each level, 1,499 M at 30 levels against over 120 s with it.
  Functions cut where the DFA moves only forward (the owner's idea) are safe, right and cost no instructions, but save nothing: gcc is slow where all states reach each other, and nothing can be cut there. One function a state with tail jumps overflows the stack on a 4 MB match unless the compiler has `musttail` (gcc 15 by the lane's memory; CI has 13.3). The table form: 711 M, the find-all 1.4 to 1.6 times.
- FOR T3's DEFAULT, not ruled (**groups-knot-limit**, for the owner with T3): a walk with 256 or more states that all reach each other stays on today's engine, with an option to raise the number. One pattern of the 449, none of the 28.
- IT HARDLY MATTERS: of 449 patterns that get a group step, 439 cost gcc LESS than today's artifact.
- THE LIMIT: no compile-time criterion. Two hard numbers bound gcc's work (about 0.1 M times the square of the states). Proposed for T3: one state limit of the group step's own, 10,000, that a user can raise (his last question); an option is a caller-visible thing, so its name goes to him with T3. Until then K280.
- FIRST for T3 (the owner's question of 2026-12-29 on `(a+)x*b{5000}c`): the build of the group machine stops where the groups are decided, as the walk does; today it builds the whole pattern's states and drops them after the limit has counted them (K280).

## First timing, 2026-12-30 (moving groups by `--engine=dfa`)
28 of 28 records faster, middle 0.446 of today, level with PCRE2's JIT (`docs/dev/lanes/groups1_evidence/table.txt`; one placement a program). Losses only
where matches are rare; none comes from reporting groups, and three of the seven do not repeat (`docs/dev/lanes/losswhy_report.md`, causes 1 and 2 are the
real ones). A second timing links each program in several placements.

## After the switch (review r423, 2026-12-30; plan items, none blocks the landing)
- F3: a work limit for a split's attempt, whose crossing takes `decline-split`; today a split tried and dropped can cost 9,587 M instructions (0.94 s, 150 MB)
  against 32 M for the artifact that ships. Trigger: a real pattern that does it, or T3.
- F11: a dropped split without lookarounds builds one machine twice; two tested lines in the machine memo's key (`docs/dev/reviews/r423_u4d4-switch/fix_memo_key.diff`:
  97,065 -> 59,003 M instructions, 0 corpus rows move). Its header chose the wider key on purpose: its own small unit, first after the landing.
- F12: a split's search entries still write the storage of a search that can give up (gcc removes it at -O2). Trigger: the entry table is next opened.
- F8b: a plant in `vm_retry_attempts` no suite sees; with the next change to check_entries.py.
