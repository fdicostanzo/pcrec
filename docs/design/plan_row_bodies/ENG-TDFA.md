# [ENG-TDFA]: long form

Moved verbatim from docs/dev/plan.md, 2026-12-29 (charter over its line limit).

NOTE (2026-11-12, lane capspike, studies/dfacap_spike/): a priority-ordered tagged DFA matched PCRE2 capture offsets exactly: 70 hard cases (incl. re2c's lazy doubt (a*)|(a*?), K18 empty iterations, last-iteration restore) and 730 of the 815 captures-only census patterns over ~752k subjects, 0 mismatches; copy-free after fixed-offset tags + union-find register colouring (all 730 anchored; 695 unanchored). Chained to [COND-FAMILY]'s plan (Frank 2026-11-12). Proposed Stage 1 admission: copy-free after fixed offsets.

## Before step T4 of tag_design.md

2026-12-29 (r413 C1 to C3, before step T4 of tag_design.md, before any data): the bar where matches are rare is "not slower" (manager); a regime with fewer than 10 ratios is printed NOT JUDGED; text and drill.py agree on the control; add `^(.+),..,(.+)$` with 8 and 12 fields on `,,,` and `a,a,a,`.

## Carried from review r416 (2026-12-29)

- T2: record pcrec's own instructions and memory for its largest finishes beside gcc's cost (F12: 576 MB at the cap against 222 MB for a search); pin the register copies run for the 28 and keep or drop the two orderings in `colour` on that (F14); the forced VM as second witness, and the groups of declined patterns under the default (F18); the walk's plants `before` and `loopend`.
- Before T3: a work limit on the finish's rows, as K271 has (F10); the finish is built again in each attempt, up to 7 times (F11).

## Carried from review r418 (2026-12-29), before T3

- F3: gcc's work on a walk of n states grows with the square and more: `(a|b)*a(?:a|b){9}` costs 149 times the artifact without groups, past the design's own mark of 10. A bound needs a ruling and the sizes of the 28.
- F4: `(a*)(b*)..`: the walk's C grows with the cube of the groups (8, 37, 202 KB at 8, 16, 32), held only by the code limit.
- F10: `rx_next(it, NULL)` runs the walk though nobody reads the groups (+9 and +24 % on two patterns).
- Fields split by a byte they can hold (`^(.+)\W(.+)..$`): C with the square of the fields, 20 are over the code limit. pcrec's own work on comma fields grows with the cube (lane tagt2's report; r416 F10, F12).
- A case for T3's table: match-here of `(\s+){2}$` on n spaces and an `x`: today a square in the text (2,888, 11,545, 43,005 M instructions at 8, 16, 32 KB), linear on the DFA.
