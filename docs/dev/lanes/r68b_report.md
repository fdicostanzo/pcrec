# r68b report: R-68 (a), rebuilt on main without R-67

Lane r68b (opus), 2026-12-31. Branch lane/memfn-r68b, worktree worktrees/r68b, cut from origin/main 71612097e
(BASE). The kit's request R-68, unit (a) (D251): the hop (D-hors) is declined at windows of k <= 2 positions, and
the deny is `--memfn=no-skip-floor`. It is ported from lane/memfn-r68a (tip af09f56dc, read only). That branch
was built on R-67, whose night timing failed (R-0). No R-67 piece came across: no WT/WL macros, no walk-loop row
or deny, no S5990-S5999, no r67 files. Rulings: docs/dev/lanes/r68b_rulings.md (R-0) and the carried R-1..R-14
with their addenda (scratch `r68a_rulings_carried.md`).

## Summary

- **The fact and its deny** are on main's base, with the whole pin package. Only three source files change
  (memfn/src/finder.c, options.def, plan_cost.def). Each applied cleanly, because those files are the same on main
  and on R-67's base.
- **The census against BASE: PASS, 13 movers.** 13 byte-corpus compiles over 7 patterns, the same as r68a's. The
  deny restores BASE at all 13,022 compiles.
- **Answers are equal** in all six arms (BASE, NEW and DENY, each under gcc-16 and clang), with guard pages, over
  141 rows. The subjects include every string of length 0 to 3.
- **The timing job is ported** with R-12 and R-14 applied:
  - manifest.txt now holds only the shared inputs, and each leg's own facts go to leg.txt;
  - a selftest runs the real writer over all six legs;
  - the job checks that the U tree is at U_SHA;
  - the reader's STOP line carries the leg's own reason;
  - each stratum's marks A-D are printed;
  - the reach probes are positive and check the compiler's rc;
  - the seeds come from crc32;
  - wlo = 0 is checked, not assumed.
- **The drops:** made at 32b8a2264 on both boxes, 0 rows dropped; the union r68a_drops.tsv is committed.
- **Final U_SHA = 86e0f37e2**, and the timed tree is c0193a49f (U_SHA plus its own U_SHA line).
- **R-13's chain** reached LAND, FAIL and STOP on the real Mac smoke legs, and it found and fixed a smoke-only census
  defect.
- FIX-1's selftest is red on four plants. The leg minutes are x86 48/48/48/49 and Mac 63/65.

## Task 1: the port and its pin package

Commits 1515d7781 (the port) and cd3c4279b (the identity pin), on the docs-only merge e90752c2e of
origin/lane/memfn-r68 (8243307c3: hop_limits.md rev 3, r68time_rule.md rev 3.1 FROZEN). In that merge, one conflict
in docs/dev/history/claude_md/docs__dev__lanes.md was resolved by keeping both sides, and `make strict` was green.

- **The fact:**
  - finder.c: SF_HORS_LONG (bit 20), read in `hors_facts`, is `whi - wlo + 1 >= KIT_COST_HORS_WIN_MIN`, or the deny;
  - D-hors requires the fact;
  - plan_cost.def: HORS_WIN_MIN 3, PROVISIONAL;
  - options.def: the caller-facing deny row `skip-floor`.
