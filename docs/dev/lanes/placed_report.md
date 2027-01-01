# placed: unit C and its mend timed again on 112's texts, with the code at every offset of a line

Evidence: `placed_evidence/`. Main is c51bc6c0a, unit C the source of b7e608c35, the mend that with `freshtext_evidence/mend.diff`, as in job 112. Nothing under `src/`, `tests/` or `docs/spec/` changed.

## Summary

- **Job `115-walkerc-placed-gcc` is queued**, about 24 minutes, quiet box. It starts by itself when the box is quiet, but not between 18:45 and 01:05. **No verdict yet; I have read no cycle.** The rule was committed (35158635f) before the dry run and the job.
- **Every arm now stands three times at each of 0, 16, 32 and 48**, read with nm from all 8,436 linked programs: 2,844 of 2,844 arms of a pattern.
- **112's way of placing, asked the same question, fails for 1,470 of the 2,844.** In 112's own programs main stood at one offset only in 219 of the 703 patterns, and at two in 168; unit C at one in 164 and at two in 185.
- **Main and unit C differ in one thing that padding cannot even out:** gcc aligns code to 64 bytes inside main's functions in 53 of 443 DFA patterns, and in unit C's in none. Three of them are word lists.

## How the code is placed

- Each arm is compiled once to assembly (`gcc -O2 -S`). Assembled without padding it is, byte for byte, the object 112 timed; the build checks that for every arm.
- The padding (`.p2align 6`, `.skip 0/16/32/48`) goes right before a function's own `.type` line, after gcc's alignment of the function.
- **Which functions:** all that a call of `ZX_search` can run. They are found in the assembly: from `ZX_search` along every name in a function's text (calls, jumps, addresses, tables, the function's `.cold` part). So I need not guess where gcc put the walk: it may be in `ZX__search`, `ZX__find`,
  `ZX_prefilter`, or copied into `ZX_search`. The VM's match functions are found the same way. All of an arm's functions get the same offset in a placement. Mostly that is one or two functions, seven at most.
- **Not placed:** what gcc put in `.text.unlikely`. A call can reach such code in 4 (main) and 13 (unit C) of the DFA patterns, and in 121 and 120 of the 260 VM patterns.
- Twelve placements. Each arm's order of offsets is drawn by itself; two arms of a pattern share an offset in 2 to 4 of the twelve.

## The proof

`placed.py list` (`placed_evidence/build.txt`): nm on every program; each placed function has to take each offset three times, and the one that was drawn. It fails on a pattern that was not built, and on an empty population.
The plant (`placed.py plant`) links the same objects 112's way, padding in an object of its own, and is refused:

| patterns whose functions take | 1 offset | 2 | 4 |
|---|---|---|---|
| main, 112's way | 219 | 167 | 317 |
| unit C, 112's way | 164 | 182 | 357 |
| the mend, 112's way (16 patterns) | 3 | 0 | 13 |
| every arm, now | 0 | 0 | all |

(A pattern counts by its worst function.) The plant uses this job's twelve balanced draws. 112's own ten programs, read the same way (`was112.txt`): main 219, 168, 49 and 267 patterns at 1, 2, 3 and 4 offsets, unit C 164, 185, 70 and 284.

**Code that gcc keeps on its line.** A `.p2align 6` inside a function: from there to the function's end the code stands at one place whatever the padding. Patterns with one in a placed function (and with only a `.p2align 5`, which leaves two places):

| | DFA, 443 patterns | VM, 260 |
|---|---|---|
| main | 53 (97) | 130 (23) |
| unit C | 0 (118) | 124 (24) |
| the mend | 2 of 15 (0) | 1 of 1 |

Among the cells 112 called worse: `(?m)^.*(8 words)` has it in main and in the mend, not in unit C; `^(\s+)*$` in main and unit C; the other three in no arm. Of the ten word lists beside the corpus, main has it in two (`\G.*?` at 8 and at 20 words), unit C and the mend in none.
I did not check whether the aligned code is the walk's loop in each case.

## The rule

`placed_evidence/PLACED_RULE.md`. The marks, the classes and the verdict are `FRESH_RULE.md`'s, run by 112's own reader. I had seen 112's result when I wrote the additions, and the rule says so. Added, none of it part of the verdict:
- the cost by offset: main and the new text at 0, 16, 32, 48, each less main over all placements, with the twin and the noise, for the corpus by single facts, every class that does not hold, and every kind;
- word lists by kind of text; `states=4-9 short=1` apart for VM (11 cells) and DFA (15); the five patterns 112 called worse, each kind of text by itself.

What each outcome means is written there beforehand: a loss at every offset is the code's own; at some offsets only, the place makes it; and where gcc kept code on its line, the table alone does not decide.
**A limit:** the value of a cell is the median of twelve, as the marks ask, so a loss at one offset of four hardly moves the verdict. Only the table shows it.

Selftest (`selftest.txt`): 112's six plants, and five through this run's files: a loss at 48 only, at every offset, at two offsets on one pattern, no loss, and unit C pinned at 48 on one pattern and dearer there. The first four are named with the right offsets; the run with the pinned arm is refused, and the arm named.

## The job

`placed_evidence/walkerc-placed-gcc.job`. Programs and texts: `/var/tmp/pcrec-pcrec/scratch/placed/prog`, built before (2 min 11 s, 8 processes). Before it times, the job asks for the listing again (12 s) and waits 20 s.
- **Estimate:** one placement with all rounds took 118 s in the dry run, on a box that was settling from the build; twelve are 1,419 s, with the listing 1,460. Cap 3,300 s, so that a start at 18:45 ends by 19:40 even if the cap fires.
- It is ready only when load is under 1, no watched application is open, and the clock is not between 18:45 and 01:05. It refuses to run if a rule, a program, a reader, the population or the offsets changed, or if a result is there.

**What differs from 112 beyond the place of the functions:** twelve placements instead of ten; every placed function starts on its own line plus the offset, where 112 left them packed as gcc did; and it runs at another time. The arms' order and far distances are 112's for the first ten placements.
The answers were asked again in the first and last program of each pattern, 163 million calls an arm against main: no difference.

## STATE AT HANDOFF

STATE: done.
OWED: job `115-walkerc-placed-gcc`; complete when its log has twelve lines `placement N load ..`. Then
`python3 -I docs/dev/lanes/placed_evidence/ana.py verdict /var/tmp/pcrec-pcrec/scratch/placed/prog CELLS.tsv`, and a cause for each class called `LOSS`.
Until then this worktree and `scratch/placed/prog` (3.6 GB, texts hard-linked to 112's) have to stay. The dry run's raw file `dry.tsv` lies there; I did not open it, and the reader does not take it.
Rulings file: empty. Patterns for the suite: none was wrong or questionable. Not done: clang.
