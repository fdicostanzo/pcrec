# findwhy: why a short pattern gets a slower search loop

Study, 2026-12-25, lane findwhy. No compiler code changed. **The night timing is OWED**; the figures below are counts, plus daytime cycles where said.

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
## State at handoff
OWED: job `290-findwhy-timing`, pending, not before 01:50 on 2026-12-26, about 12 minutes, cap 40. The rule was frozen in `findwhy_rule.md` (c4e7ecc93) before any quiet timing.
Read it with `python3 -B docs/dev/lanes/findwhy_evidence/ana.py docs/dev/lanes/findwhy_evidence/man.tsv /var/tmp/pcrec-pcrec/scratch/findwhy/night.tsv 7`; then commit `night.tsv` compressed. The job needs this worktree and `/var/tmp/pcrec-pcrec/scratch/findwhy/o` until it has run.
Counts: `count.tsv.gz` (`count.py` prints section 3), near-miss trial `cw.tsv.gz`, population `pop.tsv`. Last ruling applied: R-1.
