# tests/mech — GENERATE the sabotage detection tables ([MECH-1])

Every "disabling X fails N cases" figure that used to live by hand in
`tests/*/CLAUDE.md` goes stale silently, and every attempt to maintain one by
hand in this project has failed at least once — including twice inside the
same review, and once inside the paragraph written specifically to warn about
it (see `tests/reject/CLAUDE.md`). This directory owns the sabotage EDITS
themselves, applies each to a pristine tree, and prints a matrix instead of a
copied number. Docs should cite this script's output, not a hand-typed count.

## Files

- **run_sabotage_matrix.sh** — the driver.
- **groups_sum.sh** — the check groups together print what the whole script prints (hand-run; after adding a check to `compound` or `resource`).
- **lib/replace.py** — the ONLY thing that edits a sabotaged file.
- **scripts/m6read_check_sab_anchors.py** (outside this directory) — the standing tripwire: anchors resolve, runner plants apply, and `--compile`: every row's plant still compiles.
- **reach_only_selftest.sh** ([MECH-REACHONLY], 2026-10-21) — NO SUITE RUNS IT (it builds trees, about 2 min): run it by hand after any change to the runner's reach or fake code. self-test of `REACH_ONLY=1` (see its section below): a live probe, a failing probe, a declared-UNREACHED one.
- **nocompile_selftest.sh** (review 2026-10-24 r1 subst, CHK-1) — self-test of the compile gate (`NOCOMPILE_ERE`: a failing arm whose log shows compiled code failing is ANOMALY, never DETECTED): S1354's original non-compiling plant must read ANOMALY, its warning-clean plant DETECTED; [MECH-NOCOMPILE] also covers `SAB_EXPECT=COMPILE-CATCH` (declared + compiles-fail = DETECTED-BUILD, declared + builds = UNEXPECTED) and the anomaly ceiling (exit 1 above `MECH_ANOMALY_CEILING`).
- **lib/reach_shape.py** — the one rule for a reach probe that cannot fail (the runner FATALs on it; `make test-codegen` [REACHSHAPE] reads all rows).
- **lib/reach_fake.sh** — how a probe runs, how its expect matches (a digits-only line is a WHOLE line), and the two FAKE compilers (copies of the clean tree whose `build/pcrec*` print nothing and exit 0 / 1). A probe passing under both is refused (`VACUOUS-PROBE`, counted an anomaly); under one, a note.
- **reach_fake_all.sh** — the same for every row outside the matrix, 8 at a time; table of real/true/false/reached and seconds. A probe through `libpcrec.a` or a source grep is `not reached`.
- **reach_shape_selftest.sh** — self-test of both: bad shapes refused, near misses accepted; the fakes and the expect match on a stand-in tree.
- **rows_for.sh** ([TT-8], 2026-08-23) — lists the `SAB_ID`s whose `SAB_FILE`/`SAB_FILE2`/`SAB_HARNESS_TARGET` matches one or more given paths, at a path-component ...
- **sabotages/S\*.sh** — one file per sabotage, sourced by the driver.
- `run_recursion_identity.sh` — section "[recidfix/varland] S273, and the FIRST ARM `run_recursion_identity.sh` has ever had (2026-09-25)" (history file)

## Standing rules (kept from the Files notes)