- **The spec:**
  - tuning.md **§2.66**: r68a numbered it §2.67, after R-67's §2.66. Main has no §2.66, so the section takes the
    next free number, and the table-of-contents line and the cites follow.
  - registry.md: the §6 `skip-floor` row and the `window-skip` row's wording, and §6¶8b's floor **23** (main's 22
    plus 1; r68a's 24 counted walk-loop);
  - tuning.md §2.43¶3c's deny sentence;
  - memfn/docs/finder_history.md's row.
- **The re-pins, found by grep against what r68a moved, each re-done here without R-67's half:**
  - `scripts/emit_sweep.py`: DIFFER_PINS (6 byte / 2 utf8 on c-default, 0 on c-vm), ASSERT_ZERO for c-vm, and the
    IDENT_MEMFN skip list. The walk-loop entries are dropped.
  - `tests/axes/memfn_arm.py`: MEMFN_CLASS `skip-floor` DIFFER at both layers (6/2, c-vm 0). The walk-loop entry
    is dropped.
  - `tests/memfn/wrap_shape_check.py` form skip-floor. It was ported by hand onto main's file: r68a's version used
    R-67's restructured witness table. Its FLOORS are 6/2, **measured here** with `--every 1` at this tip
    (`r68b_evidence/shape_skip-floor_every1.log`: compiled 6803 byte / 6877 utf8, movers 6 / 2, 30 checks passed,
    0 failed).
  - `tests/memfn/run_simd_floor.sh`: the skip-floor arm (wraps); the walk-loop arm (wrapl) is dropped.
  - `tests/memfn/renderer_rows.tsv`: D-hors's witness is `...` (k = 3).
  - `tests/codegen/run_recursion_identity.sh`: (A)/(B) self-pin FILEPIN/ABASEPIN to **1515d7781**, the lane's last
    src/memfn commit, abi 121 unchanged. The gate itself is the cloud kind recidentity and was not run.
  - `tests/memfn/d27_frame/cases/floors.tsv`: see Task 4.
  - `memfn/tests/run_g2_win.sh` WT_FLOORS `neg_other` 13 -> **7** (d549355a3). It was measured here: 8 at the tip,
    plain and traced, while BASE holds 13. That is R-68's move, as r68a found (15 -> 8 at R-67's base).
- **Sabotage S6001-S6005** (memfn/src/finder.c, suite simdfloor): the five plants, the inverted predicate, the
  bound one too low, the bound one too high, the deny unread and the fact never stated, are r68a's.
  - COORD-1: their REACH is now POSITIVE. Each state prints a token the compiler's own text holds: `sh[256]` for the
    hop, `_MF1_WV(` for the walk below it. Each probe checks the compiler's rc (`K2-RC1` and similar).
  - Under a fake PCREC=/usr/bin/true every probe prints `*-NEITHER`, and under /usr/bin/false `*-RC1`. So none is
    reached by a fake compiler (`r68b_evidence/reach_fake_pcrec.txt`).
  - `reach_shape.py --row` is rc 0 for all five.
  - `REACH_ONLY=1 run_sabotage_matrix.sh S6001..S6005` at 1515d7781: 5 of 5 REACHED.
  - Planted by hand in a scratch tree, the detector (wrap_shape_check.py --form skip-floor --every 1000) goes red on
    every plant: 40, 40, 8, 16 and 28 FAIL lines. The clean tree reads 30 passed, 0 failed
    (`r68b_evidence/plants_by_hand.log`).
  - `scripts/m6read_check_sab_anchors.py` green; `tests/ci/cloud_population.sh` green;
    `check_sab_reach_arms.py --selftest` green.
- **The shard tables**, regenerated by their tool, `bash tests/ci/cloud_reweight.sh mech` and `axes`:
  - mech: S6001-S6005 at the median ESTIMATE, predicted wall 2965 s -> 2969 s;
  - axes: `--memfn=no-skip-floor` unit, ESTIMATE, 4954 s -> 5237 s.
  - `make cloud-check` reads 15 passed, 8 failed on the Mac. The failures are in every kind, including kinds this
    lane did not touch (test, ubsan, asan, growth), plus `import yaml`. They come from the Mac, not from this change.
- **The --list-axes floor:** tests/registry/axes_registry_check.sh reads §6¶8b's floor (23); test-registry is green
  (Task 6).
- `test-spec-history`, `test-plan-lint` and `test-claudemd-size` are green.
- `summary_lint --drift` names docs/summary/search_kit.md through memfn/docs/requests.md. That change came with the
  design branch's merge, not this lane's: it is not this lane's to fix.

## Task 2: the census against BASE

`tests/memfn/timing/r68a_corpus.py census --base BASE --pcrec TIP` (the BASE build is a scratch archive of 71612097e,
built with gcc-16; borrowtree refuses on Darwin). Its output is `r68b_evidence/corpus_census.txt`, with
`corpus_moved.tsv` and `corpus_sites.tsv` beside it.

- **The corpus list at BASE** was made by make_pats.py. It is byte-equal to rev 3's PATS.tsv: 6522 rows
  (`corpus_pats.sha256`).
