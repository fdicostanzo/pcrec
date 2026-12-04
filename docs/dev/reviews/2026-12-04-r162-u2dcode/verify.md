# verify — round u2dcode (r162), inline by the coordinator (every CONFIRMED item a one-call re-run or a quote)
## COMPLEXITY-1: HOLDS. k=16 `(?<=ab{250})b*|(?<=cb{250})b*|...` (complexity/p16.txt, N=250), kit/pc.sh TREE PAT abc,
   PCREC_DFA_BUILD_TRACE=1, /usr/bin/time: subject `site=reverse refused`, 3.87 s user / 214 MB; base builds reverse
   (252 states, 1,185,302 charged) 0.65 s / 24 MB. (verify/complexity1.txt)
## CHECKS-2: HOLDS. mutant source diff vs SUBJECT dfa.c = the one compare edit; checks/mut/run.sh cmponly -> 675 / 0 / 51.
## SIMULATE-2: HOLDS. simulate/pc2 product_check: BASETWIN=1 `(?<=ab)\z` ab -> FAIL reverse@from 2113 of 23601 (`ab@2` -1 vs 2); control PASS.
## SOUNDNESS-1: quote claim, HOLDS by reading dfa.c:3452 (`d->st[si].twin = twin_of(...) + 1;`, twin_of interns).
## CHECKS-1, -3, -4, -5, SIMULATE-1: mutant/plant claims by two critics; CHECKS-5 and SIMULATE-1 reach the same invariant
   from two sides (independent agreement); not re-run.
VERIFY COMPLETE
