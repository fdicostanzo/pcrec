# hunt4: what the backward pass and its distances assume, and how each was attacked

Lane hunt4, 2026-12-28. Lines are of this branch's base (515b7fa05, K277's fix in). "Plant n" = the planted mistake that breaks the sentence
(`hunt4_evidence/mkplants.py`; counts in the report). Lists are those of `gen_back.py`: `seq3`, `seq4` (every sequence of three, four items), `nl3` (the
same round a final newline), `same3` (one body as lookbehind and lookahead), `two`, `alt`, `rnd`, `utf`, `long`, `edge` (random), `cap` (with captures).
"Held" = no wrong answer on the patterns run; it says nothing beyond them. "Read" = I also tried to break the written argument on paper and could not.

| # | the sentence | where | attacked with | result |
|---|---|---|---|---|
| **what is recorded** | | | | |
| 1 | walking back, the least `position + distance` is the start | `emit_dfa.c:7862` (`acc_record`, MIN) | two lookbehinds of different lengths that may be left out; plant 3 | held |
| 2 | a counted run's own accept may be left out only where the next state's distance is at most one more | `emit_dfa.c:7900` | `edge`, `long`; plants 1 (K277 undone), 2 (the bound one wider) | held; read |
| 3 | a stop inside a counted run records one distance, the same for every state of the run | `emit_dfa.c:15180`, the else arm | `edge`, `long`; plants 9, 18 | held |
| 4 | walking forward, the later accept wins whatever its distance | `emit_dfa.c:7874` (KEEP) | lookaheads after and inside runs, `alt`; plant 6 | held; read: a certain accept cuts every thing below it, so a later one is always preferred |
| 5 | a machine with no reachable distance needs no value | `dfa.c:3968` (`dist_accept_walk`) | lookarounds of one character beside longer ones; plant 17 | held |
| **crossing the search start, and position 0** | | | | |
| 6 | below the search start only accepts already made go on, so nothing new can begin there | `dfa.c:3664` (`twin_of`), `emit_dfa.c:7972` | every start position of every text; plant 5 | held; read |
| 7 | the twin's own checkers bound the walk, no second floor is needed | `emit_dfa.c:7943` | lookbehinds longer than the text before the start (`long`) | held |
| 8 | at position 0 an undecided lookbehind is one that failed | `dfa.c:3419` (`view_edge`), `emit_dfa.c:7956` | negative lookbehinds on short texts; plants 4, 14 | held |
| 9 | the edge table may fold into the accept table where every cell a run reads is equal | `emit_dfa.c:15294` | the same; `seq3` | held |
| 10 | the byte before the search start is read by class, position 0 without one | `dir_rev_bound_accept` | `\b`, `\B` with lookbehinds, every start | held |
| **states treated as one** | | | | |
| 11 | two states are one if threads, payloads, accepts, distances, edge values and phase agree | `dfa.c:3225` (`intern`) | all lists; the hash knob not used | held; read |
| 12 | the minimizer splits on the whole accept value, and a twin is one more transition | `minimize.c:86`, `:169` | all lists; plants 11, 12 | held |
| 13 | states of one counted run have one twin, one distance, one end view | `scanedge.c:382` | `edge`, `two`; plants 8, 9 | held |
| 14 | a state entered by a view or by the switch to a twin heads no run | `scanedge.c:418`, `:512` | search starts inside runs; plant 10 | held |
| 15 | a step's target depends only on phase, byte class, threads, payloads and pending checkers | `dfa.c:3603` (`step_target`) | `same3`, `two` | held; read |
| 16 | a payload edit is a function of payload, edit and argument | `dfa.c:1809` (`pay_edit`) | loops round several lookarounds (`rnd`) | held; read |
| 17 | a machine with a checker is never kept in the memo | `dfamemo.c:19` and `pcrec_build_min_dfa` | reading | true as written |
| 18 | a stay skip on one state: the last place has the least start | `dir_rev_skip` | unlimited runs beside lookbehinds | held; read |
| **lookarounds the walk has already read** | | | | |
| 19 | a checker may be set back to its start where no thread can meet it within its reach | `dfa.c:1969`, the table at `:2359` | lookbehinds of 4 to 14 after runs; plant 15 | held; read |
| 20 | the walk before the search start reads the longest checker's reach, no more | `dfa.c:2183` | every start; plant 16 | held |
| 21 | its short forms (count of bytes, last deciding byte) equal the plain walk | `dfa.c:2109`, `:2119` | `[ab]{n}`, `a{n}` and `ba{n}` bodies (`long`) | held; read |
| 22 | several accepts at one place: the least distance walking back, the first in priority walking forward | `dfa.c:2755` (`clo_accept`) | `(?:(?<=aa)\|(?<=aab?))` shapes in `alt`, `rnd`; plant 13 | held |
| **from the end** | | | | |
| 23 | one seed is enough where no match can end by consuming the final newline | `emit_dfa.c:16436`, `:16709` | `nl3`: `$`, `\Z`, `(?=\n?\n)`, `(?!\n?\n)`, `\n?$`; set `no-rev-end-onewalk` | held |
| 24 | the seed before a final newline depends on that byte alone (`s1u`, never the start-index column) | `emit_dfa.c:16678` | `a$(?=\n?\n)`, `a$(?!\n?\n)` and `nl3` | held |
| 25 | the empty match at the end is read as yes or no there: nothing is behind it yet | `emit_dfa.c:16714` (`zero_at_n`) | `nl3`; plant 7 | held |
| **other ways to the same answer** | | | | |
| 26 | match-here (`_match`) equals the search held to one place | the anchored machine | asked at every place of every text, against `PCRE2_ANCHORED` | held |
| 27 | find-all goes on from a match's end with the text before it in view | `_next` | from 0 and 1 on every text | held |
