# COMMON brief — closure check r171c (topic u2e2b2d, CODE mode, ONE critic)

You are the ONE read-only critic of a CLOSURE CHECK on pcrec (an ahead-of-time PCRE-to-C regex compiler).
R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2d. Read this file fully, then your brief `$R/closure/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed). NO edits to either repo: no
  Write/Edit/sed -i/git command that changes any file, index, branch or worktree there. You are READ-ONLY.
- Scratch ONLY under `$R/closure/` (`export TMPDIR=$R/closure/tmp PCREC_TMPDIR=$R/closure/tmp LENS=closure` before
  running anything). Never /tmp. Never `$R/.coord/`.
- NO `make`, no suites (`make test`, mech, batteries, `tests/mech/run_sabotage_matrix.sh`, `scripts/emit_sweep.py` as a
  sweep), no `scripts/boxlock`/`boxqueue`/queue files or logs. EXCEPTIONS (light, a tree's own files, TMPDIR = your
  dir): `tests/lookaround/run_product_emit.sh` run FROM a tree's root, e.g.
  `(cd $T && PCREC=$T/build/pcrec nice -n 19 bash tests/lookaround/run_product_emit.sh)` (~20-60 s; it builds
  ASan+UBSan drivers itself; NOTE the subject's version takes the harness BESIDE $PCREC, so point PCREC at the
  tree's build/pcrec, or set PCREC_HARNESS); `tests/harness/run.sh YOUR_OWN.rxt`. You MAY run the prebuilt binaries,
  the kit, `gcc` on single emitted files (ASan/UBSan included), and edit COPIES of emitted C in your dir (e.g. add a
  marker printf to the dead-entry line).
- Plant trees are git-initialised archives already built by the coordinator; do NOT rebuild them. If you need a plant
  that does not exist, describe it (file, before, after) in your findings as SUSPECTED and the coordinator builds it.
- EVERY process under `nice -n 19` (the kit's wrappers do this). A compile or run of a GENERATED or growth family runs
  under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S closure -- ...` (kit/cc.sh and kit/drv.sh already
  do; a BARE number after -m is bytes), never bare `timeout`, never detached (`&`, setsid, nohup). ONE process at a
  time. Never `pkill -f`/`pgrep -f`.
- Patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## 2. The subject

- CODE subject (a closure check of a fix-up): branch `lane/u2e2b2abi3` frozen at
  SUBJECT = aea1abbc8b4d1fb92a575c7f04d6254e895f3ca3 (review worktree /home/pcrec/projects/pcrec/worktrees/crit-u2e2b2d).
  BASE = 682f975ff (lane/u2e2b2fix, the tree closure r171b closed). PRE = 5fba6db1c (the pre-K176 tree; the default
  identity reference).
- Between BASE and SUBJECT (subject lines only: `git -C /home/pcrec/projects/pcrec log --format='%h %s' 682f975ff..aea1abbc8`):
  an abi bump 113 -> 114 (lane u2e2b2abi) and its REVERT (lane u2e2b2abi3; net zero on the number), and lane
  u2e2b2abi2's change: RECOVER's K176 dead-start test is emitted only where the precise fact
  `dfa_seeded_entry_can_be_dead(fwd, rev)` holds (src/gen/emit_dfa.c ~4440-4479; the new `DfaForm.seeder` field
  ~6160; `emit_scan_loop`'s gate ~14070; `emit_reverse_block` ~14239; RECOVER passes `fwd->d` in `unanch_scan`
  ~14459; rev-end ~15467 and the landmark walk ~15640 pass NULL and keep the machine-only `dfa_entry_can_be_dead`).
  The emitter's refusal of a dead-capable form with no exit is unchanged. Also: tests/lookaround/run_product_emit.sh
  (K37 timeout bound on `--list-source`, TT-9 harness-beside-$PCREC, new DEADCOST rows), tests/lib/san_scripts.txt,
  sabotage rows S4080, S4081 (new) and S4063 (re-anchored).
- Diff (denied paths excluded):
  `git -C /home/pcrec/projects/pcrec diff 682f975ff aea1abbc8 -- . ':!docs/dev/lanes/u2e2b2abi*' ':!docs/dev/lanes/u2e2b2fix_*' ':!docs/dev/lanes/u2e2b2_*'`
