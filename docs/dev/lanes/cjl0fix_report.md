# cjl0fix report: the queued L0 job's defects (r217 L0JOB-1..8, rulings R-1)

## Summary
All six R-1 items and the "Lower" items are fixed in the job's plumbing and decision code; nothing timed (arms, cells) changed.
Every fix has a drill in `docs/design/memfn/class_jump/l0fix_drills.sh` (output beside it: `l0fix_drills_run.txt`), and the whole job re-rehearsed
under Rosetta ends `classjump-dirtime: DONE rc=0`. Files: `class_jump/{linux_job.sh,decide.py,time.sh}`, `classscan/{oracle_gen.py,artcheck_all.sh}`,
`class_jump.md` §4.4 and §8.6 (a correction note), `class_jump/CLAUDE.md`, new `out/decide_g16_floor.txt`.
FLOOR flips on the Mac batch are listed under Fixes (1). No src/, cli/, lib/, memfn/src or tests/ edit.

## Premise
HEAD was c5f7a1bdf; the critic file exists. Reproduced before fixing: decide.py on the Mac batch printed `FLOOR 0.176` (10 rows flagged ABOVE FLOOR, max spread 0.466);
the d1000 b4 solid x10 input gave `StopIteration` at decide.py line 187; an empty counts file gave rc 0; the brace-group repro printed no DONE line (drills 1, 2, 3, 5, "before" halves).

## Fixes
1. FLOOR (L0JOB-5): decide.py now implements max(0.15, A/A, largest round spread over every manifest arm-cell), the registered rule (§4.2 already said so). Mac batch: FLOOR 0.176 -> 0.466 (A/A 0.176, spread 0.466 at d128 dlog c4cvh4); LOSS marks 41 -> 26, WIN marks 323 -> 107.
   Flips (design-note conclusions NOT changed here): Q-2 `\d{32}` exactk 1.20 LOSS->tie and `\d{64}` exactk 1.21 LOSS->tie, solid 1.18 LOSS->tie; K_MIN (\d) b4h2 none->64, c4ah2 none->64 (others unchanged, c4ch2 stays none);
   K_MIN at [0-9a-f] 64 -> none for b4h4, c4ah4, c4ch4, c4avh4, c4cvh4 (b4h2, c4ah2, c4ch2 stay 64); COMPOSE "REGIME TRADE (4c wins 7, loses 1)" -> "4c (no LOSS)" with 0 wins, 0 losses (a tie everywhere: the label is degenerate); derived d*/K_derived/AGREE and h* unchanged. Output: `out/decide_g16_floor.txt`; drill 1.
2. No cut-over (L0JOB-6): `dstar_of()` returns none when c_s W <= c_b; prints "no cut-over: the SIMD back step never pays at W", K_derived none, and HEAD/COMPOSE/F-V still print, rc 0; mt == 0 exits 1 with a reason. Drill 2 (before: StopIteration rc 1; after: rc 0, `decide: DONE`).
3. DONE on every path (L0JOB-1): the count/cjcount brace groups are subshells. Drill 6 (a CC wrapper makes count.c's binary exit 3, the whole job): `classjump-dirtime: count (...count_lin.txt)` then `classjump-dirtime: DONE rc=1`. Drill 5 shows the brace defect in isolation.
4. artcheck K 128 (L0JOB-2): `oracle_gen.py` KS gains 128 (this changes its random stream for later classes: any classscan case file regenerated from it differs; recorded numbers are unaffected); the job and `classscan/artcheck_all.sh` FAIL an arm printing `cases 0 x`. Drill 7: new generator `cases 1080` at K 128; old generator `cases 0` (vacuous), artcheck_all FAILS it, and the whole job with the old generator reports 32 VACUOUS arms and `DONE rc=1`. Rehearsal: all 318 arms have cases > 0; the 32 d128 arms read 1080.
5. Timeout (L0JOB-3): linux_job.sh sources the tree's `tests/lib/timeout_bin.sh` (exports TIMEOUT_BIN; dry run checks the file) and uses `"$TIMEOUT_BIN"` in its artcheck loop and in time.sh (which sources it itself when run alone). Mac: resolves to bare `timeout` (GNU). Not rehearsable here: the gnutimeout branch (the file's own logic).
6. Provenance (L0JOB-7/8): decide_lin.txt's first two lines record the tree HEAD, CLASSJUMP_REV, build/pcrec sha256, cc, timeout binary, `pcrec --version`; the job REFUSES with `DONE rc=1` if HEAD does not start with CLASSJUMP_REV (drill 4). §4.4 now names origin `lane/memfn-classjump`, `worktree add --detach <REV>`, and the export line; the job header names only files it writes.
Lower: decide.py exits 1 when `--counts` lacks any of the 8 keys (rand/eng x d32/d64 hits; dlog d32/d64/h32/w40 histograms; drill 3: before rc 0, after rc 1). Also §8.6's false "no oracle cases" sentence is corrected in place, with a note that the Mac batch's FLOOR under the registered rule is 0.466.
Not done (outside R-1): rebuild when build/pcrec is older than HEAD (critic's optional suggestion). The queue must carry `export CLASSJUMP_REV=<REV>` for the refusal to bite; it is not forced.

## Rehearsal
`CLASSJUMP_REHEARSE=1 CLASSJUMP_CC="clang -arch x86_64" CLASSJUMP_REV=c5f7a1bdf` (tree HEAD c5f7a1bdf, fixes uncommitted at the time), one round, one regime. Last lines:
    decide: REHEARSAL manifest complete (134 arm-cells, rounds [1], regimes ['rand']); no decision read
    poshead: REHEARSAL manifest complete (45 arm-cells, rounds [1]); no decision read
    classjump-dirtime: DONE rc=0
artcheck_lin.txt: 318 arms, 0 mismatches, 0 `cases 0` arms; time.sh: 0 missing or failed. Record: tail of `class_jump/l0fix_drills_run.txt`.
A rehearsal of the committed tip with CLASSJUMP_REV set to it was not repeated (the commit changes only the report); the HEAD check is drill 4.

## STATE AT HANDOFF
OWED: none
Rulings file read by name before commit; last entry applied: R-1 (items 1-6 and Lower). Nothing owed, nothing queued. The manager passes the delivery commit as CLASSJUMP_REV when queuing.
Scratch: /var/tmp/pcrec-claude/scratch/cjl0fix/ (drills_full.txt, rehearsal.txt, rep/before.txt, rep/after.txt).