- `R68ACORPUS PASS compiles=13022 sites=59 movers=13 new_eq=13009 deny_eq=13022 stops=0`.
- D-hors sites at BASE: 59 over 30 patterns, by k `2:13 3:4 8:2 16:2 17:12 25:12 32:14`.
- **MOVER COUNT: 13** compiles over **7** patterns: `..`, `[^a]{2}(?=a|)`, `[^abc]{2,4}?`, `\N{2}`, `\b(\w\w)\b`,
  `\b\w*?\B\w` and `\w\B\w`. All 13 equal the same build's `--memfn=no-window-skip` text.
- r68a's count was the same, 13 from 7. The manager was told at once (SendMessage, before step 3).
- The census tool's top-level import of R-67's r67_census is removed. Its answer leg now uses this lane's own
  helpers (Task 3).

## Task 3: the answers

`r68a_corpus.py answers`, using this lane's own guard driver, `tests/memfn/timing/r68a_gdriver.c`, and its own
subject generator (sre-planted matches, random subjects). Both were written here, not taken from R-67's files.

- The seeds are `zlib.crc32(row id) & 0xffff` (CODE-1), and each row's seed is printed in answers.tsv.
- `R68AANSWERS PASS rows=141 moved=87 matching=141 stops=0`. That is:
  - population rows: M 64, all moved, and N 32, none moved;
  - arms: BASE, NEW and DENY, each under gcc-16 and clang, all six equal to BASE-gcc;
  - six guard modes: end, start, and poison 0, 65, 97 and 255;
  - the subjects: 585 short subjects (every string of length 0 to 3 over `ab0 _\n.\xff`) plus the made ones.
  - The files are `r68b_evidence/answers.tsv` and `answers.txt`.
- **The driver's control** (`answers_driver_control.txt`): the bound of `..`'s NEW loop was planted from
  `c + 1 < n` to `c < n`, a read at N. The planted build dies with SIGBUS (rc 138) in mode end. In start and poison
  it gives a different answer (57903 against 57315).

## Task 4: the timing job, ported, with R-12 and R-14

The files are tests/memfn/timing/r68a_{job.sh,ana.py,census.py,prep.py,ptime.py,texts.sha256}, taken from af09f56dc
and then changed as follows.

- **The R-67 dependence is dropped.** The R67_SHA input, fresh3.tsv and FRESH3 are gone, and so is the census's
  `r67` drop source, by R-0: there is no R-67 list. The texts' overlap check still reads r67list's committed texts
  as one of the earlier lanes, which is a docs read.
- **R-12, manifest.txt holds only the shared inputs.** `write_manifest` is now the job's ONE writer.
  - manifest.txt: U_SHA; the rule's, the population's, the rows' and moved.tsv's sha256; the texts manifest; the
    gap-fills, with no leg named; the judged-set sha256; the c/ shas.
  - The writer STOPS if the manifest names the leg.
  - leg.txt: the leg, its compiler and version, the not-before, the box, and the count of rows timed apart.
  - The reader (`r68a_ana.py same_inputs`) compares manifest.txt byte for byte, requires leg.txt, and checks that
    leg.txt names its dir's leg. The smoke's legs are checked too.
- **R-12, a selftest with the real writer:** `r68a_job.sh --selftest-manifest` sends six fake legs through
  census_step, write_manifest, timed_rows and write_legs (cells from ana fakecells), then through the REAL reader.
  It PASSES all six of its checks:
  - the six manifests are byte-equal and the six leg.txt files differ;
  - agreeing legs read `VERDICT a FACT LAND`;
  - one deciding cell planted to 1.30 reads `VERDICT a FACT STOP` on the marks;
  - one leg's c/H text changed (a real input difference) reads `STOP the legs differ: ... (manifest.txt)`;
  - JOB-3 (below);
  - the U check (below).
- **R-12, planting the old per-leg line back:** see `r68b_evidence/manifest_plants.log`.
  - With the writer's guard in place, the fake night does not build.
  - With the guard also removed, the selftest goes red: six different manifests, and the agreeing night reads
    `STOP the legs differ`.
- **R-12, host-dependent fields:** per the addendum, the c/ sha lines stay in the shared manifest. main has a
  one-line command that compares them: the digest of the 624 c/ files from its drops run, against the Mac's
  b29624d11e42...6806.
- **R-12, the U tree is at U_SHA:** `utree` refuses a tree at another commit, and the refusal names both shas. The
  selftest covers it.
