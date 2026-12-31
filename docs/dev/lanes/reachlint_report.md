# reachlint — a sabotage row whose reach probe cannot fail

STATE AT HANDOFF: done. Rulings file read (empty). No sabotage ids taken. No
cloud run, no agent. Nothing owed.

## Rule
`tests/mech/lib/reach_shape.py`: refused when a line the probe prints with
echo/printf, not itself a whole expect line, contains an expect line. Not
read: piped, redirected-to-file or `$(..)` prints (they are not the probe's
output as written). The runner FATALs on it beside the blank-expect refusal
(`--row`); `make test-codegen` [REACHSHAPE] reads all rows (`--all`, 0.2 s;
floor 700 probes) and runs `tests/mech/reach_shape_selftest.sh` (5 s).
"A longer line the row really wants" is read as: the expect is the longer
line and another print is a piece of it (`X-FOUND` / `X`): accepted.

## Before and after
- All rows: 2,638 rows, 1,110 with a probe; 4 refused before (S5667, S5890,
  S5891, S5950, the same four as main's scan), 0 after.
- Each mended row, pattern swapped for `abc` in a copy: new probe UNREACHED;
  old probe printed `NO-...`, which holds the expect (it passed). As they
  stand: 4 of 4 REACHED.
- One-row mech runs: S5667, S5890, S5891, S5950 all DETECTED, the declared
  verdict, 0 unexpected / anomalies (at 68c080f4d; S5950 at 08d4395c2).

## The wider class, read over all 1,110 probes
| shape | rows | verdict |
|---|---|---|
| a printed miss line holds the expect | 4 (above) | refused, mended |
| expect printed unconditionally (`cmd; echo X`) | 0 of 656 that echo an expect line | none; no exact rule added |
| miss line holds the expect only after `$var` expands | 0 (14 rows print a variable: S264 S332 S334 S335 S336 S338 S339 S340 S3530 S3532 S3533 S3711 S431 S614) | a hole of the static rule |
| `bash -c` / `sh -c` script inside a probe (not read) | 0 | none |
| expect text is also a filter argument or in the pattern (`grep -o X`) | rest of the 95 such lines | output only when found: can fail |
| expect is `clang`, met by `command -v clang` | S1123 S1124 | the grep lines do not hold it: can fail |
| expect is a BARE NUMBER matched as a substring | 51 (37 lines `1`, 7 `0`) | loose, not vacuous; NOT refused |

The last is the one worth a ruling: `1` is met by a `grep -c` of 10 or 21,
and in the 7 `echo $?` probes by exit 124 or 139 (timeout, crash). Ids: S1008
S1072 S1151 S1160 S1636 S1684 S1708-S1714 S1720 S1721 S1740 S1741 S1764 S1886
S1888 S200 S247 S248 S3030-S3034 S327 S328 S332 S334-S342 S367 S3802 S4390
S440 S4410 S4411 S5160 S5191 S5193 S5899 S74. A fix would be a whole-line
match for an all-digit expect in the runner; it changes the documented
substring contract, so it is not done here.

## Checks
- `make -s strict`, `test-plan-lint`, `test-doc-lint`, `test-cloud-population`:
  rc 0. Anchors check and `check_sab_reach_arms.py --selftest`: green.
- `make test-codegen` at 68c080f4d: 1 FAIL, [K37], a `"$PCREC"` inside a fake
  probe string of my selftest; every other line green, [REACHSHAPE] PASS. Fixed
  in 08d4395c2; the [K37] block then run alone (both lines PASS) and the
  selftest rc 0. The whole section was NOT re-run after that one-word edit.
- Logs: `$PCREC_TMPDIR/scratch/reachlint/logs/`.

## Box
My first attempt ran the four rows at once: simdfloor uses 4 jobs, so about 16
processes (over the 6 asked) for about 2 minutes, and the 590 s call limit
killed the drivers. I stopped the orphaned arms (scripts/safekill, my own
PIDs) and re-ran the rows one at a time under the box lock.
