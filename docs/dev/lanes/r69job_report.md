# r69job: R-69's timing job, units P and T (walk_bound.md rev 3 §12), built from the FROZEN TEXT

Lane r69job (opus), 2027-01-01, on the Mac. Worktree `worktrees/r69job`, branch `lane/memfn-r69job`, based on 70acd1364 (the FROZEN
TEXT 2e68a0b40 with `lane/memfn-r69list` merged). Rulings: `docs/dev/lanes/r69d_rulings.md` R-0 to R-9 (the build's and the list
branch's R-4/R-5) and main's messages to this lane (below). **Nothing in this lane was timed.** The lane read no time of R-69's text.

## STATE AT HANDOFF

- STATE: delivered. Nothing is queued by this lane. Main queues the three jobs on Linux. The last ruling read was R-9 in
  `r69d_rulings.md`, plus main's messages of 2027-01-01, all applied:
  - all building goes in a separate non-timing job before 20:00, and the timed job only measures;
  - the names are 104 (build), 105 (pre) and 111-kit-r69time-gcc (timing), and main orders them by NAME;
  - no job key appears in any `--ready`;
  - 111's `--ready` checks only the box;
  - 105 has no load check and uses `-j 12` at most.
- **Jobs:** `docs/dev/lanes/r69job_evidence/104-kit-r69build.job`, `105-kit-r69pre.job` and `111-kit-r69time-gcc.job`, at the commit
  named in the handback. They are pinned to `TOOLS_SHA` 0571e192b5322c38c69bba8d54b48db28643e44f; the pins are checked with
  `git show HEAD:path`.
- **Queue them as:**

      scripts/boxqueue add --name 104-kit-r69build FILE
      scripts/boxqueue add --name 105-kit-r69pre FILE
      scripts/boxqueue add --name 111-kit-r69time-gcc FILE

  104 and 105 run before 20:00; 111 holds until its not-before. First: `git -C /home/pcrec/projects/pcrec fetch origin
  lane/memfn-r69job`, or the dry run refuses with "no commit".
- **Unit P's DONE WHEN** (its outputs committed at BUILD's frozen sha) is OWED to main. On Linux, copy `B/pre/listings.txt`,
  `objcheck.txt`, `stoppath_*.txt`, `jumps_*.txt` and `B/findings.txt` into `docs/dev/lanes/r69job_evidence/linux/`.