- **R-12, U_SHA holds r68a_drops.tsv:** see Task 5; this is open until main's x86 file arrives.
- **R-14 JOB-2:** the night's per-box `scripts/wtprune` line is in "STATE AT HANDOFF".
- **R-14 JOB-3:** when a leg dir has verdict.txt but no legs.tsv, the reader prints `VERDICT a FACT STOP DIR ended
  before timing: <that verdict.txt's last line>`. The selftest case checks it with VOID RED.
- **R-14 JOB-4:** report.txt prints each stratum's marks A-D as `(printed, not judged) stratum S, N rows: ...`.
- **R-14 COORD-1:** see Task 1.
- **R-14 CODE-1:** see Task 3.
- **R-14 CODE-2:** floors.tsv is re-measured at THIS base on the Mac: three plain seeds and the traced seed, at
  20000 cases a seed, with the QUICK tier's pop lines.

  | seed | BASE 71612097e | SUBJECT (the tip) |
  |---|---|---|
  | 1 | 502 | 426 |
  | 2 | 529 | 457 |
  | 3 | 501 | 412 |
  | traced 1 | 502 | 426 |

  The count moved against r68a's 427/471/417. So by the house rule the floor is the least, 412, less about 10%:
  **371** for both rows, cell E-find/HORS/NO and method E-find/D-hors. The dated note is in the neonk5 shape.
  BASE and SUBJECT break the same three Mac-only SIMD floors (framed_simd_target, simd_bracketed_text,
  layer_pairs), and those are not re-pinned here.
- **R-14 CODE-3:** wrap_shape_check.py now CHECKS wlo = 0 where it reads k = D + 1.
  - The first proof: the shift table's largest entry is D + 1.
  - The second proof: the window test's lowest read is `<H>s[<H>c]`.
  - A site that neither proof reaches fails loudly, by name.
  - The old comment ("D + 1 equals the largest entry") is corrected. It does not hold for every window: the corpus's
    `\p{L}\P{L}\p{L}` reads D + 1 = 3 with a largest shift of 2, and it is the second proof that passes it. A first
    version, using only the table, read that pattern red at `--every 1`.
- **Selftests:** all green.
  - `r68a_ana.py --selftest` PASS;
  - `r68a_census.py --selftest` PASS;
  - `r68a_job.sh --selftest-notbefore` PASS;
  - `r68a_job.sh --selftest-drops` PASS;
  - `r68a_job.sh --selftest-leg` PASS;
  - `r68a_job.sh --selftest-manifest` PASS.
- **The drops' U = 32b8a22642f9** (38dbf2097 set it). Its emitted bytes equal 1515d7781's (`git diff --quiet` over
  the EMIT paths). The final U_SHA is in Task 5.

## Task 5: the drops

- **The Mac drops:** `R68A_UTREE=<archive of U_SHA> r68a_job.sh --drops-mac`. It took 0.8 min. Both Mac legs read
  M 48, N 24, 12 a stratum, with 0 rows dropped (`r68b_evidence/mac_drops.tsv`, `drops_mac.log`; U=32b8a2264).
