# Lane walkfix: the findings of review r457 on the DFA writer, and gcc's long compile times (K294)

Charter: `walkfix_rulings.md`, all of it; the last ruling applied is R-8. Evidence: `walkfix_evidence/`. Base: 5f2d750ff (lane walkmend) with 15df3b2e1 (lane walkutf) merged. "main" is 786e8782c. The findings themselves: /var/tmp/pcrec-pcrec/scratch/crit-walkmend/review.md.

## Summary

- F2, F4 to F8 and F10 are mended, each in a commit of its own. F3 waits for job 121, as ruled. F9 is noted below.
- **K294 is cured for every walk, in both encodings.** From 12 states that end in a `switch` on, a walk marks "no end passed yet" by a position past the text and not by -1. Over 2,112 lists no text takes gcc-14 or gcc 15.2 more than three times main's time; the longest takes 0.32 s. Before, some took over 15 s.
- **Words in capitals, digits and two-byte letters keep their range** (R-1a, wanted by R-5). They are lists of words now and jump by a table. At the default encoding they end as a DFA later than on main, in every family asked.
- **Two families end below main:** lists in small letters that begin with three or four letters, at 464 to 523 words, where main goes to 600 and more. This comes from F2, and it is for the owner.
- No cycle has been read. Two jobs wait in the queue: 121 decides F2, 122 decides R-1a. Each of the two can be taken out by one patch that is ready and checked.
- No answer differs from main or from libpcre2.

## Findings one by one

| finding | what is done | commit | planted bugs |
|---|---|---|---|
| F1 | lane walkutf's; what it left is K294, below | | |
| F2 tables for three or four first letters | no list where the state the walk stands in most is easy to guess (`home_of`); droppable | 112446e6a | S6150, S6151 |
| F3 a list with `$` whose free run holds the newline | no change; its cells are in job 121 | | |
| F4 K293 in one direction only | where a listing is dropped, its failed allocation goes to the listing that ships; `held` and W10_TAIL are gone | a32667a44 | W10, a row for each direction |
| F5 two rows lost their site | S1112 and S1125 ask by a list of words | 063bfaf31 | |
| F6, F7 gaps in the checks | lists that match the empty text, lazy loops up to the last newline, exact counts for the numbers of `spread`, the start by an address, a find body's wrapper | 9003a62af | S6152 to S6156 |
| F8 sentences that became false | design, limits, layout, tuning.md, match_api.md, headers, the d3 notes; D255 addendum 1 names the four losses as they were asked | 1d75a706b | |
| F9 small costs | noted; a line for the plan, below | | |
| F10 a third form outside the tables | one function, `by_table`, answers for the state and for the start; the design names the form | 262fd503e | |
| R-2 rows | S6134 gives a register another value and is seen in the text; S6109 has a witness that is no list | 00420b35f | both |
| R-1a, R-5 words of rare bytes | below; droppable | baa52f87d, a857b9f1f | S6159 to S6162 |
| R-4, R-8 K294 | below | 0c2681341 | S6157, S6158 |
| R-6 split model | the utf8 lists of walker_ends.rxt `stays`; the movers part is green (590 move, 396 stay) | 1b8225591 | |

**K294.** The start value is `subject_length + 1`, and "there is an end" is `last <= subject_length`.
- *The number 12* (`PCREC_WALK_MANY_SWITCHES`): with 15 `switch` states and fewer gcc took at most 2.4 times main's time, with 18 it took 2.9 times, with 22 4.4 times. gcchang's small program takes 0.06 s with 10 labels and 0.42 s with 12. 12 leaves a margin.
- *No wrap:* a text of SIZE_MAX bytes cannot exist, for no object is that long, and a match's end has to fit a `ptrdiff_t`. So `subject_length + 1` is always a position past the text.
- *Readers of `last`:* two places in `emit_attempt`, both changed. The writer never reads the value, and the group step has no such value.
- *Way (1)*, a sixth of the states in place of a quarter under `-e utf8`, was built and set aside: way (2) cures every case, and under utf8 no family ends below main without it.

**R-1a, words of rare bytes.** The byte rates take capitals, digits and the bytes of Cyrillic letters for rare, so nearly every step looks easy and no such list was found.
- Now a walk is such a list when more than a quarter of its states have five ways or more to states with a choice, and the rates find at most half of the states with many ways hard. It jumps by the number of ways.
- The second half of the rule was first asked of all states. That gave tables to `^level=.*(?:error|warning|fatal)`, whose words are usual ones, and so undid F2 behind any prefix. a857b9f1f asks it of the states with many ways. 205 of the 1,753 moved texts went back. The 16 patterns of job 122 kept their texts, so the job times what ships.

