# findwhy: why a short pattern gets a slower search loop

Study, 2026-12-25, lane findwhy. No compiler code changed. **The night timing ran on 2026-12-26 and the mend as picked does not hold: see "The night run"**; the figures below are counts, plus daytime cycles where said.

## Summary
Take `([^a-z ])`: find one byte that is neither a small letter nor a space. On ordinary letters it looks at each byte and moves on.
Asked for no groups, pcrec writes that look as five comparisons in a row, 10 instructions a byte. With groups it looks the byte up in a small table: 6.
Nobody chose the slow way. The search that writes it is taken whenever it is allowed, and no cost is asked; the cost on record is for the table form.
A second cause hits `\b(\d{4})\b`: gcc merges the finding loop with the loop around it, and each byte then costs three jumps instead of one.
Changing only those two things in the C text makes the search level with the other one on text without a match, and leaves it ahead on ordinary text.
So keep the search and write its loop better. That helps every pattern using it, with or without groups.
A third loss is real and is not mended by this: long runs of one class (`\d{16}`) on text full of shorter runs.
**Names.** K: today's window search (`cover`). D: the DFA walk (`unanchored`), which patterns with groups get. Per byte, gcc 15.2 -O2, Zen 4, 4 KB with no match.

### 1. Why (arms in `findwhy_evidence/arms.py`; each changes one thing in the emitted C)
| pattern | K instr / cycles / jumps taken | D | one change to K | what it shows |
|---|---|---|---|---|
| `([^a-z ])` | 10.0 / 2.0 / 1 | 6.0 / 1.0 / 1 | stop test read from a table: 6.0 / 1.0 | the compare chain is the loss. D given K's chain: 10.0 / 2.05 |
| `\b(\d{4})\b` | 10.0 / 3.0 / 3 | 7.0 / 1.0 / 1 | table alone: 10.0 / 3.0; loop kept apart by a barrier: 7.0 / 1.0 | the merged loop is the loss, not the test |
| `([+-])\d` | 0.39 / 0.08 | 6.0 / 1.0 | none | two `memchr` streams; K wins by x13 to x15 |

One step over a byte that cannot match, `([^a-z ])`: K `movzbl, lea, cmp, ja, sub, cmp, ja, add, cmp, je`; D `movzbl, cmpb table, jne, add, cmp, jb`. Neither stores.
**Why cycles say x3 where instructions say x1.42:** the near-miss path `c++` and the finding loop's `c++` are the same text, so gcc joins them; the step goes to a far block and back. The core follows about one taken jump a cycle, so three jumps are three cycles. clang does not join them.
**Near misses.** D takes a DFA step (class, next state, accept: about 11 instructions a byte). K tests the window and restarts one byte on, so it re-reads a long run. `\d{16}` on packed near misses: K 40.8 instructions, D 11.5. One change, restarting after the byte that failed: 62.3 to 7.3 (both on a plain loop over the window).
A chain also splits one test into several guesses: `([.!?])\s` on prose misses 65 guesses a KB, the table 14 to 21, D 11.
### 2. Who chose it
- **pcrec:** the LOCATE row `cover` (`cand_rows[]`, `src/gen/emit_dfa.c`), first match, 14 conditions in `cover_conj[]` (`src/gen/known.c`). All are about being allowed; **no price is asked**. Condition C1 (the finisher is the DFA) sends patterns with groups to the DFA walk.
- **The kit:** row R7w "main's walk" of the find rows (`memfn/src/finder.c`), marked measured. What was measured is the 256-entry TABLE walk (`docs/design/memfn/walk_vs_v1_record.md` section 5). At this site it writes a compare chain, never priced. **So the belief is right for a form that is not the one written.**
- **The hybrid's loop is a form the kit has** (C-table). It needs a table OFFERED by pcrec; pcrec offers one only where it already emits one for a DFA, and this search has none (`cover_window`).
### 3. How wide (instructions, K over D; 6,760 distinct patterns, 1,274 on this search without groups: 1,089 today, 185 on the DFA walk today because of groups)
817 distinct searches and 26 of the reviewer's, 843 in all. "Slower" is over 1.05. `natural` is prose, a web log, C source and CSV together.
| stop found by | searches | no match: typical, slower | packed matches | packed near misses | natural | with the mend: no match, natural |
|---|---|---|---|---|---|---|
| byte loop | 143 | 1.33, 126 | 0.54, 0 | 1.80, 20 of 32 | 0.85, 56 | 1.00 (3 slower), 0.70 (3 slower) |
| one `memchr` | 584 | 0.97, 2 | 0.46, 0 | 0.98, 11 of 436 | 0.98, 4 | not touched |
| two `memchr` | 65 | 0.07, 4 | 1.30, 43 | 1.22, 9 of 18 | 0.45, 1 | not touched |
| skip table | 30 | 0.11, 3 | 0.55, 0 | 0.06, 0 | 0.37, 1 | not touched |
| other | 21 | 1.00, 3 | 0.63, 2 | 1.00, 4 | 1.00, 3 | not touched |

