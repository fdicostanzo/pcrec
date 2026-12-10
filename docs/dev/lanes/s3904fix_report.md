# s3904fix report

## Summary
Margin definition: overshoot / headroom. headroom = distance from the CLEAN
value to the window edge the plant crosses; overshoot = distance of the
PLANTED value past that edge. Target >= 2x. (Ratio rows: window = [0, max].)
Re-aimed: S3904 (new witness), S3909 (window high edge), S3911 (REACH row).
Everything else is far outside its window or an exact pin and is left.

## Work
Margin table (measured by the s3904tri margins job, product_check clean vs planted):

| row | witness | clean | planted | window | margin | action |
|---|---|---|---|---|---|---|
| S3842 | K=3 answer case, plus count rows | answers right | many answers wrong; count rows 1066 vs [1230000,1420000] etc. | answer cases | far outside | leave |
| S3866 | `(?<=ab{64})b*` exact pins | interned 2212 | 2213 (exact pin), 250-row 31880 vs 31879 | exact | exact pin, no window | leave |
| S3870 | reverse facts/exact pins | facts hold | phase/twin facts FAIL (10+ lines) | facts | far outside | leave |
| S3904 old | `{1024}` vs `{2048}` read ratio | x4.00 | x4.00 (plant invisible) | max 6.0 | 0x | replaced |
| S3904 new | 16 vs 32 distinct nodes read ratio | x4.06 (32->130) | x7.96 (272->2164) | max 5.0 | 2.96/0.94 = 3.1x (was 1.0x at 6.0) | NEW row |
| S3905 | `(?<=[^a]{2})a` answer cases | right | 53419 of 149069 wrong etc. | answer cases | far outside | leave |
| S3908 | `[^a]{32}` refusal row | refuses at cap | no refusal; charged 142539, arena +5.7MB | refusal | far outside | leave |
| S3909 | 8-node count row | 5333 | 5375 | [5290,5360] -> [5290,5345] | 15/27 = 0.56x -> 30/12 = 2.5x | high edge tightened |
| S3911 | 8-node row (REACH moved) | 5333 | 5093 | low edge 5290 | 197/43 = 4.6x | REACH re-aimed |
| S3911 old REACH | `[^a]{31}` count | 801773 | 736236 | [745000,860000] | 8764/56773 = 0.15x | REACH left it (the row still runs) |

The 32 vs 64 pair is x2.00 clean and x3.92 planted: no margin, not used.
Edits (tests/core/product_check.c, run_core_tests.sh, S3904 and S3911 sabotage
files): PRODUCT_CHECK_PASS 845 -> 846 (read row) before the main merge; the
merge with main (3d-A took 844 -> 845) resolved to 847 = 844 + 3d-A + 8-node +
read row. No sabotage row added or deleted, so cloud_mech_shards.tsv did not
move; `make cloud-check` 17/17.

Verification (local, niced, single-row on committed HEAD 8b4d5cd87):
S3904, S3909, S3911 DETECTED (core 1 fail / 26 pass each, REACH live); clean
core suite rc=0 before and after the main merge (merge tip c760a3048 + this
report).

## STATE AT HANDOFF
Rulings file: none. Cloud mechrows run on the final tip dispatched as the last
act (see the lane's final reply for the ls-remote line); verdict arrives as a
CLOUD-DONE line to main. Not run: full make test.