**Range:** the longest list that is still a DFA, `-e byte` (`most.py`; 600+ is the end of the search).

| words | form | main | without R-1a | tip |
|---|---|---|---|---|
| any first letter | `^.*(..)` / `^[^,]*(..)$` | 422 / 377 | 600+ / 600+ | 600+ / 600+ |
| three first letters | same | 600+ / 600+ | 523 / 516 | **523 / 516** |
| four first letters | same | 600+ / 600+ | 476 / 464 | **476 / 464** |
| five first letters | same | 600+ / 600+ | 600+ / 600+ | 600+ / 600+ |
| capitals | same | 422 / 377 | 148 / 147 | 600+ / 600+ |
| a capital first | same | 457 / 457 | 195 / 195 | 600+ / 600+ |
| digits | same | 600+ / 546 | 342 / 320 | 600+ / 600+ |
| Russian | same | 197 / 187 | 146 / 145 | 357 / 348 |
| Chinese | same | 206 / 186 | 178 / 173 | 442 / 435 |

Under `-e utf8` every family reaches main's number or a higher one (Russian 155 on main, 227 here; any first letter 347 and 509).

**The second way to the range** is ready as `again.patch`; it applies to the tip, and the form check is green with it.
- A walk whose text alone is over the size limit is written a second time, with tables wherever there are five ways. It moves no pattern that is a DFA today.
- Without R-1a it brought every family, those of three and four first letters too, to 600+ (Russian 357 / 348, Chinese 442 / 435); that was measured on 9003a62af. On the tip I repeated three and four first letters (600+ in both forms), capitals (600+) and Russian (357).
- One hole stays: a walk that fits by itself in an artifact that does not still goes to the VM, in narrow bands such as capitals from 149 to 153 words. Closing it takes a row in `fit_rungs[]`: the table row, its order pairs, limits.md 8.4 and run_fallback_table.sh. That is a piece of work of its own.

**F9, for the plan's [JUMP-TABLE] note:** 38 or more fixed bytes in front of a list (a git hash) make it no list again, because the easy states in front are counted with the others.

## What moved

Texts that differ, out of 21,096 to 21,122 patterns in each of six settings (`movers.py`; `moved.txt`). In each cell: patterns of the corpora and the 703, then made-up lists.

| step | default | `--engine=dfa` | `--tune=-2` | `-e utf8` | flat rates | utf8 with rates |
|---|---|---|---|---|---|---|
| F10 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| F2 | 0, 227 | 0, 229 | 0, 227 | 0, 0 | 0, 0 | 0, 30 |
| start value | 66, 1,096 | 62, 1,096 | 66, 1,096 | 77, 1,094 | 50, 651 | 81, 1,244 |
| R-1a | 0, 473 | 0, 476 | 0, 473 | 0, 0 | 0, 0 | 4, 122 |

