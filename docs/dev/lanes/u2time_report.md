# u2time — R-64 U2's x86 timing: the rule (DRAFT), the -O3 census, the job (lane u2time, opus, 2026-12-29)

## Summary

- **The rule:** `docs/dev/lanes/u2time_rule.md`, `STATUS: DRAFT`, for the kit manager to freeze. It carries walk_vector.md
  §7.1 as written (OLD/NEW/OLD2, -O2 and -O3, loopmend's texts and figure, the OLD2 null at 5 % with VOID, the proposed
  marks, `short` as an absolute delta, D240's slower-cell list, the boxes), the -O3 row and the vectorized column (EMIT-1,
  D210), and 10 open choices with a recommendation each.
- **The Mac census** (gcc-16 16.2.0 and Apple clang 21.0.0, -O2 and -O3, 606 rows, the timed objects OLD vs NEW):
  gcc-16 moves 99 at -O2 and the same 99 at -O3. 77 of the -O3 movers have the walk vectorized, and none of the -O2 movers.
  clang moves 12 at each level, with 0 vectorized. Object growth NEW over OLD is at most 3.66x at gcc -O3, 1.03x at gcc -O2
  and 1.11x under clang. Evidence: `u2time_evidence/mac_census.tsv`, `mac_census_summary.txt`, `mac_census.log`.
- **The job:** `tests/memfn/timing/u2time_job.sh`, key **`300-kit-u2time`**. It makes its own worktree at `SHA`
  (d2f59a339), builds pcrec and the trace build, then runs the bundle, the census (gcc and clang at -O2 and -O3), the timing
  (35 rounds) and the analysis. Its last line is `VERDICT LAND|HOLD|VOID ...`.
  - Wall: est 3600 s (about 60 min). Cap: 10800 s.
  - The dry run refuses a DRAFT rule. **The freeze commit must re-pin `SHA=`.**
- **Checks:** `bash -n` clean on both shell scripts. The dry run ran here: rc 1 plain (the DRAFT refusal, by design) and rc 0 with
  `--draft-ok`. `u2time_ana.py --selftest`: 8 of 8. `make strict` (gcc-16): clean. shellcheck is not on this Mac. One end-to-end
  plumbing run was made on 7 rows (`u2time_evidence/mini/`). No emitted byte moves: `git diff 2ec23723d d2f59a339 -- src cli lib memfn`
  is empty.

## The rule (draft for freeze)

`docs/dev/lanes/u2time_rule.md`. Its parts:
- **Programs:** OLD = `--memfn=no-walk-vector`, NEW = the default, OLD2 = OLD built again. Each is one `-shared -fPIC`
  object loaded by loopmend's driver. Each -O level is its own cell.
- **Population:** `tests/memfn/timing/u2time_pop.tsv`, 606 rows, plus pcrec-bench's patterns on the box (read-only):
  - corpus 407 byte movers and 120 utf8 movers, from r64u2's `sweep_tip/*.movers`;
  - R-64's six plus main's eight, 9 distinct;
  - a new list of 70 patterns: 46 classes x bands 1, 2, 3, 4, 5-8 and 9+ x one-position and near-miss shapes. None of them is
    in findwhy's 143, loopmend's 150 or the corpus;
  - each row carries its band, its form (cmp or tab) and its offset.
- **Census:** OLD vs NEW objdump of the timed objects, per box, compiler and level. A row whose code did not move is listed and
  not timed.
- **Texts, figure and null:** loopmend's, with ROUNDS = 35. The null is OLD2 against OLD, at the 95th percentile, and over
  5 % the run is VOID.
- **Marks (proposal):** no cell over 1.03; each text's mean at most 1.00; no answer differs; `short` at most the band + 5 cycles
  or + 2 ns a call.
- **Verdict:** LAND, HOLD or VOID. Every slower cell past the null is listed in slower.tsv.
- **Boxes:** x86 decides (four cells); the Mac is reported.

Open choices, each with a recommendation in the rule:
1. Rounds 7 vs 35 (35).
2. What mark 2's mean is taken over (all movers of a cell, 1.00 as written).
3. The short-call number (band + 5 cycles / + 2 ns).
4. Which cells decide (all four x86 cells, with vectorized movers judged and their gain reported apart).
5. Population sizes (the 606 + bench).
6. The vectorized test is object-wide (accept it).
7. Answers compared across every program on the box (yes).
8. VOID: run once more, no third run.
9. Patterns without made texts are timed on natural and `short` only.
10. `vector-loop-r62-inside`: list the tab movers and re-read them from the same result by R-62's marks (main's step).

