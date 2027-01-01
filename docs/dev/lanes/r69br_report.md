# r69br report: P2's Linux command, the taken-branch column, the one-change test of R-0

Lane r69br (opus, 2027-01-01). Branch lane/memfn-r69br, cut at 639265224 (lane r69b's P2 WIP). Listings and scripts only;
nothing was timed on the Mac, and nothing changed under src/ or memfn/src/. The rulings file is `r69br_rulings.md`, R-0
(items 1-3). Evidence is in `r69br_evidence/`.

## STATE AT HANDOFF

- STATE: delivered. The last rulings entry applied is R-0, all three ASKED items.
OWED: none (nothing is owed by the lane). Still OPEN, because only main can run these (Linux, x86 gcc 15.2; neither can run on the Mac):
  - `linux_p2_cmd.sh` has not run on Linux yet. It gives the x86 verdicts and taken-branch counts for P2 over all 593 rows.
  - `z71_time.sh` has not run yet. It is the `prose none` timing at four offsets for O, N and Ne. It needs a timing window.
  - The arm64 figures below are DIRECTIONAL. They are not the x86 answer.

## Deliverables

1. **`linux_p2_cmd.sh`**, for main as pcrec. It runs these steps in order:
   - fetches this branch;
   - makes a detached worktree `worktrees/r69b-p2` at 6def6554c and runs `make -j12 all` there;
   - emits all 593 rows with P2 into `scratch/r69br/p2/c/P2/`. The flags are the jobs' (u2time_lib `compile_c`: `-p rx --features all ARGS`, with `_` as a space and the pattern unescaped);
   - emits fresh69b's 270 O texts with `r69time/build-2e68a0b40/bO/pcrec`;
   - builds placement-0 `.so` files the way the jobs' `mkso` does;
   - runs `jumps_all.py --mode so` with O = the jobs' own `so/ID.O.0.so` (r69time for fresh69, r69ztime for fresh69z) and, for fresh69b, the new O objects;
   - prints the COMPLETE lines, every non-ok row, z0090 and z0071, and the taken-branch counts;
   - tars the results to `scratch/r69br/r69br_p2_x86.tgz`.

   fresh69b.tsv is checked against r69bt's sha256 (fc6e8b9b...).

   Mac dry run: stand-ins were r69b's P2 `build/pcrec`, r69zero's c51bc6c0a `bO` (the jobs' O sha), gcc-16 and `MODE=s`. All stages ran clean: 593 + 270 texts emitted, 863 objects built, 0 failures, rc 0. The fresh69 + fresh69z verdicts match r69b's `arm64_O_P2.txt` exactly (1 fail, z0090).

   One fault came up in the first dry run. I edited the script while bash was still reading it, so the run died with a syntax error at its last stage. The script itself was sound, and the second run, from a frozen copy, was clean.

2. **`jumps_all.py` taken-branch column** (R-0 item 2). The simulator now records the kind of every taken jump on a byte's path:
   - `E`: the END test, a jcc on flags not derived from the byte (the bound);
   - `B`: the BYTE test, a jcc the simulator decides from the byte value v;
   - `T`: a jcc on byte-derived flags the simulator cannot decide;
   - `U`: an unconditional jmp.

   Each row line gains `Otk=SHAPE sigs` and `Ntk=SHAPE sigs`. SHAPE is one of:
   - `END`: no non-stop byte takes a byte test;
   - `BYTE`: every taken conditional is a byte test;
   - `BOTH`: some byte takes both kinds, or the bytes differ;
   - `NONE`: no conditional is taken.

   New `jumps_all tk:` lines count row-sites by set, by class (`cls` column, or z when d = w = 0) and by (O, N) shape. They come before the COMPLETE line, which stays last.

   The selftest passes 22/22, with six new rows: x86 O plant = BYTE (`jne 1110`), x86 N = END (`jne 1111`), x86 N2 = BOTH, arm64 table = END, arm64 O = BYTE, and the row line carries the column.

3. **`endback.py` + `z71_time.sh`** (R-0 item 1). endback.py is the ONE change, made on N's own `gcc -S` output:
   - the back-edge byte test is inverted to jump forward to the stop path;
   - the step block (increment, compare, exit) is copied after it, with its exit inverted into `jNOT-EXIT head; jmp out`, so the END test becomes the back edge;
   - everything else stays as it was, including the original step block, which is still the preheader's entry.

   It refuses unless the simulator reads the input as j=1 BYTE and the output as j=1 END with the same instructions per byte. Tests:
   - On the Mac, z0071 N (gcc-16 arm64) reads `IN j=1 i=9 tk=BYTE` and `OUT j=1 i=9 tk=END`.
   - A 200k-call random-subject driver gives the same answer hash for N, the changed N (Ne) and O (49b5cae0605ba393).
   - A synthetic x86 gcc -S loop of the shape R-0 describes (`ja .L22` back to the step) transforms the same way.

   `z71_time.sh` follows position_test.py/position_test3.py's method. It pads before `.type rx__search`, tests offsets 0/16/32/48, and runs `none` and `prose none` in 5 processes each, with taskset -c 6 and the job's drv (field 7). It runs O, N and Ne, and checks the answer hash. The one line to run it is in its header. btb2.py was not needed.

## Finding (R-0 item 3): does P2 have the byte-test-taken shape? On arm64: yes, nearly everywhere

These are gcc-16 arm64 Mac figures, DIRECTIONAL. The files are `mac_arm64/*.p2.txt`, the output of `linux_p2_cmd.sh` with `MODE=s`.

| set (class) | sites | O: END / BYTE / BOTH / other | P2: END / BYTE / BOTH | O=END to P2=BYTE |
|---|---|---|---|---|
| fresh69 (wd) | 190 | 4 / 165 / 20 / 1 NONE | 0 / 188 / 2 | 4 |
| fresh69z (z) | 133 | 41 / 77 / 15 / 0 | 2 / 127 / 4 | 39 |
| fresh69b wd | 140 | 5 / 114 / 19 / 2 unread | 1 / 137 / 2 | 4 |
| fresh69b z | 130 | 47 / 69 / 13 / 1 unread | 1 / 125 / 4 | 46 |

- Over all four sets, **93 row-sites move from END in O to BYTE in P2: 8 in class wd and 85 in class z**. On arm64, gcc-16 already lays most O loops out BYTE (the step sits before the head and the byte test is the back edge). z0071 itself reads O=BYTE, N=BYTE on arm64. So R-0's x86 contrast (O END, N BYTE) is mostly an x86/gcc-15 fact. Only main's `linux_p2_cmd.sh` run gives the x86 counts for P2.
- The 93 rows: g0027 g0038 g0042 g0059; b0029 b0039 b0044 b0052 b0142-b0259 (50 rows, see the listing); z0001 z0011 z0014 z0015 z0016 z0018 z0020 z0021 z0024 z0026 z0028 z0029 z0031 z0044 z0045 z0048 z0051 z0053 z0055 z0063 z0066 z0072 z0073 z0075 z0082-z0086 z0089 z0092 z0093 z0107 z0108 z0110-z0113 z0115.
- Bar verdicts on arm64:
  - fresh69: 190 ok.
  - fresh69z: 1 BAR FAIL, z0090 (O j=1 BYTE; P2 j=2, B+E on all 252 non-stop bytes). The byte test and the end test are both taken.
  - fresh69b: 0 fail, 267 ok, 3 UNMATCHED (b0063 b0076 b0241: no O loop realizes the site; P2 reads j=1 BYTE).
- R-0 (3) says a real +0.5 cycle on ordinary use is for the marks to judge. Nothing here mends anything.

## Files

All under `docs/dev/lanes/r69br_evidence/`:
- `linux_p2_cmd.sh`: item 1, main's Linux command.
- `jumps_all.py`: r69b's reader plus the taken-branch column.
- `fresh69b.tsv`: r69bt's draw, sha256 fc6e8b9b....
- `endback.py`, `z71_time.sh`: item 1 of R-0.
- `mac_arm64/fresh69{,z,b}.p2.txt`: the directional readings.