- INPUTS (read them): closure r171b `docs/dev/reviews/2026-12-04-closure_r171b.md` on main (its CLOSURE-1 and
  "Manager rulings"), review r171 `docs/dev/reviews/2026-12-04-r171-u2e2b2.md` and both their dirs. NOTE: r171b's
  ruling 2 chose option (a) (accept the default move as an abi event); the subject instead implements option (b)
  (gate the test, default byte-identical) and withdraws the bump. The record of that later choice is not on main;
  the coordinator notes it. Do not spend effort on it: judge the code.
- K176: docs/dev/known_issues.md at SUBJECT (`git -C /home/pcrec/projects/pcrec show aea1abbc8:docs/dev/known_issues.md`,
  section K176). Design: docs/design/checkers.md at SUBJECT, "(a) PRIME" (~851-890).
- Lever answers that need the later sites (b) RESOLVE / (c) the lookahead accept value / (d) EDGE may be WRONG today
  by design (r171 ANSWERS-N1): a wrong answer is NOT a finding unless it is NEW vs BASE, or a crash / sanitizer report.
  The finding this round hunts is MEMORY: a dead reverse start read with no test (the K176 class re-opened).
- The levers: `--harness=product --harness=product-emit` (pcrec-harness only); `--engine=dfa` FORCES the product DFA.
- Rulings files: `git -C /home/pcrec/projects/pcrec show b917b6de7:docs/dev/decisions.md` (main at the freeze), never
  the live tree. D203 (bugs: name the CLASS, the mechanism, a sibling grep count).
- House rules: docs/dev/guide/{README,coding,style}.md; src/gen/CLAUDE.md. The owner's directions for Q4, verbatim:
  "I'd rather not have custom gotos everywhere"; "If you're putting another setjmp path be sure the memory
  management is solid." (src/ CLAUDE.md: errors longjmp to ctx.jb; memory is arena-owned.)

## 3. The run kit ($R/kit)

TREE names: base | pre | subject | plant:<ID>, each with suffix `h` (bare pcrec-harness) or `pe` (pcrec-harness WITH
both levers), e.g. `subjectpe`, `basepe`, `plant:S4080pe`. `kit/bin.sh TREE` prints the compiler path; `kit/tree.sh
TREE` the source root (subject = the review worktree; base/pre = clean git-archive builds in $R/base, $R/pre).
- `kit/cc.sh TREE OUTDIR 'PAT' [flags]` one compile to OUTDIR/rx.c (rc, wall, diagnostic). Pass `--features all`.
- `kit/drv.sh TREE OUTDIR 'PAT' SUBJECTFILE START search|match|all [flags]` compile + link a driver + run one entry
  (`match S E` / `nomatch` / `count N`). For ASan+UBSan link yourself: `gcc -O1 -std=gnu11 -w -fsanitize=address,undefined
  -fno-sanitize-recover=all -g -I OUT -include OUT/rx.c -o OUT/drv $R/kit/drv.c`.
- `kit/oracle2 FLAGS 'PAT' SUBJECTFILE [START]` libpcre2-8 10.46, same format; FLAGS `A` anchored, `g` find-all, `u`,
  `i`, `m` or `-`.
- `kit/pair.sh OUTDIR 'PAT' [flags]` base (or `PAIR_A=pre`) vs subject build/pcrec: IDENTICAL / DIFFER.
- The population runner: `$R/pop/bin/run.py POPFILE TREE TAG` (python3 -I; writes `$R/pop/TAG/`): every subject of
  length 0..7 (env MAXL) over each row's alphabet, `_search` + `_match` from every start + find-all, ASan+UBSan
  artifact, one fork per subject; env ENGFLAGS (default `--engine=dfa`; empty = default route). POPFILE rows:
  `FLAGS<TAB>PATTERN<TAB>ALPHABET` (FLAGS `-` or oracle2 flags). Use your OWN TAG (prefix `cl_`) and your own popfile
  under `$R/closure/`; `$R/pop/bin/compare.py A B` compares tags `p26_A` vs `p26_B` (copy and adapt it for yours).
