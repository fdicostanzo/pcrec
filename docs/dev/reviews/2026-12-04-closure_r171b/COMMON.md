# COMMON brief — closure check r171b (topic u2e2b2c, CODE mode, ONE critic)

You are the ONE read-only critic of a CLOSURE CHECK on pcrec (an ahead-of-time PCRE-to-C regex compiler).
R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2c. Read this file fully, then your brief `$R/closure/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed). NO edits to either repo: no
  Write/Edit/sed -i/git command that changes any file, index, branch or worktree there. You are READ-ONLY.
- Scratch ONLY under `$R/closure/` (`export TMPDIR=$R/closure/tmp PCREC_TMPDIR=$R/closure/tmp LENS=closure` before
  running anything). Never /tmp. Never `$R/.coord/`.
- NO `make`, no suites (`make test`, mech, batteries, `tests/mech/run_sabotage_matrix.sh`, `scripts/emit_sweep.py` as a
  sweep), no `scripts/boxlock`/`boxqueue`/queue files or logs. EXCEPTIONS (light, a tree's own files, TMPDIR = your
  dir): `tests/lookaround/run_product_emit.sh` run FROM a tree's root, e.g.
  `(cd $T && PCREC=$T/build/pcrec-harness nice -n 19 bash tests/lookaround/run_product_emit.sh)` (~20-60 s; it builds
  ASan+UBSan drivers itself); `bash scripts/tests/emit_sweep.py.test` (the script's self-test, run from a tree's
  root) and importing ONE function of scripts/emit_sweep.py in python on dumps YOU craft; `python3 -I
  scripts/m6read_check_sab_anchors.py` from a tree's root; `tests/harness/run.sh YOUR_OWN.rxt`. You MAY run the
  prebuilt binaries, the kit, `gcc` on single emitted files (ASan/UBSan included), and edit COPIES of emitted C in
  your dir (e.g. add a marker printf to the dead-entry line).
- STATIC-CHECKER plants: `git archive` the SUBJECT into your dir, `git init` + add + commit, plant, run the checker on
  that copy.
- The OWNER USES THIS BOX TONIGHT: EVERY process under `nice -n 19` (the kit's wrappers do this). A compile or run of a
  GENERATED or growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S closure -- ...`
  (kit/cc.sh and kit/drv.sh already do; a BARE number after -m is bytes), never bare `timeout`, never detached (`&`,
  setsid, nohup). ONE process at a time. Never `pkill -f`/`pgrep -f`.
- Patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## 2. The subject

- CODE subject (a FIX-UP round): branch `lane/u2e2b2fix` frozen at SUBJECT = 682f975ff501aaaa45994c55056a6196a3c08ddf.
  BASE = 5fba6db1c (the fix lane's PARENT: lane/u2e2b2 881a817fa + a merge of lane/wclassfix). REVIEWED = 881a817fa,
  the tree review r171 reviewed (BASE differs from it only by the wclassfix merge, src/opt/select_engine.c and tests).
- Diff (denied paths excluded): `git -C /home/pcrec/projects/pcrec diff 5fba6db1c 682f975ff -- . ':!docs/dev/lanes/u2e2b2fix_*' ':!docs/dev/lanes/u2e2b2_*'`
  (manifest_s2_vm_forced.tsv has very long lines: `--stat` or `| cut -c1-200`). Subject lines only:
  `git -C /home/pcrec/projects/pcrec log --format='%h %s' 5fba6db1c..682f975ff`.
- THE RULINGS THIS FIX ANSWERS: docs/dev/reviews/2026-12-04-r171-u2e2b2.md on main (findings + "Manager rulings";
  the r171 critic texts are in docs/dev/reviews/2026-12-04-r171-u2e2b2/). These are INPUTS: read them. FIX-NOW items:
  ANSWERS-1 (filed as K176, ruling 2), CHECKS-1, CHECKS-2, IDENTITY-1, STRUCTURE-1. Ruling 2 verbatim: "ANSWERS-1 is a
  bug (D203): filed as K176 by the fix lane, class "a reverse loop entered on a DEAD start state (no dead_entry on the
  reverse and landmark directions)". The fix covers the CLASS, not the six patterns: the subject's new dead cells AND
  the BASE sibling (the `e == n` arm and an all-dead one-byte reverse column, `x*(?=ab)` on `ab`), for every direction
  whose start can be dead (grep count in the K entry). What a dead reverse start MEANS for the reverse pass's contract
  is derived and stated by the fix lane, with a libpcre2-checked witness; the loop never steps from the dead
  sentinel. Lever-only today; it must be closed before (f)."
- The design: docs/design/checkers.md at SUBJECT, "(a) PRIME" (~851-890) and gate items 3a/7 (~1046-1103). Lever
  answers that need the later sites (b) RESOLVE / (c) the lookahead accept value / (d) EDGE may be WRONG today by
  design (r171 ANSWERS-N1): a wrong answer whose witness needs (c) is NOT a finding unless it is NEW vs REVIEWED.
- The levers: `--harness=product --harness=product-emit` (pcrec-harness only); `--engine=dfa` FORCES the product DFA.
- Rulings files: `git -C /home/pcrec/projects/pcrec show b917b6de7:docs/dev/decisions.md` (main at the freeze), never
  the live tree. D203 (bugs: name the CLASS, the mechanism, a sibling grep count).
- House rules: docs/dev/guide/{README,coding,style}.md; src/gen/CLAUDE.md.

## 3. The run kit ($R/kit)

