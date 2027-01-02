# Lane walkutf: lists of words jump by a table without byte rates too

Charter: `walkutf_rulings.md` R-0 to R-6. Evidence: `walkutf_evidence/`. Arms: main 786e8782c, unit C alone 97c4f6dde, the base 5f2d750ff ("mend"), this lane's text ("new"). The expectation was committed before any measurement (`EXPECTED.md`).

## Summary

- Under `-e utf8` lists of words are found again. No count of words that main compiles as a DFA falls to the VM in the five families asked, and gcc takes no longer than on main.
- No artifact made with byte rates moved: 0 of 20,965 patterns at each of six settings, 0 of the 703.
- No rates and flat rates now answer alike, for both rows. `test-encoding-checks`, where the red was, is green.
- No answer differs from main or from libpcre2.
- The same rule mends K294 for lists: gcc -O2 did not finish on some of them written with `switch`. Whether walks that stay on `switch` have it is asked by a job after 02:30; none is known.
- Two things do not hold and are not mended here: lists of words in two-byte letters still lose range under `-e byte` (R-1 forbids the change), and very long lists that are DFAs now cost gcc more than the 10 s of D45.

## The rule without byte rates

**Lists of words** (`word_list`, `many_choices`, `spread`, src/gen/state_code.c). Where no rates tell bytes apart, a walk is a list of words when more than half of its states have five ways on or more (as with rates), and more than a quarter have five ways or more to states that have a choice of their own, two ways on or more. In such a walk every state with five ways on or more jumps by the table. With rates the rule is the one of 5f2d750ff, unchanged.

**Why the number of ways alone does not do.** Under utf8 `.` has seven ways by itself, one for each kind of first byte. `^.*healthcheck` has five ways or more in 65 % of its states, more than some lists. Behind such a first byte there is one way on; in a list each way leads into other words. So a way counts where its target has a choice.

**The gap** (`ways.py`; 20,979 patterns, 1,700 of them shapes the corpora lack). Share of the states with five such ways, among the walks that pass the first half of the rule, under utf8:

| walks | share |
|---|---|
| no list (45 walks, all one word behind a free run) | 0 |
| two words behind a free run | 0 to 0.11 |
| `^(?:.*,)?(?:N words)`, where no word can begin inside another | 0 to 0.03 |
| three to six words behind a free run | 0.21 and up |
| eight words and more behind a free run | 0.29 and up |
| the lists of the corpora | 0.72 to 1.0 |

A quarter is a place in the gap between 0.11 and 0.29. Short lists of words in two-byte letters lie on both sides of it: Russian lists of four and six words have 0.21 to 0.34. They are far too short for range to matter. Lists of Chinese words pass only when they are longer: ten words have five ways in a third of their states, and the counts below show that lists of 100 and more are taken.

**Flat rates.** `pcrec_find_tells` (src/core/findings.c) is a new primitive of the findings seam: do the rates tell bytes apart? NONE: no; a flat table, which is what equal counts normalize to: no. The readers no longer ask whether a table answers. A table that is nearly flat does count as a claim.

**The newline** (`stays_and_back`) asks the same question. Without rates, or with flat ones, the loop holds the newline only where the walk has no way on: the narrower choice, on both sides.

**What the earlier lane had found** (S6135, 9cf5c8ff2). That commit made the newline row refuse without rates, since the count of bytes is no weight of them. Lists were refused for want of a measurement, not because a pattern had been judged wrongly. Judged by the number of bytes, utf8 would take `^.*healthcheck` for a list and flat rates would not take `^.*(..)`; S6135 now plants that.

## What moved

`movers.py`, 5f2d750ff against the new text; `movers.txt` has every line. Corpora: everything but this lane's made-up shapes.

| setting | accepted | moved, corpora | moved, this lane's shapes |
|---|---|---|---|
| as they stand | 17,903 | 0 | 0 |
| `--tune=-2` | 17,903 | 0 | 0 |
| `--tune=2` | 17,903 | 0 | 0 |
| `--engine=dfa` | 15,938 | 0 | 0 |
| `-e byte` | 17,787 | 0 | 0 |
| `-e utf8` under the shipped rates | 17,896 | 0 | 0 |
| `-e utf8` | 17,896 | 29 | 601 |
| `-e utf8 --engine=dfa` | 15,920 | 29 | 601 |
| `-e byte`, flat rates | 17,787 | 33 | 683 |

All 29 under utf8 are lists of words. Of the 33 under flat rates, 25 are lists and eight have the newline. No engine or stamp moved, and every mover compiles at -O1 and -O2 with `-Wall -Wextra -Werror`. Of the 703, 0 move as they stand and at `--tune=-2` and `2`; with `-e utf8` 12 of their 678 distinct patterns do, all lists.

