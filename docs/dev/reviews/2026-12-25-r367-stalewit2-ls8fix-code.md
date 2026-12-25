# r367: four repaired witnesses (A: lane/stalewit2 c54511a45; B: ls8fix d146d2205, 176e1c2d2)
Verdict: the four repairs do what they claim. Two findings, both on B's S1827 / section 3; neither is a wrong answer.
Method: private git-archive copies (scratch a.*, b.*, m.*), plants applied from the row files, load ~14.

## F1 CONFIRMED (medium): on lane/ls8fix the guard form WITHOUT the pre-check has no cost check
Section 3's one pattern now emits the pre-check form there (`lmwalk_pays`); on main it emits the plain form, so coverage MOVED.
Repro: apply main's old S1827 plant (`if (0 && landmark_position < lmwalk_reach) break;`, plain form only) to ls8fix:
section 3's cell stays x3 (quiet), while `[a-z]+@(?:[a-z]+@)*[0-9]` (plain form, needed byte dominated), text (a@)^n,
grows 4682637 -> 74876281 ns from n=2000 to 8000 (x15; unplanted 9314 -> 37269, x4). No other test holds that line (grep of tests/: by reading).
The new S1827 plant (the shared assignment) does not cover a fault in one form's `break` alone.
Proposed: FIX (small): a second section 3 cell with that pattern, and assert each artifact's form (`lmwalk_pays` present / absent).

## F2 CONFIRMED (low): S1827 reads DETECTED from the control's grep, whatever the cost cell does
The plant emits exactly what the control's sed writes, so a planted artifact holds `lmwalk_reach = scan_position;` 0 times
(count in w/b_sp_planted.c: 0) and `[reach] control: ... exactly once` goes red by text. A text that stopped reaching the guard
would still read DETECTED on the row. (The old guard string did the same on main: older than this repair.)
Proposed: FIX with F1: plant keeps the line and undoes it on the next (`lmwalk_reach = scan_position;` then `lmwalk_reach = search_from;`),
so only the cost cell can go red. Or accept and record it in the row's header.

## Held
- A/S4949: unplanted both new patterns refuse (row 9); planted, `(?>a+)(?:(?:a&a)\b|x)c` gives the internal error and the suite's refusal cell is red (97 of 98).
  Old `(?>a+)(?:a&a)b` and `(a)a++(?:a&a)` stay quiet under the plant. Without `\b`, or with `\b` outside that item, also quiet: the stated reason holds.
  Report's claim holds (by reading + the old witnesses): if the walk stops asking `ps_node` here, output is the normal row 9, so the row reads UNDETECTED (red in a matrix run, not quiet).
- A/S4950: planted, `(a)a++(?:a&a)` counts 1 rc 0 and `(a)\1&b` counts 1 rc 0; suite cell red (96 of 98). Unplanted: 98 of 98.
  (The second line alone already detects; the added one is extra.) REACH_POP counts 2 and 1 match the file.
  (Other bool_ops cells fail in my copy for files I did not export; not a finding.)
- B/text: the space ends the text after `@`, so `[a-z]+ ` cannot match for any n; rc 0 at 2000 and 8000. ls8fix: guarded x3, cut x15;
  without the space, cut reads x4 (hidden, as stated). main: guarded x4, cut x15, with or without the space.
- B/S1827 new plant: the bound never leaves search_from and landmark_position never goes below it, so it is "guard never true" in both forms; planted cell x14 (ls8fix), x15 (main).
- B/S4909: `(SubjectReach){1,1}` is the described fault: the old plant does not compile on ls8fix; the new one does, ships K=1 where 3c wants K=2 and ships CAPREF instead of refusing it (both cells would be red).
- Q4: no other check weakened by the text change; the other landwalk rows are judged by other sections (by reading). The one coverage loss is F1.

## Rulings (main, 2026-12-25)

F1 FIXED and F2 FIXED on lane/ls8fix, d9ce37e63 (two cells, each asserting its form; the plant keeps the line and puts the bound back). lane/stalewit2 LANDS as it is.
