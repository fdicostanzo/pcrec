# r68a — R-68 unit (a) built: the window search's hop is declined at windows of k <= 2 positions

Lane r68a (opus), 2026-12-30, branch lane/memfn-r68a, worktree worktrees/r68a, cut from R-67 at 4c57fae73 (merge
66ef85b3d brings R-68's frozen design). Mac (gcc-16 16.2 arm64, Apple clang 21). Rulings read: r68a_rulings.md R-1 to
R-6, re-read before each commit and long run. The rule docs/dev/lanes/r68time_rule.md rev 3.1 (FROZEN at 8243307c3,
sha256 92f16d39...) was read and never edited.

**R-2, the landing run.** R-67's final tip 5d1fc1cb1 (code 40810e1a3) was merged ALONE as d693e3adb, and `make strict` was
clean. The census, the answers and the sections then ran ONCE on the merged tip, against BASE 5d1fc1cb1 (a scratch archive
built with `make CC=gcc-16`). Every number below is from that run. The earlier runs (BASE 4c57fae73) gave the same census
and answer counts and are superseded.

## Summary

Unit U1a of `docs/design/memfn/hop_limits.md` rev 3 (section 2.6, 2.8) is built. D-hors (the hop by a shift table) now
needs a third site fact, `SF_HORS_LONG`: the stop's window has at least `HORS_WIN_MIN` = 3 positions
(`whi - wlo + 1`, the offsets `hors_facts` already reads). At a window of two the search takes the row below D-hors,
byte for byte the text `--memfn=no-window-skip` gives. The fact reads no rate, no analysis and no compiler (D252).
Its caller-facing deny `--memfn=no-skip-floor` states the fact wherever `SF_HORS_WINDOW` holds, so the artifact is the
build before's, byte for byte.

- Census over the byte corpus: 59 D-hors sites over 30 patterns. Exactly the 13 k = 2 sites move (7 patterns) and
  nothing else: NEW equals BASE at the other 13,009 of 13,022 compiles, refusals included. The deny equals BASE at
  13,022 of 13,022.
- Answers are equal to BASE in six arms (BASE, NEW, DENY under gcc-16 and clang) at six guard-page modes, over 141 rows
  with every subject of length 0 to 3 added. The rows include the frozen population (M 64 of 64 moved, N 0 of 32 moved)
  and synthetic k = 1 and k = 2 windows.
- Sabotage rows S6001 to S6005: each REACH prints its expected lines on the clean binaries (gcc-built and clang-built)
  and different lines on the plant. Each plant was shown red by hand by the shape check's skip-floor form.
- The timing job `tests/memfn/timing/r68a_job.sh` implements the frozen rule. Its `--dry-run` wall estimate: see "The
  timing job".

## The fact and its deny

- `memfn/src/finder.c`: `SF_HORS_LONG` (bit 20). `hors_facts(q, st, opts)` states it when
  `st->whi - st->wlo + 1 >= KIT_COST_HORS_WIN_MIN` or when `skip-floor` is denied. D-hors's row requires it beside
  `SF_HORS_WINDOW` and `SF_HORS_DENSE`. `SF_HORS_WINDOW` keeps its meaning (two positions or more, the last at an
  offset >= 0), so a trace still tells "too short for the hop" from "no window". The row's doc reads "three
  positions or more (HORS_WIN_MIN; R-68)".
- `memfn/src/plan_cost.def`: the row `HORS_WIN_MIN` 3, unit "window positions", basis PROVISIONAL until the rule's
  verdict. One number, no table carries it per compiler.
- `memfn/src/options.def`: the deny row `skip-floor` (MF_OPT_DENY, any budget, layer scalar). Caller line: "the window
  search's skip (window-skip) is taken only over a window of three bytes or more; over two, the search finds its byte
  as if the skip were denied; denied, the skip is taken over a window of two bytes too, as before".
- **Why the name `skip-floor`.** The option namespace (memfn/NOTES.md, "The kit's option namespace"; D147 addendum 9)
  wants a kit-owned, arch-blind `[a-z0-9-]` id, and D174 names a caller-facing row by what the caller turns off. The
  row is a floor under `window-skip` (the existing D-hors deny), so it reads as the skip's floor in `--list-axes`
  beside it. It is also the name the frozen rule and the design use for the H arm (`--memfn=no-skip-floor`), so the
  job's arms and the shipped option are one spelling. No flags-word bit (D212 addendum 3's place for a caller-facing
  kit deny).