**The fact that separates them at compile time:** whether the stop is found by a byte loop. Inside the byte loops, the loss follows the number of compares in the stop's test: 1.07 at two, 1.5 at three or four, 2.0 at five to eight, 2.9 above.
**Losses left, cause not shown by a one-change trial here:** (a) two `memchr` streams on packed matches (`[\08]` x1.8), likely the cost of a call per match; (b) a few searches that look for a common byte where D looks for a rarer one (`(?=\x{e9}).e` in UTF-8, x16 to x37 on natural text; `a[*/]b`, x1.3 to x2.8): the choice of byte, D221's subject; (c) `\b(\w\w)\b` x1.3 with the skip table.
**The same losses elsewhere today:** the window search is also the kit's for any caller. The chain writer `kit_set_test` has three other callers, and the backward loops of `memfn/src/generic.c` can use it too; read, not measured.
### 4. The mend: ONE recommendation
**Keep the choice, mend the loop, in the kit.** Two changes in the byte loop of the window find (`wf_b_walk`): it runs on its own cursor, so gcc cannot join it; and over N compares the stop is read from a 256-byte table the kit writes in its own define. The night run picks N. No clause for groups.
Gains, against today: 0.75 on no match, about 0.78 on natural text, 0.95 on packed matches. Cost: 256 bytes where a table is written; about ten of the pattern-and-text cells get worse, up to 1.36 (`(?m).$`, `[^\xe9]`: tests of one or two compares, which N should exclude). Small: two kit functions; the emitted text moves.
Not recommended: a price between the two searches (after the mend 3 of 143 lose on natural text), or a table offered by pcrec (it would mend one caller).
**The kit request, as facts for main to file:** (1) at a window site with no offered table, the walk row's text is a compare chain; its measured basis is the table walk. (2) Count and cycles by number of compares: the tables above. (3) The finding loop's step and the caller's near-miss step are the same statement, and gcc 15.2 joins them: 1 jump a byte becomes 3. (4) After a failed window of one repeated class, no start up to the failing byte can match; the site's resume is one byte on.

**R-1, conditions that read another choice instead of a fact of the pattern:**
| row | condition | needed for right answers? |
|---|---|---|
| `cover` | C1 the finisher is the DFA | **No, a habit.** All 96 searches that are VM hybrids today were given the window search in place of the DFA walk: 435,199 matches, every group equal (`finish.py`; a planted late start differs on 44) |
| `cover` | C4 the anchored machine was built | as evidence: the proof is read off it. The fact is the pattern's; the machine can be dropped for size |
| `landmark-walk` | finisher is the DFA; anchored machine built | its text asks the seed to verify inline, so today yes; not tested with a VM |
| `landmark-walk` | `next-landmark`, `rarity` read what NEXT would pick | no: a price, not a proof |
| NEXT, all rows | the DFA or VM route; the offset rows need the start-byte skip approved first | the route: the text differs. The approval: carries the proof that the start state cannot accept |
| NEXT `handoff` | FIRST chose `handoff`; the finisher is not a VM that dropped it | the first: it needs the landmark position. The second: not tested |
| NEXT `first-*-bounded` / `first-class` | a plain skip exists to replace / no DFA prefilter in the VM | the first carries the same proof; the second only avoids seeking twice |

`rev-end` once had the same finisher condition and it was dropped (D156 addendum 1). Dropping C1 is pcrec's, a second step AFTER the mend: before it, 18 more searches would get today's slow loop. On the 96 it counts 0.77 on no match (16 slower) and about 0.83 on natural text (8 to 10 slower).
## Decisions
None made for the owner. Mine: the `memchr`, two-`memchr` and skip-table searches are timed but not judged. No wrong answer was found in today's code: every arm agrees on 6,284 pattern-and-text cells.
## Checks run
`ana.py --selftest` 6 of 6 planted cases; every program of the job run once on this box, 1,308 of 1,308, no error, answers equal (its times were not used: the null moved 24 to 42 % by day). `finish.py` 96 of 96, plant red. No `make test`: no product file moved.
Limits: one box, one gcc; daytime cycles are the best of a busy box; the repeated text lets the branch predictor learn, so guess costs are understated.
## The night run, 2026-12-26
Read by lane readtimes. Data `night.tsv.gz`, verdict `ana_night.txt`, the extra figures `read_fw*.py`, all in `findwhy_evidence/`. K today, D the DFA walk, S own cursor, T table, M both.

**Valid.** 9,156 of 9,156 programs, no answer differs, no counter shared, no round missing, load 1.0 to 1.1. The null's 95th percentile is 0.5 %, so every band is the 3 % floor.