## The -O3 census

The command was `u2time_census.py BUNDLE OUT gcc-16 clang` (J=6, 2 min 18 s), at 2ec23723d's src. The bundle came from
`u2time_bundle.py tests/memfn/timing/u2time_pop.tsv BUNDLE --no-texts --no-bench` with `PCREC=build/pcrec` (gcc-16 build).

The vectorized test counts SIMD byte-compare and reduce instructions in each object. The instructions are x86 `pcmpeq*`/`pminu*`/
`pmovmskb`/`ptest`/`vpcmp*b`/`kortest*` and arm64 `cmhs`/`cmhi`/`cmeq`/`umaxp`/`umaxv`/... on a v register. A mover's walk is
vectorized in a cell when NEW's count is over OLD's.

| cell | code moved (of 605 text movers) | by src | form | walk vectorized | max size NEW/OLD |
|---|---|---|---|---|---|
| gcc-16 -O2 | 99 | corpus 30, corpus8 38, named 6, new 25 | cmp 99 | 0 | 1.03 |
| gcc-16 -O3 | 99 | the same | cmp 99 | **77** (band 1: 6, 2: 53, 3: 6, 4: 12) | **3.66** |
| clang -O2 | 12 | corpus 7, corpus8 5 | tab 5, cmp 7 | 0 | 1.11 |
| clang -O3 | 12 | the same | tab 5, cmp 7 | 0 | 1.08 |

- **The vectorized walk:** at gcc -O3, 40 of the 99 OLD objects already hold some SIMD (other loops), so the column compares
  the two counts. No B-walk-table (tab) site moves under gcc at either level. This agrees with EMIT-1's "not on
  B-walk-table" and with §3.5's gcc cause (cmp sites only).
- **`vector-loop-r62-inside`:** the 5 tab movers under clang are that list on the Mac.
- **The x86 compilers' census** runs inside the job, first, with the same columns (`census.tsv` under the run dir).
- **The first census was wrong and was re-run:** its arm64 pattern missed llvm-objdump's `cmhs.16b v31, ..` spelling. It
  read 0 vectorized at -O3, against EMIT-1. The fixed pattern matches both spellings (checked on sample lines). The table above is
  the re-run.

## The job script

`tests/memfn/timing/u2time_job.sh`, key `300-kit-u2time`. The prefix 300 follows RUNS.md: a prio of 100 or more only breaks
ties. The header gives the expected wall, the build steps and the output. The repository is `/home/pcrec/projects/pcrec`
(`U2T_REPO` overrides it, for a dry run elsewhere). Steps:
1. A detached worktree `worktrees/u2time-job` at SHA.
2. `make -s -j16 all`.
3. The trace build: `make BUILD_DIR=$OUT/trace CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all`, as run_cand_oracle.sh does it.
4. `u2time_bundle.py`: OLD/NEW C for the 606 rows and pcrec-bench, and loopmend's texts.
5. `u2time_census.py gcc clang` with OLD2=1 writes `census.tsv`.
6. `u2time_run.sh` with ROUNDS=35, PERF=1 and CPU=6 writes `timing/result.tsv`, the raw file.
7. `u2time_ana.py` writes `verdict.txt` (its last line the VERDICT) and `slower.tsv`.

All output goes to `$PCREC_TMPDIR/scratch/u2time/run-d2f59a339/`. HOLD and VOID end 0; a broken step ends 1.

- **Wall:** est 3600 s, cap 10800 s, which is over the soft hour on purpose: one window, one null per cell. Two scales give it:
  - loopmend's: 7,140 programs at about 0.11 s;
  - this lane's plumbing run: 126 programs in 16.7 s.

  At the Mac's mover share (222 movers x 3 programs x 35 rounds = 23,310 programs) that is about 45 min, plus about 10 min of
  builds. If x86 gcc moves twice the Mac's share, the run takes about 85 min.