- `memfn/docs/finder_history.md`: the row edit is logged (section 1.8's rule).

## Census and identity

`tests/memfn/timing/r68a_corpus.py census` (evidence `r68a_evidence/corpus_census.txt`, `corpus_sites.tsv`,
`corpus_moved.tsv`). Input: r68rev3_evidence/PATS.tsv (6,522 byte-corpus (pattern, flags); 11 rows with flags other
than imsx skipped, as census3.py did), each compiled with groups and with `--no-captures` by three pcrecs into
directories of their own under the same basename: BASE (built at 5d1fc1cb1, R-67 final), NEW (the merged tip d693e3adb),
DENY (the tip, `--memfn=no-skip-floor`). k is read from BASE's emitted text by esh.py (the probe offset D, k = D + 1),
not from the kit.

| reading | result |
|---|---|
| compiles | 13,022 (926 refused at BASE, identically in every arm) |
| D-hors sites at BASE | 59 over 30 patterns, 0 unparsed |
| sites by k | 2: 13, 3: 4, 8: 2, 16: 2, 17: 12, 25: 12, 32: 14; k = 1: none |
| largest shift differs from k | 0 sites |
| moved compiles | 13, exactly the k = 2 sites: `..`, `\N{2}`, `[^a]{2}(?=a\|)`, `[^abc]{2,4}?`, `\w\B\w`, `\b\w*?\B\w` (with and without groups), `\b(\w\w)\b` (without; with groups the default takes the VM's search) |
| moved compiles equal to `--memfn=no-window-skip` | 13 of 13 |
| NEW == BASE elsewhere | 13,009 of 13,009 (refusals included) |
| DENY == BASE | 13,022 of 13,022 |
| bytes per moved artifact | 13 to 120 smaller (the 256-byte shift table out, the walk in) |

The census's last line: `R68ACORPUS PASS compiles=13022 sites=59 movers=13 new_eq=13009 deny_eq=13022 stops=0`.
A first run read 9 STOP items from a race in the script (two workers shared one output directory); the script was
fixed (one directory per worker thread) and rerun: PASS. The flagged compiles were byte-equal when compiled alone.

The population's k >= 3 rows are unmoved: all 32 N rows of r68a_pop.tsv compile to BASE's text (answers leg, below),
and all 64 M rows move.

**Over the whole emit_sweep corpus, one binary, default vs deny** (`r68a_evidence/emit_sweep_arm.txt`): c-default
6 byte / 2 utf8 distinct patterns differ, c-vm 0 / 0, no start stamp moves. The utf8 two are `\w\B\w` and
`\b\w*?\B\w`: the fact moves them in utf8 too. The shape check (below) counts the same 6 / 2.

## Answers

`tests/memfn/timing/r68a_corpus.py answers` (`r68a_evidence/answers.txt`, `answers.tsv`): find-all on the two-sided
guard-page driver r67_gdriver.c at six modes (end, start, poison 0, 65, 97, 255), over r67_census.subjects (404 made
subjects plus matches planted from the pattern by sre) plus all 585 subjects of length 0 to 3 over `ab0 _\n.\xff`.

| rows | count | moved by the fact |
|---|---|---|
| corpus moved sites (moved.tsv) | 13 | 13 |
| corpus k >= 3 keep-witnesses (`...`, `\b[0-9a-f]{8}\b`, `[^\n]{17}`, `\W{2}(?=a\|)\W`; cap, nocap) | 8 | 0 |
| synthetic k = 1 (`[^a]`, `\w`, `(?<=a)[^b]`, `\b\w\b`) and k = 2 (`[^a]{2}`, `\w\w`, `\b\w\w`, `.\B.`, `(?s)..`, `[^\n]{2}`, `\W\W`, `[^ab]{2}(?=b)`), cap and nocap | 24 | 10 |
| the frozen population, M | 64 | 64 |
| the frozen population, N | 32 | 0 |

Six arms (BASE, NEW, DENY, each under gcc-16 and clang) agree with BASE-gcc at every mode at all 141 rows; every row
finds a match (the K35 floor). Last line: `R68AANSWERS PASS rows=141 moved=87 matching=141 stops=0`. (`.\B.`,
`(?s)..` and `[^ab]{2}(?=b)` do not take D-hors today, so they do not move; they stay as k = 2 answer rows.)

## Pins and spec

- **The shape check's skip-floor form** (`tests/memfn/wrap_shape_check.py --form skip-floor`, run by
  `tests/memfn/run_simd_floor.sh`, `make test-memfn-simdfloor`). Its short hop is read HERE from the emitted text (the
  probe bound `<H>c + D < <H>n`). At every corpus cell: the default holds no short hop; the deny moves the artifact
  iff the deny's text holds one; at a mover whose hops are all short, the default equals the same binary's
  `--memfn=no-window-skip` text. Four witnesses (`\b(\w\w)\b`, `..`, `\w\B\w`, `[^abc]{2,4}?`) and three nulls
  (`...`, `\b[0-9a-f]{8}\b`, `\W{2}(?=a|)\W`) run at every target. Floors at the measure (--every 1): byte 6, utf8 2
  (`r68a_evidence/shape_skip-floor_every1.log`: 30 passed, the only fails the two then-unpinned floors).
- `tests/axes/memfn_arm.py` MEMFN_CLASS `skip-floor` DIFFER at both layers (byte 6, utf8 2, c-vm 0; witnesses `..` and
  `\w\B\w`). Not a `--measure` run of that file (no local axes batch); the emit_sweep arm and the shape check measured
  the same counts.
- `scripts/emit_sweep.py`: DIFFER_PINS (6 / 2 on c-default, 0 on c-vm), ASSERT_ZERO for c-vm, IDENT_MEMFN gains
  `skip-floor`.
- The registry's `--list-axes` memfn section floor 23 -> 24 (`registry.md` §6¶8b).
- Shard tables regenerated with their tools: `make cloud-reweight KIND=axes`, `make cloud-reweight KIND=mech`;
  `bash tests/ci/cloud_population.sh`: every kind PASS.
- **(B) and (A) self-pin**: `tests/codegen/run_recursion_identity.sh` FILEPIN and ABASEPIN to d693e3adb (the merge of R-67
  final into the lane; the lane's own last src/memfn commit is 8ae3b9d34), abi 121 unchanged (D207: matcher program only; no entry, symbol, `rx_info` member or stamp moves). This gate
  is the cloud kind recidentity; the lane did not run it.
- **abi: none** (D207).
- **Spec (D80):** `tuning.md` new §2.67 "The window search's skip needs a window of three bytes (the kit deny
  `--memfn=no-skip-floor`, no bit)" and its contents line; §2.43¶3c's scalar-row list; `registry.md` §6¶8a (the row
  list), the `window-skip` row (three positions, `skip-floor` its row), a new `skip-floor` row, §6¶8b floor 24. No
  match_api.md or limits.md change.
