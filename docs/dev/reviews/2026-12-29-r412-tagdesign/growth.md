# Critic growth, round r412 (tagdesign)

## Findings

All runs: scripts and outputs in R/growth (fam.txt, fam1.txt, fam2.txt, big2.txt, gcc2.txt, ord.txt, rt.txt, rt2.txt, rt3.txt). "Finish C" = the model's `gen.code` alone
with its class table; the page's sizes are whole objects. gcc 15 -O2; instructions and peak memory by perf_event / wait4.

### GROWTH-1 (CONFIRMED; size, and the owner's page; mend: text now, one count in T1; blast radius: page l.36, sections 1 and 2)
Attacks: "**The main risk was size, and it is gone.** ... never has more states, before merging, than the machine pcrec already builds without groups", and section 2
"Raw states are equal ... that is the construction, not luck."
The equality is of RAW states; what is emitted is the MINIMIZED finish, and there the gap grows with the pattern. The study's own nginx line with k optional tails
(client, server, request, upstream, host, referrer: nginx's real order), `python3 R/growth/big2.py`:

| tails | raw | finish states | the same machine without groups, minimized | writes + copies | finish C | finish object |
|---|---|---|---|---|---|---|
| 0 | 74 | 34 | 31 | 113 | 6.6 KB | 1.1 KB |
| 2 | 120 | 55 | 31 | 368 | 20 KB | 3.1 KB |
| 4 | 434 | 206 | 31 | 4,533 | 144 KB | 45 KB |
| 5 | 694 | 333 | 31 | 11,002 | 273 KB | 83 KB |
| 6 | 1,094 | 530 | 31 | 21,529 | 489 KB | 174 KB |

Without groups the minimized machine does not grow at all. With groups 2 -> 4 tails is x7 in C. Same shape elsewhere:
`^(.*?)(?:, NAME: "([^"]*)")?..$` with 2 / 4 / 8 fields: 108 / 428 / 1,521 states against 74 / 236 / 681, C 44 KB / 242 KB / 1.36 MB (x5.5 a doubling);
`^(?:(\w+)(=\w*)?[,;]?){1,12}$` 532 against 181, `{1,20}` 1,980 against 461, C 304 KB and 1.3 MB.
Comma fields, the page's example, are the kind case (k+1 states). Optional and repeated groups are the common large patterns that are not.
Say instead: "States no longer multiply. But the finish can merge fewer of them than the machine without groups, and the gap widens with each optional part: the
nginx line goes from 34 to 530 states as it gets six optional parts, where the machine without groups stays at 31. A size limit is what holds this, not the construction."

### GROWTH-2 (CONFIRMED; speed; mend: texts for the timing night; blast radius: page l.33, question 2, section 3, section 6)
Attacks: "None of the 28 costs more than today in a search that finds something; the least gain is 0.67", and question 2's leaning "where it can back up; that is where the large gains are".
True of the 28 with their texts. But where today's engine CAN back up and on this text hardly does, and the finish shifts registers on many bytes, the finish loses.
Every pattern below has VM_FRAMELESS 0, so the leaning of question 2 switches it ON. Instructions a byte, one match over a 64 KB subject, all groups equal
(`rt.py`, `rt3.py`); n = 128 and 256 KB as well:

| pattern | text | states / registers / widest step | today | DFA with groups | no groups |
|---|---|---|---|---|---|
| `^(.*),(.*)..$` 12 fields | only commas | 13/11/11 | 24.0 | 34.0 | 12.0 |
| the same, 32 fields | only commas | 33/31/31 | 24.0 | **74.0** | 12.0 |
| `(.*)[a-z](.*)[a-z]..` 8 / 16 groups | prose | 9/7/7, 17/15/15 | 23.0, 24.0 | 28.0, 36.3 | 11, 12 |
| `^(.+)\W(.+)\W(.+)$` | prose | 16/5/4 | 24.1 | 29.7 | 12.0 |
| `^(.+)\W(.+)\W(.+)\W(.+)$` | prose | 27/9/8 | 24.1 | 32.7 | 12.0 |
| the same, 6 / 12 groups | prose | 58/20/18, 223/77/72 | 24.5, 55.0 (32.5 at 256 KB) | 38.7, 65.1 | 12, 13 |
| `^(.+)\s+(.+)\s+(.+)$` | prose | 19/10/8 | 24.1 | 28.8 | 12.0 |

Cause: today's second run is about 12 instructions a byte plus a fixed cost for its few steps back from the END (`.*` runs to the end, the last separators are near it); the finish
pays its copies at EVERY separator from the start. It is not a long-text effect only: `(.+)\W..` with 4 groups already loses at 320 bytes (10,453 against 10,080) and
8 class-separated groups at 640 (17,857 against 16,405), `rt2.txt`. On short texts the same patterns win by 1.4 to 180 times. The cross-over is subject length x separator density.
The timing night cannot see it: every text of `big.py` has at most 206 bytes a match (instr_record.txt), except `kv` and `nested-ab`, which hold many matches a record.
Section 6's row 3 only judges the patterns and texts it is given.
Say instead: "None of the 28, whose matches are at most about 200 bytes. On long matches with a separator every few bytes it costs more: 1.2 to 1.4 times today's instructions for three to
four `(.+)`-like groups, 3.1 times for 32 fields of nothing but commas." Add to section 6 before any data: one regime of long matches (4 KB and 64 KB) and one of dense separators.

### GROWTH-3 (CONFIRMED; compile cost; mend: one number or one gate in T2; blast radius: section 2, T2, section 3 last bullet)
Attacks: "Step 2 uses the existing emitted-size limits, no new number."
The limits do bind (500,000 bytes outside tables, 1,000,000 in all, checked after emission, compile.c:4870-4871), and nothing I found under them passes D45's 10 s. But they leave no margin, and bytes do not predict the cost here:
`^(?:(\w+)[,;]?){1,34}$` has 1,159 states, FOUR classes, 2 registers; finish C 432 KB (admitted); gcc 99,600 M instructions, 7.7 s. `{1,36}`: 484 KB, 123,400 M, 9.7 s.
Today's artifact of the first: 2,700 M instructions, 0.2 s, 20 KB of object against 56 KB for the finish alone. So `--engine=dfa` costs its caller 37 times the gcc work. `nginx6`'s finish has the same
bytes (489 KB) and costs 35,000 M: a factor 3.5 at equal size. Per doubling of the repeat count (8, 16, 32): C x3.9, x4.0; gcc x6.3, x10.2.
limits.h says itself that the 500,000 was placed in a gap measured on VM programs and that it "is not a compile-cost oracle". Over the cap: `{1,20}` with two groups emits 1.3 MB, gcc 14 s (refused, rightly).
Say instead: "The existing limits hold, just: the dearest finish they admit that a critic found takes gcc about 10 s, against 0.2 s today." T2 should record gcc's cost of its largest
admitted finishes; step 3's `groups-growth` row (half as large again) refuses this whole family by default (3.4 times), so the exposure is `--engine=dfa` only.

### GROWTH-4 (CONFIRMED; compile cost, design; mend: small, one line of the worklist plus where the charge sits; blast radius: section 1 "one analysis", section 2)
Attacks: "It is a greatest fixed point by partition refinement, cost about (steps) x (slots of a state); it is charged to the existing subset budget."
The model does not cost that. Its worklist is last-in first-out (tagmodel.py, `work.pop()`), and one state's partition is split once per slot (counted: 65 changes of one state at 64 fields, 278 at
`(.*)a(.*)b..` 24). Slot visits against the page's formula, `ord.py`:

