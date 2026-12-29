# [ENG-TDFA]: long form

Moved verbatim from docs/dev/plan.md, 2026-12-29 (charter over its line limit).

NOTE (2026-11-12, lane capspike, studies/dfacap_spike/): a priority-ordered tagged DFA matched PCRE2 capture offsets exactly: 70 hard cases (incl. re2c's lazy doubt (a*)|(a*?), K18 empty iterations, last-iteration restore) and 730 of the 815 captures-only census patterns over ~752k subjects, 0 mismatches; copy-free after fixed-offset tags + union-find register colouring (all 730 anchored; 695 unanchored). Chained to [COND-FAMILY]'s plan (Frank 2026-11-12). Proposed Stage 1 admission: copy-free after fixed offsets.

## Before step T4 of tag_design.md

2026-12-29 (r413 C1 to C3, before step T4 of tag_design.md, before any data): the bar where matches are rare is "not slower" (manager); a regime with fewer than 10 ratios is printed NOT JUDGED; text and drill.py agree on the control; add `^(.+),..,(.+)$` with 8 and 12 fields on `,,,` and `a,a,a,`.

## Carried from review r416 (2026-12-29)

- T2: record pcrec's own instructions and memory for its largest finishes beside gcc's cost (F12: 576 MB at the cap against 222 MB for a search); pin the register copies run for the 28 and keep or drop the two orderings in `colour` on that (F14); the forced VM as second witness, and the groups of declined patterns under the default (F18); the walk's plants `before` and `loopend`.
- Before T3: a work limit on the finish's rows, as K271 has (F10); the finish is built again in each attempt, up to 7 times (F11).