- Against 15df3b2e1 (walkutf) 6,679 texts move, and they are exactly the union of the three steps. Every text that F2 or R-1a moves is one that the start value moves too. Against 5f2d750ff 3,512 move, over the three settings without an encoding.
- F2 and R-1a move lists of words only. In the start value's step the two texts differ in the value and its test alone. 16 exceptions are two patterns whose DFA was dropped for its size: their VM artifact quotes that size.
- Every moved text compiles with gcc 15.2 -O2 -Wall -Wextra -Werror in under 10 s, except `(*UCP)^\p{L}{2,5}$` and `(*UCP)^\w{1,8}$` at `--tune=-2`. See STATE AT HANDOFF.
- gcc time (`gcctime.py`, R-4's sweep): 2,112 cells, 2 to 12 words, four alphabets, both encodings. With gcc-14 and with gcc 15.2, 0 cells are over three times main. That holds for the text without R-1a (longest 0.25 and 0.29 s) and with it as of baa52f87d (0.28 and 0.32 s). Every text of a857b9f1f is one of those two.

## The timing job

Two jobs, both with the rule committed before any cycle, both with programs placed evenly and a reader that finds planted differences.

**121-walkfix-lists-gcc** (not before 02:00): F2, F3 and lists of 2 to 12 words. Rule: `LISTS_RULE.md`.
- `python3 docs/dev/lanes/walkfix_evidence/job121.py verdict /var/tmp/pcrec-pcrec/scratch/walkfix/job121/prog CELLS.tsv`
- Its programs were built before the start value changed. Of its patterns 62 have another text on the tip, by F2 and by that value; 122 prices the value.

**122-walkfix-long-gcc** (not before 02:00, behind 114, 120 and 121, not beside 130; cap 25 minutes). Rule: `RARE_RULE.md`.
- `python3 docs/dev/lanes/walkfix_evidence/job122.py verdict /var/tmp/pcrec-pcrec/scratch/walkfix/job122/prog CELLS.tsv`
- 16 patterns, 115 cells: eight words in capitals, HTTP methods, numbers and Russian, three words in capitals, and a list of 500 words.
- The last line says three things:

| word | meaning |
|---|---|
| `R-1A STANDS` | keep it |
| `R-1A FALLS` | apply `drop_r1a.patch`; the range then needs `again.patch` |
| `OPEN` | main rules by the table of sets and kinds of text |
| `THE START VALUE IS FREE` / `COSTS` | the price of K294's cure |
| `500: THE DFA` / `THE VM` / `BY TEXT` / `EVEN` | R-1b, for the owner |

**Taking a part out.** `drop_f2.patch`, `drop_r1a.patch` or `drop_both.patch`, one of them, with `git apply` on the tip. A plain `git revert` conflicts in tuning.md. With each of them the tree builds, the form check is green (144, 140 and 137 checks) and the anchors hold. Afterwards run `make cloud-reweight KIND=mech`, for rows go, and set the two identity pins.

## Checks and planted bugs

- `tests/core/state_code_check.py`: 146 checks, green. `tests/assertions/walker_ends.rxt`: 5,193 cases, green, and the DFA axis agrees on all 4,718 it dumps.
- Answers (`answers.py`, AddressSanitizer, every start and three beyond the end): 119 of the 3,437 moved texts of the settings default, `--engine=dfa` and `-e utf8`, 5,655,413 calls an arm on short texts and 470,682 on long ones. The new text, and the new text without its loops, equal main in every call; main equals libpcre2 in all 5,057,918 calls it was asked.
- `make strict` is clean. Part layout 55 of 55. Expansion diff green with its population re-pinned (852 blocks). Admitted patterns 105, unchanged. Limits 47 of 47.
- **Mended rows:** S6109, S6131 (header), S6134, S1112, S1125. Aimed again because their text moved: S6135, S6137, S6156, S6159, S6161.
- **New rows:** S6150 to S6162. Each was planted in a copy of the tree, and each is red for its reason.
- **Reach of every row** (R-2): all rows were probed at 67e05469e: 1,711 reached, one not, S6109, which is mended. On the final sources I probed again every row that aims outside the kit, and the kit rows up to S4684: nothing undeclared is unreached. The kit rows after S4684 were not probed again. They run slowly, and nothing under memfn/src changed here.

## STATE AT HANDOFF

- Everything is committed on lane/walkfix. Nothing of mine runs on the box. owed: 121-walkfix-lists-gcc 122-walkfix-long-gcc. Both are in the queue; their programs in scratch/walkfix/job121 and job122 must stay until they have run. About 7 GB lie in scratch/walkfix, most of it copies of the tree with planted bugs; after the two verdicts all of it can go.
- The cloud runs `test` and `mechrows` are started from the tip as my last act; the handback names the branches. I ran no suite of the full set here.
- **For the owner:** lists in small letters with three or four first letters end at 464 to 523 words, main at 600+. `again.patch` cures it, and so does `drop_f2.patch` (600+ with each, measured).
- **Doubts.**
  - `(*UCP)^\p{L}{2,5}$` and `(*UCP)^\w{1,8}$` cost gcc about 6 and 8 s at the default, and over 10 s at `--tune=-2`. Their texts are 437 and 692 KB. This is not K294: neither the start value nor `-fno-tree-vrp` helps. On main they are VM artifacts that compile in 0.17 s.
  - Short lists are lists too under R-1a: two Russian words, and three words in capitals, whose free run is easy in the sense of F2. Job 122 prints three capitals by themselves.
  - Long lists cost gcc time as they did: capitals 160 words 10 s here and 9 s on main, 300 words 26 s on both.
- The two identity pins name a857b9f1f, the last commit that moves src; the landing sets them to its merge.
- **At the landing:** main places F9's line in the plan, and rules on F2 and R-1a by the two jobs.