| pattern | formula | last-in first-out (the model) | first-in first-out |
|---|---|---|---|
| comma fields 16 / 32 / 64 | 7,491 / 51,331 / 379,139 | 96,301 / 1,280,357 / 18,577,109 (x13, x25, x49) | 14,982 / 102,662 / 758,278 (x2.0) |
| `(.+)\W(.+)..` 8 / 16 | 17,100 / 208,276 | 99,930 / 4,895,540 | 26,353 / 322,925 (x1.6) |
| `(\S+)\s+..` 64 | 51,055 | 1,490,349 | 68,334 (x1.3) |

Same registers in all orders. Growth is x14.5 a doubling as modelled, x7.4 in order of arrival. The stated bound is therefore wrong as a worst case: each change splits a set, so a state changes at most
(slots + 2) times and the bound is (steps) x (slots) SQUARED; finite, never a loop. Consequence if T1 copies the model: by extrapolation about 75 comma fields would cross the auto route's 30,000,000 and about 80
the hard 48,000,000 (SUSPECTED, not run), for a finish of some 80 states; and a charge by the page's formula would be 49 times too low.
Say instead: "worst case (steps) x (slots) squared, about twice (steps) x (slots) when states are served in order of arrival; every slot visit is charged, at the visit." T1 must name the order; its test is the 64-field pattern's count.