- A ROW RUNS NO MORE THAN ITS CATCH NEEDS: `SAB_GROUPS="compound:G2 resource:k7"` runs those check groups of the two sections that have them (names: each script's `GROUPS_ALL`), `SAB_HARNESS_TARGET` the named corpus files or dirs. A new row on `compound`, `resource` or `harness` states one; `MECH_FAILS_OUT=DIR` keeps each red arm's FAIL lines under their group header, which is where the names come from. An unknown group, or a selection that runs no check or case, fails.
- `MECH_TIMES_OUT=FILE` appends `ID<TAB>SECONDS` per finished row ([CLOUD-SUITE] D: the cloud `mech` kind's shard weights, tests/ci/cloud_mech_shard.sh). Observation only.

- THE RUNNER ARCHIVES HEAD PER ROW (`git archive HEAD` is re-read for EVERY sabotage): COMMIT BEFORE YOU START AND COMMIT NOTHING DURING THE RUN, or the matrix measures N trees.
- A RUNNER THAT STOPPED EARLY HAS NO ZERO (K259): a count of 0 from a suite that ended non-zero (or hit its bound) is unmeasured. The status comes from `"${ARMT[@]}"`, so run every suite through it; excused statuses are listed in `arm_stopped`. A plant must keep every symbol used where a unit check includes the source (`src/ir/dfa.c`: decline_refusal_check.c, -Wall -Wextra -Werror): `(void)name`.
- A MISSING OR UNSCRAPEABLE SUITE LOG SCORES ANOMALY, NEVER A SYNTHESIZED COUNT: all arms route through `score_arm`; never default a missing failure count to a detection.
- A PLANT'S RED COUNTS ONLY WHERE THE CLEAN TREE PASSES (K225): `score_arm` sends every failing arm to `clean_verdict`, which runs the same arm (`run_arm`) on the clean tree, once per matrix run (`clean_baseline`; `harness` once per target and flags). An arm red on the clean tree, or with no count there, is unmeasured: `NAME:..(clean-tree-red:N)`, and the row reads ANOMALY unless another arm caught it. `harness` alone compares case keys. Rule changes here: run docs/dev/lanes/armbasefix_evidence/scoring_mutants.py. An arm reads `$tree`, `$pcrec`, `$lib` and `$work`, never a row's own path. The run ends with one `clean-tree run: arm-X N s` line per arm it ran. The clean tree cannot show an arm that ANY plant turns red (a check of the sabotage table itself): S5181 (`codegen`) and S5251 (`rxtsource`), inert plants, must stay UNDETECTED; such a check stands aside where MECH_PLANT_TREE is set (every arm) and the tree has no .git; run an inert plant once on an arm you add.
- A DESIGNED COMPILE-TIME CATCH IS DECLARED, NEVER INFERRED ([MECH-NOCOMPILE]): `SAB_EXPECT=COMPILE-CATCH` on a row whose plant must make an arm's artifact fail to compile (S07 S1112 S1242 S184 S272 S403 S989); an arm log with a compiler error = `DETECTED-BUILD`, none = UNDETECTED `***UNEXPECTED***`. An undeclared compile failure stays ANOMALY, and `run_sabotage_matrix.sh` exits 1 when anomalies exceed `ANOMALY_CEILING_PIN` (override `MECH_ANOMALY_CEILING`; pinned 0).
- Mech ids are passed without a suffix (`S222`, never `S222_...`); read a row verdict from its own `== mech run COMPLETE` trailer; take S-ids from the range your brief names.


## D69 — the mech re-run policy is TIERED, and how to run it (2026-08-23)

Full matrix != every merge. `docs/dev/decisions.md` D69 tiers the re-run
obligation by what changed (docs-only -> tripwire; tests-only -> tripwire +
the changed rows; src changed -> tripwire + the rows whose `SAB_FILE` or
target changed; module/milestone CLOSE -> the full matrix), on the argument
that a row's verdict is a property of the pair (compiler, corpus) and this
lane's retro-diff of `build/mech_m64.log` (99 rows) against
`build/mech_m65.log` (118 rows) found ZERO rows flipping DETECTED ->
UNDETECTED without their own `SAB_FILE`/definition changing across 99 rows
in common — the measurement the ruling's risk acceptance rests on. The
tripwire is `python3 scripts/m6read_check_sab_anchors.py` (its second half, the
RUNNER PLANT pass, reads the four shell runners' own plants and holds each
shared id to its row as an explicitly declared twin that an arm of the row's SAB_SUITES
runs; `--selftest` is its control); the rows for a
changed-files list are `bash tests/mech/rows_for.sh <path>...` (above).
`python3 scripts/check_sab_reach_arms.py` (make test-codegen, [REACHARM]) holds every row's .sh/.py
SAB_REACH_POP target to be RUN by one of its SAB_SUITES arms (S3953 sat on `registry`, which never ran
its script; the `axesreg` arm now does).
Three more tripwires (lane mechrot, 2026-12-10): `scripts/check_sab_after_idents.py` ([SABAFTER], per PR)
fails a row whose AFTER names a callee/macro/field the tree lacks (S222's class; it cannot see a name that
moved meaning, S1077's); `scripts/check_matrix_arm_bounds.py` ([ARMBOUND], per PR) fails an arm that runs a
suite unbounded (every arm is `"${ARMT[@]}" bash ...`, MECH_ARM_WALL, default 14400 s; rc 124 reads UNMEASURED, and says `TIMEOUT after N s (not a verdict on the code)`);
the g2pres/g2pres-asan arms also bound the recorder (`MECH_G2P_REC_WALL`, default 180 s) and `score_g2pres` never reads a
`RECORDER-WALL:` kill as a detection (only the driver's flushed `FAIL <tag> site` answers count; none = ANOMALY; S3061, lane s3061fix);
`scripts/count_window_census.py` (`make count-window-census`, opt-in) lists product_check count/read windows and,
with `--margin ROW CLEAN_LOG PLANT_LOG`, the plant's distance past its window (S3909's class; needs two builds).
Full tiers table, the anchor-drift/new-row accounting for the two
exceptions the retro-diff DID find (`S48`'s anchor-count fix, `S107`/
`S108` undetected-from-birth), and the earlier-journal corroboration:
docs/testing.md's "D69 — the mech re-run policy is TIERED, and how to run
it" section.

## A sabotage that zero checks catch is the finding, not a bug

If every suite a sabotage lists comes back with 0 failures, the matrix marks
that row `**UNDETECTED**` and calls it out again in a summary block at the
end. An UNDETECTED verdict means a guard regressed and is the thing to go fix.

**As of 2026-08-12 there are no UNDETECTED rows** (35 of 35 DETECTED, 0
anomalies, 0 pc3-skipped), and the row that used to be the standing exception
is worth reading before anyone re-adds one.

`S19-new-wrong-row` — the SR-4 blind spot, "a NEW row with a plausible wrong
module and no hand-written entry" — was documented HERE and in its own header
as EXPECTED to land UNDETECTED, with PC-3 named as the only thing that could
see it and declared out of scope for this matrix. Both halves of that were
retired at MOD-0.8c slice 1, and the two failure modes are different lessons:

- **It had already stopped being UNDETECTED, and nothing noticed.** Measured
  at `11352be` with `reject` as its only arm, BEFORE the new arms existed:
  `reject 1fail/486pass`. The exact iterated-row count (100 ≠ 101) trips, as
  `tests/reject/CLAUDE.md` records. A hand-maintained "expected UNDETECTED"
  that had quietly become DETECTED is precisely the staleness this directory
  exists to prevent — occurring in the directory that exists to prevent it,
  which is this project's oldest recurring shape and its fourth instance.
- **PC-3 is in scope now**, because there is a `pc3` arm. Measured:
  `pc3 1fail/154pass` — libpcre2 has no `\j`, so the fabricated `RS_MODULE`
  row fails PC-3's "a row naming a construct PCRE2 does not have" clause.
  That is an external answer rather than a count moving, which matters: R8/C4-10
  records that a count-shaped tripwire prints its own remedy, so following its
  instructions verbatim is how a wrong row gets past the suite.

(Rest of this section: see the history file.)

## Conventions

Anchors are copied from `git show HEAD:<path>`, not from a live working-tree
read — this repository routinely has other in-flight work editing the same
files this tool sabotages, and `run_sabotage_matrix.sh` always measures
committed HEAD via `git archive` regardless of what the working tree looks
like at run time. When source drifts enough that an anchor's occurrence count
changes, the run fails LOUDLY on that one sabotage (`APPLY-FAILED`, anchor
mismatch reported by `lib/replace.py`) rather than silently applying to the
wrong place or skipping. Re-derive the anchor from `git show HEAD:<path>` when
that happens; do not weaken the count check.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__mech.md`.
