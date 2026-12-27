# r62cause: why clang's `[[:xdigit:]](?!\w)` can lose with the loop-mend's table (2026-12-27, opus)

For kit R-62 (r387 condition 2); dev box (Zen 4), shared with two build lanes; no source changed. Arms: K today's compares, K2 the same file again, R the table, RC and RT the one-change arms. Evidence: `r62cause_evidence/`.

## Summary

**The table is not what misses.** Every miss that could be placed sits on one jump of the NEXT-BYTE `\w` test, `c - 58 > 36`
("not an upper case letter"), which K and R both have. The loss needs the test text: 8 KB of random bytes, read over and over,
which the predictor learns by heart. K's extra compare jump helps it learn; R has no such jump and sometimes has not finished
learning when the timing starts. On text that does not repeat, R misses half as often as K. Nothing here is against landing R-62.

1. **Is the loss in every placement? No, and not in every launch.** Placement = the code's offset in a 64-byte line, 12 paddings.
   - The original quiet run (35 launches, offset 0) was two states, not one 1.25 (`orig_split.txt`):

     | arm | launches | cycles a byte | misses a byte |
     |---|---|---|---|
     | K | 35 | 5.22 | 0.0000 |
     | R, few misses | 14 | 4.88 | 0.0004 |
     | R, missing | 21 | 6.55 | 0.0265 |

   - Here, after the bundle's text list, launches of R with 0.002 misses a byte or more: offset 0, 9 of 20; 16, 0 of 20; 32, 0 of 20;
     48, 5 of 20. K and K2: 0 of 160. Instructions 21.29 (R) against 25.40 (K) everywhere.
   - More training seems to lower it (`training_n115.txt`): 0.02 or more in 1 of 12 launches at 1 ms a batch, 0 of 12 at 4 and 16 ms.
2. **Which jump** (`where_n115.txt`, `where_calib.txt`, `code.txt`): in R the flagged entries are on `ja` at rx_search+0x6f, 99-100 %
   in every launch with a real miss count; the table's jump (+0x3a) had 0 to 1 in about 2100. This is the place of the
   report's second reading, but not its reason: the test is NOT compiled differently, K has the same instructions at +0x5f to +0x83
   with other registers. On this text every byte is a stop, so the class test always goes one way.
   Two traps: plain `perf annotate` puts 42 % of R's misses on the table's own `jne` (`annotate.txt`). That is skid: the jump
   never varies on that text. And the branch stacks hold taken jumps only, so they see only part of the misses; the text
   changes below are the proof, the stacks only point.
3. **Checked by changing one thing** (`n115_tables.txt`; misses a byte, median [max] over 80 launches):

   | change | predicted | K | R |
   |---|---|---|---|
   | none | R misses at times | 0.0000 [0.0002] | 0.0000 [0.0580] |
   | upper case folded to lower: that jump goes one way | R stops missing | 0.0003 [0.0016] | 0.0001 [0.0001] |
   | digits made a-f: K's own digit jump goes one way | K starts to miss like R | 0.0003 [0.0423] | 0.0002 [0.0592] |
   | the same shape, 4 MB, no repeat | both miss, K more | 0.3057 | 0.1483 |
   | that `\w` test rewritten as one table load | R stops missing | 0.0000 [0.0005] | 0.0001 [0.0001] |

   All five came out as predicted. The third row is the point: take away K's varying digit jump and K has the same trouble.
4. **A second, smaller part is placement.** With no misses at all (upper case folded), R at offset 0 takes 6.01 cycles against K's 5.03;
   at 16, 32 and 48 it takes 5.01, 5.01, 4.01 against 5.47, 5.69, 5.79. The bundle's program sits at offset 0. Padding alone moves it;
   which part of the front end charges for it was not measured.
5. **The two other clang cells of six compares over 1.10 on `near` that end in a `\w` test look the same**: `[0-9A-Fa-f]\b` (23 of 35
   launches missing) and `[A-Za-z0-9]\b` (23 of 35), K never. Read from the old run only; no change was tried on them.
6. **gcc cell: `[A-Za-z0-9]\b` on `near`, 1.143, is code placement** (`n110_tables.txt`). No misses in it (old run: R at most 0.0008).
   K moves with its offset and R hardly does. Cycles a byte, near alone:

   | offset | 0 | 16 | 32 | 48 |
   |---|---|---|---|---|
   | K | 3.89 | 4.88 | 4.81 | 3.89 |
   | R | 4.03 | 4.01 | 4.01 | 4.22 |

   After the whole text list, as the bundle runs it, offset 0 gives 4.06 against 4.67, the reported loss; at 16 and 32 R wins (5.23
   against 4.67, 4.94 against 4.68). The one change is 16 bytes of padding; the bundle's program sits at K's best offset.
   R runs 15.80 instructions against 18.02. Why R itself reads 4.0 or 4.7 by launch was not looked into.
**Same loss on another route today?** Yes: K misses on this same jump whenever the text does not teach it (rows 3 and 4 of the table).

## Decisions

- Recommended: r387 condition 2 is met; R-62 lands at 6 as ruled (D238). No repair is needed in the table.
- **A possible repair elsewhere, for the kit to weigh, not part of R-62:** the next-byte `\w` test as one table load. On this pattern it
  removes the misses in all 80 launches and cuts R from 21.29 to 13.01 instructions a byte (K from 25.40 to 17.12); on the 4 MB
  text R goes from 0.148 misses a byte to 0. It costs one more 256-byte table. One pattern, one compiler, two texts: a lead, not a result.
- For later timing sets: a short random text read many times measures how fast the predictor learns it; use a longer one.
- Times are not given as evidence: K2 against K was 1.00 in the median but 0.83 to 1.12 over single launches (over the brief's 5 %).
  Cycles come from the shared box as well, so read them as hints; misses and instructions are the evidence.

## Checks run

- Premise: K and RC, and R and RT, disassemble identically under clang 21.1.8 (sha256 of the listing equal, both pairs). HOLDS.
- `place.sh` (5 arms, 12 placements, 16 launches; then K, K2, R at 8 placements, 10 launches per text): no answer differs between
  arms, no flagged line. The gcc arm R is the same machine code as the bundle's own R.
- `where.sh` calibration on the text with no repeat: R 100 % on the `\w` jump; K about 70 % on its digit jump, 30 % on the `\w` jump.
- STOP RULE: not met; the misses are where reading 2 puts them, with another reason, and that reason was tested, not fitted.
- Inputs: `mktext.py` (texts), `mkfix.py` (the `\w` table), `r62build_evidence/mkvar.py` (gcc's arms from the bundle's n110.c).

## State at handoff

Complete. OWED: none. Rulings file: empty. No queued job, no process left; the scratch folder can go.
