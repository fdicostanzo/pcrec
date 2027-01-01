# verify (by the coordinator; scripts in verify/)

- COST-1 HOLDS, by own word lists (verify/v3.py, 4 to 7 letters, another seed than the critic's): largest N still on the DFA, BASE to SUBJECT: `^.*(?:words)` 1,080 to 361; `\G.*?(?:words)` 1,372 to 433; `^[a-z]*(?:words)$` 774 to 330.
- COST-2 HOLDS (verify/v.py, gcc 15 -O2, user s, two word lists): N=10 0.05 to 0.09; 20 0.06 to 0.14; 40 0.11 to 0.43; 80 0.20 to 0.99; 160 0.38 to 3.43. Ratio per doubling from 40 on: BASE 1.9, SUBJECT 2.3, then 3.5.
- COST-3 HOLDS, and reaches 8 words: `^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)` on 2,600 bytes: 23,422 to 31,535 instructions (1.35) and 23,482 to 29,020 (1.24) on a log line; 80 words 1.48 and 1.24; on digits only 0.80 to 0.89. `^.*foo` and `^(.*)=(.*)$` are 0.87.
- COST-3, a trial fix (plants/coord-fewstay: one or two bytes that stay, beside three ways or more, are a way and not a loop): 8 words 28,946 and 26,583, 80 words 32,279 and 28,918 (1.24 and 1.11). gcc's time does not move (1.00 s). 11 of 7,523 corpus texts and the gen1 movers below change; answers equal. It is half of the loss; the switch is the rest.
- COST-1 to 3, why the frozen run does not show it: of the 578 corpus patterns whose text holds the walker, the widest `switch` has 7 case lines; 473 have none of three ways or more, 9 have four or more (verify/census.py).
- ANSWERS-1 HOLDS: `_match` from pos = SIZE_MAX on "abb", pattern `(?m:^)([^\n ]{2,})?(\W{2}|ab{2}\b)*(b)(?=a)`, --engine=dfa, ASan: heap-buffer-overflow, `rx__match` to `rx__span` to `rx_reqrun`, the same in BASE and SUBJECT (verify/m.c).
- CHECKS-1 HOLDS for S6105: 0 differences on the pattern its header names over 22,807 calls; the red lines are `^a*\B` and its like.
- CHECKS-2 HOLDS for four plants: end-eolfirst `^a(?:\z|$\n)` on "a"; nl-plain `^a(?m:$)\Z` on "a\n"; match-count `^(?:[acegikm]+1|[bdfhjln]+2)` --tune=-2 on "ba2"; widen-hi `^[^\xff]+` on "b\xff". Each plant differs from SUBJECT and from libpcre2. cls-255 not re-run.
- CHECKS-3 HOLDS: `(?<=b)\G` on plants/checks-start-collapse: heap-buffer-overflow read under ASan.
- CHECKS-4 to 8, SEAM, CONTRACT: quote claims; the quoted lines were read for CHECKS-6, SEAM-1, SEAM-3, CONTRACT-2. CONTRACT-1 was corrected by its critic: BASE prints the same legend.
- COORD-1 HOLDS: tests/ci/cloud_population.sh in the subject tree: FAIL for kind mech (S6090 to S6105 in no shard, S1112 and S1125 in a shard and not on disk) and for kind axes (the lever's job).
- S1114 and S1120 (tests/partlayout/run_partlayout.py in a borrowed tree each): clean 49 passed, 0 failed; S1114 19 and 30; S1120 13 and 36. Both are caught.

VERIFY COMPLETE
