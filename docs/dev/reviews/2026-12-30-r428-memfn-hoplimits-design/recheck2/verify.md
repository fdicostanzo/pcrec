# VERIFY: memfn-hoplimits-recheck2

## V1 FREEZE-1

HOLDS. Own script RD/verify/v1.py over r68a_pop.tsv (64 M rows, ranks 1..64 cycling W/tab,R/tab,W/cmp,R/cmp). Rule :39 judged = first 48 by rank left after drops. Drops d taken in one stratum from ranks <=48: stratum size at d=1: 11-12 (W/tab backfilled by chance), d=4: 9, d=7: 7 (W/tab,R/tab,W/cmp) and 6 (R/cmp); its own spares unused: 3 at d=4, 2-3 at d=7. So 7 drops leaves 6 (<8, INCOMPLETE) while 2-3 spares of that stratum sit unused (backfill is by global rank, ~d/4 returns). Under 12 from d=1 (11, three strata).

## V2 FREEZE-5

HOLDS (mean none is over 48 cells, one none cell per row; geometric mean). 10,000 draws, 48 rows, true mean 1.00: P(mean>1.00) = 0.497 at sigma 0.5 %, 0.469 at 2.5 %. True 1.002: 0.997 / 0.676; true 0.995: 0.000 / 0.069. Mean SD is sigma/sqrt48 (0.07 %, 0.36 %), so a true 1.00 trips the veto about half the time; it needs a true mean ~0.5 % below 1.00 to be safe at 0.5 % noise.

## V3 FREEZE-8

HOLDS. Four equal strata of 12, so mean natural = geometric mean of the stratum means: (0.92^2 x 0.97 x 1.00)^(1/4) = 0.9519 > 0.95, so A fails (although two strata are at 0.92). For A to hold with W/tab 0.97, W/cmp 1.00 the two R strata (equal) must reach (0.95^4/0.97)^(1/2) = 0.9163, i.e. about 0.916 or lower.

## V4 FREEZE-4

HOLDS on the numbers. 12-row stratum geometric means with k rows at 1.15 on all four natural cells, others 1.00: k=1 1.0117, k=2 1.0236, k=3 1.0356 (over 1.03 only at 3 rows; the rule's :202 'two such rows' reading is wrong: 2 rows give 1.024, under 1.03). Mark B (r68time_rule.md:143-145 Definitions + :202 'a text's 12 cells at 12 rows'): a text's mean is over M's judged rows (48 rows = 48 cells per text per the :143 definition, 'mean ... over M's judged rows'), not 12; :202 says 12 cells, which would be per stratum. Definitions control: 48 cells per text, so one row at 1.15 on one text moves B's mean by 1.15^(1/48)=1.0029; the :202 sentence is inconsistent (TEXT-ONLY wording, unless the intent was per-stratum).

## V5 COORD-1

HOLDS. (1) tail -n +2 of r68rebase_evidence/r68a_pop_fefe435e8.tsv vs r68rev3_evidence/r68a_pop.tsv: diff identical (SAMEROWS); 96 shared pattern strings in col 15. (2) Patched files differ from committed only by: earlier.py:63 adds `or rel == 'docs/dev/lanes/r68rebase_evidence/r68a_pop_fefe435e8.tsv'`; earlier3.py:29 SELF gains that file and r68rebase_evidence/gen_pop3_out.txt (also excluded, a superset of 'one line'; the log adds no pattern rows). (3) Logs: base re-run 'dropped as seen 341 live 6769', census substring drops 18, search texts 77737; patched 'dropped as seen 245 live 6865', substring 6, search texts 77596. The 96 extra 'seen' drops are the copy's 96 rows matching themselves. Consistent with the coordinator's claim that the committed script does not reproduce the pin and the patched one does (I did not recompute the rows sha myself; the logs do not show it).

## End

VERIFY COMPLETE
