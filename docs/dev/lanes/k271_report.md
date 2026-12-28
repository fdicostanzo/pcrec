# K271: a one-pass `^` search that gives up costs about what ships

## Summary

- **The three patterns of K271 now cost 1.79, 1.55 and 1.20 times their `-fno-one-pass-caret` compile,** in instructions; they cost 42, 41 and 23 times. Their bytes are unchanged.
- **0 movers in the corpus.** 6,893 patterns, six option sets, each with and without the switch: 82,716 compiles, 0 differ from lane/caretua5 in C, messages or exit code.
- **The cause.** The one-pass search builds two machines, one forward and one backward. In all three patterns the forward one is built whole and the backward one ends at the cap on its table (2,000,000 cells, about 20,000 states). The caps count what is STORED. Nearly all the cost is in what is VISITED while a state is made: 70 to 78% of the instructions are in the closure walk.
- **The bound.** One machine of a one-pass search may cost 8,000,000 closure steps (`PCREC_MAX_ONE_PASS_WORK`). A machine past it ends the search as the other caps do, and the switch's compile ships.
- **What it takes away.** Of 192 random compiles that shipped the one-pass artifact, 2 lose it. Both are dear machines that would have fitted; they get the attempt scan. No corpus pattern is one.
- **What it leaves: a second kind this bound does not mend.** Where the EMITTED-SIZE limit ends the search, giving up still costs up to 5.3 times what ships, and up to 22 G instructions more (29.8 G against 7.6 G on `(?:^|x)\p{Lu}{1,34}\p{N}*,`, utf8). None of the three patterns is of this kind, nor did I find a bound for it. See Decisions.
- **Review r408:** F1, F2 and F3 (ruling R-1) are done, one commit each.

### Where the instructions went

M = million. "Visited" is NFA states visited by the closures.

| pattern (utf8) | instructions, with the search | with the switch | states forward / backward | visited, both machines | visited, attempt scan's machine | instructions now |
|---|---|---|---|---|---|---|
| `^(?:\p{L}{1,17} ){2}\|(?:\p{L}{1,8} ){2}` | 36,636 M | 866 M | 17,955 / refused near 20,000 | 579 M | 0.05 M | 1,561 M |
| `(?:^\|\s)\p{L}+.*x.{0,33}` | 24,287 M | 593 M | 14,240 / refused near 20,000 | 371 M | 0.15 M | 933 M |
| `(?:\p{L}+\|^a)(?:\p{L}{1,26} ){2}` | 83,368 M | 3,615 M | 19,030 / refused near 20,000 | 1,382 M | 14 M | 4,344 M |

The attempt scan's machine passes its own cap too, at 10,000 states; the artifact that ships holds a smaller prefilter (2,872, 1,113 and 1,796 states).

## Decisions

- **The unit is a closure step, and it is fitted.** Over about 140 patterns that gave up, 58 instructions go to each NFA state visited, 7.7 to each thread stepped and 537 to each transition. So a transition counts 9 steps and a thread an eighth. The fit is within 20% on all but one (31%). My first bound counted the visits alone and left two of the three patterns over 2 times.
- **8,000,000 is what the compile that ships pays for its own refused machine.** 10,000 states of about 100 byte classes at 9 steps a transition is 9 M; the three measure 7.7, 9.4 and 23.2 M. It is 3.5 times the dearest machine of any corpus pattern that ships the search (2,300,286; the next is 758,376).
- **Asked only under `--engine=auto`.** `--engine=dfa`, `-fprefilter` and a pattern with an `&` have asked for the DFA by name or have no VM, so they keep the old caps and the old cost. Each exemption has a witness that would lose the search without it.
- **Tested once a state, not once a transition.** The finer test cost every compile about 3%; this one costs 0.4 to 1.8% on the three patterns under the switch.
- **What is left, on 400 random patterns in two encodings.** Compiles that give up at over 2 times: 178 before, 54 now. Worst: 79.8 before, 6.4 now. Median: 2.5 before, 1.22 now. Two kinds remain.
  - 22 where this limit or a state cap ends the search. The extra is at most 1.05 G instructions; the ratio is high only where the second compile is small.
  - 32 where the emitted-size limit ends it: up to 5.3 times and 22 G more, about the same as before this lane. The machines fit every cap and are built and written before the size is known. Compiles that ship the one-pass artifact cost the same 4 to 5 times, so a bound on work low enough to stop these would take the search from patterns that ship it. A size forecast before the text is written might tell them apart; I did not try one. Main may want this as a row of its own.
- **Not fixed, the deeper cost.** A closure over a wide class under a count visits hundreds of NFA states for each one it stores. That is every DFA build's cost, not this search's. It is a candidate row for main.
- **Three existing cells of `one_pass_caret_check.py` now end for another reason** (`sel1-collapse` or `sel1-drop`); each still ships the switch's compile. Two cheaper patterns took over the reasons `drop-prefilter` and `decline-dfa-size`.
- **F1.** The paragraph gives the limit, what it does not cover, and the cost under `--engine=dfa`: two to three times a like pattern without the `^`. That last figure is r408's, not mine.
- **F2.** The witness still runs twice under the bound: 16,122 allocations against 2,369 with one run, a control that fails if it stops. It takes 200 trials spread evenly in each mode, not every allocation.
- **F3.** Measured on `(?:^|x)[ab]*a[ab]{12}c`: the listing's count is that of `-o -`; `-o s.c` states 91 bytes more, and a longer name more again.
- **The mech shards stay 120;** the planner was run by hand, as in caretua4 and caretua5.

## Checks run

| check | result |
|---|---|
| `movers5.py` against lane/caretua5's binary | 0 of 82,716 differ |
| `three.sh` (same bytes; instruction ratio) | same; 1.79, 1.55, 1.20 |
| `make strict` | pass; run before the r408 commits, which change no file under src |
| `make test-codegen` | pass, 23 of 23 scripts |
| `one_pass_caret_check.py` | pass, 90 checks; red once before (three moved reasons, one bad new cell of mine) |
| `make test-registry` | red once (its own count of limit checks, 46 to 47), pass after |
| `tests/resource` | pass; new section 1k: 18.2 M steps against 10.2 M, 18.5 against 10.5, 32.8 against 24.8 |
| `make alloc-locked` | red once (the new witness lacked its feature set), pass after: 71 witnesses, and the command line's own sweep |
| cloud population, sabotage anchors, reach arms | pass |

| sabotage | plants | seen by |
|---|---|---|
| S5774 | no bound | DETECTED (resource, fallbacktable) |
| S5775 | the bound under `--engine=dfa` | DETECTED (fallbacktable, 1 fail) |
| S5776 | the walk left out of the work | DETECTED (resource, 2 fails) |
| S5777 | the bound on a pattern with an `&` | DETECTED (fallbacktable, 1 fail) |

The `-fprefilter` exemption has its own cell in `one_pass_caret_check.py` and no row.

Counts of instructions are `perf stat`'s user-mode counts; nothing here is a time.

## State at handoff

- Everything is committed on `lane/k271`, which sits on lane/caretua5; the two land together.
- **For main:** K271's entry in `known_issues.md` (it is only on main): the three patterns are mended, the emitted-size kind is not, so narrow it or close it with a new entry; the pins FILEPIN and ABASEPIN; the full suite.
- No emitted byte moves, so there is no abi step. No `.rxt` file changed, so no corpus pin moves.
- Evidence and scripts: `k271_evidence/`. `count.patch` is the counting build used for the first measurement.
