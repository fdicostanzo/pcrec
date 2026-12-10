# COMMON brief — critic round u2ecode (CODE mode), review r164

You are ONE read-only critic in an adversarial code-review round on pcrec (an ahead-of-time PCRE-to-C regex
compiler). R=/var/tmp/pcrec-pcrec/scratch/crit-u2ecode. Read this file fully, then your brief `$R/<lens>/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed here). NO edits to either repo:
  no Write/Edit/sed -i/git commands that change any file, index, branch or worktree there. You are READ-ONLY.
- Scratch ONLY under your own `$R/<lens>/` (make `$R/<lens>/tmp`; `export TMPDIR=$R/<lens>/tmp
  PCREC_TMPDIR=$R/<lens>/tmp LENS=<lens>` before running anything). Never /tmp. Never another lens's dir.
- NO `make`, no test suites (`make test`, mech, batteries, `tests/**/run_*.sh`, `tests/mech/run_sabotage_matrix.sh`,
  `scripts/emit_sweep.py`), no `scripts/boxlock`/`boxqueue`/queue files or logs. You MAY run the prebuilt binaries
  below, `gcc -S`/`gcc -c` on single emitted files, a single `gcc` build of a MODIFIED COPY of
  tests/core/product_check.c (copied into your own dir) against a prebuilt `libpcrec.a` (kit/mkpc.sh has the exact
  flags), a MODIFIED COPY of one src/ file compiled into your dir and swapped into a COPY of libpcrec.a with `ar`,
  then linked (cli/main.c + that .a: copy the gcc lines from `make -n` output you read in the Makefile, never run make),
  valgrind, `perf stat`, and the kit. You MAY copy the 10-row lever section of tests/core/run_core_tests.sh into your
  own dir as a standalone script and run THAT against a tree's pcrec-harness (that is not running the suite).
- The OWNER USES THIS BOX BY DAY: EVERY process you start runs under `nice -n 19` (the kit's wrappers already do),
  builds included. Any compile or product_check run of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (kit/cc.sh and kit/pc.sh do this; a
  BARE number after -m is bytes), never bare `timeout`, never detached (`&`, setsid, nohup): watchdog sums only the
  tree it started. kit/pc.sh also sets `ulimit -v` (2 GB, PC_ULIMIT=KB to change, at most 4000000).
- Keep your parallelism to ONE process at a time.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- Never use `pkill -f`/`pgrep -f`; you start no long-lived processes anyway.

## 2. The subject

- CODE subject: branch `lane/u2e` frozen at SUBJECT = abcba337d78f9a839aadec20d9b39ff84a42f982.
  BASE = 70f3908feb74dc8f51866d133e21ef74afcb0a6d (lane/u2d, the lane's PARENT; u2c2/u2c3/u2d are reviewed
  separately in r160-r163: review ONLY the range BASE..SUBJECT). main at the freeze =
  038a7ccc5308fff1720837961db98569ee91a72e (u2c2, u2c3, u2d, u2e are NOT merged there; main is not an ancestor of
  SUBJECT; u2c2..u2d each claim default byte-identity, so main-vs-SUBJECT default bytes are also expected equal).
- The diff (42 files): `git -C /home/pcrec/projects/pcrec diff 70f3908fe abcba337d -- . ':!docs/dev/lanes/u2*'`
  src/: ir/dfa.c (`decline_rows[]`, `pcrec_dfa_site_declines`, `pcrec_dfa_seedcol_has_dead`), core/internal.h
  (`PcrecDeclineSite`, `pcrec_dstate_accept_uniform`, `PcrecWrapGate`, the harness `product` bit, the look row's
  `lever` column, `pcrec_look_product_body_ok`), gen/emit_dfa.c (the site readers + dead-start column readers +
  `state_acc_varies`), gen/known.c (cover-entry / cover-accept), opt/scanedge.c (`class_invariant`, `member_ok`,
  `acc_same` replacing `end_acc_of`), opt/dfamemo.c (`checker_build`: ADMISSION-COPY assert, wrap gate NONE, the
  start-gated refusal deleted), opt/select_engine.c (`analyses[]` row `product-unemitted`), ir/nfa.c + core/compile.c
  (the wrap's gate input), parse/ctxnode.c (the `product` row, `pcrec_look_product_body_ok`), dump/axes_dump.c
  (`--list-axes` lever column), cli/main.c (`--harness=product`). Spec: docs/spec/tuning.md §2.32 (¶1, ¶2). Design
  record: docs/design/checkers.md (the "As built, U2e" paragraph ~line 743, the carried table rows ADMISSION-COPY,
  EDGE-EMIT, ACCEPT-UNIFORM, PROJECTION-NONMONOTONE, U2e-2 ~lines 753-762; §3.1, §3.2 item 5, §3.10 the seed sites,
  §6.1 the admission). Tests: tests/core/product_check.c (+162; pins 679 PASS / 51 NOTE / 0 inconclusive),
  tests/core/run_core_tests.sh (the lever-row section, 10 rows + lever-off), tests/axes/run_axes.sh (INTERNAL_ARMS),
  tests/lookaround/run_lookaround_diff.sh (LOOK_FLAGS), scripts/emit_sweep.py, tests/core/alloc_check.c,
  tests/mech/sabotages/S3884..S3898 (new) and S126 (re-anchored).
- What it claims (read it in the code and checkers.md at SUBJECT, not from this paraphrase): default compiles
  BYTE-IDENTICAL; the product machine is still DARK on default (no emitter reads one; product_check reaches it); the
  `product` lever row admits only under `--harness=product` (pcrec-harness only); a lever compile's DFA route is
  declined through ONE `analyses[]` row so it lands on the VM, its artifact differing from the default only in
  `RX_ENGINE_WHY`; the emitter is a LATER unit U2e-2.
- RULINGS: read via `git -C /home/pcrec/projects/pcrec show 038a7ccc5:docs/dev/decisions.md` / `plan.md`.
  FREEZE NOTE: the manager's ruling R-1 (2026-12-04, "option (ii)": the emitter split out as U2e-2; lever compiles
  land on the VM) is recorded outside the denylist ONLY in checkers.md at SUBJECT (the U2e As-built paragraph and the
  U2e-2 row). Things it moves to U2e-2 (emitted priming table / start-index column, the emitted RESOLVE phase,
  adist recording, EDGE-EMIT, the 51-row state-count check, PROJECTION-NONMONOTONE) are NOT findings against this
  subject unless this subject depends on them or claims them.
- KNOWN INHERITED REDS, NOT this subject's (do not report): test-registry's GCHK_PENDING allowlist FAIL and
  test-codegen's dfamemo.c facts include/link.
- Reviews you may read: docs/dev/reviews/2026-12-0[34]-r153..r163 and their dirs (r161-r163 are the reviews of
  u2c3/u2d/u2c2fix; r155 ACCEPT-3 is where ACCEPT-UNIFORM came from; r129 READYU2.md (c) states the lever's reach).
- House rules: docs/dev/guide/{coding,style,architecture,critics}.md; the owning dirs' CLAUDE.md (src/ir, src/opt,
  src/gen, src/parse). Memory-style rules the owner holds: "decisions are declared first-match tables, one table per
  slot", "a flag follows its caller effect: wrongness-risk changes get a TEST-ONLY lever, no public flag".
- Trees: SUBJECT review tree (built) W=/home/pcrec/projects/pcrec/worktrees/crit-u2ecode; BASE (clean git-archive
  build) $R/base; main (clean build) $R/main. Each has build/{pcrec,pcrec-harness,libpcrec.a,product_check}.

## 3. The run kit ($R/kit; TREE names: base | subject | main | subjecth | subjectp | plant:S<ID>)

- `subjecth` = the SUBJECT's build/pcrec-harness; `subjectp` = the SUBJECT's pcrec-harness with `--harness=product`
  PREPENDED (the lever on; kit/harnp.sh). build/pcrec REFUSES `--harness=...`.
- `kit/bin.sh TREE` compiler path; `kit/tree.sh TREE` source root (subjecth/subjectp: use subject).
- `kit/cc.sh TREE OUTDIR 'PAT' [flags]` one compile to OUTDIR/rx.c (+ rx.h; `RX_ENGINE`, `RX_ENGINE_WHY` are
  `#define`s in rx.c), nice + watchdog; prints rc, wall, diagnostic. `HARN=1 kit/cc.sh subject ...` uses the harness.
  Modules are opt-in on the CLI: pass `--features all` (or the named set, e.g. `--features lookaround`).