TREE names: base | reviewed | subject | plant:<ID>, each with suffix `h` (bare pcrec-harness) or `pe` (pcrec-harness
WITH both levers), e.g. `subjectpe`, `reviewedpe`, `plant:S4063pe`. `kit/bin.sh TREE` prints the compiler path;
`kit/tree.sh TREE` the source root (subject = /home/pcrec/projects/pcrec/worktrees/crit-u2e2b2c, the review worktree;
base/reviewed = clean git-archive builds in $R/base, $R/reviewed).
- `kit/cc.sh TREE OUTDIR 'PAT' [flags]` one compile to OUTDIR/rx.c (rc, wall, diagnostic). Pass `--features all`.
- `kit/drv.sh TREE OUTDIR 'PAT' SUBJECTFILE START search|match|all [flags]` compile + link a driver + run one entry
  (`match S E` / `nomatch` / `count N`). For ASan+UBSan link yourself: `gcc -O1 -std=gnu11 -w -fsanitize=address,undefined
  -fno-sanitize-recover=all -g -I OUT -include OUT/rx.c -o OUT/drv $R/kit/drv.c`.
- `kit/oracle2 FLAGS 'PAT' SUBJECTFILE [START]` libpcre2-8 10.46, same format; FLAGS `A` anchored, `g` find-all, `u`,
  `i`, `m` or `-`.
- `kit/pair.sh OUTDIR 'PAT' [flags]` base vs subject build/pcrec: IDENTICAL / DIFFER.
- PLANTS, built by the coordinator on SUBJECT git-initialised archives (the row's own edits, exact SAB_COUNT, binaries
  deleted then rebuilt; `$R/plants/<ID>/plant.log` shows each applied edit): `plant:S4063`, `plant:S4064`,
  `plant:S4065` (the subject's three new rows), `plant:V1` (RECOVER's `emit_reverse_block` passed NULL instead of its
  no-start exit, nothing else), `plant:V2` (the faithful OLD shape: V1 plus `emit_scan_loop`'s test back to
  `if (f->dead && (...))`, so the refusal cannot fire). Row files: tests/mech/sabotages/S406{3,4,5}_*.sh and
  $R/rows/V1_recover_null.sh and $R/rows/V2_oldshape.sh.
- POPULATION (the coordinator's own job, do NOT repeat): the r171 answers critic's 26 lookahead hosts
  (`$R/pop/bin/pop26.tsv`: 16 reverse-primed + 10 negative/bounded), EVERY subject of length 0..7 over each
  pattern's alphabet (exhaustive), `_search` + `_match` from every start + find-all, artifact under ASan+UBSan
  (no recover), one fork per subject, on basepe, reviewedpe and subjectpe. Per tree `$R/pop/p26_<tree>/`:
  `summary.txt` (per pattern: subjects, crashing subjects, rev dead tests), `<i>.got` (ours; `k CRASH ...` lines for
  a crashed subject), `<i>.exp` (libpcre2), `s<i>.hex` (subject k = line k), `c<i>/rx.c` the artifact. `$R/pop/DONE`
  when all three trees finish; `$R/pop/compare.txt` the coordinator's per-cell comparison (may arrive after you start).
- Default identity (BASE vs SUBJECT C + facts over the unique and lookaround populations) is the COORDINATOR's;
  results land in `$R/sweeps/`; do NOT repeat it.

COMPILE BUDGET (stated once): about 1,500 runs for you. A CLI compile, drv.sh run, oracle2 call does not count; a
run_product_emit.sh run counts 20; a .rxt run one per block.

## 4. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e2b2fix_*` and `docs/dev/lanes/u2e2b2_*` (the lanes' reports: present in the review worktree
  and in git: never read or `git show` them); the lane scratch dirs /var/tmp/pcrec-pcrec/scratch/u2e2b2fix/ and
  /var/tmp/pcrec-pcrec/scratch/u2e2b2/; every worktree except `worktrees/crit-u2e2b2c`; every other round dir under
  /var/tmp/pcrec-pcrec/scratch; `$R/.coord/`; `git log` message BODIES (subject lines OK); job logs, the box queue.
- The r171 review file and its dir ARE inputs (allowed).
- Git pathspec exclude: `':!docs/dev/lanes/u2e2b2fix_*' ':!docs/dev/lanes/u2e2b2_*'`. Plain grep:
  `--exclude='u2e2b2fix_*' --exclude='u2e2b2_*' --exclude-dir=.coord`.
- Your deliver file and findings file are YOURS to append to; other lanes' deliver files are inputs, never written.

## 5. Output (findings file ALREADY CREATED with its headings — APPEND to it)

- Append with Edit or a shell `>>`; NEVER overwrite it with Write. Append each item THE MOMENT you have it. Write a
  one-line "started" note under `## Findings` within your first 10 minutes.
- Under `## Closure`: one entry per r171 FIX-NOW id (ANSWERS-1/K176, CHECKS-1, CHECKS-2, IDENTITY-1, STRUCTURE-1)
  plus "K176 entry" and "general form": CLOSED / OPEN / REGRESSED, with evidence (exact command, observed).
- Under `## Findings` (ABOVE `## PROBED-AND-HELD`): NEW findings ONLY if they block closure: id `CLOSURE-n`;
  CONFIRMED (repro) or SUSPECTED; severity (answer / speed / size / maintenance / doc / design); effort; file:line.
- `## PROBED-AND-HELD`: what held, WITH CASE COUNTS and witness lengths.
- Last: under `## End` the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/closure/deliver.txt closure` and end only after
  it prints `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix what it names).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line in the
  findings file is the delivery.
