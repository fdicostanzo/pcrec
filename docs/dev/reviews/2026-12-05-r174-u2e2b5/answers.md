# answers: critic round r174, u2e2b5

## Findings

No finding. Over every probe below, 0 lever cells differ from libpcre2 10.46 on SUBJECT (auto and --engine=dfa), so the not-worse check (`comm -13` on sorted DIFF lines, basepe vs subjectpe) has 0 regressions. The only DIFF lines are UTF-8 starts inside a multibyte character (pcrec error-7 vs pcre2 error-36 BADUTFOFFSET; both refuse, the codes differ, and BASE is identical). That is outside this round's scope and was not counted as wrong.

## PROBED-AND-HELD
Runner scripts and outputs are in /var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/answers/ (run.sh, runf.sh, cmp.sh, rows*.tsv, o*/summary.tsv). Every row uses kit/mdrv.sh with LIMIT=1e8: `_search` from every start, `_match` at every start, and find-all from 0. Unless a line says otherwise, each row ran on BASE and SUBJECT with the levers, under auto and --engine=dfa. Subject lengths reached: MIN 0 (the empty subject is in every enumeration) and MAX 305 (the long pool). UTF pool: 781 valid subjects over {a, b, é, €, \n}, up to 4 code points (12 bytes). About 1,736 compiles. Cell counts below are SUBJECT cells per family (auto+dfa):
- Anchored hosts (A1-A20: ^, \A, \z, $, \Z, (?m)^/$, both ends): 38 artifacts, 128,769 cells, 0 wrong. BASE is wrong on A4/A5/A16/A17; SUBJECT fixes them.
- \G (G1-G4): 6 artifacts, 11,568 cells, 0 wrong. G3/G4 refuse under dfa (VM).
- Find-all, empty and adjacent matches, straddling windows (F1-F9, R37-R39): F family 18 artifacts, 25,788 cells, 0 wrong. BASE is wrong on F5.
- Lookbehinds wider than the subject (W1-W12, subjects of length 0-4/7): 24 artifacts, 55,260 cells, 0 wrong. BASE is wrong on W4/W5/W11.
- Alternations of widths (L1-L7): 14 artifacts, 402,750 cells, 0 wrong. BASE is wrong on L4/L6.
- Several lookbehinds on one host (S1-S6): 12 artifacts, 45,150 cells, 0 wrong.
- Lookbehinds holding \b/^/\A/$/lookaheads, and nested lookbehinds (C1-C14): 14 artifacts, 35,553 cells, 0 wrong.
- Case-insensitive (I1-I4, -i + oracle i, (?i)): 8 artifacts, 75,238 cells, 0 wrong. BASE is wrong on I1/I4.
- \b/\B by-class hosts (B1-B7): 14 artifacts, 78,828 cells, 0 wrong. BASE is wrong on B7.
- UTF-8 (U1-U11, U21-U32, -e utf8, oracle u): 44 artifacts, 515,636 cells, 0 wrong (excluding the mid-character starts above). BASE is wrong on U6/U8.
- Reverse-walk hosts (R1-R64, variable-length hosts below lookbehinds of every shape above, +, ++, atomic): 117 artifacts, 1,221,576 cells, 0 wrong.
- Mixed or alternated hosts, lookbehinds mid-host, lazy hosts, (?<!^|b), (?s), (?m) EOL (T1-T52): 88 artifacts, 1,190,924 cells, 0 wrong.
- Landmark, prefilter and match-end-lookbehind shapes (M1-M12; M3 takes landmark-walk): 24 artifacts, 847,260 cells, 0 wrong.
- Edge distances above 255 (X1-X8, (?<!x{255|256|300})c+, (?<=x{256})c+, (?<!x{254}|y)c+, (?<!x{300})c*\z; subjects x^250..261 and x^296..303, plus c/y variants, up to 305 bytes): 14 artifacts, 1,389,332 cells, 0 wrong. BASE is wrong on X1/X2/X3/X6/X7. X5/X8 exceed 32000 states and refuse identically on both trees.
- Random lookbehind x host x prefix x (?m)/(?i)/(?s) grammar, 160 patterns, SUBJECT only (BASE only on a wrong cell): 100 compiled under dfa (1,571,632 cells), and the 60 that refuse under dfa ran under auto (984,432 cells). 0 wrong.
- Optimization axes, SUBJECT --engine=dfa over 34 edge-reaching rows x 16 flags: -fno-premul-table, -fno-scan-edge, -fno-rev-end, -fno-rev-end-onewalk, -fno-view-edge, -fno-start-width, -fno-start-landing, -fno-start-pinned, -fno-revdet, -fno-end-window, -fno-landmark-walk, -fno-length-prune, -fno-cls-pack, -fno-anchored-dfa, -fno-startpos-guard, -fstartpos-guard=align. That is 544 artifacts and 6,335,664 cells, 0 wrong beyond the mid-character UTF starts, which BASE answers identically.
- Reach: 303 SUBJECT artifacts (plus all 544 of the flag sweep) emit `<p>_reverse_is_accepting_at_edge`, the switch's floor-0 arm. Every edge artifact took locate `unanchored`: no rev-end or landmark-walk form carried an edge table in this pool, so those forms' edge read is UNREACHED here, not held.


## End

CRITIC COMPLETE