- `kit/pair.sh OUTDIR 'PAT' [flags]` base and subject side by side: IDENTICAL / IDENTICAL-REFUSAL / DIFFER.
- `kit/sweep.sh TREE_A TREE_B facts|c POPFILE OUTDIR [flags]` per-row diff over a population (2 compiles/row).
  Populations kit/population_unique.q.tsv (6,554), kit/population_look.q.tsv (1,650 lookaround rows).
  The COORDINATOR runs, as its own job: base-vs-subject C over BOTH populations, main-vs-subject C over look, and
  subject-vs-subjectp (the lever) C over look. Results land in `$R/sweeps/<name>.txt` + `$R/sweeps/<name>/summary.tsv`
  and `$R/sweeps/DONE` when all four finish (may arrive after you start; ~1 h). Do NOT repeat them.
- `kit/facts.sh TREE 'PAT' [flags]` (`--emit-facts` prints to stdout, takes NO `-o`; FULL=1 for every row).
- `kit/pc.sh TREE` the tree's own product_check (whole case list, ~5-10 s; subject: rc 0, 679 PASS / 51 NOTE).
  `kit/pc.sh TREE 'PATTERN' 'ALPHABET' [plain|decline|optdecline]` one pattern over generated subjects (read
  product_check.c for its modes; the UTF-8 kind `utf8-search@from` is driven from its CK_UTF8 case list).
