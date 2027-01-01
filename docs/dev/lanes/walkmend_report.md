# Lane walkmend: two mends of the DFA writer, unit C ready to land

Charter: `walkmend_rulings.md` (R-0, the owner's "agree and I accept losses 3&4"), losscause_report.md "What a mend could be" B and D, freshtext_report.md "The trial arm". Evidence: `walkmend_evidence/`. Arms everywhere: main 786e8782c (abi 124), unit C alone 97c4f6dde (that main merged into it), the final text.

## Summary

- Both mends are built, as one row each of the writer's tables (`src/gen/state_code.c`). No answer differs from main or from libpcre2.
- **Lists of words** jump by a table of label addresses. All ten lists of the population have it; the two line filters that the trial also took (`..&~.*healthcheck.*`, `..&~.*(?:retry|timeout).*`) do not.
- **The newline** that comes back to its state stays in the loop, up to the last byte but one. The share the trial guessed (0.05 to 0.07) decides nothing; what decides is how often the newline comes back before the walk goes on to another state.
- Of the 703 timed patterns 18 move: twelve lists of words and six with a newline (one of them in two forms). All are of the intended shapes.
- A table of addresses cannot be copied by gcc, so the part layout's row P2 (`not-copyable`), which unit C had removed, is back, for lists of words alone.
- The three numbers the rows ask are rows of `src/core/limits.def`, as every number that steers a choice.
- One older bug came up on the way and is fixed: K293, a failed allocation that nobody reported. Main has it; no answer was wrong.
- The timing job 120 is queued and not read.

## The two rules as built

**`table`, in `way_forms[]` before `switch`.** A walk is a list of words when, in more than half of its states, the next byte is hard to guess: five ways on or more, none of them writing, and none of them, nor the bytes that stay, over 0.9 of the expected bytes. Such a state then has no loop (row `way` of `stay_forms[]` takes whatever stays as one more way) and jumps by the table.

| constant | rests on |
|---|---|
| 5 ways | wordcause_report.md: patterns of two and three ways lose by the table; lists have seven and more. Nothing was measured between, so 5 is a place in a gap |
| 0.9 | the same report: a loop in front costs 0.4 cycles a byte where the likeliest way takes 0.92, nothing at 0.95, and gains from 0.98 on |
| half of the states | a place in a gap: over the 18,827 patterns (`states.txt`) lists have 0.97 to 1.0 such states, every other pattern 0.28 or less. One state alone does not tell: the two filters have 2 of 29 and 9 of 32 |
| byte rates needed | nothing was measured without them; `-e utf8` has none by default, and there every pattern keeps unit C's text |

**`loop-back`, in `stay_forms[]` before `loop`.** A newline has a way back to its own state where the text's last newline has a step of its own. The loop now holds it, up to the last byte but one, and one more test takes the last byte. The row fires where the way back writes nothing and the walk has no way on, or has one and the newline is at least a fifth as frequent as that way's bytes. The tests behind the loop still have the way back, since a range may end before the text does.

| constant | rests on |
|---|---|
| a fifth | this lane's timing, next but one section |
| at most one way on | nothing was measured with two and more, so they keep the loop (R-1) |
| byte rates, where there is a way on | as above: not measured without |

**One more line.** gcc takes a jump by a table for one that may go to every label, and warns that a register of the group step may be read unwritten. Where there is a table the registers are declared `= 0` (`emit_finish.c`). The trial text had that warning too; nobody had compiled a group step of it with `-Wall`.

Every artifact is one text for every compiler; no compiler is in a decision. The table is the GNU form main's walker used.

## What moved

Counted over every pattern of the corpora, main's walkers, the population of 115 and the group step's variants (`movers*.txt`), unit C against the final text and against each row alone. 18,827 patterns before my tests came in, 15,765 accepted:

| options | moved | words | newline |
|---|---|---|---|
| default | 53 | 17 | 36 |
| `--engine=dfa` | 55 | 17 | 38 |
| `--tune=-2` | 53 | 17 | 36 |

With this lane's own test patterns in, the committed files count 87 at default (29 and 58). None of the movers changes its engine or a stamp beside the part layout's, is refused by one text alone, or is moved by both rows; every moved artifact compiles at -O1 and -O2 with `-Wall -Wextra -Werror`.

**The 703, all 18** (object bytes, main / unit C / final):

| pattern | object |
|---|---|
| `^.*(?:8 words)` | 10,080 / 8,024 / 9,976 |
| `^.*(?:20)` | 18,928 / 14,712 / 18,728 |
| `^.*(?:72)` | 61,888 / 58,096 / 61,872 |
| `\G.*?(?:8)` | 10,760 / 7,312 / 9,696 |
| `\G.*?(?:20)` | 20,080 / 13,000 / 18,296 |
| `\G.*?(?:72)` | 59,048 / 51,344 / 60,432 |
| `^[a-z]*(?:8)$` | 10,120 / 7,920 / 10,048 |
| `^[a-z]*(?:20)$` | 19,104 / 15,424 / 18,936 |
| `^[a-z]*(?:72)$` | 62,104 / 65,320 / 64,632 |
| `^.*(?:20)` with `-i` | 18,928 / 14,856 / 18,728 |
| `(?m)^.*(?:8)` | 11,122 / 8,330 / 10,906 |
| `(?i)^.*(?:8)` | 10,088 / 8,048 / 9,984 |
| `^[^,]*$` | 3,968 / 3,888 / 3,968 |
| `^[^,]*$\n` | 2,722 / 2,402 / 2,402 |
| `^\s*$\n` | 2,720 / 2,400 / 2,688 |
| `^(\s+)*$` | 9,761 / 9,481 / 9,825 |
| `(?s)^x(?:(.))*$` | 5,618 / 3,966 / 4,972 |
| the same with `--engine=dfa` | 3,274 / 2,642 / 2,722 |

All 703 together: 6,010,228 / 3,597,170 / 3,638,816 bytes.

**The part layout.** A part with a table of addresses takes row P2, `not-copyable`; 42 patterns of the evaluator's population do. That is main's row, text and stamp, restored with its spec, listing, fixtures and planted bugs; unit C had deleted it since nothing wrote a table.

**Range and gcc time** (`limits.txt` against main, `limits_unitc.txt` against unit C; gcc -O2, at the largest count both take):

| family | main | unit C | final | at unit C's count: gcc, object | at main's count: gcc, object |
|---|---|---|---|---|---|
| `^.*(?:N words)` | 464 | 153 | 678 | 9.0 s, 178 kB to 0.8 s, 174 kB | 6.6 s, 482 kB (main) to 6.3 s, 480 kB |
| `\G.*?(?:N words)` | 522 | 172 | 774 | 5.3 s, 193 kB to 0.8 s, 188 kB | 7.2 s, 527 kB to 6.5 s, 532 kB |
| `^[a-z]*(?:N words)$` | 414 | 157 | 672 | 5.3 s, 190 kB to 0.8 s, 177 kB | 6.0 s, 434 kB to 5.3 s, 427 kB |

No other family's limit moves against unit C alone.

## The newline share

Job 115's method on one core: fresh texts, every arm equally often at 0, 16, 32, 48, twins; the expectation was committed before each round (`NEWLINE_EXPECTED.md`). Three rounds: 56 walks, 28, and the 5 walkers among the moved patterns (six of the 28 have two ways on or more; the row was not written there, so they say nothing of it). Arms: main, unit C twice, the row written everywhere in two spellings.

**Where the walk cannot go on, the row pays at every share tried, 0.010 to 0.37.** `[^,]*` (0.010): 17 to 21 cycles less of about 90. `^[ \n]*$`: 67 to 128 less. On texts where no newline comes back it costs up to 4 cycles (`^[a-z\n]*$`, 41.1 to 45.2; main 55.4).

**With one way on, the newline's weight against that way's decides:**

| newline / way on | M and L, final text less unit C |
|---|---|
| 0.08 and less | dearer, up to 44 cycles, 20 % |
| 0.105 to 0.172 | by class: `[ \n]` and `e` gain 9 to 18 %, `A-J` loses 12 to 17 %, `0-9` between -1 and +11 % |
| 0.223 | no class loses: `A-J` -1.7 and +0.9 %, the others 17 to 24 % better |
| 0.247 and more | all gain, 27 to 58 % |

So the limit is a fifth: above every loss seen, below the first value without one. My expectation was half right. Right: the share does not matter, the returns a visit do. Wrong: I expected the turn at a weight of one, then at 0.10 to 0.13.

Of the two spellings the single test behind the loop was taken. A second loop is up to 20 cycles better on some matching texts of `..$\n` and worse where no newline comes back.

**Round 3, the moved patterns of the corpus** (cycles a call, main / unit C / final):

| pattern | M | L | fails at once (E) | prose, no match |
|---|---|---|---|---|
| `^\s*$\n` | 135 / 273 / 96 | 123 / 156 / 89 | 40 / 39 / 35 | 26 / 20 / 21 |
| `^(\s+)*$` (VM) | 306 / 411 / 247 | 138 / 155 / 76 | 55 / 46 / 44 | 38 / 27 / 29 |
| `^[^,]*$\n` | 104 / 146 / 69 | 102 / 89 / 61 | 35 / 30 / 24 | 108 / 82 / 60 |
| `^[^,]*$` | 111 / 88 / 71 | 134 / 87 / 66 | 32 / 26 / 23 | 119 / 65 / 55 |
| `(?s)^x(?:(.))*$` (VM) | 131 / 87 / 68 | | 23 / 12 / 16 | 23 / 12 / 16 |

losscause's own trial edit had made the last one 15 to 45 % dearer; this text does not. It does cost it 4.5 cycles against unit C on a text that fails on its first byte, where the loop is never reached; I did not look for the cause. It stays under main.

## Checks and planted bugs

**Answers** (`answers.py`, main against the final text, and the final text with its loops taken out; AddressSanitizer; every start from 0 to three past the end; texts of every length 0 to 40 and long ones, ending in none, one and two newlines; libpcre2 asked): 716 artifacts, 37.0 million calls on short texts and 2.8 on long ones, at default and at `--tune=-2` each, with `--engine=dfa` forms of every shape in the default run. No difference from main and none from libpcre2. walkerc's own 725 artifacts (`arms.txt`), 18 million calls: none. Neither engine has a partial entry or a caller's end below the text's end. The group step does walk a range that ends early; `rangeback` in `state_code_check.c` is that machine, by hand, with text behind the range.

**Tests.** `tests/core/state_code_check.py` states the form of 18 patterns (how many steps by a table, by a switch, whether a loop holds the newline), among them both filters and the two sides of the newline's limit. `walker_ends.rxt` gains lists and newline shapes with libpcre2's answers; `tests/mixed` three rows; the part layout's fixtures six lists.

**Planted bugs**, each detected on this box at the suite named, the site's mark printed:

| row | plant | seen by |
|---|---|---|
| S6128 | the table's cells one class off | harness (132 wrong answers) |
| S6129 | the newline's loop takes the last byte | harness (32) |
| S6130 | the loop on a way that writes a group | assertions (5) |
| S6131 | every walk is a list of words | core |
| S6132 | the newline's loop at any weight | core |
| S6133 | the part layout is not told of the table | partlayout |
| S6134 | the group step's registers not set beside a table | core |
| S6135 | a list judged without byte rates | core |

S1112 and S1125, main's rows for P2, are detected too. S6109 and eight older rows had to be aimed again at moved text.

| S6136 | K293 taken back | resource |

**K293** (docs/dev/known_issues.md). `test-resource` was red at first: one forced allocation failure went unreported. The place is not this lane's. A compile that runs twice and ships its first artifact wrote the facts listing of the second too and dropped it, with any failure in it. Main does the same; its sampled test did not land there, and this lane's rows moved the count of allocations by 61. The dropped artifact is now not listed, and the test tries the last 80 allocations always. 0 of 18,871 patterns get another text by it.

**Suites on this box:** `make strict`, `test-core`, `test-assertions`, `test-registry`, `test-codegen`, `test-rxtsource`, `test-compound`, `test-startset`, `test-cpset-structure`, `test-findings`, `test-mixed`, `test-partlayout`, `test-resource`, the admitted list: green. Both engines over the two corpora this lane changed: 0 mismatches, 0 undocumented refusals; `run_axes.sh` itself says FAILED on so small a set, for the population floors of a whole corpus. Registry and resource ran again after the last change of `src`; the others ran before it, and the cloud runs all of them at the tip. The recursion identity ran on the cloud only.

## The timing job

`120-walkmend-placed-gcc`, queued and not run; nobody has read a cycle of it. Not before 2027-01-02 01:05, behind the kit's 114. Expected 31 minutes (one placement took 154 s on a shared box, `dry.txt`), cap 70.

- **Population:** 804 patterns, 3,076 cells. Job 115's 703 with their numbers, so their texts (`pop115.json`); 86 shapes of this lane in kinds `new: ..`, 15 walkers that came into the corpus with its tests.
- **Arms:** main, unit C without the rows, the final text, each with its twin. The final text has programs of its own for the 88 patterns a row moves; elsewhere it is unit C's text.
- **Before any cycle:** every arm of every pattern stands three times at each of 0, 16, 32, 48 (`build.txt`); 287 million calls compared with main while building, no difference. The job asks the offsets again and refuses to time if they are uneven or a frozen file has changed.
- **The programs are the committed text.** They were built before the three numbers moved to limits.def; after that, 0 of 18,871 patterns get another text.
- **Marks:** `MEND_RULE.md`, committed before the job was queued: 115's, unchanged. The accepted losses are printed by themselves and count in nothing. Every other class that does not hold, and every cell dearer than main or than unit C, is listed by name. `selftest.txt`: three made-up cases, told apart.
- **Read it with:** `python3 docs/dev/lanes/walkmend_evidence/job120.py verdict /var/tmp/pcrec-pcrec/scratch/walkmend/job120b/prog CELLS120.tsv`

The kinds `new: newline` repeat shapes this lane timed by hand; they test the limit at all offsets, not on new patterns. The kind `new: lists of words` and the final text on the rest of the population have not been timed by anyone.

## STATE AT HANDOFF

OWED: cloud runs and 120-walkmend-placed-gcc

Last entry applied: **R-1**.

1. **Read the cloud runs** of the tip (owner main, names `walkmend`): test, recidentity, axes, asan, ubsan, mech, mechrows.
2. **Read job 120** with the command above, by `MEND_RULE.md`. Keep this worktree and `scratch/walkmend/job120b` until then: the job reads both. If a kind `new: newline` loses against unit C, the limit of a fifth is wrong there and the narrower rule wins (R-1).
3. **At the landing:** the two identity pins go to the landing merge (they name this lane's last `src` commit), and the `verified:` line of `docs/summary/dfa_code.md` likewise.
4. **For the critics:** the condition `list` asks every state of the walk once more before anything is written (gcc and compile time above are with it); the group step uses both rows too and was not timed by itself, only as part of whole calls.
5. **Left as it was:** the newline with two ways on or more; patterns without byte rates; the alignment of the states (R-0, a later item).
6. **Scratch:** after the verdict, `scripts/scratchprune --lane walkmend --apply` from this worktree puts 9 GB away; it refuses while the queued job names the lane. `job120` is a first build of the programs, superseded by `job120b`.
