# Lane altboundfix2: the merge limit no longer refuses what compiles today (K197, K198, review r287)

STATE: done, runs owed

## Summary

Every ruling of r287 is carried out, at 512 reads a unit. Every row of F1 and F2 gives main's bytes. With the default limits no pattern main compiles was found refused, in 45 configurations.

One stop number was met and ruled (R-1, price unchanged): with the emitted-size limits lifted and the VM forced, patterns main compiles in under 60 s are still refused. **R-1 speaks of compiles of 18 to 35 s, which were my first two examples. The later runs found cheaper ones:** the plain cascade of 29,500 rectangles, 8.4 s on main, and with 3 letters in front 19,000, 12.6 s.

F4a: 4.2 s of merging over 12 calls, so the limit stays per call.

## Finding by finding

| id | done |
|---|---|
| F1 | `proto_price.diff` at 512; the eighth has a name, `ANF_COUNTS_PER_READ`. Witnesses `front`, `front60`, `wcascade`, `dead` in Section 1g; S4897. |
| F2 | A false match is charged the positions it read. Witness `samekey` (the critic's 256 words); S4898. |
| F3 | `widths` has two branches per width and 60,000 words; S4816 plants the whole-list pass itself. |
| F4a to F4i | Reworded in altnf.c, limits.def, tuning.md section 2.6, the design note and K194, K197, K198. K197 and K198 have their sibling counts. |
| F5 | K203 has a second witness (below). |
| F6 | K160 names the union as the whole cause. |
| F7a | The section checks six expressions of altnf.c's hash, not five bare constants: one of those also stands in `anf_bucket`. |
| F7b | The proposed `twolong` cannot see it at 512 (it spends too little). `nokey` replaces it: 150 long branches of one width beside a cascade of 8,000. S4899. |
| F7c, F7e | S4853 and S4855 say they are red because a charge works; the section says what its cost lines do not prove. |
| F7d | One stamp, not two: `c(?:cc)c\|ccb\|ccac\|acaba\|cb` drops from MERGES 1 to 0 under either slip. The other proposed pattern changes no stamp. S4900 plants the lost hashes; the unopened group was planted by hand, red. |
| F8a, F8e | Review ids, dates and figures are out of altnf.c; giving up is stated as a trade in K198. |

**The new price had silenced three rows.** At 512, S4853, S4854 and S4855 were green on the old witnesses. `lowkey` is now 4,096 words and `clskey` 2,048; all three are red again. S1880 was re-anchored.

`drag` is now a cascade of 12,000 beside two branches of 16,000 letters. It takes about 6 s of CPU, because half a billion reads take 2.5 s whatever the witness; its budget is 30 s. The branches left are read off the frame stamp instead of the listing, which takes no pattern over 128 KB.

## The price table

`-e utf8`, G = 10^9 instructions of the whole compile, box busy. "Same" = main's emitted C, compared by hash without its first three lines.

| pattern | options | main | 854ecd399 | now |
|---|---|---|---|---|
| plain cascade, 8,000 | default | 5.1 G | 4.0 G, same | 3.9 G, same |
| `qq` before 7,600 | default | 9.5 G | refused, 155 G | 6.2 G, same |
| 14 letters before 5,500 | default | 31.3 G | refused, 435 G | 11.1 G, same |
| 2 letters, 8,928 | default | 24.2 G | refused, 255 G | 15.5 G, same |
| 14 letters, 7,312 | default | 109 G | refused, 289 G | 37.0 G, same |
| 60 letters, 4,288 | default | 194 G | refused, 796 G | 25.0 G, same |
| 300 letters, 1,312 | default | 379 G | refused, 11.7 G | 12.6 G, same |
| 5,000 rectangles, 60,000 duplicates | VM | 24.2 G | refused, 31.0 G | 5.8 G, same |
| 450 at 30 widths | VM, limits lifted | 54.2 G | refused, 4.7 G | 5.2 G, same |
| 256 words with one key (F2) | VM | 0.8 G | refused, 52.9 G | 0.9 G, same |
| `drag 60000` | VM | over 120 s | refused, 347 G | refused, 188 G |

**F4a.** The critic's three alternations (335 KB, default options), seconds of merging in all 12 calls: main 12.8, 854ecd399 4.6, now 4.2. None of the calls reaches the limit now.

**Step 3.** Each configuration was walked to the largest size the new build compiles; main was then run just above it. Varied: letters in front (0 to 500), behind, or both; 1 to 300 widths; 1 to 40 alternations; 2 to 30 dimensions; 2-byte characters; filler words; duplicates.

- Default limits, 45 configurations: 43 where main refuses too or passes 120 s, 2 that compile up to the largest size their characters allow.
- `--engine=vm --max-emit-code-bytes=4000000 --max-emit-bytes=8000000`: refused where main compiles, with main's cost:

| configuration | first refused | main |
|---|---|---|
| plain cascade | 29,500 | 60 G, 8.4 s |
| 3 letters in front | 19,000 | 74 G, 12.6 s |
| 5 widths | 8,250 each | 137 G, 16.5 s |
| 7 letters | 14,250 | 93 G, 18.2 s |
| 5 widths and 20,000 duplicates | 7,875 each | 160 G, 20.6 s |
| 30 letters | 8,125 | 217 G, 35.1 s |
| 45 letters | 6,625 | 284 G, 46.3 s |

30 widths, 60, 80 and 100 letters are refused too, where main takes 61 to 86 s. The lifted walk was cut short after these: the other configurations with lifted limits were not run, except three alternations (no refusal up to 24,000 each).

**Longer calls than r287 saw.** Both need lifted limits and are in the records.

- A call that spends the limit on COUNTS takes 7.5 s (316,000 branches, 1.2 MB), against 2.5 to 3.4 s on reads: an eighth is a low price for a count.
- A call takes 9.4 s where the uncharged comparison dominates: 300 branches of 1,500 letters with a blocker between every two, beside a cascade of 3,000. This is K203 with one-interval classes. Several such alternations in one pattern would pass F4a's 10 s, and sharing the counter would not bound them, since the comparison is not counted.

## Movers

- Corpus: OWED (three sweeps against main; src/ is the same at 080fdb9b5 and 252b39036). One `--list-limits` row, PCREC_MAX_ALTNF_WORK, is declared changed.
- The review's identity driver, fresh seeds, this source against main's in one process: 60,000 patterns, 320,622 calls at code-point level, and 4,000 patterns, 59,924 calls (53,586 at byte level): 0 different trees, 0 inputs written. 621,181 forced give-ups, 35.0 million comparisons with libpcre2, 0 wrong; 148 printed patterns were too large for libpcre2.

## Checks run

- `make strict` clean; limits_check.sh 45 of 45; run_altcls_tests.sh 20 of 20; altnf_rules.rxt 93 of 93; altnf_lowering.rxt 33 of 33; cloud_population.sh, the reach-arm lint and the anchor check green; doc, plan, spec-history and claudemd-size lints green before the last text edits (the queue runs them again).
- Section 1g on the final build: 16 of 16.
- Plants, by hand on the file or section each names: S4793, S4813 to S4817, S4852 to S4856, S4897 to S4900, S1880, S1889, S4849 to S4851: all red. The matrix run is OWED.
- No emitted scaffolding moves, so no abi event (D207). No `.rxt` file changed, so no corpus pin moves.

## STATE AT HANDOFF

OWED: altboundfix2-b202612221105124185755.suites altboundfix2-b202612221105124186235.sweep-default altboundfix2-b202612221105134186714.sweep-utf8 altboundfix2-b202612221105134187163.sweep-dfa altboundfix2-b202612221105134187612.mech-cost altboundfix2-b202612221105134188125.mech-price altboundfix2-b202612221105134188611.mech-answer

- `scripts/lanecheck` ends at rc=1 on one issue: the deliver file says `owed: none`, and these seven runs are owed. That file is main's to change; with the keys above in its `owed:` line the check can pass.
- Seven independent jobs. I edited their `--ready` so that none starts between 18:00 and 01:00: a two-hour cap then ends by 20:00.
- `sweep-dfa` can report the known "4818 < floor 4920"; then read its movers and that both sides reach the same count.
- K198 says no corpus or pcrec-bench pattern gives up. For the corpus that rests on the sweeps; for pcrec-bench on the earlier lane's peak (831,549 units), not measured again.
- Main 252b39036 is merged; the cloud mech shards are regenerated.

Rulings file: R-1 applied. Scratch: /var/tmp/pcrec-pcrec/scratch/altboundfix2/ (`kit/run.sh` one compile, `kit/edge.sh` the walk of step 3, `p/gen.py` its patterns, `edge.out` and `edge2.out` its results, `identity/` the driver).