- `kit/pcre2_oracle 'PAT' SUBJECTFILE START` libpcre2 reference, BYTE mode only (no PCRE2_UTF: `^.x` on `éx` is
  nomatch). For a UTF-mode reference use `(*UTF)` at the pattern head (PCRE2 honours it), or a modified product_check
  copy (its CK_UTF8 path calls libpcre2 in UTF mode).
- `kit/mkpc.sh TREE_ROOT [LIBA]` the exact gcc line product_check is built with (use it on a COPY in your dir).
- Plants: prebuilt by the coordinator from each row's own SAB_BEFORE/AFTER with an exact SAB_COUNT, compiler +
  harness + libpcrec.a + product_check rebuilt from a deleted binary: plant:S126, plant:S3884 .. plant:S3898
  (`$R/plants/<ID>/plant.log`). ONLY the `checks` lens runs plants.

COMPILE BUDGET (stated once; your brief gives your share): about 3,000 runs for the whole round, the coordinator's
sweeps excluded. A CLI compile, a product_check run, a perf stat run, a valgrind run each count as one.

## 4. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e*`, `docs/dev/lanes/u2d*`, `docs/dev/lanes/u2c3*`, `docs/dev/lanes/u2c2*` (lane reports,
  deliver and rulings files; deleted from the review tree's working copy, still in git: do not `git show` them);
  every worktree except `worktrees/crit-u2ecode` (in particular worktrees/u2e, u2c2fix2, u2c3fix, u2d, u2c3);
  every other round dir under /var/tmp/pcrec-pcrec/scratch; `$R/.coord/`; other lenses' dirs in $R;
  `git log` message BODIES (subject lines OK); job logs, the box queue and its logs.
- Git pathspec exclude: `':!docs/dev/lanes/u2*'`. Plain grep: `--exclude='u2*_*' --exclude-dir=.coord`.
- Your deliver file and findings file are YOURS to append to; other lanes' deliver/lanes files are inputs, never written.

## 5. Output (findings file ALREADY CREATED with its headings — APPEND to it)

- Append with Edit or a shell `>>`; NEVER overwrite it with Write (a subagent's whole-file Write is refused). Append
  each finding THE MOMENT you have it, one append per finding. Write a one-line "started" note under `## Findings`
  within your first 10 minutes.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, exact
  command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance /
  doc / design); effort; blast radius; file:line or §. A dark-path wrong answer (product_check-reachable only) is still
  severity `answer` (say "dark"). A finding against a ruled item cites the ruling and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, WITH CASE COUNTS, and the MINIMUM/MAXIMUM witness length your
  pool reached (a 0-wrong below the witness length is not evidence).
- Last: under `## End` write the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end only
  after it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names). If lanecheck cannot
  run, say so in your final reply.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in the findings file is the delivery.
