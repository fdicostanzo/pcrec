# verify: r418 tagt2, by the coordinator (inline; scripts in R/verify)

| finding | verdict | the call and what it gave |
|---|---|---|
| EMITTED-1 | HOLDS | `perf stat -e instructions:u gcc -O2 -c`: `(a\|b)*a(?:a\|b){7..10}`: 6,336 / 20,225 / 72,779 / 271,296 M; `{9}` with `--no-captures --engine=dfa` on BASE 489 M. Beside it: BASE already ships `^(?:a\|b)*a(?:a\|b){9}$` without groups at 35,724 M, so the shape (one function of n states) is not new, the factor is |
| EMITTED-2 | HOLDS, fix built | `(a*)`+`bcdefghij` x 32/64/128/256+`(k*)`: gcc 2,205 / 5,213 / 15,464 / 51,430 M. With chain.diff (30 lines in emit_finish.c): 818 / 996 / 1,348 / 1,545 M, finish C 816 to 824 bytes instead of 24 to 194 KB. run_finish.sh default set: rc 0, no FAIL. answers' own checker on it: 560 random patterns, 425 artifacts compared, 72 million matches and 22 million retries, no difference. `(\w+)=(\d+)`: same text |
| EMITTED-3, READERS-9 | HOLDS | emitted `rx__one_local` hands `rx__next` a local array of NCAPS pairs |
| EMITTED-4 | HOLDS, its cure REFUTED | `(a*)(b*)..` 8 / 16 / 32 groups: finish C 8 / 37 / 202 KB. One label per (list, target) would save 8 % of the write lines at 32 (5,952 to 5,456). The lines hold 527 different values: eleven registers get the same value in a row. `^(.*),..` with 32 fields has 62 lines: no cube there |
| EMITTED-5 | HOLDS | gdb breakpoint on `pcrec_mark_finish_attach`, 56 groups: 8 hits; 10,131 M instructions to refuse, BASE 3 M |
| READERS-1, 2, 3, 5, 8, 10, 11 | HOLD | each message reproduced by one call (`(?&s=piece)` through readers/w/a.rxt) |
| READERS-6, 7 | HOLD | `(\w+)=(\d+)\b` under `-e utf8 --ucp`, and `(a+)(b)?&.*a` with bool-ops, both without `--engine`: refused on BASE and SUBJECT; the new sentences say they compile |
| READERS-4, HOUSE-2, 3, 8 | HOLD | texts read |
| CHECKS-1 | HOLDS | mutants 0, 21, 39, 56, 62 in one build, the REAL run_finish.sh (default set, both readers): all rc 0. The three witnesses through fixed_drv.c: mutant wrong, subject equal to libpcre2 |
| CHECKS-2 | PARTLY | the real suite on `declined named`: 20 and 32 are red (10 FAIL lines each: the whole-text artifact, which the critic left out, shows them); 24 is red by the shape `step-nl` alone; 27 and 35 green |
| CHECKS-3 | HOLDS | mutant 29, real default set: rc 0 |
| CHECKS-4 | PARTLY | mutant 77, real default set: rc 1, but only `named never reached: cycle`; the registers (65 against 21) are printed, not judged |
| CHECKS-5 | HOLDS | read: `zip(subs, got[0], vm[0])`, `'rc-' not in y`; got[1] is never read |
| CHECKS-6, 7 | HOLD | mutants 65, 66, 67: the messages quoted |
| HOUSE-7 | HOLDS for the suites | no caller passes `--vm`; whether a one-off run exists is in the denied report |
| ANSWERS-1 | HOLDS, older | `(?m)^` on `0a c3` from 1: libpcre2 (MATCH_INVALID_UTF) no match, BASE's default matches at 1 |
| answers' slow case `(\s+){2}$` | not the DFA | match-here on spaces + `x`, 8 / 16 / 32 KB: `--engine=dfa` 2.37 / 2.50 / 2.76 M; the DEFAULT's VM 2,888 / 11,545 / 43,005 M: a square, on BASE |

VERIFY COMPLETE