**Verdicts, in the rule's terms**
1. **Cause: the two text changes account for the loss**: 88 of 89 losing patterns come level. The table alone mends 67, the own cursor alone 15.
2. **Mend: "own cursor, a table over 2 compares" DOES NOT HOLD.** (a) fails: packed near misses 1.040 of today (1.01 allowed). (b) fails: 18 of 276 natural cells over 1.10 (2 % allowed). (c) holds: 38 of 38 repaired. Judged half: no match 0.624, late 0.705, dense 1.004, natural 0.849.
3. "No price between the two searches is needed" (2 of 143), but only with that pick in place, and it did not hold.

**The losses of the pick, by cause** (judged half unless said)
| where | loss | cause |
|---|---|---|
| `(?m).$` (4 cells) | 1.37 to 1.40 | **Shown.** Nearly every byte stops the loop, so the path that counts is "wrong place, step on". Today gcc joins the two steps into one tight loop of 1 jump a byte; the own cursor keeps them apart: 3 jumps, 3 more instructions |
| packed near misses: `([[:upper:]]{2})\b` 2.00 (choosing half), `\d{4}` 1.42, `(\d)(\d)(\d)` 1.29 | same cause | jumps a byte 1.0 to 2.5, 1.5 to 2.25, 1.33 to 2.0. The joining that hurts on rare stops helps on frequent ones |
| `(*UCP)[[:print:]]` (4 cells), `(*UCP)[[:graph:]]` (choosing half) | 1.15 to 1.21 | The table does it (own cursor alone: 1.00). Nearly every byte matches, so the loop never turns: 2 instructions fewer, yet 2 cycles more a call. **Why 2 cycles: not shown** |
| `(?xx)(?^)[a b]` 1.18 | table | about 230 wrong guesses a KB. My reading: a table's answer arrives later than a compare's, so each costs more. **Not shown** |
| `[0-9]{17}`, `{24}`, `{25}`, `\d{32}` on CSV 1.14 to 1.16; `\w*\b\w` 1.10 | small | the digit runs: equal jumps, fewer instructions, the near-miss step moved to a far block; **not shown**. `\w*\b\w`: 2.19 to 3.11 jumps a byte |

**Losses of today's search outside the byte loops** (reported, not judged; 53 of 150 patterns): the big ones are **K249**. In 14 patterns the walk needs one scan of the text to see that no match is possible; the window search has no such test: `(?:(x)){0}a(?1)b` 488 times, `a[*/]b` 307, `(?:cat|bat)(?<=[cb]at|a{1,3}t)s` 243, `(?=\x{e9}).e` 58, `(?<=q)a:` 17. Checked on these five by adding only that test, each falls to the walk's instruction count (24.0, 21.3, 16.8, 3.6 and 1.1 a byte, all to about 0.1). So section 3 (b) above, "the choice of byte", is corrected for `a[*/]b` and `(?=\x{e9}).e`: it is the missing test. The other nine are not shown; on `x.{3}abcde` a plain search for the whole run in front costs more than it saves (0.79 to 2.75). The skip table on a text without a match (`\b(\w\w)\b`, 5 times) and two `memchr` streams on packed text (up to 3.4) stay unexplained.

**What the data supports (chosen AFTER seeing it, so not a verdict).** Mend only stop tests of **four compares or more**; leave the rest as today.
- 66 of the 143 patterns change: 0.43 of today on no match, 0.75 on natural text (median pattern-and-text cell 0.87 to 0.88), all 62 slow ones repaired. Both halves agree.
- Worst natural cell 1.10 (`\w*\b\w`, CSV); worst made cell 1.23 (`[A-C]*\b[a-c]`, packed matches: 1 cycle a byte). Cost: about 300 bytes a pattern (164 to 452).
- Not mended: 27 slow patterns with two or three compares, `\b(\d{4})\b` among them (3.0 cycles a byte; the own cursor alone gives 1.0). 16 of 143 would still be over 1.10 of the walk on natural text (37 today), so verdict 3 does not carry over.

**Smallest build.** One condition in the kit's `wf_b_walk`: at four compares or more, own cursor plus the kit's own 256-byte table; else today's text. K249 is a separate repair: this run shows its size, not its price, and `known_issues.md` records up to 2.4 times on dense matches for a plain test in front. Do not tie the two together.

**The question.** "May the kit build the better loop for tests of four compares or more, to land only if a new rule, frozen first, holds on patterns and texts this run has not seen?" Leaning: yes. This run used all 143 byte-loop patterns, so new ones must be made.

**Not shown:** other boxes or compilers; a table's cost in a cold cache on short calls; patterns with groups (all were built without).

**Named here and with no `pattern` line of their own in a `.rxt` file:** `\d{4}`, `\d{8}`, `(\d)(\d)(\d)`, `([[:upper:]]{2})\b`.

## State at handoff
The night timing is READ (2026-12-26): see "The night run". OWED: the causes marked "not shown" there (they need cycles in a cleared window).
`night.tsv` is committed as `findwhy_evidence/night.tsv.gz`.
Counts: `count.tsv.gz` (`count.py` prints section 3), near-miss trial `cw.tsv.gz`, population `pop.tsv`. Last ruling applied: R-1.