- Cites of the design are written "hop_limits.md section N": `make test-spec-history` read the design's file name with a
  section sign as a dangling cite of limits.md (its [cites] check matches the file name's tail). Every such cite in the lane's files
  was rewritten.

## Sabotage rows

S6001 to S6005 in `tests/mech/sabotages/` (ids from the brief's S6001-S6009; S6006-S6009 unused). All plant
`memfn/src/finder.c`'s one fact line; suite simdfloor; detector the shape check's skip-floor form (witnesses and nulls
at every target, so red at any `--every`).

| id | plant | REACH, clean (gcc-built and clang-built) | REACH, plant | red by hand (shape check on the plant, --every 50) |
|---|---|---|---|---|
| S6001 | the predicate inverted (`<` for `>=`) | K2-DECLINED, K3-HOPS | K2-HOPS, K3-DECLINED | `\b(\w\w)\b`: the default holds a short hop; the nulls lose theirs |
| S6002 | the bound one low (`HORS_WIN_MIN - 1`) | K2-DECLINED | K2-HOPS | every witness: the default holds a short hop, does not move |
| S6003 | the bound one high (`HORS_WIN_MIN + 1`) | K3-HOPS | K3-DECLINED | the null `...`: a long window lost its hop |
| S6004 | the deny not read | DENY-HOPS, K2-DECLINED | DENY-DECLINED, K2-DECLINED | every witness: does not move |
| S6005 | the fact never stated | K8-HOPS, DENY-HOPS | K8-DECLINED, DENY-DECLINED | every witness and null |

Each plant applies once (its SAB_BEFORE is unique) and compiles warning-clean under gcc-16 and clang (`-Wall -Wextra
-Wshadow`). Plant trees were made in the lane's scratch (borrowtree refuses on the Mac) from the lane tip's archive,
each built by `make CC=gcc-16` (`r68a_evidence/plants_by_hand.log`). No mech row was run locally (the brief: the cloud
judges mech); five rows go to one cloud `mechrows` run. `scripts/m6read_check_sab_anchors.py`: all runner plants
apply. `scripts/check_sab_reach_arms.py --selftest` and the lint: green.

## The timing job

`tests/memfn/timing/r68a_job.sh` (with `r68a_prep.py`, `r68a_census.py`, `r68a_ptime.py`, `r68a_ana.py`,
`r68a_texts.sha256`; written by the lane's job fork, reviewed here). It implements the FROZEN rule rev 3.1 (8243307c3) clause
by clause, which the job never edits.

- **Shape (R-3).** It is one queue job per leg, `--leg NAME --not-before ISO`. The legs are x86-gcc-O2 and x86-clang-O2
  (deciding); x86-gcc-O3 and x86-clang-O3 (the -O3 vetoes); mac-gcc-O2 and mac-clang-O2 (the Mac vetoes). Each leg has its own
  manifest and a last line `VERDICT a leg NAME PASS|FAIL|VOID|INCOMPLETE|VETO|UNREAD|CLEAR`. A leg that goes VOID re-runs once,
  whole, into a new file. ONE reader, `--read DIR...`, ends `VERDICT a FACT ...`, and the legs it reads must share the manifest's
  texts.
- **Inputs, checked by step 1; a mismatch STOPS the job.** These are the rule's sha256 (92f16d39...) and its FROZEN line, the
  population file (a4c30fca...), its rows (7b4178bb...), moved.tsv, R-67's list, u2time's tools by blob, and the skip-floor row
  at U_SHA. Each leg's manifest records U_SHA, the texts manifest and the sha256 of every timed text (c/{H,W,H2}/*.[ch]).
  Equal matches inside the run come from an answer pass (RED stops the job before timing). The N census STOPS on an N row whose
  texts differ. Refill is PER STRATUM (FREEZE-1, `r68a_census.py`). Marks A-F, VOID, INCOMPLETE, RED and the vetoes are in
  `r68a_ana.py`.
- **Not-before (R-6).** The not-before is FIXED and REQUIRED (`--not-before` or `R68A_NOT_BEFORE`). It is printed as given
  (`boxqueue: not-before 2026-12-31T01:00`). Nothing computes a date. `--selftest-notbefore` checks that a past not-before
  still reads ready with the same value, and that a missing or relative value refuses.
- **U_SHA is daf32c31e**: the merged code of d693e3adb (R-67 final plus the lane; no emitted-byte path differs), the R-8/R-9/R-11 job and the committed drop list. It holds the fact, the deny and this job; the job checks that the job files and the
  skip-floor row exist there.
- **Texts and the log DEVIATION (R-4, R-5).** The texts are drawn from 4c57fae73's tree and pinned by `r68a_texts.sha256`.
  The log is 207,323 B, not 262,144: it is the three unused stretches of apache_logs.txt ([262183, 299924), [563037, 599861),
  [862179, 999976)), cut to whole lines. The DEVIATION record (bytes, offsets, reason) and the OVERLAP CHECK are written into
  the manifest before any data. The overlap check COMPARED byte offsets (log, records) and file names (prose, source) with
  loopmend's, u2time's, loopwhy's and r67list's committed stretches, read from their committed code: `overlap: none` on every
  line (`r68a_evidence/texts_manifest_smoke.txt`). There is no byte weight: each text is one ratio in its mean. An ana
  selftest case with unequal sizes reads an equal-weight mean of 0.9266 (byte-weighted it would be 0.9094).
- **Wall estimates (`--dry-run`, measured on a sample of real cells).** The sample is the first judged row of each M and N
  stratum, the fixed point twice and one corpus pattern.
  - mac-gcc-O2 is 64 min and mac-clang-O2 is 65 min (3 rounds, 78 sample processes; 126/128 min if a leg re-runs VOID). An
    earlier 1-round sample read 85/86 min, OVER 70 (`r68a_evidence/job_dryrun_mac.log`). So the Mac legs are near or over
    70 min.
  - The x86 legs cannot be measured on the Mac. Their estimates come from each leg's own `--leg NAME --dry-run` on the x86 box,
    and the kit or main runs that before queueing. Each leg is 32,760 processes (234 programs x 4 placements x 35 rounds).
- **K37.** Every step is bounded: make by timeout 1800, each compile, census and driver call by its timeout=, ptime by 600 s a
  process, and the queue cap. TT-9: the job fork judged that no new entry is needed. No pattern list and no compiler name are in
  a kit decision (D252).
- **Smoke (the Mac, 3 rounds, 1 placement).** The end-to-end path ran: mac-gcc-O2 read CLEAR; mac-clang-O2 read UNREAD (null
  over 5 % on short, at 3 rounds); the reader read FACT STOP because the x86 legs were not run, as expected
  (`r68a_evidence/job_smoke_mac.log`). The smoke readings are a pointer only.
- **Selftests:** census PASS (14 cases), ana PASS (22, no byte weight among them), notbefore PASS (7): 43 `selftest ok` lines
  (`r68a_evidence/job_selftests.log`).
- **R-7 and R-8 (rulings on the ten items below).** R-7 accepted 1, 4-8 and 10. R-8 REPLACES R-7's items 2/3 and 9 with
  two GAP-FILLS of the frozen rule that change no mark. The job writes both into every manifest, dated 2026-12-30, before
  any data (e0a097cfb):
  - (2/3) A text with under 4 judged M rows makes THAT LEG VOID. The VOID line names the text and its row count, and the
    leg's one unchanged re-run applies. The printed-not-judged paths of mark A and the 1.05 veto are deleted. In a veto leg
    such a text reads UNREAD VOID, never CLEAR.
  - (9) The bench drops are ONE committed list, `tests/memfn/timing/r68a_bench_drops.tsv` (id, the pattern's sha256, the
    pcrec-bench commit, why). `r68a_job.sh --bench-drops OUT.tsv` makes it ONCE on the Linux box, reading that box's
    pcrec-bench checkout read-only. Every leg reads that list, the Mac's included. Until it is in the tree at U_SHA, a leg
    run REFUSES; a dry run says so and still estimates. Each leg's manifest carries its judged-row sha256, and the reader
    prints it per leg and REFUSES to combine legs whose sha256 differ.
  - Selftests: thin text -> VOID (deciding) and UNREAD VOID (veto); four rows is not thin; differing judged sets -> the
    reader refuses; a leg without the drops file refuses; the committed list drops its row. All PASS, along with
    selftest-drops in every dry run's checks.
  - After main returns the file, the kit commits it and moves U_SHA to that commit (no timed byte changes; the leg checks
    the file exists at U_SHA).
  - A Mac dry run at the R-8 job: mac-gcc-O2 WALL 64 min (125 min if it re-runs VOID).
- **R-9 (main): the judged set is ONE committed drop list**, `tests/memfn/timing/r68a_drops.tsv` (6ee6d43ed; it replaces
  R-8's bench list).
  - What it holds: the UNION of every leg's census drops (all six legs) plus the bench drops. Each row has its id, the
    pattern's sha256, its reason and the legs that dropped it. The header names its U commit.
  - How it is made, in three steps:
    - `--drops-x86 OUT.tsv`: main, on Linux. The four x86 censuses, compile only, plus the bench drops, with 2 processes.
    - `--drops-mac OUT.tsv`: the kit, on the Mac. Run for real at U_SHA 6ee6d43ed (the union needs both box files at ONE U): 0.6 min; 0 rows dropped (both Mac legs M 48, N 24, 12 per
      stratum; no pcrec-bench on the Mac) (`r68a_evidence/mac_drops.tsv`, `drops_mac.log`).
    - `--drops-union X86 MAC OUT`: the kit. It writes the list, or STOPS (exit 5) when the union takes more than a tenth of
      a stratum's rows that differ on some leg, or leaves a text under 4 judged rows.
  - What a leg does with it: it refuses when the list is missing, or when it was made at other emitted bytes
    (`git diff --quiet LIST_U U_SHA` over src, lib, cli, shared, memfn/src, memfn/data, memfn/include, measure_store,
    third_party and the Makefile). It STOPS when its own census disagrees with the list.
  - Rows apart: a row dropped only by other legs is timed apart and never judged. Over 1.05 it is a `VERDICT a FINDING`
    line for main.
  - The manifest: GAP-FILL 2 (and 2 apart) is dated before the data.
  - Selftests: census 20, ana 27, drops 6 and notbefore 7, all PASS.
  - Not run end to end: the census-agreement and apart paths, and `--drops-x86` on a box with pcrec-bench. Main's run is
    its first.
- **R-11: the drop list is committed.** `tests/memfn/timing/r68a_drops.tsv` (1751feded) has 0 rows. It is the
  `--drops-union` of two files:
  - main's x86 file: lane/r68a-x86drops 634108c6e, taken by `git show` with that branch not merged, sha256 4e602399...ce22,
    pcrec-bench a53b1d967, 412 bench patterns, 1.4 min on Linux;
  - the Mac file at U 6ee6d43ed.
  Every leg keeps all 64 M and 32 N rows, and each stratum judges 12. Main's addition to the tenth's definition is in
  (daf32c31e): a row the bench list or R-67's list takes counts among its stratum's rows that differ. It has a selftest,
  and a plant turns it red.
- **The fake leg** (`--selftest-leg`, daf32c31e). It exercises the leg's own census_step, timed_rows and write_legs
  functions on a synthetic census and synthetic cells, with no build and no timing:
  - the census agrees: the leg proceeds;
  - a row kept by the leg but listed as dropped: STOP 4;
  - a row dropped by the leg but not listed: STOP 4;
  - a row dropped only by another leg is timed apart, unjudged and printed apart. At W/H 1.06 it gives a FINDING naming the
    leg, row and text; at 1.04 it gives none. The FACT is unchanged either way.
  Six hand plants turned it red. Fixing it found one bug: the timed ids read the apart file's header row. The dry run's
  checks now run it.
- **R-10:** test-memfn-d27frame's two floors `cell E-find/HORS/NO` and `method E-find/D-hors` were re-pinned 438 -> 375 (the
  fact's expected effect; cloud run 52881061905 at 8d51e3648 read 417-427, least 417, less ~10%), with a dated note in
  `tests/memfn/d27_frame/cases/floors.tsv`.
- **DEVIATIONS AND INTERPRETATIONS OF THE FROZEN RULE: the complete list (ten).** The rule is not edited; each is stated
  here for the manager to rule.
  1. The `log` text is 207,323 B, not 262,144: a DEVIATION ACCEPTED by R-4/R-5 and recorded in the manifest before any data.
  2. Mark A: a text with under 4 rows is printed, not judged, and the marks are computed over the HELD (non-VOID) texts
     (the job fork's reading of FREEZE-7).
  3. The veto "any text's mean over 1.05" applies only to texts with at least 4 rows.
  4. N's made texts come from the `--memfn=no-window-skip --memfn=no-walk-vector` walk (u2time_bundle.made()); (a)'s
     `near` replaces loopmend's.
  5. A leg's VOID re-run (once, whole, into a new file, never pooled) is also triggered by UNREAD null, missing rounds,
     multiplexing or an unparsed line.
  6. `--dry-run` measures 1 placement of the sample, not 4; it assumes placement does not change the cost a process.
  7. The x86 legs' wall estimates cannot be measured on the Mac; each comes from its own `--leg NAME --dry-run` on the x86 box.
  8. Given only the Mac legs' dirs, the reader lists the x86 legs as not run (the frozen rule's grammar).
  9. The Mac has no pcrec-bench checkout, so the drops there read 0 bench rows; on the x86 box they read the box's pcrec-bench.
  10. The legs share one build worktree `$WTR/r68a-U` at U_SHA; each leg dir builds its own bU, bU2 and tU (and `--smoke`
      passes the internal env R68A_SMOKE=1). No K37 entry (no bare `$PCREC`); TT-9 does not apply (no run_* files).

## Checks run

All on the Mac (arm64, gcc-16 and Apple clang), under the FILE lock `worktrees/.mac-suite.lock` (owner line confirmed,
released between runs). Verdicts are make's `*** [test-X] Error` lines (`r68a_evidence/sections_vs_base.txt`).

**The landing run** is the merged tip d693e3adb against BASE 5d1fc1cb1:
- `make CC=gcc-16` and `make strict CC=gcc-16` (after the merge): clean. The plants build warning-clean under gcc-16 and clang.
- The census: `R68ACORPUS PASS compiles=13022 sites=59 movers=13 new_eq=13009 deny_eq=13022 stops=0`.
- The answers: `R68AANSWERS PASS rows=141 moved=87 matching=141 stops=0`.
- The sections, run with `make -k -j4 CC=gcc-16`: test-registry, test-rxtsource, test-memfn-g2, test-startset, test-gentimeout,
  test-memfn-simdfloor, test-memfn-rows, test-memfn-finder and test-codegen.
  - GREEN: registry, startset, gentimeout, memfn-simdfloor (wraps 30 passed, 0 failed; skip-floor byte movers 6 at floor 6,
    utf8 2 at floor 2), memfn-rows and memfn-finder.
  - RED: rxtsource, codegen and memfn-g2. The same three are RED at BASE 5d1fc1cb1, and every FAIL line at the tip is also a
    FAIL line at BASE (numbers normalised; 0 lines only at the tip; BASE has two more C1 lines). They are the base set:
    the C3 .rxt count, SABCOMPILE (the clean pc4_check.c), K100, K255, the codegen empty-.text groups and twins, the G2
    `loops report` floors and the 39 unit cases, the arm64 any/mfind population floors and fn/mfind-w16/w32.
- Before the merge, at 5f262fc7d against 4c57fae73, two reds were only at the tip, and 5f262fc7d fixed them:
  1. D-hors's renderer witness `..` is a k = 2 window, which now takes the row below. It was moved to `...`.
  2. run_g2_win.sh's neg_other floor: measured 15 -> 8, re-pinned at 7. The file's rule is "each floor the measure less
     ~10%": 8 x 0.9 = 7.2.
- The job fork's two files had tripped the temp-root census, and caa7d9741 fixed them.
- `make -s test-plan-lint` and `make -s test-spec-history`: green.
- The D252 check: 6 passed, 0 failed. The decider census: 124 / 0. `scripts/m6read_check_sab_anchors.py`: every anchor
  resolves.
- Not run locally, as the brief says: mech batches, the axes batch and recidentity (cloud kinds).

## OWED

This lane owes nothing. The items below are OPEN FOR OTHERS: the cloud kinds the brief gives to the cloud, and the steps that wait on the manager.

- Cloud: `mechrows` for S6001-S6005, `recidentity` (FILEPIN/ABASEPIN self-pinned to d693e3adb), and the axes kinds for the
  new MEMFN_CLASS row and DIFFER_PINS. The kit or main queues these; this lane ran none of them.
- The x86 legs' wall estimates can only be measured by `--dry-run` on the x86 box (see The timing job).
- The FILEPIN/ABASEPIN and U_SHA pins name the lane's merge d693e3adb. The manager re-pins them to the landing merge on main, as the precedent rows do.

## STATE AT HANDOFF

- OWED none (by this lane; the open items for others are in OWED above).
- The last ruling applied is R-11 (the committed drop list); R-10, R-9 and R-8 before it. R-2's merge is done (d693e3adb), with the landing run on it. The rulings file was re-read before this report.
- The branch is lane/memfn-r68a, pushed. The tip is named in the handback message. Nothing is running; the Mac suite lock is
  released.
- The rule docs/dev/lanes/r68time_rule.md is unedited (sha256 92f16d39... checked by the job's step 1).
