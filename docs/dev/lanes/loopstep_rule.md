# loopstep: the rule, written before any cycle figure of this lane

2026-12-31, lane loopstep, tree 40d2893d9 (product code: main 4fe853349 or later, unchanged here). Seen before it was written: covchoice's and grouprest's
reports (so `\b(\w\w)\b`, the 17, `\p{Lowercase}+\p{Uppercase}` and `(?:a(?!b)|ab)(?:cd){0,3}b` are SEEN and prove nothing new), and this
lane's census of the corpus (which patterns, which text). No cycles.

## Forms
Fault T (the test for enough bytes in the scan's start-state block). T1: ask only where the skip moved. T2: the skip's own loop stops at the last
place with enough bytes (table loops only; the kit's text). T3: no test in the scan, only the one at the search's head. T4: the same test,
written `position > length - W`.
Fault J (landmark walk). J1: an empty asm behind the byte loop. J2: the byte loop as `if (..) do .. while (..)` (the kit's text). J3: the next start is
computed when the landmark is found; a failed landmark only goes round. All in `loopstep_evidence/forms.py`.

## Units
A unit is a distinct search function that the mend changes, over the corpus with groups off and at default (`units.tsv`; its pattern is the one with the
smallest hash). Timed: every J unit (136); the first 80 T units by hash (a blind draw); beside them the 17 of grouprest's `set17.tsv` with lane
capu4d4's compiler and `--memfn=no-window-search`, reported apart; and two named, seen patterns (`q1`, `q2`: the premise).

## Texts
Judged: the first 128 KB of prose, log, source, records (find-all); `none` 4 KB of one byte without a match (one search); `dense` 4 KB of the
pattern's own matches (find-all); three texts cut into subjects of 8 to 40 bytes, find-all in each: `shfox` (words, mostly no match), `shmix` (natural),
`shdense` (matches). `fox` (4 KB of words, one search) is reported only.

## Figure
User cycles a byte of text. Core 6, one process at a time, every program holds all its arms, 16 code placements. A figure is the median over the 16.
gcc 15.2 -O2 decides, clang 21 -O2 stands beside. A layout during which thread 14 was over 10 % busy is run again, three times at most, then void.

## Noise, a loss, a gain
Noise of a program on a text: the largest difference between the medians of `ta` and its twin `tb` over the four groups of placements (j div 4).
LOSS: form minus today is over that noise AND over 0.10 cycles a byte AND over 5 % of today. GAIN: the same the other way.
UNDECIDED: over 0.10 and 5 % but within the noise. Every loss is listed with its size. No mean stands without the count and the worst beside it.
A loss must hold in at least 3 of the 4 placement groups to be called the form's; else it is listed as "placement".

## What picks a form
For each fault the form with no loss of its own, or else the one whose losses are fewest and smallest, all of them listed. A form that
needs the kit's text is named as such and is not picked over one of pcrec's own unless that one loses.
STOP on a fault: no mover, or the best form's summed losses are over its summed gains (cycles a byte over the judged cells), or a design of record forbids it.
Any answer that differs from libpcre2's under a form and not today: that form is out.

## Amendment 1 (2026-12-31, after the first run was read)
The first run (job loopstep-timing, 07:51 to 08:01, both compilers) is VOID for verdicts; its figures were seen. Its twin `tb`, the same code as `ta`, read 0.123 cycles
a byte (3 cycles a call) slower than `ta` on `shfox` and `shmix` at the median, in every code placement: a bias, not noise, and every form carried it too.
Cause, by a control (job loopstep-order: 8 programs, the same objects): the driver (lane capnight's `drv.c`) calls all arms through ONE indirect call, which is
cheaper for the arm it called first. With the twin named first the sign turns; with a direct call for each arm the offset is gone (0.000 to 0.020).
Changed: the driver gives every arm its own copy of each timed loop with a direct call (`run.py relink .. y`), and `fox`, reported only, is left out for box time.
NOT changed: units, forms, objects, placements, the other texts, the noise, the bars for a loss and a gain, what picks a form. The second run decides alone.