- **Never tested here:** `scripts/borrowtree` (the build step's source copy) refuses on the Mac because `/var/tmp` is a link. This is
  known (r64rev3, r64u2pfix, r59oom), and no way around it was taken. So the Mac run used stand-in binaries, listed under Validation.
  The first real use of the job's build path is 104 on Linux. A borrowtree failure there stops 104 with its tail in the log; nothing
  after it runs.
- **Lints:** `make -s test-plan-lint` is green. `make -s test-spec-history` is RED on two items, both inherited from the FROZEN TEXT
  (this lane touches no file outside `r69job_*` and the history index line, `git diff --name-only 70acd1364 HEAD`):
  - `tuning.md [narrative] 1 history marker(s), baseline 0`;
  - `[cites] tuning: dangling citation ... docs/dev/lanes/r67loop1_report.md:31 §2.66¶5`.
  They belong to R-69's spec hunks (r69build listed `make test-spec-history` as OWED), to be fixed in the build branch or at the
  landing. They are not this lane's to fix.
- OWED: none from this lane (the Linux runs are main's, as briefed).

## The jobs (in `docs/dev/lanes/r69job_evidence/`)

Main ruled (2027-01-01, BINDING) that ALL building goes in a separate non-timing job run before 20:00. The timed job only measures:
it reads the built artifacts from a fixed path, checks each file's sha256 against the build's manifest, and fails loudly if a file is
missing or differs. Main named the jobs and orders them by NAME under the box lock. There is no job key in any `--ready`.

| job | what | --ready | declarations |
|---|---|---|---|
| `104-kit-r69build.job` | NOT TIMED. inputs; 4 borrowed builds (O, O2, O's trace build, N); bundle; census; 3 arms x 4 placements of every row; manifest | 0 | cap 3600, est 600, `expect parts=6` |
| `105-kit-r69pre.job` | NOT TIMED, unit P. verify the build; objcheck (§4.2), stop-path listing (§4.3), jump listing (§4.4) | no load check; 75 only while `build.done` is missing | cap 3600, est 1500, `expect parts=3` |
| `111-kit-r69time-gcc.job` | THE TIMING, unit T. verify the build, then only measure (ptime on core 6), then verdict69 | the box only: load under 1 and `loadshame --present` clean, else 75 | not-before 2027-01-02T01:30, idle-ok, cap 3600, est 420, `expect verdict=1 lines=^VERDICT ` |

All three are written by `mkjobs.py TOOLS_SHA` from one text, so their pins and checks cannot drift. The steps are in `r69run.sh`:
R-67's job steps (`tests/memfn/timing/r67time_job.sh`), moved there unchanged, with `texts69` in place of `texts3`, plus `pre` and
`manifest`. boxqueue runs a COPY of a job (r444 TIMING-3), so no job reads anything from `$0`'s place or from the environment. Every
input is read from git at its pinned commit and then checked.

**Paths (Linux):** repo `M=/home/pcrec/projects/pcrec`. Build dir `B=/var/tmp/pcrec-pcrec/scratch/r69time/build-2e68a0b40`; unit P writes
`B/pre/`. Timed run `RUN=/var/tmp/pcrec-pcrec/scratch/r69time/run-2e68a0b40`, which holds `times.out` and `verdict.txt`.
**Manifest:** `B/artifacts.sha256`, one sha256 line per file the timing reads: `in/`, the timer, `r69run.sh`, the driver, `so/*.so`,
`bundle/t`, `bundle/b`, `c/`, `texts.tsv`, `findings.txt` and R-67's `manifest.txt`/`.line`. `B/build.done` is
`artifacts N sha256 H objects NSO rows NROW N=<N_SHA> O=<O_SHA>`. The timed job's `verify` checks:
- `build.done` exists;
- H is the sha256 of `artifacts.sha256`, and the file has N lines;
- the commits are the pinned ones;
- there are 12 x NROW objects;
- `sha256sum -c` passes on every listed file;
- the rule, the list, `verdict69.py` and `r69run.sh` equal their pins.

**Pins (literals in every job):**

| pin | value |
|---|---|
| N_SHA | 2e68a0b40c663c46a77ba02384b51b9dadfe6788 |
| O_SHA | c51bc6c0a27ca7f7475dbbbbcab5635d9067b8d2 |
| FREEZE_SHA | 70acd1364f6b67567a57aa902c821b8195692682 |
| TOOLS_SHA | 0571e192b5322c38c69bba8d54b48db28643e44f |
| U2T_SHA | 6ca3c31b9592bc85ed631db3aa9f740842a88394 |
| RULE_H | 5ccb72b272c0521636a7c3188c1f783c5029cc0262d70de354b49be3c42ca4e4 |
| LIST_H | 93ad66e12b32d460eda4f015299bd605af34c22d070034bdfc73ff6771536445 |
| PTIME_BLOB | da34d0b9bb36d1a182e53fd791a1dfb49930a327 |
| NOT_BEFORE | 2027-01-02T01:30 |

O_SHA is `git merge-base 2e68a0b40 origin/main`, the rule's "main without the branch", and is the same BASE r69build names. The
`--dry-run` also checks:
- O is an ancestor of N, and N is an ancestor of FREEZE;
- no code moved between N and FREEZE;
- the rule's first line says FROZEN;
- the u2time bundle blob is 782e6176f1fd;
- gcc is 15.2 and taskset exists (Linux).

**Matching the frozen rule:**
- Population: fresh69.tsv, 190 rows (the job stops on another count).
- Arms: O, N, O2. O2 is a second build of O.
- Rounds and placements: R-67's timer unchanged (`r67time_ptime.py`, pinned by blob): 16 rounds, 4 placements of 16-byte steps, the
  first arm rotating, taskset to one core (6). MIN_NS is 300000, as R-67's job had it.
- D7: the 137,856-byte log needs about 1.9 times the passes, because the driver repeats a text until MIN_NS. Nothing is set for it.
- Reader and verdict line: `verdict69.py` at FREEZE. The job's last line is its `VERDICT c=..`.
- A VOID re-runs the timed job unchanged from the same build.

**Why unit P is its own job, not the timing job's first stages:**
1. It is heavy compile work, about 15,000 compiles.
2. It must end before the quiet window.
3. The rule sends its findings to main BEFORE the run.
4. Main's ruling keeps the timed job to measuring only.

A census finding or a failed object check makes 105 RED once every part has run. The timed job does not wait on 105's green: main
rules, and the list does not change either way.

**The §4.4 C67 population:** covchoice's printed count ("C67 walk nat 118 | slower 31 (40 patterns)") cannot be re-derived exactly
from the committed cells file, because the per-placement diff is gone.
- `c67losers.py` reads the noise with an upper bound on the half range and gets exactly 31 units and 40 patterns, its control.
- `c67losers.tsv` lists all 118 walk units and marks the 31. The listing covers all 118 that hold WL.

## Validation on the Mac (compile only, no time read; DIRECTIONAL, gcc-16 16.2 arm64 and Apple clang)

The Mac ran the COMMITTED jobs, copied with four lines changed (`mac/copy-*.diff`: M, B/RUN paths, `CC=gcc-16 J=8`), under the Mac
suite lock, 10:57 to 11:04.

**Stand-in binaries,** because borrowtree refuses on the Mac. Each is recorded in `mac/builds.txt`:
- O and O2 are r69build's `basesrc` build of c51bc6c0a. Its 245 of 245 source files under src, cli, lib, memfn, include and shared
  equal `git ls-tree c51bc6c0a`.
- N is built from this worktree, whose code equals N_SHA (`git diff --quiet 2e68a0b40 HEAD` over the code paths).
- The trace build is N's source with `-DPCREC_CAND_TRACE`, not O's (a Mac-only deviation: it feeds only the made texts' window sets).

Whole population, every part:
- **104 (build):**
  - the log holds 6 of 6 expect lines;
  - bundle: 190 rows, 0 refused, 929 made texts (dense 190, freq 190, late 181, near 178, none 190); natural texts 5 of 5 equal
    `texts69.sha256`;
  - census: 190 rows, 0 findings;
  - 2,280 objects (190 x 3 x 4);
  - manifest: 4,368 files.
- **The timed job's `verify`** (111's own text, run as a function from the copy):
  - the real build: COMPLETE;
  - one byte appended to one `.so`: `VERIFY FAILED: so/g0000.N.0.so: FAILED`, rc 1;
  - the driver removed: FAILED, rc 1;
  - restored: COMPLETE.
  - `r67time_ptime.py --check`: 190 patterns, 0 missing files. ptime was never run in timing mode.
- **105 (unit P):**
  - the log holds 3 of 3 expect lines; `r69pre VERDICT census-findings 0 objcheck-rc 0 (clean)`;
  - objcheck: 796 rows (606 + 190), 485 covered, legs gcc-16 and clang, -O2 and -O3: 0 differ, 0 text-fail, 0 red (clang 796 of 796
    equal at each level; gcc 311 of 311 uncovered rows equal).
  - Stop-path listing:

    | population | level | KEPT | MERGED | UNREAD |
    |---|---|---|---|---|
    | the draw's 120 c rows, all holding WL | -O2 | 116 | 0 | 4 |
    | the draw's 120 c rows | -O3 | 94 | 0 | 26 |
    | the 606's 365 WL rows | -O2 | 93 | 254 | 18 |
    | the 606's 365 WL rows | -O3 | 76 | 231 | 58 |
    | the C67 rows | -O2 | 37 | 78 | 3 |

    **The control reaches:** the 606 -O2 row is r69build's Mac row, 365 of 365 per-row verdicts equal `stoppath_mac_O2.txt`. The
    detail fields differ in function order and in the `other=` pairs that the committed reader prints.
  - Jump listing (arm64 reading, DIRECTIONAL; the verdict is Linux x86's):
    - the draw: 120 rows, 408 loops, 19 with a forward branch (22 jumps);
    - C67: 118 rows, 897 loops, 28 with one (134 jumps);
    - by covchoice's loser mark: losers 31 rows, 4 with a forward jump; others 85 rows, 16.
  - `jumps69.py --selftest`: 4 of 4.
- **The reader on the whole population** (`reader_check.py`, `reader_check.mac.txt`): 5 of 5. The bundle's real `texts.tsv` (190
  rows, every text each row has) was fed MADE-UP constant figures in ptime's line format; no time was measured.
  - `all`: 120 / 60 / 10 patterns; the c cells per text equal `texts.tsv`'s (1,067); HOLDS.
  - `reach` (the control): one planted c row is listed by id, 4 cells, and the verdict stays HOLDS (0.8 % of natural cells is under
    mark 3's 2 %). Ten rows give 40 cells listed and FAILS on mark 3 alone.
  - `null` 1.05 gives VOID. One changed match hash gives `FAILS both` naming the cell. A missing row gives `VOID .. 189 of 190`.
- Dry runs of all three copies: rc 0. `111 --ready` answered 75 on the busy Mac ("loadshame --present names a loader"). After every
  run the worktree holds only this lane's files (`git status`).

Recorded in `r69job_evidence/mac/`: the 104/105 logs, `listings.txt`, `objcheck.txt`, every `stoppath_*`/`jumps_*` listing,
`build.done`, `builds.txt`, `findings.txt` (empty), `census.tsv` and the copy diffs.

## Files

- `r69job_evidence/104-kit-r69build.job`, `105-kit-r69pre.job`, `111-kit-r69time-gcc.job`: the jobs (written by `mkjobs.py`).
- `r69job_evidence/r69run.sh` (the steps), `r69time_prep.py` (R-67's prep, texts69: `diff` against
  `tests/memfn/timing/r67time_prep.py` shows only names), `jumps69.py` (§4.4, selftest 4 of 4), `c67losers.py`/`.tsv`/`.out`,
  `reader_check.py`, `mkjobs.py`, and the Mac validation records named above.