After these runs the question moved from a reader into a primitive of the findings (the seam's own check asked for it). Of 20,979 patterns none gets another text by that, in three settings.

## Range and gcc time

**The largest count still a DFA** (`most.py`, `most.txt`), main / unit C / mend / new; `+`: all the words there were.

| family | `-e utf8` | `-e byte` |
|---|---|---|
| `^.*(?:N words)` | 355 / 120 / 120 / 525 | 441 / 160 / 600+ / 600+ |
| `^[a-z]*(?:N words)$` | 381 / 159 / 159 / 600+ | 381 / 159 / 600+ / 600+ |
| `(?i)^.*(?:N words)` | 328 / 114 / 114 / 490 | 441 / 160 / 600+ / 600+ |
| `(?m)^.*(?:N words)` | 347 / 118 / 118 / 514 | 440 / 159 / 600+ / 600+ |
| `\G.*?(?:N words)` | 401 / 130 / 130 / 588 | 499 / 174 / 600+ / 600+ |
| `^.*(?:N Russian words)` | 151 / 72 / 72 / 220 | 189 / 141 / 141 / 141 |
| `^.*(?:N Chinese words)` | 175 / 100 / 100 / 260 | 201 / 245 / 245 / 245 |

**gcc -O2, `-e utf8`, seconds, main / new** (`range_utf8.txt`; seven compiles at a time on a shared box):

| N | `^.*(..)` | `^[a-z]*(..)$` | `(?i)^.*(..)` | `(?m)^.*(..)` |
|---|---|---|---|---|
| 8 | 0.1 / 0.1 | 0.1 / 0.1 | 0.1 / 0.1 | 0.1 / 0.1 |
| 50 | 0.3 / 0.3 | 0.3 / 0.3 | 0.4 / 0.3 | 0.5 / 0.3 |
| 100 | 0.8 / 0.7 | 0.9 / 0.8 | 1.0 / 1.0 | 1.1 / 1.3 |
| 150 | 1.5 / 1.2 | 1.6 / 1.5 | 1.8 / 1.6 | 1.9 / 1.8 |
| 200 | 3.1 / 2.0 | 2.6 / 2.4 | 2.9 / 2.4 | 3.0 / 2.6 |
| 300 | 4.9 / 3.9 | 5.9 / 5.3 | 5.6 / 4.9 | 7.1 / 6.1 |
| 460 | VM / 8.6 | VM / 16.2 | refused / 11.5 | VM / 11.9 |
| 600 | VM / VM | VM / 27.9 | refused / refused | VM / VM |

The fifth family, `\G.*?(..)`, is in the file. No cell where both are DFAs is above 1.3 times main's.

**What does not hold**

1. **Two-byte letters under `-e byte`.** Russian lists lose from 189 words to 141, in all forms with `.*`. The shipped rates give bytes above 0x7F almost no weight, so nearly all bytes go back to the start and the share test says no. Two ways on: accept it, or give the rule with rates the same second half. That moves artifacts made with rates, so it cannot come before job 120 is read.
2. **The compile bound.** D45's budget is 10 s of CPU for each compile of generated code in the tests (docs/testing.md). Lists under `-e byte` at -O2, `range_others.txt`, five at a time: 9.5 to 14.5 s at 460 words, 12 to 19 at 520, 15 to 28 at 600. So the bound does not hold from about 460 words on, in both encodings. Main itself is over it once, `\G.*?(..)` at 460 with 11.7 s. No corpus pattern is near: the longest list has 72 words. pcrec's size cap decides DFA or VM by the size of the text, and the new text says more in fewer bytes. Memory was not measured here; the critic's run has up to 1.6 GB at 600 words (R-5). I changed nothing there.

**K294: gcc that does not finish** (R-4; docs/dev/known_issues.md). `hang` is 6 s and more, one compile at a time:

| pattern | encoding | main | 5f2d750ff | new |
|---|---|---|---|---|
| `^.*?(?:error\|warning\|fatal\|panic\|timeout\|refused)\z\|^(?:failed)` | utf8 | 0.11 s | hang | 0.11 s |
| `^.*?(?:ju\|en\|DELETE\|warning\|z9)\z\|^(?:failed)` | utf8 | 0.11 s | 2.9 s | 0.11 s |
| both | byte | 0.06 s | 0.06 s | 0.06 s |

The steps of the slow ones are `switch`; the new text has the table there. What sets gcc off is not known, so any walk left on `switch` may have it. Two samples of such walks (46 and 25 of them) compile in 0.44 s at most. The whole question, the corpora, the 703 and 3,000 random lists of two to five words, most with a second `^` branch, is **not yet answered**: it is job `130-walkutf-k294sweep-gcc`, queued for after 02:30 as R-4 (c) allows.

## Checks and planted bugs

**Answers** (`answers.py`, AddressSanitizer, main against the new text and against the new text without its loops; libpcre2 with PCRE2_UTF). 1,637 artifacts under `-e utf8`, 85.1 million calls an arm, 57.2 million of them asked of libpcre2; at `--tune=-2` every fifth pattern, 327 artifacts, 17.0 million. No difference. Texts: characters of one to four bytes, every length 0 to 40 characters ending in no, one and two newlines, some with bytes that are no UTF-8. Every start is tried; starts inside a character are compared with main only, since libpcre2 refuses them.

**Why no check on the box caught the loss of range.** Three reasons. No list of words in the corpora was compiled with `-e utf8` by its own flags. The longest list anywhere had 72 words, and the loss begins at about 120. And no test states how long a list may get; the earlier lane measured it by hand, under `-e byte` only. `enc_hot_loop.py` did see the other half, but the earlier lane ran `test-codegen` and not `test-encoding-checks`.

**New checks.** `tests/core/state_code_check.py`: a list of 300 words is a DFA under `-e byte` and under `-e utf8` (the base says VM for utf8); the forms of lists and of the newline without rates and with flat ones; `^.*healthcheck` and a line filter stay as they are. `tests/assertions/walker_ends.rxt`: seven patterns with `encoding utf8`, answers by libpcre2; their pins are regenerated, no entry lost.

**Planted bugs.** All but S6140 were DETECTED by the matrix on this box with their sites reached. S6140 was planted by hand after 19:45: 18 failures in `state_code_check.py`, one of them D45's limit on the K294 pattern; its matrix run is in the cloud.

| row | plant |
|---|---|
| S6137 | no walk without rates is a list (the loss itself); six failures in core, the 300 words among them |
| S6138 | flat rates count as a claim |
| S6139 | every way counts as a choice |
| S6135, aimed anew | without rates the number of bytes judges |
| S6131, aimed again | every walk is a list |
| S6140 | no step by the table: lists go back to `switch` (K294) |

**The counts in `test-lookaround`** (R-3). Its population is pinned anew in `run_expansion_diff.sh`, by its own generator on three texts of `walker_ends.rxt`: before walkmend 811 blocks and 17,783 cells, with walkmend's 832 and 18,763, with mine 839 and 18,910. The first two are the old pin and the cloud's numbers. My seven blocks are all disqualified for their encoding, so patterns and starts beyond the end (72) are walkmend's alone. The suite itself was not run here. Other suites that count blocks (`test-partlayout`, `test-startset`, `test-compound`, `test-mixed`, `test-cpset-structure`) did not run either; the cloud's `test` asks them.

**The same class elsewhere** (D203), not changed:

| reader | decides by rates being absent? |
|---|---|
| `pcrec_req_rate_why`, src/facts/req.c | no: reports which rule answered |
| `req_byte_dominated_by`, src/gen/emit_dfa.c, by `pcrec_find_no_commoner` | yes, by contract: COMPARE answers no without rates and yes for two equal ones. `enc_hot_loop.py` rule 1 excuses it |
| `req_landmark_admits` and `req_landmark_hit_ppm`, emit_dfa.c; `lc_rarity`, src/gen/lmwalk.c; the picks | no: MASS or PICK, where none is uniform |
| src/gen/memfn_sites.c | states `PRIOR_NONE` to the kit; the kit's own rules were not read |

**Suites on this box**, green: `strict`, `test-encoding-checks` (all of it), `test-core`, `test-findings`, `test-registry`, `test-codegen`, `test-rxtsource`, `test-assertions`, the admitted list, both engines over `walker_ends.rxt` (0 mismatches, 0 undocumented refusals). `test-findings` was red once, for a reader that tested the rates itself; that question is now the primitive, and the suite is green. `test-core` and `test-findings` ran again after that change; the others ran before it or while it was made, and it moves no text. `test-partlayout`, `test-startset`, `test-compound`, `test-mixed` and `test-cpset-structure` did not get their turn before 19:45 and run in the cloud only. After 19:45 `state_code_check.py` ran once more by itself with the K294 patterns: 121 passed.

## STATE AT HANDOFF

OWED: none

Still to be read by main: the cloud runs, and job 130-walkutf-k294sweep-gcc, which answers R-4 (c).

Last entry applied: **R-6**.

1. **Read the cloud runs** of the tip (owner main, name `walkutf`): test, and mechrows for S6131, S6135, S6137 to S6140. None is read here. The full set is walkfix's (R-6).
2. **At the landing:** the two identity pins in `tests/codegen/run_recursion_identity.sh` name this lane's last `src` commit, a57cedd40, and go to the landing merge; the `verified:` line of `docs/summary/dfa_code.md` likewise.
3. **Job 120** is not touched, and the artifacts it times are the ones this tip writes.
4. **Job 130-walkutf-k294sweep-gcc** (no timing; eight threads; about 5 to 15 minutes by a sample at two threads): read its lines `NAMED` and its count line, and put what it names into K294. It needs this worktree and scratch/walkutf/bin.
5. **To rule:** the two points under "What does not hold" (R-5 has the second).
6. **Cycles under utf8 are not measured by anyone.** The table was timed on byte artifacts only. Proposed, not written or queued: one cell, `^.*(?:8 words)` under `-e utf8`, main / unit C / new, by job 115's method at offsets 0, 16, 32 and 48 on ASCII and on mixed texts. It can follow the landing: what it would test is speed, and the range is the blocker.
7. **Scratch:** /var/tmp/pcrec-pcrec/scratch/walkutf/bin is needed until job 130 has run; nothing else there is.
