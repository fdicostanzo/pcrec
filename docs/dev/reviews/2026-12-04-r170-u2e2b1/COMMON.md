# COMMON brief — critic round u2e2b1 (CODE mode), review r170

You are ONE read-only critic in an adversarial code-review round on pcrec (an ahead-of-time PCRE-to-C regex
compiler). R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b1. Read this file fully, then your brief `$R/<lens>/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed here). NO edits to either repo:
  no Write/Edit/sed -i/git commands that change any file, index, branch or worktree there. You are READ-ONLY.
- Scratch ONLY under your own `$R/<lens>/` (make `$R/<lens>/tmp`; `export TMPDIR=$R/<lens>/tmp
  PCREC_TMPDIR=$R/<lens>/tmp LENS=<lens>` before running anything). Never /tmp. Never another lens's dir.
- NO `make`, no test suites (`make test`, mech, batteries, `tests/**/run_*.sh`, `tests/mech/run_sabotage_matrix.sh`,
  `scripts/emit_sweep.py`), no `scripts/boxlock`/`boxqueue`/queue files or logs. ONE exception: `kit/core.sh TREE`
  runs that tree's own `tests/core/run_core_tests.sh` (~30 s, light). You MAY run the prebuilt binaries below,
  `gcc -S`/`gcc -c` on single emitted files, a MODIFIED COPY of tests/core/product_check.c (copied into your dir)
  built against a prebuilt `libpcrec.a` (kit/mkpc.sh has the exact flags), a MODIFIED COPY of one src/ file compiled
  into your dir and swapped into a COPY of libpcrec.a with `ar` and linked (copy the gcc lines from the Makefile,
  never run make), the python checks `tests/core/start_readers_check.py ROOT`, `tests/core/harness_levers_check.py
  ROOT`, `scripts/m6read_check_sab_anchors.py` (run from a tree's root with `python3 -I`), valgrind, `perf stat`,
  and the kit. You MAY copy a section of tests/core/run_core_tests.sh into your own dir as a standalone script.
- The OWNER USES THIS BOX: EVERY process you start runs under `nice -n 19` (the kit's wrappers already do), builds
  included. Any compile or product_check run of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (kit/cc.sh and kit/pc.sh do this; a
  BARE number after -m is bytes), never bare `timeout`, never detached (`&`, setsid, nohup): watchdog sums only the
  tree it started. kit/pc.sh also sets `ulimit -v` (2 GB, PC_ULIMIT=KB to change, at most 4000000).
- Keep your parallelism to ONE process at a time. Never `pkill -f`/`pgrep -f`.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite before
  reporting a byte-identity or route claim.

## 2. The subject

- CODE subject: branch `lane/u2e2b1` frozen at SUBJECT = d9786acc8be3dee7ec925afdf0a0489ddbe66f54.
  BASE = 8fa35b0e704ee0a06080708ca2a00aec40e6997f (the lane's PARENT: a merge of lane/u2e2rev2 into the lane, on
  lane/rxtcomp2). Review ONLY BASE..SUBJECT. main at the freeze = 8ca575853 (BASE is not in main; ignore main).
- The diff (exclude the denied paths, section 4):
  `git -C /home/pcrec/projects/pcrec diff 8fa35b0e7 d9786acc8 -- . ':!docs/dev/lanes/u2e2b1_*' ':!docs/dev/lanes/rxtfix3_*'`
  Commit subject lines: `git -C /home/pcrec/projects/pcrec log --format='%h %s' 8fa35b0e7..d9786acc8` (bodies denied).
  src/: ir/dfa.c (K174 `dist_accept_reachable`; R5 decline fact SETS + `landmark` row), ir/nfa.c (R4
  `pcrec_nfa_side_reach`), core/internal.h, core/harness_levers.def (R3 the lever table, NEW), core/compile.c (R5
  `revend_build_one`'s accepted-erasure parameter), cli/main.c (R3 lever parsing), opt/select_engine.c (R2
  `attempt-look` row + the ONE WHY walk; R10 the island's exclusion list), opt/dfamemo.c, opt/scanedge.c (R8 the twin
  conjunct), gen/emit_dfa.c (R7 `cand_rows[]` `.decline` column; R9 the bound column of the directions), gen/known.c,
  gen/lmwalk.c, gen/memfn_*.c, parse/ctxnode.c, facts/facts.c, dump/axes_dump.c. Tests: tests/core/product_check.c
  (+K174 cases, reach agreement, the reverse simulator's scan-edge arm), tests/core/run_core_tests.sh (pins
  791 PASS / 80 NOTE; collide 770/80; new sections R2 attempt-look, R5 decline sets, R10 island exclusion, R3 lever
  table), tests/core/harness_levers_check.py (NEW), tests/core/start_readers_check.py (+ the R7 rule),
  tests/core/start_readers.tsv, tests/core/alloc_check.c. Sabotage rows: NEW S3990..S4006 (17); RE-ANCHORED
  (21): S1080 S126 S3286 S3302 S3312 S3685 S3840 S3889 S3891 S3895 S3897 S3898 S3907 S3952 S3953 S615 S72 S73 S768
  S881 S887.
- What it claims (read it in docs/design/checkers.md at SUBJECT, not from this paraphrase): step 1 of the [CHECKERS]
  U2e-2 build per checkers.md REVISION 7 — "Binding checks (before the first emitter commit)" (K174 first),
  "Remodels, in landing order (each its own commit, default byte-identical)" R2..R10, the gate items that apply to
  remodels (gate item 2 IDENTITY: its crafted pairs and its HEAVY ROWS; item 6 ATTEMPT), and plants from gate item 7
  that the remodels own. EVERY commit DEFAULT BYTE-IDENTICAL: no emitted-output change, no abi change. The emitter
  commits (a)/(c)/(b)/(d), (f) and (i)/(j) are NOT in this subject (later steps): their absence is not a finding.
  `git -C /home/pcrec/projects/pcrec show d9786acc8:docs/design/checkers.md` — read lines ~793-1108 ("U2e-2: the
  emitter (REVISION 7)") and its sub-sections (e), (e2), (g), (h) at least. K174: docs/dev/known_issues.md at SUBJECT.
- Under the levers (`--harness=product`, `--harness=product-emit`; pcrec-harness only, build/pcrec refuses them)
  lever compiles MAY move where a remodel says so (R2 attempt-look, R5 decline sets, R10 the island exclusion's
  refusal); default compiles may not move at all.
- RULINGS: read via `git -C /home/pcrec/projects/pcrec show 8ca575853:docs/dev/decisions.md` / `:docs/dev/plan.md`
  (never the live tree). The r168 manager rulings and the r168b closure check: docs/dev/reviews/2026-12-04-r168-u2e2b.md
  (main 8ca575853). The owner's two directions this round must weigh, verbatim from the launcher:
  setjmp-memory: "If you're putting another setjmp path be sure the memory management is solid."
  frame-unwind: "I'd rather not have custom gotos everywhere".
- KNOWN BASE ISSUES (not the subject's; do not report): test-codegen on BASE is red on S3985 not sourcing
  gen_timeout.sh and S3654 SITE 2's stale anchor (m6read_check_sab_anchors prints that one STALE ANCHOR on SUBJECT
  too); a separate fix lane owns them.
- House rules: docs/dev/guide/{README,coding,style,architecture,critics}.md; the owning dirs' CLAUDE.md (src/ir,
  src/opt, src/gen, src/core, tests/core, tests/mech). Owner rules: "decisions are declared first-match tables, one
  table per slot"; "a flag follows its caller effect: wrongness-risk changes get a TEST-ONLY lever, no public flag".
- Trees: SUBJECT review tree (built) W=/home/pcrec/projects/pcrec/worktrees/crit-u2e2b1; BASE (clean git-archive
  build) $R/base. Each has build/{pcrec,pcrec-harness,libpcrec.a,product_check}. Baseline: `kit/pc.sh subject` rc 0
  791 passed / 80 notes; `kit/pc.sh base` rc 0 724 / 66; `kit/core.sh subject` 23 passed, 0 failed.

## 3. The run kit ($R/kit)

TREE names: base | subject | plant:S<ID> | plant:BS<ID> | subjecth | subjectp | subjectpe | baseh | basep.
- `subjecth` = SUBJECT build/pcrec-harness; `subjectp` = it with `--harness=product` prepended; `subjectpe` = it with
  `--harness=product --harness=product-emit` (R3's second lever: lifts `product-unemitted`, the route open as after
  (f)); `baseh`/`basep` the same for BASE (BASE has no `product-emit`).
- `kit/bin.sh TREE` compiler path; `kit/tree.sh TREE` source root.
- `kit/cc.sh TREE OUTDIR 'PAT' [flags]` one compile to OUTDIR/rx.c (+ rx.h; `RX_ENGINE`, `RX_ENGINE_WHY`,
  `RX_DFA_SCAN`, `RX_DFA_START` are `#define`s), nice + watchdog; prints rc, wall, diagnostic. `HARN=1 kit/cc.sh
  plant:S<ID> ...` uses that tree's pcrec-harness. Modules are opt-in: pass `--features all` (or a named set).
- `kit/pair.sh OUTDIR 'PAT' [flags]` base and subject side by side: IDENTICAL / IDENTICAL-REFUSAL / DIFFER.
- `kit/sweep.sh TREE_A TREE_B facts|c POPFILE OUTDIR [flags]` per-row diff over a population (2 compiles/row).
  Populations kit/population_unique.q.tsv (6,554), kit/population_look.q.tsv (1,650 lookaround rows).
  The COORDINATOR runs, as its own job: base-vs-subject C over look AND unique, basep-vs-subjectp C over look (the
  lever arm), base-vs-subject facts over look. Results: `$R/sweeps/<name>.txt` + `$R/sweeps/<name>/summary.tsv`
  (+ `diff/<row>.diff`); `$R/sweeps/DONE` when all four finish (may arrive after you start; ~1-2 h). Do NOT repeat.
- `kit/facts.sh TREE 'PAT' [flags]` (`--emit-facts` prints to stdout, takes NO `-o`; FULL=1 for every row).
- `kit/pc.sh TREE` the tree's own product_check (whole case list); `kit/pc.sh TREE 'PATTERN' 'ALPHABET'
  [plain|decline|optdecline]` one pattern (read product_check.c for its modes). `kit/pc.sh TREE collide` the
  collide pass.
- `kit/core.sh TREE` the tree's own core suite (TMPDIR must be your lens dir).
- `kit/pcre2_oracle 'PAT' SUBJECTFILE START` libpcre2 reference, BYTE mode (for UTF use `(*UTF)` at the head).
- `kit/mkpc.sh TREE_ROOT [LIBA]` the exact gcc line product_check is built with (use it on a COPY in your dir).
- PLANTS (built by the coordinator from each row's own SAB_FILE[n]/SAB_BEFORE[n]/SAB_AFTER[n] with an exact
  SAB_COUNT, compiler + harness + libpcrec.a + product_check rebuilt from deleted binaries; `$R/plants/<ID>/plant.log`
  shows the applied edits): `plant:S<ID>` for all 38 rows (17 new + 21 re-anchored) on the SUBJECT tree;
  `plant:BS<ID>` for the 21 re-anchored rows = the row's BASE text planted on the BASE tree (the OLD shape, so a
  re-anchor can be compared with what it replaced). Only the two checks lenses run plants.

COMPILE BUDGET (stated once; your brief gives your share): about 3,000 runs for the whole round, the coordinator's
sweeps excluded. A CLI compile, a product_check run, a core.sh run, a perf stat run, a valgrind run each count one.

## 4. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e2b1_*` (the lane's report, deliver, rulings; deleted from the review tree's working copy, still
  in git: never `git show` them), `docs/dev/lanes/rxtfix3_*`, any file under docs/dev/reviews/ about u2e2b1, the lane
  scratch dir /var/tmp/pcrec-pcrec/scratch/u2e2b1/, every worktree except `worktrees/crit-u2e2b1`, every other round
  dir under /var/tmp/pcrec-pcrec/scratch, `$R/.coord/`, other lenses' dirs in $R; `git log` message BODIES (subject
  lines OK); job logs, the box queue and its logs.
- Git pathspec exclude: `':!docs/dev/lanes/u2e2b1_*' ':!docs/dev/lanes/rxtfix3_*'`. Plain grep:
  `--exclude='u2e2b1_*' --exclude='rxtfix3_*' --exclude-dir=.coord`.
- Your deliver file and findings file are YOURS to append to; other lanes' deliver/lanes files are inputs, never
  written.

## 5. Output (findings file ALREADY CREATED with its headings — APPEND to it)

- Append with Edit or a shell `>>`; NEVER overwrite it with Write (a subagent's whole-file Write is refused). Append
  each finding THE MOMENT you have it, one append per finding. Write a one-line "started" note under `## Findings`
  within your first 10 minutes.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, exact
  command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance /
  doc / design); effort; blast radius; file:line or §. A dark-path wrong answer (lever- or product_check-reachable
  only) is still severity `answer` (say "dark"). A finding against a ruled item cites the ruling and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, WITH CASE COUNTS, and the MINIMUM/MAXIMUM witness length your pool
  reached (a 0-wrong below the witness length is not evidence).
- Last: under `## End` write the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end only after
  it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names). If lanecheck cannot run,
  say so in your final reply.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in the findings file is the delivery.