### GROWTH-5 (CONFIRMED; scope of the gain; mend: text; blast radius: page l.12 "log lines", G1)
The search, not the finish, is the first to leave: nginx's error line with its six real optional parts is refused as a DFA WITHOUT groups (`--engine=dfa --no-captures`: "1075558 bytes of emitted C
source (limit 1000000"); by default it ships as VM with no prefilter, ENGINE_SEL "size-cap-retry" (R/growth/cap.sh). So this design gives that pattern nothing, though its finish (530 states, 489 KB) fits the limits
by itself. At five parts: 648 KB without groups + 273 KB of finish = about 920 KB, just inside. The page's nginx row has four. Section 2 lists `((a)|ab){0,4000}c` and `(.*)x(.{14})`, which nobody writes; it should
list this one, and say that the finish's bytes come on top of the search's under one shared cap.

### GROWTH-6 (CONFIRMED numbers; size/doc; mend: one sentence and one check; blast radius: limits.md section 5, T2)
Attacks: "registers as locals". No limit names registers. They grow with the square of the groups: `^(.*)a(.*)b..$` with 4 / 8 / 16 / 24 groups: 6 / 28 / 120 / 276 registers, 22 / 140 / 920 / 2,852 writes
(26 states at 24 groups). gcc's frame for the finish (-fstack-usage): 856 bytes at 16 groups, 2,104 at 24, 1,472 for 16 `(.+)\W` groups. limits.md [5 par. 2] promises
the entry's own frame stays under one 4 KB page; a finish inlined there passes it at some 35 groups (SUSPECTED: extrapolated). T2: keep the finish out of line or refuse past a register count, and say which.


## PROBED-AND-HELD

- Linear in the match: instructions a byte equal to two digits at 64, 128 and 256 KB for 9 matching patterns in rt.txt and 10 in rt3.txt (up to 72 writes on a step); registers never make it worse than linear. It never costs what a
  backtracking run costs at its worst: `(.+)\W..` 12 groups at 80 bytes 2,592 against 472,507.
- Raw states equal with and without groups: not attacked again (358 in ratio.txt); used, not re-proved.
- The families of grow.py at twice and four times its sizes: comma fields to 64 (65 states, 63 registers, 7.4 KB object), `(\S+)\s+` to 64 (129 states, 126 registers, one write a step): states linear, as the page says.
- Alternation arms `(a+)=(\d+);|..` 4/8/16: 14/26/50 states, 2 writes at most; arms that overlap `(\w+),|(\w+);|..` 2/4/8: 3 states. Nested `(?:((\w+),?)+;?)+` 2/4/8 deep: 5/7/11 states, 4/8/16 registers.
  `(?:(.*),(.*);){1,k}` to 32: 95 states against 4 without groups, but 25 KB of C. All mild.
- Wide classes (`([\w.-]+)[^\x00-\x1f,;:]..` 2/4/8): 7/24/94 states, as `(.+)\W`.
- The fixpoint ends: each change splits a set; largest seen 278 changes of one state.
- Minimizing twice: pcrec's primitive is O(n x classes + m log m) (minimize.c header), any number of labels; two passes over at most 4,096 states are cheap beside the search's machines.
- A finish that fails a cap late: the work spent is one more construction, analysis and emission, bounded by the 3x stop in compile.c (size_stop_bound), and the declined split runs the compile once more (retries = 1). It is one repeat, not a ladder.
  Largest pcrec run seen in this area: 607 M instructions (nginx6, today).
- The finish called from two places (gcc2.py, 432 KB finish, two callers that differ): gcc's cost does not double (42,900 M against 99,600 M for one).
- NOT covered: UTF-8 patterns. The model's parser refuses a dot, a negated class and a non-ASCII class in UTF-8 (three tries), so the page has no growth figure there for such patterns either; T1's listing should give one.

## Patterns for the suite

None gave a wrong answer: in every run that matched, all groups of the model equalled today's pcrec (`same=1`; that is not libpcre2). Worth keeping for size and cost, right answer = libpcre2's:
- `(?m)^(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d) \[(\w+)\] (\d+)#(\d+): (?:\*(\d+) )?(.*?)(?:, client: ([^,\n]+))?(?:, server: ([^,\n]*))?(?:, request: "([^"\n]*)")?(?:, upstream: "([^"\n]*)")?(?:, host: "([^"\n]*)")?(?:, referrer: "([^"\n]*)")?$` (over the source cap without groups)
- `^(?:(\w+)[,;]?){1,34}$` (gcc cost just under the cap); `^(?:(\w+)(=\w*)?[,;]?){1,20}$` (over the cap)
- `^(.*),(.*)..$` with 64 and 100 groups (analysis cost); 32 groups on a text of commas only (dearest step)
- `^(.+)\W(.+)\W(.+)\W(.+)$` on 64 KB of prose (dearer than today)

## End
CRITIC COMPLETE
(working notes, first append 00:1x: family runs in R/growth/fam.txt; findings are appended at the end of this file's sections)
