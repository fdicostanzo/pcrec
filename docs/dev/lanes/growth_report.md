# Lane growth: how large may the group step get, and does cutting it into functions help

2026-12-31, opus. Measurement only: no line of `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. Rulings applied: R-1, R-2, R-W.
"Work" is the compiler's own user instructions in millions (M), whole file, `-O2`, gcc 15.2 and clang 21.1, x86-64. Scripts and tables: `docs/dev/lanes/growth_evidence/`; the rule (`RULE.md`) was committed before the first run.

## Summary
The group step is the function that walks a match once more to find the groups that move. The question was whether cutting it into smaller functions makes it cheaper to compile.
- **The left-to-right cut is safe and right, but it buys nothing.** Where the machine only moves forward, gcc's work already grows about in step with the size. Where gcc is slow, all states can reach each other, and there is no place to cut.
- **One function a state, with tail jumps, is cheap to compile for large knots but not safe.** Without a special attribute it crashes on a 4 MB match, even with clang at -O2. gcc 13, which our CI uses, lacks the attribute.
- **The entry switch, recommended two days ago, should not be built.** On loops nested in loops it doubles gcc's work with every level: one function 1,499 M at 30 levels, with the switch over two minutes.
- **So: leave it as one function, and set no compile-time limit.** Today's size limit already stops the worst case at about 50 seconds of gcc.
- For the later default I propose one limit: 256 states that can all reach each other. It touches one of 449 real patterns and none of the 28.
- No timing was run or queued; no form earned one.

## Population
| name | what | size |
|---|---|---|
| families | `pops.py`: 12 kinds of pattern, each growing one thing, 3 to 6 sizes; 57 patterns, 3 refused by pcrec before any walk | 54 |
| nested loops | added after the caps run showed the entry switch failing on one; not in the committed rule's list | 7 sizes, 4 more for the growth |
| the 28 | `tests/captures/finish_big.py` | 28 |
| at the caps | the largest of 8 families that default limits accept (`cap.py`) | 8 |
| real | gccwork's population: 5,773 patterns with a group, 449 get a walk; counted, not compiled again | 449 |

A **knot** is a set of states that can all reach each other (a strongly connected component). Of the 449, 410 have no knot of more than one state: the owner's "the dfa moves left to right" holds for nine in ten.

## Today
Question 1 was dropped by R-1; `docs/dev/lanes/gccwork_report.md` answers it. The premise holds: N = 7, 8, 9, 10 of `(a|b)*a(?:a|b){N}` cost 6,333 / 20,225 / 72,778 / 271,289 M.

One function, group step alone (whole file less the same file with an empty walk), to show what drives the work:

| family, size | states | largest knot | register writes | bytes of C | work, M |
|---|---|---|---|---|---|
| choices, no way back | 1,537 | 1 | 4 | 168,731 | 7,094 |
| `(\w+)[,;]?` 64 times | 377 | 1 | 187 | 58,314 | 2,474 |
| nginx line, 5 optional parts | 310 | 300 | 1,278 | 112,813 | 8,084 |
| one knot | 512 | 512 | 1,028 | 106,674 | 19,760 |
| one knot | 1,024 | 1,024 | 2,052 | 214,266 | 72,262 |
| 16 fields `(.+)` between `\W` | 377 | 1 | 9,815 | 257,393 | 13,007 |
| `(.*)a(.*)b..`, 25 groups | 25 | 1 | 2,900 | 73,801 | 8,113 |

Two things drive it: the size of the largest knot, and, with few states, the number of register writes. The number of states alone does not: 1,537 states without a knot cost a tenth of 1,024 in one.

## The cuts
Four forms (`cuts.py`): today; the entry switch; one function a state, registers as arguments (`tail`) or in a struct (`tailm`); functions cut where the machine never comes back, packed up to 64 states (`parts`).

gcc, whole file, M (`scale.txt`, `nest.txt`):

| pattern | states, largest knot | today | entry switch | tail | tailm | parts |
|---|---|---|---|---|---|---|
| knot, N = 7 | 256, 256 | 6,333 | 2,408 | 3,543 | 3,454 | 6,354 |
| knot, N = 10 | 2,048, 2,048 | 271,289 | 24,633 | 25,370 | 24,557 | 271,014 |
| `(?:(a{1,1000})b)*c` | 1,002, 1,001 | 84,847 | 17,399 | 11,766 | 12,317 | 88,785 |
| choices, 512 | 1,537, 1 | 7,918 | 9,171 | 13,787 | 12,555 | 6,349 |
| fields, 64 | 377, 1 | 4,942 | 5,102 | 6,790 | 6,807 | 5,128 |
| nginx, 5 parts | 310, 300 | 18,288 | 18,968 | 30,080 | 16,857 | 17,883 |
| 16 fields `(.+)` | 377, 1 | 17,474 | 25,174 | 38,277 | 31,226 | 22,444 |
| 25 groups | 25, 1 | 8,956 | 10,693 | 10,200 | 5,784 | 8,978 |
| loops nested 30 deep | 32, 30 | 1,499 | **over 120 s** | 1,377 | 1,330 | 1,504 |
| loops nested 240 deep | 242, 240 | 33,625 | **over 120 s** | 9,087 | 8,595 | 21,246 |

By the committed rule **no form works for the compiler**: `parts` fails on the knot and the count; the entry switch on nested loops and the 16 fields; `tailm` on the 16 fields (its walk costs twice today's) and the 25 groups (0.6 of today's, the rule asks a third).

- **Why the left-to-right cut does nothing:** it can only cut between knots. The nginx line of the 28 has 163 states, 153 of them in one knot. Smaller pieces (16 states) do not change this.
- **Why the entry switch explodes:** `nest_growth.txt`: 2,750 / 8,785 / 32,583 / 125,615 M at 16, 18, 20, 22 levels, where one function costs 686 to 857 M. That is a factor 2 a level. gcc's own time report puts it in the value-range pass (1.28 of 1.95 s) and the dominator pass (0.60 s), not in the pass the switch was meant to help. gccwork measured no nested loops.
- **clang** (`scale_clang.txt`): `parts` changes little (choices 512: 3,546 to 3,161; nginx, 4 parts: 436,110 to 406,337, of which 433,695 is not the walk). The entry switch takes `(.*)a(.*)..` with 19 groups from 2,730 to 789,859 M. nginx with 5 parts passes 120 s in every form, the empty walk too: the search does that.
- **The 28** (`big.txt`): `parts` cuts two of them (nginx 7,685 to 7,518 M, user and password 2,220 to 2,278).

## Run time
No cycles were measured: R-1 says to skip the timing if the tail-jump forms fall on safety, and they do. Instructions a match, find-all, gcc -O2 (`instr.txt`), against one function, over the 28:

| form | middle | least | most |
|---|---|---|---|
| parts | 1.00 | 1.00 | 1.02 |
| tailm | 1.04 | 0.89 | 1.11 |
| tail | 1.13 | 0.91 | 2.25 (30 registers) |
| entry switch | 1.01 | 0.97 | 1.03 |

NOT ANSWERED: why main's tail-jump program read 103 and 168 million cycles on 4 KB texts in two runs. With that form out, the answer changes nothing.

**Safety** (`safe.txt`): 4 patterns, 2 compilers, 18 settings (-O0 to -O3, -Os, -Og, address, undefined and thread sanitizers, coverage, profiling hooks, no sibling calls ..), a match of 4 KB and one of 4 MB, an 8 MB stack.

| form | cells of 144 that fail |
|---|---|
| one function | 0 |
| parts | 0 |
| tail | 54 (crash, or over 10 s under the thread sanitizer) |
| tailm | 40 |
| tail, tailm with `__attribute__((musttail))` | 0 |

- Without the attribute the stack grows with the text at gcc -O0, -Og and -O1, with thread sanitizer, and with coverage on two of the four patterns. With clang the nginx line crashes at every level, -O2 included, once its 22 registers are arguments.
- The attribute exists in gcc 15 and clang 21 here. Our CI's gcc 13.3 predates it (gcc added it in 15; from memory, not run). clang knows the attribute for PowerPC, MIPS and WebAssembly and then refuses the call, so a test for the attribute is not enough there.
- gcc's `-finstrument-functions` refuses the attribute unless the functions are marked `no_instrument_function`; the figures above have that mark.
- The fallback would be the walk as one function, written beside the other: two texts of the walk in one artifact, against a limit of 500,000 bytes.
- `parts` needs none of this. Each function is entered at most once a walk, so plain calls nest no deeper than the number of functions, whatever the text.

## Where a limit would sit
**Test of gccwork's recommendation (R-1):**

| it said | what I find |
|---|---|
| no compile-time limit | HOLDS. At default limits the worst seen is 428,821 M, 50 s and 179 MB in one run on a shared box (`(?:(a{1,2240})b)*c`); the next size is refused by the 500,000 bytes of C |
| one state limit of the group step's own, with an option (K280) | HOLDS as a mend for K280. It is not a measure of gcc's work: 4,081 states without a knot cost 25,247 M |
| about 0.1 M times the square of the states bounds the work from 256 states | HOLDS for the walk alone (most: 0.092). Below 256 states registers break it: 50 states with 50 groups cost 78,256 M |
| the entry switch from 256 states | DOES NOT HOLD. Wrong unit (states, not the largest knot: fields with 377 states get 1.44 times dearer), and it explodes on nested loops |

What the default limits let through, one function (`cap.txt`): knot 271,292 M, 43 s; count 428,821 M, 50 s; 50 groups 78,256 M, 9 s; nested loops 36,281 M, 4 s; 18 fields 25,334 M, 4 s; choices 25,247 M, 5 s; the other two under 10,000 M.

**If a limit is wanted, its unit is the states of the largest knot**, counted by pcrec on the finished machine. No compiler is in it (D252).

| largest knot of at least | of the 449 | of the 28 | worst work seen below it |
|---|---|---|---|
| 64 | 6 | 1 (nginx) | not looked at |
| 128 | 3 | 1 (nginx) | not looked at |
| **256** | **2, one pattern in two rows** | **0** | 78,256 M (50 groups), 33,625 M (a knot of 240) |

No cut moves these numbers, since none is recommended. With `tailm` and the attribute no knot limit would be needed (24,557 M at 2,048 states).

## What a default would meet
- Of 449 real patterns, 435 have under 64 states. The only one over a knot of 256 is `(a|b)*a(?:a|b){9}`, this lane's own example, in the tests twice.
- The heaviest one a person wrote, a date spelled out by month (392 states, knot 108, 265,613 bytes), costs 9,326 M against 16,507 for today's artifact (gccwork). A limit in states or in bytes at 250,000 would send it to the dearer form; the knot limit does not.
- **The one writer** (`one_writer_design.md`): nothing recommended here needs a new field. The largest knot is counted from the machine before anything is written. Its records would also carry `parts` or a function a state (every way out is a state and a write list), so the door stays open.

## Checked
- Answers (`groups.txt`): `parts` at 64, 4 and 1 states, `tail`, `tailm`: each 71 named, 28 large, 693 family and 110 corpus patterns, 2,493,195 matches in five ways of asking, every group libpcre2's, 0 wrong. The FAIL lines there say only that a form has other text.
- In `safe.txt` and `instr.txt` every form that ran to the end gave one function's groups.
- Limits of this: one gcc and one clang, x86-64 only; seconds are single runs on a shared box; the nested-loop family was found by accident, so other shapes that hurt some form may exist.
- Patterns for the suite: none gave a wrong answer. Worth a compile-time row if the entry switch is ever tried: `(?:(a)(?:b(?:c .. )*)*)*!`, 20 levels and more.

## For the owner
1. Your cut is sound: it never changes an answer, never risks the stack, and costs no speed we can count. It does not help, because the slow machines are exactly the ones that do not move left to right.
2. The objective limit today is 500,000 bytes of C, raised with `--max-emit-code-bytes`. I recommend adding none for `--engine=dfa`.
3. For the later default, `groups-knot-limit`: may a walk with a knot of 256 states or more stay on today's engine, with an option to raise the number? Leaning yes; it decides one known pattern. It can wait for step T3.

## STATE AT HANDOFF
STATE: done. Branch lane/growth. Last ruling applied: R-W. Nothing runs, nothing is queued.
Main's to correct: `docs/design/plan_row_bodies/ENG-TDFA.md`, "THE WAY TO WRITE IT, for T3's design", still recommends the entry switch.
OWED: none