- PLANTS (built by the coordinator on SUBJECT git-initialised archives, the row's own edit, exact SAB_COUNT, binaries
  deleted then rebuilt; `$R/plants/<ID>/plant.log`): `plant:S4063`, `plant:S4080`, `plant:S4081` (the subject's rows,
  tests/mech/sabotages/S4063_*.sh, S4080_*.sh, S4081_*.sh in the worktree) and coordinator plants on the fact's arms:
  `plant:V3` (the fact returns false always), `plant:V4` (the `e == n` arm `if (end && rd->s0 < 0) return true;`
  disabled), `plant:V5` (the constant-seed arm returns false). Row files $R/rows/V*.sh. The coordinator already ran
  each subject row's SAB_REACH: prints on SUBJECT, not on its plant (all three).
- POPULATION (the coordinator's, COMPLETE, do NOT repeat): r171's 26 lookahead hosts (`$R/pop/bin/pop26.tsv`), length
  0..7 exhaustive. Tags in `$R/pop/`: `p26_subjectpe` (SUBJECT, levers + --engine=dfa), `p26_basepe` (BASE, same, from
  r171b), `p26_subjectdef` (SUBJECT default route), `p26_predef` (PRE default route). Each tag: `summary.txt`
  (per row: subjects, crashing subjects, `rev_dead_tests` = count of the dead test in the artifact), `<i>.got`
  (`k CRASH ...` lines = a crashed subject), `<i>.exp` (libpcre2), `s<i>.hex`, `c<i>/rx.c`. Comparisons:
  `$R/pop/compare_subjectpe_vs_basepe.txt`, `$R/pop/compare_subjectdef_vs_predef.txt`.
- Default identity sweeps (PRE vs SUBJECT, C + facts over the lookaround and unique populations) are the
  COORDINATOR's, landing in `$R/sweeps/` (may finish after you start); do NOT repeat them.

COMPILE BUDGET (stated once): about 1,500 compiles for you, population-runner artifacts included (one per row per
tree). A drv/oracle2 run of an existing artifact does not count; a run_product_emit.sh run counts 30.

## 4. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e2b2abi*` (all three lanes' files), `docs/dev/lanes/u2e2b2fix_*`, `docs/dev/lanes/u2e2b2_*`
  (present in the review worktree and in git: never read or `git show` them); the lane scratch dirs
  /var/tmp/pcrec-pcrec/scratch/u2e2b2abi*/ , .../u2e2b2fix/ , .../u2e2b2/; every worktree except
  `worktrees/crit-u2e2b2d`; every other round dir under /var/tmp/pcrec-pcrec/scratch; `$R/.coord/`; `git log` message
  BODIES (subject lines OK); job logs, the box queue.
- Git pathspec exclude: `':!docs/dev/lanes/u2e2b2abi*' ':!docs/dev/lanes/u2e2b2fix_*' ':!docs/dev/lanes/u2e2b2_*'`.
  Plain grep: `--exclude='u2e2b2abi*' --exclude='u2e2b2fix_*' --exclude='u2e2b2_*' --exclude-dir=.coord`.
- docs/dev/history/claude_md/docs__dev__lanes.md's lines naming these lanes summarise their reports: skip them.
- Your deliver file and findings file are YOURS to append to; other files under docs/dev/lanes are inputs, never written.

## 5. Output (findings file ALREADY CREATED with its headings — APPEND to it)

- `$R/closure/closure.md`. Append with Edit or a shell `>>`; NEVER overwrite it with Write. Append each item THE MOMENT
  you have it ("append each finding to your file the moment you have it, one append per finding"). Write a one-line
  "started" note under `## Findings` within your first 10 minutes.
- Under `## Closure`: one entry per question Q1..Q4 of your brief: CLOSED / OPEN, with evidence (exact command,
  observed), and the MINIMUM WITNESS LENGTH your pool reached.
- Under `## Findings` (ABOVE `## PROBED-AND-HELD`): NEW findings ONLY if they block closure: id `CLOSURE-n`;
  CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer /
  memory / speed / size / maintenance / doc / design); effort; file:line.
- `## PROBED-AND-HELD`: what held, WITH CASE COUNTS and witness lengths.
- Last: under `## End` the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/closure/deliver.txt closure` and end only after
  it prints `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix what it names).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line in the
  findings file is the delivery; do not escalate to anyone.