- **`--ready`:** loopmend's quiet gate (load under 2 and `loadshame --present`).
- **The time gate:** not declared. Main adds `boxqueue: not-before` (01:05) as it said it would.
- **The worktree is left behind:** `worktrees/u2time-job` stays after the run, for `scripts/wtprune`.

## Dry run

These dry runs were run on this Mac (`U2T_REPO=/Users/claude/pcrec`, `PCREC_TMPDIR=/var/tmp/pcrec-claude`):
- `bash tests/memfn/timing/u2time_job.sh --dry-run` gave rc 1 with `the rule at d2f59a339... is DRAFT, not FROZEN: re-pin SHA
  to the freeze commit`. This refusal is by design.
- `--dry-run --draft-ok` gave rc 0:
  - `would make worktree .../worktrees/u2time-job at d2f59a339... (detached), build pcrec and the trace build, then in
    .../scratch/u2time/run-d2f59a339:`
  - `bundle: 606 population rows + 0 pcrec-bench patterns; census gcc clang at -O2 -O3 (OLD2=1);`. The Mac has no pcrec-bench
    checkout.
  - `ana selftest: u2time_ana selftest 8 of 8`
  - then the declarations `cap 10800`, `patience none`, `est 3600`, `idle-ok` and
    `expect verdict=1 lines=^VERDICT (LAND|HOLD|VOID) `.

On the Linux box, the dry run checks five more things: the commit is present (otherwise it says to fetch
lane/memfn-r64u2), taskset is present, gcc is 15.2, no verdict exists yet, and the worktree path is not at another commit.

**The plumbing run** (`u2time_evidence/mini/`) was 7 rows: 3 corpus, the named `\d{8}`, 3 new, and a clang tab mover.
- The trace build: `make -j6 CC=gcc-16 BUILD_DIR=... CFLAGS="-O2 -g -DPCREC_CAND_TRACE"`, 9 s.
- The bundle gave 7 of 7 rows texted, with `none late dense near freq.set` made for each.
- The census: gcc-16 6 movers (5 vectorized at -O3), clang 1.
- `u2time_run.sh` at ROUNDS=3 printed `u2time_run COMPLETE programs 126 bad 0`.
- `u2time_ana.py` printed `VERDICT VOID null over 5 %: ...` (a loaded Mac at load 4.5, 3 rounds).

These figures were not read as results. The rule's "Seen before" names this run.

## Pass patterns and their sources

The job's automatic pass is its rc plus ONE pattern: `expect verdict=1 lines=^VERDICT (LAND|HOLD|VOID) `. It was copied from the
real last line of `u2time_ana.py`'s output in the plumbing run (`u2time_evidence/mini/verdict.txt`, last line
`VERDICT VOID null over 5 %: Darwin-arm64 clang-21.0.0-O2 null log,source; ... | slower cells 7: ...`). The selftest's
`VERDICT LAND` and `VERDICT HOLD` lines have the same shape.

These lines are printed for a reader, and no automatic pass reads them:
- `u2time_run COMPLETE programs N bad B` (`mini/run.log`);
- `u2time_census COMPLETE lines N build_failed B` (`mac_census.log`);
- `u2time_bundle COMPLETE rows ...`.

The census and the run exit non-zero on a build failure or a BAD program, which fails the job. The dry run reads no ERE from the
tools.

## STATE AT HANDOFF

- **Branch:** lane/memfn-r64u2. The tools and the rule are in d2f59a339 (SHA in the job). The job's SHA pin, `-B`, this report and
  the evidence are in the tip commit. Pushed.
- **Rulings file:** `docs/dev/lanes/u2time_rulings.md`, empty at every re-read. Last entry applied: none, because there are none.
- **The Mac suite lock:** removed. No background jobs are running. Scratch is `/var/tmp/pcrec-claude/scratch/u2time/` (the
  trace build, the full Mac bundle and the dry-run dirs).
- **Owed, not this lane's:**
  - the kit manager's freeze, which settles the open choices and re-pins `SHA=` to the freeze commit;
  - main's queueing of `300-kit-u2time` with `not-before`;
  - the Mac leg under the frozen rule, by the same tools (`U2T_GCC=gcc-16`; the census with `OLD2=1`).
OWED: none (this lane's work is complete; the freeze, the queueing and the Mac leg above are other owners').
