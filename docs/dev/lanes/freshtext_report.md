# freshtext: unit C on texts that come once, and the word-list mend as a third arm

Brief: `freshtext_brief.md`. Evidence: `freshtext_evidence/`. Main is c51bc6c0a, unit C the source of b7e608c35 (lane/walkerc's). Nothing under `src/`, `tests/` or `docs/spec/` changed; `lane/walkerc` not touched.

## Summary

- **The job is queued** (`112-walkerc-fresh-gcc`, not before 2027-01-02 01:45, about 13 minutes): 703 patterns, 2,613 cells, 32,768 calls in turn a cell, main and unit C each twice, the mend twice where it moves the text. The rule is committed; **no verdict yet**.
- **Texts called again and again favour unit C**, and not only on lists: it learns one to eight thousand short texts by heart, main's text does not. On the three patterns tried that are no list, unit C still wins on 32,768 texts, by 11 to 43 % where 64 texts say 24 to 65 %; on the list it loses 9 to 15 % where nothing matches, and where something does it is level (+4 % in one run, -6 % in the other).
- **The mend works as a trial:** no wrong answer, and it moves only 16 of the 703 patterns, the ten lists among them. It also gives back the range that unit C loses on lists (464 words in main, 153 in unit C, 678 with the mend) and gcc's time.
- **Of the decisions of the last two weeks one rests wholly on repeated short texts: D255's go for unit C.** Three more do in part: D257's whole matches, the group step, D258's short and dense cells.

## The texts

**How many.** `fresh.py learn`: cycles and wrong guesses a call, by the number of different texts called in turn (`learn.txt`; box shared, 6 placements). `copies` is 64 texts laid out as often as the largest number: what the memory alone costs.

| pattern, kind | | 64 | 1,024 | 8,192 | 32,768 | 65,536 | copies |
|---|---|---|---|---|---|---|---|
| `^-?\d+(?:\.\d+)?(?:e-?\d+)?$`, no match | main | 98, 0.7 | 135, 1.9 | 143, 2.3 | 146, 2.6 | 148, 2.7 | 98 |
| | unit C | 38, 0.0 | 43, 0.0 | 73, 1.5 | 92, 2.5 | 93, 2.5 | 38 |
| `^(\w+)=(\w+)$`, prose | main | 27, 0.0 | 33, 0.2 | 55, 1.1 | 56, 1.2 | 57, 1.2 | 27 |
| | unit C | 18, 0.0 | 20, 0.0 | 22, 0.0 | 44, 1.0 | 45, 1.1 | 18 |
| `^.*(8 words)`, prose | main | 229, 3.5 | 432, 12.4 | 437, 12.7 | 439, 12.9 | 439, 12.9 | 233 |
| | unit C | 161, 0.1 | 353, 7.7 | 499, 15.5 | 503, 15.9 | 502, 15.8 | 157 |

- **32,768 texts a cell.** From there to 65,536 cycles move by 4 % or less in 16 of 18 figures (the other two, both `^-?\d+..`: main on matches +6 %, unit C on prose 11.9 to 13.6), wrong guesses by 0.1 at most. 8,192 are too few for unit C.
- **The old texts favoured unit C.** It learns one to eight thousand short texts by heart; main's text guesses wrong at 64 already on most kinds. So job 110 will show gains that are too large, wherever it is read, not only on lists.
- The rise is not the memory's: at 32,768 the copies cost unit C what 64 texts cost (within 6 cycles in every kind but one, where 64 was the dearer); main's matches swing by 30 cycles and more at 64 and in copies alike. At 65,536 one kind (`^(\w+)=`, no match) pays about 20 cycles for memory: a second reason to stop at 32,768.

**The kinds.** `M` a match, `L` no match after three bytes or more, `E` no match within two, all from random walks of the pattern's own machine; `PM`, `PF` pieces of this tree's prose, 6 to 60 characters, with and without a match; `T` find-all over 200 joined texts where the
scan may start anywhere; `W`, lists only, 256 pieces of 2,600 bytes. The order is drawn once and is the same for every arm.

| kind | cells | with 32,768 different texts | different walks, median | under 64 different walks |
|---|---|---|---|---|
| M | 485 | 377 | 3,866 | 49 |
| L | 372 | 304 | 6,023 | 4 |
| E | 650 | 50 | 425 | 28 |
| PM | 315 | 92 | 98 | 130 |
| PF | 661 | 637 | 124 | 30 |
| T / W | 120 / 10 | 40 / 256 texts | | |

A walk is the part of the text that the machine reads. Where few are possible (`^if\b`, or prose that fails at once) there is little to learn and little to forget; such a cell is filled by drawing again, and what stays random is the order. A kind with fewer than 8 different texts is no cell.
Three patterns `^(?=([ab]+)+#)..` get walks of 12 bytes at most: on 40 bytes their VM tries for milliseconds.

**What these texts are not.** Random walks are harder to guess than real records of one shape. A real log lies between the old texts and these.

## The trial arm

`mend.diff` (made by `mk_mend.py`), a patch of `src/gen/state_code.c`, built in a borrowed tree. 53 lines added.
- **The condition:** five ways or more on which the walk goes on, none of them with a write, and no single one, the staying bytes included, over 0.9 of the bytes it goes on with. Rates: pcrec's for this compile; under `-e utf8` there are none, and the text is unit C's.
- Where it holds: a table of label addresses in place of the `switch`, the staying bytes one way more, and the entry by an address if the first state is such a state. Where it does not: unit C's rows as they are, its few-byte row too.

**Answers:** `arms.py --check` with the mend as the new text: 703 walkers, 15.0 million short and 2.4 million long calls an arm, all groups, under AddressSanitizer: 0 differences from main; libpcre2 asked 13.2 million times, 0 differences. No engine and no scan moved.

**What it moves** (`movers.txt`, 18,827 patterns, 15,765 accepted): 27 by default, 26 under `--engine=dfa`, no warning at -O1 and -O2. Of the 703 timed it is 16: the ten lists and

| pattern | tables | |
|---|---|---|
| `(?m)^.*(8 words)`, `(?i)^.*(8 words)` | 40, 39 | lists in the corpus |
| `.*&.*ERROR.*&~.*(?:retry\|timeout).*` | 9 of 30 | wordcause had it as "keeps today's text": true of its first state only |
| `.*&.*ERROR.*&~.*healthcheck.*` | 2 of 29 | the same |
| `^(?:[x\n]\|aa\|bb\|cc\|dd\|ee\|ff)*$` | 1 of 1 | |
| `^(?>(?:kern\|user\|mail\|..)\.(?:emerg\|..` | 2 of 6 | |

The other 11 are eight of these patterns again under `--engine=dfa`, and three group steps, whose function gets one or two tables.

**The range** (`limits_mend.txt`, unit C from `walkermerge_evidence/limits.txt`; N words, the largest count that the DFA takes), and gcc's time:

| | main | unit C | with the mend | gcc, unit C | gcc, with the mend |
|---|---|---|---|---|---|
| `^.*(?:N words)` | 464 | 153 | **678** | 9.3 s at 153 (main 0.8) | 6.1 s at 464 (main 6.7) |
| `\G.*?(?:N words)` | 522 | 172 | **774** | 5.0 s at 172 (main 0.9) | 6.4 s at 522 (main 7.0) |
| `^[a-z]*(?:N words)$` | 414 | 157 | **672** | 5.3 s at 157 (main 1.0) | 5.2 s at 414 (main 6.0) |
| `^(?:N words)$` | 794 | 2,207 | **2,452** | 0.9 s at 794 (main 6.2) | 1.2 s at 794 (main 6.1) |

**So the mend also gives back the range that unit C loses on lists, and gcc's time.** That was the other half of F1 (b), which waits for the owner. The other families were not moved.

**Not done, for a build:** the walk's function holds label addresses again, so gcc will not copy it, and walkerfix's layout row P2 comes back. I did not run the test suites on the trial.

## The rule

`FRESH_RULE.md`, committed before any cycle of the job. The classes and marks are walkerc's: 0.5 cycles and 2 % over main's twin, by class; D255's exception for 13 cells stays. New: a class within its own noise, read from the twins of both texts, holds; and a class
that breaks only the mark in cycles is said apart ("loss under 2 %"), since a call costs up to three times more here.

| said | means |
|---|---|
| UNIT C STANDS | unit C passes the corpus and the kinds; the mend is not needed for speed |
| UNIT C WITH THE MEND STANDS | only the mend passes both: unit C should not land without it |
| OPEN | no class loses over 2 %, but something smaller stands against it: main rules |
| UNIT C STANDS BUT FOR KINDS | the corpus is right, a kind beside it loses, with the mend too: the owner's |
| UNIT C FALLS | a class of the corpus loses over 2 %, with the mend too |

**What I had seen before I wrote it:** wordcause's rounds, and four patterns' cycles from `learn` above (unit C ahead on three, behind on the list).
`ana.py selftest` puts made-up cycles on the real population: each of the five verdicts comes out where it is planted (`selftest.txt`). One plant was changed after its first try: 1.5 % on ten lists crossed the 2 % mark by the made-up noise of 0.6 % alone, so it is 1 % now. **So classes of ten cells
cannot tell 1.5 % from 2 %** at such noise; the reader prints the noise beside each.

## The job

`freshtext_evidence/walkerc-fresh-gcc.job`; programs and texts in `/var/tmp/pcrec-pcrec/scratch/freshtext/prog` (2.9 GB, built today). Every timed text was asked of every arm against main before, 242 million calls: no difference.
Core 6, ten placements, 12 rounds; a round is one pass of every arm over all texts of the cell. Estimate by the dry run on a busy box: 13 minutes; declared 900 s, cap 3600. Ready check as in job 110. The job refuses to run if the rule, the program or the population has changed, or if a result is there.
The dry run wrote one round of one placement to `dry.tsv`; it prints no cycle and I did not open the file.

To read it: `python3 -I freshtext_evidence/ana.py verdict /var/tmp/pcrec-pcrec/scratch/freshtext/prog CELLS.tsv`. One line a class, then `VERDICT:`, then the moved patterns in all three arms, then the worse cells.

## Decisions that rest on repeated texts

Read from the programs that did the timing. "Hide": could the learnt texts have hidden a loss?

| decision | texts timed | hide a loss? |
|---|---|---|
| D253 finisher table | none; no mover | no |
| D254 run loops in the walker | one record a pattern, again and again; beside it 4,000 different records (`jitsteps_evidence`) | the direction no: runs win on the 4,000 too. The sizes (950 to 425 cycles) are of a learnt record |
| D255 the one writer, unit C | up to 64 short texts a cell | **yes**: shown on the lists. This job asks the rest |
| D256 lane close-out | none | no |
| D257 fixed groups by default: the scan | four natural texts of 256 KB (`covchoice`, `grouprest` part 1) | no |
| D257: whole matches | `capnight`: three made texts of 4,096 bytes: one match at the end, none, a few words repeated | **partly**: the repeated words are learnt by both arms. The accepted losses on dense text (`(b\|c)`, `([+-])\d`) were measured there and may be larger |
| the group step | the record alone (`jitsteps`), `capnight`'s repeated words | **partly**: it jumps on the text as unit C does, from the same writer. No timing on records that come once but the 4,000 of D254 |
| K290 range test | no timing; answers only | no: one test that is always false, no branch on the text |
| D258 / R-72 rotated loop | four natural texts of 128 KB; and 4 KB each of the pattern's own words, of no match, and of subjects of 8 to 40 bytes (not counted) | natural texts: no. **Partly** for short and dense: 16 of the 27 accepted losses are there (dense, `shmix`, `shdense`), and their sizes are of learnt texts |

First to ask again, if any: the group step on records that come once. It is the same writer's text, and so far only the 4,000 records of D254 speak for it.

## STATE AT HANDOFF

STATE: done.
OWED: job `112-walkerc-fresh-gcc`. Log: `job.log` of its run under `worktrees/.boxqueue/`; complete when it has ten lines `placement N load ..`. Then the verdict, with the command above, and a cause for each class called `LOSS`.
`scratch/freshtext/prog` has to stay until the verdict is read, and this worktree too (the job runs `fresh.py` from it).
`lanecheck` has one issue left that is not mine to mend: the deliver file says `owed: job 112-walkerc-fresh-gcc`, and lanecheck reads each word as a job's name, so it misses a job called "job". It is the only issue printed.
Left in `scratch/freshtext`: `fresh` (4.8 GB, a first build, not needed) and `chk`; `scratchprune` keeps both while the job is queued, and takes them after the verdict.
No rulings file entry (it is empty). The manager's brief asked for an estimate under 30 minutes and for queueing by 17:30: both met, with the trial arm.
Patterns for the suite: none was wrong or questionable.
Not done: clang; the suites on the trial; whether the mend should serve the group step (it does today in three).