- **The x86 command was sent to the manager.** It runs fetch, two worktrees (r68b-U at U_SHA and r68b-J at
  4e8753603, which holds the job with this U_SHA), and `--drops-x86` with R68A_J=2, compile only. It should take
  about 2-3 minutes (r68a's took 1.4). It does not touch main's stale worktrees/r68a-U.
- After 4e8753603, the job changed only in its `--selftest-manifest` lines (fc6f4a267, K35's LC_ALL=C), so the
  sent command needs no change.
- **The union (R-11):**
  - main's x86 file was taken by `git show` from origin lane/r68b-x86drops 3b0048f03, with that branch not merged
    (sha256 c65f7955...bdfa4; 4 x86 legs, pcrec-bench a53b1d967, 412 bench patterns, 0 rows dropped).
  - `--drops-union` with the Mac file reads `R68ADROPS UNION ok: 0 rows`; judged M 48 N 24, 12 a stratum.
  - main's c/ digest equals the Mac's (b29624d1...6806, 624 files), so the c/ shas stay shared.
  - **b9559c231** commits tests/memfn/timing/r68a_drops.tsv with the x86 file as evidence. Its emitted bytes equal
    32b8a2264's, where the list was made.
- **The c/ digest is closed:** main's Linux digest EQUALS the Mac's, b29624d11e4227eaeb6d542f70e7c93a4daa265e49d758c3e9aaf42631666806
  over 624 files, so the c/ shas stay in the shared manifest.
- **U_SHA naming itself.** A commit cannot hold its own hash.
  - The U check takes a tree at U_SHA, or one whose ONLY change from U_SHA is the job's one `U_SHA=` line, and that
    line must name U_SHA (`self_line`).
  - So the timed tree runs its own job, and no separate J tree is needed.
  - Tested on real commits (`r68b_evidence/selfline.log`).
- **FIX-1 (r429): `--selftest-selfline`.** It is run by every dry run's checks.
  - It works on a throwaway repo. It ACCEPTS a tree whose only change is the line naming U. It REFUSES U itself,
    another file moved, a second job line moved, the line naming another commit, a file added, and a missing commit.
  - Red on four plants in scratch copies of the job (`r68b_evidence/selfline_plants.log`):
    - P1, the other-files diff unread: 2 BAD;
    - P2, the line count unread: 1 BAD;
    - P3, the name unread: 1 BAD;
    - P4, accept all: 6 BAD.
  - The clean job is PASS.
- **FIX-3 (r429): self_line matches the WHOLE line** on both sides: `^+U_SHA=<sha>( +#.*)?$`, and the `-` line the
  same way. The old prefix match accepted `U_SHA=<sha> ; EMIT="" ; echo x` and `U_SHA=<sha> $(...)`; an `EMIT=""`
  would empty the drop list's emitted-bytes check.
  - New selftest cases: those two `+` lines are refused, a base whose own line runs more is refused, and a trailing
    comment is accepted.
  - Planting the old regex back (P5) turns all three refusals BAD (`selfline_plants.log`).
  - On the real commits: 86e0f37e2 to c0193a49f reads rc 0, and 86e0f37e2 to 5be1cc94c reads rc 1.
- **The final pins:**
  - **U_SHA = 86e0f37e2**. It holds r68a_drops.tsv, FIX-1, FIX-3 and R-13's census fix.
  - The timed tree is **c0193a49f**, which differs from it only in the U_SHA line.
  - The earlier pairs b9559c231/78941fcc2, 2afbce664/8ca779a9f and 5be1cc94c/2f993ce25 are superseded.
  - Emitted bytes equal 32b8a2264's, where the list was made, and 1515d7781's.
- **Dry-run minutes, measured:**

  | leg | box | minutes | measured at |
  |---|---|---|---|
  | x86-gcc-O2 | Linux | 48 | 78941fcc2's tools (main) |
  | x86-clang-O2 | Linux | 48 | 78941fcc2's tools (main) |
  | x86-gcc-O3 | Linux | 48 | 78941fcc2's tools (main) |
  | x86-clang-O3 | Linux | 49 | 78941fcc2's tools (main) |
  | mac-gcc-O2 | Mac | 64 | c0193a49f, the final tree (63 at 2f993ce25); `dry4-mac-gcc-O2.log` |
  | mac-clang-O2 | Mac | 65 | 78941fcc2 (129); `dry-mac-clang-O2.log` |

  Every dry run's checks passed, including all the selftests. Since 78941fcc2 the tools moved only in the selftest
  and the smoke-only census path, and no emitted byte moved. So the minutes hold.

## R-13: the whole chain on real legs

- **The two real Mac smoke legs**, mac-gcc-O2 and mac-clang-O2, ran through the REAL writer. The tree was an archive of 8ca779a9f
  with R-13's census fix copied in, which is 5be1cc94c's content but the U_SHA line. The final tree c0193a49f adds
  only FIX-3's self_line and its selftest, which the smoke does not exercise. Its dry run's checks passed.
  - First run: `r13/smoke_listbug.log` exposed a real defect. The smoke builds 2 rows a stratum, so its census read
    the 84 rows it never built as drops. Those disagree with the committed list (`STOP its census disagrees ... on 84
    rows`). Before the list existed, the smoke judged alone and never saw this.
  - **The fix:** under R68A_SMOKE_ROWS only, the census judges the rows the smoke made, the ids in its rows.tsv. A
    full leg is unchanged. `r68a_census.py --selftest` is PASS.
  - The re-run (`r13/smoke.log`): both legs `R68A TIMES ... U=8ca779a9f ... manifest-sha256=a5d3e0770ee0...`, the
    same manifest. mac-gcc-O2 reads `VETO mean freq 1.063 over 1.05` on 3 rounds, and mac-clang-O2 reads `CLEAR`.
  - **The REAL read of the real legs:** `SMOKE VERDICT a FACT STOP gcc VOID x86-gcc-O2 not run; clang VOID x86-clang-O2
    not run; UNREAD x86-gcc-O3 not run; UNREAD x86-clang-O3 not run; VETO mac-gcc-O2 mean freq 1.063 over 1.05`.
- **How the planted nights were made** (`r13/chain.sh`, `chain.log`):
  - The six leg dirs are the two real Mac dirs, plus four x86-form copies of the real mac-clang-O2 dir. Each copy
    has its leg name rewritten in its file names, legs.tsv, leg.txt, the census line and the apart file. The emitted
    code is proven equal across the boxes (the c/ digest above).
  - The timings are planted by the analyzer's own `fakecells` (W/H: none 0.5, natural 0.9, made 0.95, N 1.0).
  - Each night is read by the real `--read` (R68A_SMOKE=1).
- **The verdict lines:**
  - **LAND:** `SMOKE VERDICT a gcc LAND`, `SMOKE VERDICT a clang LAND`, `SMOKE VERDICT a FACT LAND`.
  - **FAIL**, with one deciding cell planted `r68a_000:prose:1.30` on x86-clang-O2: `SMOKE VERDICT a gcc LAND`,
    `SMOKE VERDICT a clang DROP C`, `SMOKE VERDICT a FACT STOP clang DROP C`.
  - **STOP, the inputs differ.**
    - The plant: the LAND night, with one line (`/* r68b R-13 plant */`) appended to x86-gcc-O3's c/H/r68a_000.c,
      and that leg's manifest.txt carrying the file's true new sha256 9fb44c30..., as the writer would.
    - The result: `VERDICT a FACT STOP the legs differ: the commit and the timed texts (manifest.txt) differ between
      the leg dirs`.
    - My first STOP plant used the wrong line pattern and left the manifest unchanged, so that night read LAND. It
      was redone, and both are in chain.log.

## The night's queue commands (one job a leg; NB = the night's fixed not-before)

- **Linux (main):**
  - Prune first: `scripts/wtprune --apply --force r68b-J r68b-U` (r68a-U is unused).
  - Then: `cd /home/pcrec/projects/pcrec && git fetch origin lane/memfn-r68b && git worktree add --detach
    worktrees/r68b-U c0193a49f33f181e8dcb0a19b00c192666773e65`.
  - Then one job per leg, for each of x86-gcc-O2, x86-clang-O2, x86-gcc-O3 and x86-clang-O3:
    `R68A_UTREE=/home/pcrec/projects/pcrec/worktrees/r68b-U bash
    /home/pcrec/projects/pcrec/worktrees/r68b-U/tests/memfn/timing/r68a_job.sh --leg LEG --not-before NB`
- **The Mac:**
  - Make the tree once: `mkdir -p /var/tmp/pcrec-claude/scratch/r68b/UD4 && git -C /Users/claude/pcrec archive
    c0193a49f | tar -x -C /var/tmp/pcrec-claude/scratch/r68b/UD4 && echo c0193a49f33f181e8dcb0a19b00c192666773e65 >
    /var/tmp/pcrec-claude/scratch/r68b/UD4/.r68a_sha`. UD4 exists now.
  - Then one job per leg, for each of mac-gcc-O2 and mac-clang-O2:
    `R68A_UTREE=/var/tmp/pcrec-claude/scratch/r68b/UD4 bash
    /var/tmp/pcrec-claude/scratch/r68b/UD4/tests/memfn/timing/r68a_job.sh --leg LEG --not-before NB`
- **The reader:** `r68a_job.sh --read DIR...` over the six leg dirs.

## Task 6: the suites that count, tip against BASE

Each suite was run with make CC=gcc-16 on the Mac, in the worktree (tip) and in the BASE archive, under the file
lock. The results are in the table below, filled from `scratch/r68b/suites/all.log`.

BASE is a `git archive` of 71612097e, with no .git, so the checks that read git history or the commit are red there
and only there. Each red was compared by its FAIL lines (`scratch/r68b/suites/*.fails`).

| suite | tip | BASE | red only at the tip |
|---|---|---|---|
| test-registry | rc 0 (130 s) | rc 0 | none |
| test-codegen | rc 2 (790 s) | rc 2 | **[K35]**: r68a_job.sh's two `sort -u` lines ran under the ambient locale. Fixed in fc6f4a267 (LC_ALL=C), and selftest-manifest is green again. Every other red is in both trees: the Mac's empty .text, K100, and SABCOMPILE's S-U11/S3602, whose files this lane does not touch. BASE has three more, all from having no .git. |
| test-rxtsource | rc 2 | rc 2 | none: the tip's 2 FAIL lines are a subset of BASE's 4 |
| test-memfn-g2 | rc 2 (975 s) | rc 2 | **G2W `walk-table neg_other: 8 < 13`** (plain and traced). This is R-68's own move (r68a read 15 -> 8). Re-pinned to 7 in d549355a3. A re-run at d549355a3 gives the same FAIL set as BASE (`tip2.g2.fails`) |
| test-memfn-d27frame | rc 2 | rc 2 | none: the same three Mac-only SIMD floors, and the new 371 holds |
| test-startset | rc 0 (700 s) | rc 0 | none |
| test-memfn-rows | rc 0 | rc 2 (D190 ledger not readable in the archive) | none |
| test-gentimeout | rc 0 | rc 0 | none |
| test-memfn-simdfloor | rc 0 (974 s) | rc 0 (905 s) | none |

## Charter vs committed

- [x] 1. Port the fact and its deny; the re-pins found by grep; the spec hunk; the --list-axes floor (23); the
  registry row; S6001-S6005, REACH-checked; the shard tables regenerated by their tool.
- [x] 2. The census against BASE 71612097e: 13 movers. The deny restores BASE exactly. The manager was told before
  step 3.
- [x] 3. The answers are equal in six arms, with guard pages, at lengths 0 to 3, with the CODE-1 seeds.
- [x] 4. The job is ported without R-67, with R-12 and R-14 in full: manifest/leg.txt, the real-writer selftest, the
  U check, the JOB-3 STOP reason, the JOB-4 stratum marks, COORD-1, the floors note with per-seed figures
  re-measured here, and CODE-3. U_SHA is a commit on this branch.
- [x] 5. The drops on both boxes, the union (0 rows), and U_SHA moved to the list's commit. Final: U_SHA 86e0f37e2,
  timed tree c0193a49f.
- [x] 6. The suites that count were run against BASE's set (table above).
- [x] R-13's whole chain: two real Mac smoke legs through the real writer, then --read reaching LAND, FAIL (clang
  DROP C) and STOP (the legs differ), with each plant recorded. It found and fixed the smoke's census-list defect.
- [x] FIX-1 (r429): `--selftest-selfline`, red on four plants; FIX-3: the whole-line match, red under the old regex.

## STATE AT HANDOFF

- The tip of lane/memfn-r68b, pushed (the commit that holds this report).
- **U_SHA is 86e0f37e2fea2f4383489f0902459223677722e2.** The timed tree is
  **c0193a49f33f181e8dcb0a19b00c192666773e65** (U_SHA plus its own U_SHA line).
- Since 78941fcc2 only test, data, evidence and report files moved: r68a_job.sh (selftest-selfline and the U_SHA
  line), r68a_census.py (the smoke-only path) and tests/memfn/timing/CLAUDE.md. Nothing under the emitted-byte paths
  moved.
- The last ruling applied is R-0 (r68b_rulings.md), with the carried R-1..R-14 and their addenda.
- OWED: none. No queue job is owed.
- Open, not this lane's: the night itself (the six legs, then the reader).
- The mech rows S6001-S6005 were not run by the full mech runner. They were run REACH_ONLY (5 of 5 REACHED) and
  planted by hand. By the house rule, more than 3 rows go to one cloud mechrows run.
- The night's wtprune lines (R-14 JOB-2) are in the queue commands above.
- The BASE build, the plant trees and UD4 are in the lane's scratch, `/var/tmp/pcrec-claude/scratch/r68b/`. Nothing
  is borrowed.
- lanecheck: r68b_deliver.txt was rewritten in lanecheck's fields, as the manager asked (report, sections, nonempty
  all, commit yes, owed none).
