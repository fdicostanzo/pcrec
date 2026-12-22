# landfix: the small landing fixes of reviews r291 and r292

## Summary
TASK A on lane/cpset2 (from lane/cpset), TASK B on lane/posmass2 (from lane/posmass), commit c8dc5c23c. Rulings file empty at every read. F5 is not built: filed as K205 (the next number named in wake.md). No S4923. No artifact byte can move from TASK A by construction (a counter, comments; no corpus sweep run here).

## Finding by finding
- r292 F1: FIXED. S4881's SAB_DESC and the Section 1f comment say only the shuffled cases go red.
- r292 F2: FIXED. pcrec_cpset_visit counts each fold link fold_link_in looks at into the cpset work record; Section 1f case "N caseless letters in a word" (under 8 steps per operation). Now: 10000 / 20000 steps over 5000 / 10000 operations (2 per operation). With d9526deee's fold.c and only the counter: 2946000 / 5892000, the case prints FAIL (run by extracting the case from the script). S4922 planted by hand: 46000 / 92000 (over 8). Its mech run is owed.
- r292 F3: FIXED, compile.c comment uses cpset.c's wording. F4: FIXED, parse.c adds "one step per interval".
- r292 F5: NOT BUILT, more than about ten lines with a witness. Measured, instructions:u of the whole refusal, n = 2000/4000/8000: disjoint classes 46M / 180M / 712M (quadratic, co_char_min 99% at 8000); control (?:a|ab) branches 1.4M / 2.3M / 4.2M. K205.
- r291 F1: FIXED on posmass2. Facts rows .*87.*78 req_whole_run 3738 by default and utf8 (new bin letter u in the table), sabotage S4917. With the cube order dropped both rows read 3837 (run_facts_checks.sh FAIL, facts-rep); unplanted: 22 cells, 24 checks passed, 0 failed. No source change.

## Checks run
Both trees: make strict rc 0; test-cloud-population checks (tests/ci/cloud_population.sh) all pass; mech shard table regenerated (cloud_reweight.sh mech); m6read_check_sab_anchors.py ok; check_sab_reach_arms.py --selftest green; VALIDATE_ONLY for S4922 S4881 S4884 (cpset2) and S4917 (posmass2). posmass2: run_facts_checks.sh green.

## STATE AT HANDOFF
Rulings applied: none (file empty). Owed, queued at prio 295, each chain waits job on job:
- cpset2 batch b20261222115719742589: build, registry, codegen, resource, mech (S4922 S4881 S4884).
- posmass2 batch b20261222115720744362: build, registry, codegen, mech (S4917).
