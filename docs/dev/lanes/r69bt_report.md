# r69bt: R-69 version 2's ONE timing design for both site classes

Lane r69bt (opus), branch `lane/memfn-r69bt`, worktree `worktrees/r69bt`, cut at f364bdeba (lane/memfn-r69zwhy), on the Mac. A
DESIGN lane: nothing was built under `src/`, `cli/`, `lib/` or `memfn/`, and nothing was timed.
DISCLOSURES:
- The lane read main's data of lane/memfn-r69data 9777f02cf: 111's and 113's verdict.txt and times.out, pieces.tsv and
  pieces_learnt.txt, README.md, and position_test*.py. Those files hold cycles of the OLD populations (fresh69.tsv, fresh69z.tsv;
  arms O, N of lane/memfn-r69, O2).
  - They were read to design the null.
  - Every figure the lane computed from them is O against O2. `nullalt.py` drops arm N lines before splitting them.
  - The verdict files, which print N/O, were opened.
  - x86/ was not read.
- No time of any row of `fresh69b.tsv` exists or was read, on any arm. No instruction or jump count of version 2's text was read.

## STATE AT HANDOFF

- STATE: @STATE@. Rulings: `docs/dev/lanes/r69bt_rulings.md`; the last one applied is @LASTR@.
- Branch `lane/memfn-r69bt` at @HEAD@ (pushed).
- OWED: @OWED@

## What was done

### 1. The draw (`r69bt_evidence/fresh69b.py`, frozen sha256 9c7da30e...)

- It is a derived script. It imports the frozen fresh69.py (fefa0eab...) and fresh69z.py (4df0a29e...) by path and checks both
  hashes. It changes DIFF 1 to 8 of its docstring:
  - both draws' shapes for every class;
  - seed 6921;
  - the class filter: z = d = w = 0, wd = w > d;
  - a 13th column `cls`;
  - one pool per (class, stratum), with the quotas c1..c4 30, table 10 and five 10 a class;
  - the exclusions gain `r69z` (the second draw) and the refs r69zero and r69zwhy;
  - a check that plants both earlier draws' first rows;
  - a Mac smoke mode.
- Mac smoke (no exclusions, 1 in 8 candidates by sha256): 280 picked (`smoke_mac.out`).
  - A first smoke with a positional stride picked almost no `one` rows: the stride hit the same few shapes of the 12 a class.
  - It was replaced by a subset chosen by sha256 before the freeze.
- Main's Linux run (fc8b8be6c; `draw.out`, `check.out`): 270 rows from 14,064 new candidates, `CHECKB PASS`.
  - wd: 140 (c1..c4 30 each, five 10, table 10).
  - z: 130 (c1..c4 30 each, 15 one and 15 test; five 10; table 0, since no z table walk had a new loop text).
- `mklist69b.py` writes `timed69b.tsv`: 593 rows, the 270 fresh and the 323 seen (fresh69.tsv 190, fresh69z.tsv 133), sha256
  b157d1a8....

### 2. The null that can hold (`nullalt.py`, `null_choice.txt`, `null_*_cells.txt`; main ACCEPTED it, R-5)

- What splits the null is the PROCESS, not the placement. This is READ from the data. Among the cells with O and O2 more than
  3 % apart under today's figure, the four rounds of ONE placement of ONE build fall in two levels:
  - 113 run 1: 63 of 65 cells;
  - 113 run 2: 62 of 63;
  - 111: 50 of 50.
  The levels are often a whole cycle a byte apart: 2.01 against 3.01, which is the 8,219 to 12,311 cycles for 4 KB jump. The
  other placements of the same cell agree between O and O2.
- The chosen figure is per placement the MEDIAN of its four rounds, then the mean of the placements. Its null p95, with today's
  in brackets:
  - 113 run 1: 1.55 % (3.97 %);
  - 113 run 2: 1.65 % (3.87 %);
  - 111: 1.09 % (2.68 %, short left out as its rule did).
  - The control, the mean of all 16 rounds, gives 5.1 / 5.1 / 2.5 %.
- Other choices:
  - (a) more placements: not taken, since the split is inside a placement.
  - The median of medians: lower p95, but worse maximum cells.
- Cause of the two levels, a HYPOTHESIS not tested here: a per-process state (ASLR-dependent addresses or predictor state).
  Running with ASLR off (`setarch -R`) would decide it.
- Main's R-5 adds two PRINTED conditions, both in verdict69b.py:
  - today's figure beside the judged one, with a comment on a class line when the two disagree;
  - per arm, the two-level and upper-level shares.

### 3. The placements (main's R-3 (b) (c), R-4; `place69b.py`, `r69brun.sh` steps `so` and `place`)

- Main found that the top-of-file `.skip` was taken up again by a later `.p2align 6` in N's assembly, so N's loop sat at one
  offset in all four placements.
- The so step now pads in gcc's `.s`, right before the first of rx__search and rx_search.
- The build's `place` step proves, before any cycle, for every row and arm:
  - no alignment above 16 bytes between the padding and the functions;
  - .text aligned to 64 or more, read from the ELF headers;
  - both functions start at four offsets 16 apart;
  - every byte loop read takes four head offsets.
- An alignment inside a function body marks the row TEXT-PINNED: counted, not a failure (R-4).
- The crossing cells are printed per arm.
- Mac check (clang x86 ELF objects, 3 rows x 3 arms): PASS. gcc 15.2 on Linux decides. `smoke_place.sh` is main's
  pre-107 smoke.

### 4. Which earlier verdicts used the top-of-file padding (R-3 (d); nothing changed)

- R-67's job (`tests/memfn/timing/r67time_job.sh`) and R-69's 111/113 (`r69run.sh`, `r69zrun.sh`): the same mkso.
- R-70 and R-71 (`r70t.py`, `r71t.py`): a separate pad object linked before each arm's object. A 64-aligned `.text` in the arm
  object eats its 16-byte step the same way.
- R-72 did no timing of its own.
- Which arm was pinned can only be read on Linux: `pinned69b.py` on loopplace.py's output per so dir, and `readelf -S` for R-71.

### 5. The rule (`rule69b_gen.py` B1..B15 from the frozen r69ztime_rule.md; `counts.txt`, `figure.txt`)

- @RULE@
- The reader is `verdict69b.py` (the diff against verdict69z.py is `verdict69z_vs_verdict69b.diff`):
  - the fresh rows are judged as c.wd and c.z, each with its own null and marks 1 and 3;
  - the output ends with a VERDICT line per class (R-2), then the combined line last;
  - the seen rows are printed in their own block;
  - selftest 16/16 + 13/13. A control with today's figure VOIDs the lucky-process case.

### 6. The jobs (`mkjobsb.py`; names 107-kit-r69v2build and 114-kit-r69v2time-gcc, R-1)

- @JOBS@

## Standing questions (docs/design/CLAUDE.md)

- **Measurement regime:** relevant. gcc 15.2 -O2 on the Linux box decides. This lane's own runs were Mac compile-only
  listings, which are DIRECTIONAL.
- **Independent control:** relevant. O2, O built again, is the null.
  - The figure is chosen on O and O2 only, and its control (the mean of all rounds) fails.
  - The placement proof reads the objects, not the emitted C.
- **What moves when data is regenerated:** the draw moves with fresh69b.py's seed and the exclusion sources. The texts are
  texts69z's, unchanged.

## Patterns for the suite

None. No pattern's answer was argued, and no two engines, forms or switches disagreed in this lane's work.
