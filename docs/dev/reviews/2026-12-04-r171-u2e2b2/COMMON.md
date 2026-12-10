# COMMON brief — critic round u2e2b2 (CODE mode), review r171

You are ONE read-only critic in an adversarial code-review round on pcrec (an ahead-of-time PCRE-to-C regex
compiler). R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2. Read this file fully, then your brief `$R/<lens>/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed here). NO edits to either repo:
  no Write/Edit/sed -i/git commands that change any file, index, branch or worktree there. You are READ-ONLY.
- Scratch ONLY under your own `$R/<lens>/` (make `$R/<lens>/tmp`; `export TMPDIR=$R/<lens>/tmp
  PCREC_TMPDIR=$R/<lens>/tmp LENS=<lens>` before running anything). Never /tmp. Never another lens's dir.
- NO `make`, no test suites (`make test`, mech, batteries, `tests/mech/run_sabotage_matrix.sh`,
  `scripts/emit_sweep.py` as a sweep), no `scripts/boxlock`/`boxqueue`/queue files or logs. EXCEPTIONS (light, all
  through a tree's own files, TMPDIR = your lens dir): `tests/harness/run.sh YOUR_OWN.rxt` (a .rxt file YOU wrote in
  your dir; `PCREC=<a compiler> RXTFLAGS='...'` select the compiler and flags, e.g. the subject harness under the
  levers, see §3); `tests/lookaround/run_product_emit.sh` run FROM a tree's root with `PCREC=<that tree>/build/
  pcrec-harness` (~20 s); `kit/core.sh TREE` (that tree's tests/core/run_core_tests.sh, ~30 s); importing ONE
  function of scripts/emit_sweep.py in python on dumps YOU crafted (e.g. `dumps_declared_delta`); the python checks
  `tests/core/start_readers_check.py ROOT`, `tests/core/harness_levers_check.py ROOT`,
  `scripts/m6read_check_sab_anchors.py` (run from a tree's root with `python3 -I`). You MAY run the prebuilt binaries
  below, `gcc -S`/`gcc -c` on single emitted files, a MODIFIED COPY of one src/ file compiled into your dir and
  swapped into a COPY of a libpcrec.a with `ar` and linked (copy the gcc lines from the Makefile, never run make),
  valgrind, `perf stat`, and the kit.
- STATIC-CHECKER PLANTS (r170/r170b): to test a checker that reads the tree (start_readers_check.py and friends),
  make a `git archive` copy of the SUBJECT under your dir, `git init` + add + commit it, plant the edit, and run the
  checker directly on that copy (some checkers read `git ls-files`/`git grep`).
- The OWNER USES THIS BOX TONIGHT: EVERY process you start runs under `nice -n 19` (the kit's wrappers already do).
  Any compile or run of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (kit/cc.sh, kit/drv.sh, kit/pc.sh do
  this; a BARE number after -m is bytes), never bare `timeout`, never detached (`&`, setsid, nohup): watchdog sums
  only the tree it started. kit/pc.sh also sets `ulimit -v`.
- ONE process at a time. Never `pkill -f`/`pgrep -f`.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite before
  reporting a byte-identity or route claim.

## 2. The subject

- CODE subject: branch `lane/u2e2b2` frozen at SUBJECT = 881a817fa8bd3c0105fca87658e1c4ff0ba85ddc.
  BASE = 8ba158a7a1b35609e3678b4cbd5b71c7b913d94a (lane/u2e2b1fix, the lane's PARENT). Review ONLY BASE..SUBJECT.
  main at the freeze = 2ae408f76 (BASE is not main; ignore main).
- The diff (exclude the denied paths, section 4):
  `git -C /home/pcrec/projects/pcrec diff 8ba158a7a 881a817fa -- . ':!docs/dev/lanes/u2e2b2_*' ':!docs/dev/lanes/wclassfix_*'`
  (tests/startset/manifests/manifest_s2_vm_forced.tsv has very long hex lines: diff it with `--stat` or `| cut -c1-200`.)
  Commit subject lines: `git -C /home/pcrec/projects/pcrec log --format='%h %s' 8ba158a7a..881a817fa` (bodies denied).
  src/: gen/emit_dfa.c (AXIS D `dfa_seeds[]` gains `primed` first, `DfaSeed.table` bool -> `emit_table` function
  column, `seed_init_line` (the shared initializer), `dfa_prime_of` (the role accessor), `prime_pool_names`,
  `prime_pool_emit` (called once in `pcrec_emit_dfa`), `seed_primed_applies`, `seed_table_primed`,
  `seed_emit_primed`, `DfaDir.prime_at`), dump/axes_dump.c (the `seed primed` row text). scripts/emit_sweep.py (the
  `--dumps-declared-new` KEY@ORDER renumbering rule). Tests: tests/lookaround/product_prime.rxt (+ .gen.py),
  tests/lookaround/run_product_emit.sh (new, a `make test-lookaround` section), tests/lib/p2gen.py (`mg` lines),
  tests/core/start_readers.tsv + start_readers_check.py (`prime` joins FIELD), tests/mech/run_sabotage_matrix.sh
  (arm `prodemit`), NEW sabotage rows S4030 S4031 S4032, tests/rxtsource pins, the startset vm-forced manifest.
  Docs: docs/spec/registry.md ¶3b, docs/design/emitter_form.md AXIS D table.
- What it claims (read it in docs/design/checkers.md AT SUBJECT, not from this paraphrase): step 2 of the [CHECKERS]
  U2e-2 build, the emitter's FIRST commit, "(a) PRIME", per REVISION 7: section "U2e-2: the emitter (REVISION 7)",
  sub-section "(a) PRIME", and the gate list items 3a, 7 and 18 (section "The gate a build lane must pass").
  `git -C /home/pcrec/projects/pcrec show 881a817fa:docs/design/checkers.md` — "(a) PRIME" is around lines 849-888,
  the gate list around 1046-1103; also 3.6 "Priming" (~434) and 3.10 "The seed sites" (~501).
  EVERYTHING new is behind the TEST-ONLY levers; the ONLY default-visible change claimed is the DECLARED
  `--list-axes` delta (`seed 1 primed` new; `seeded` 1->2, `constant` 2->3) with its AXIS_DESC text. No abi change.
  The later emitter commits (b) RESOLVE, (c) the accept value, (d) EDGE, (f) the deletion of `product-unemitted`,
  (i)/(j) are NOT in this subject: their absence is not a finding, and lever answers that need (b)/(c)/(d) (a
  lookbehind with a loop after it that needs the RESOLVE phase, a lookahead accept value, an edge accept) may be
  WRONG today by design. Before reporting a lever wrong answer, say which site ((a), or a later (b)/(c)/(d) the
  design assigns it to) the witness needs; checkers.md gate item 3a lists the witnesses by site. A wrong answer whose
  witness needs ONLY (a) is a finding; one that needs a later site is a NOTE (cite the design line).
- The levers (`--harness=product` + `--harness=product-emit`; pcrec-harness only, build/pcrec refuses them) are how
  the product DFA is reached; `--engine=dfa` FORCES it (refuses rather than falls back to the VM).
- RULINGS: read via `git -C /home/pcrec/projects/pcrec show 2ae408f76:docs/dev/decisions.md` / `:docs/dev/plan.md`
  (never the live tree). Earlier reviews on the PARENT step (may be read): docs/dev/reviews/2026-12-04-r170-u2e2b1.md,
  docs/dev/reviews/2026-12-04-closure_r170b.md (at main 2ae408f76). The owner's two directions this round must weigh,
  verbatim from the launcher:
  frame-unwind: "I'd rather not have custom gotos everywhere".
  setjmp-memory: "If you're putting another setjmp path be sure the memory management is solid."
- KNOWN BASE ISSUE (not the subject's; do not report): `make test-cpset-structure`'s [5b] FAIL on
  `bot_outside_looks` in src/opt/select_engine.c (A_WCLASS as a leaf) comes from the base; a separate lane owns it.
- House rules: docs/dev/guide/{README,coding,style,architecture,critics}.md; the owning dirs' CLAUDE.md (src/gen,
  src/core, tests/core, tests/mech, tests/lookaround, tests/lib). Owner rules: "decisions are declared first-match
  tables, one table per slot"; "a flag follows its caller effect: wrongness-risk changes get a TEST-ONLY lever".
- Trees: SUBJECT review tree (built) W=/home/pcrec/projects/pcrec/worktrees/crit-u2e2b2; BASE (clean git-archive
  build) $R/base. Each has build/{pcrec,pcrec-harness,libpcrec.a,product_check}. Baselines (coordinator):
  `kit/pc.sh subject` 792 passed / 80 notes; `run_product_emit.sh` on SUBJECT: 3 checks passed, 0 failed.

## 3. The run kit ($R/kit)

TREE names: base | subject | plant:S<ID> | subjecth | subjectp | subjectpe | baseh | basep | basepe.
- `subjecth` = SUBJECT build/pcrec-harness; `subjectp` = it with `--harness=product`; `subjectpe` = it with
  `--harness=product --harness=product-emit` (the route this subject's text is reached by); `baseh`/`basep`/`basepe`
  the same for BASE (BASE already has both levers; its product DFA has no `primed` row, so it reads the one-byte seed).
- `kit/bin.sh TREE` compiler path; `kit/tree.sh TREE` source root.
- `kit/cc.sh TREE OUTDIR 'PAT' [flags]` one compile to OUTDIR/rx.c (+ rx.h; `RX_ENGINE`, `RX_DFA_SCAN`,
  `RX_DFA_START` ... are `#define`s), nice + watchdog; prints rc, wall, diagnostic. Modules are opt-in: pass
  `--features lookaround` (or `all`). `HARN=1 kit/cc.sh plant:S<ID> ...` uses that tree's pcrec-harness (add the
  lever flags yourself then).
- `kit/drv.sh TREE OUTDIR 'PAT' SUBJECTFILE START search|match|all [flags]` compile + link a driver + run ONE entry:
  `search` = `rx_search` from START; `match` = `rx_match` anchored at START (the `_match` entry, `Job.adfa`); `all` =
  `rx_next` find-all from 0. Output: `match S E` / `nomatch` / `count N`. Example:
  `kit/drv.sh subjectpe $R/<lens>/o '(?<=ab)c' SUBJ 2 match --engine=dfa --features lookaround`.
- `kit/oracle2 FLAGS 'PAT' SUBJECTFILE [START]` libpcre2-8 10.46, SAME output format. FLAGS letters (or `-`):
  `A` anchored (compare with `match`), `g` find-all from START (pcre2test /g rules), `u` UTF, `U` UCP, `i`, `m`.
  (kit/pcre2_oracle 'PAT' FILE START is the older unanchored-only oracle.)
- `kit/pair.sh OUTDIR 'PAT' [flags]` base and subject side by side (build/pcrec): IDENTICAL / IDENTICAL-REFUSAL / DIFFER.
- `kit/sweep.sh TREE_A TREE_B facts|c POPFILE OUTDIR [flags]` per-row diff over a population (2 compiles/row).
  Populations kit/population_unique.q.tsv (6,554 rows), kit/population_look.q.tsv (1,650 lookaround rows).
  The COORDINATOR runs, as its own job: base-vs-subject C over look AND unique (default identity), basepe-vs-subjectpe
  C over look (the lever arm: these MAY move), base-vs-subject facts over look. Results: `$R/sweeps/<name>.txt` +
  `$R/sweeps/<name>/summary.tsv` (+ `diff/<row>.diff`); `$R/sweeps/DONE` when all four finish (may arrive after you
  start, ~1-2 h). Do NOT repeat them.
- `kit/facts.sh TREE 'PAT' [flags]` (`--emit-facts` prints to stdout, takes NO `-o`; FULL=1 for every row).
- `kit/pc.sh TREE` the tree's own product_check (whole case list); `kit/pc.sh TREE 'PATTERN' 'ALPHABET'
  [plain|decline|optdecline]` one pattern (read tests/core/product_check.c for its modes). product_check SIMULATES
  the machines; it is not an oracle for the emitted text.
- `kit/core.sh TREE` the tree's own core suite (TMPDIR must be your lens dir).
- `kit/mkpc.sh TREE_ROOT [LIBA]` the exact gcc line product_check is built with (use it on a COPY in your dir).
- PLANTS (built by the coordinator from each row's own SAB_FILE/SAB_BEFORE/SAB_AFTER with an exact SAB_COUNT,
  compiler + harness + libpcrec.a + product_check rebuilt from deleted binaries; each plant tree is git-initialised;
  `$R/plants/<ID>/plant.log` shows the applied edit): `plant:S4030`, `plant:S4031`, `plant:S4032` on the SUBJECT
  tree. Only the checks lens runs plants.

COMPILE BUDGET (stated once; your brief gives your share): about 3,000 runs for the whole round, the coordinator's
sweeps excluded. A CLI compile, a drv.sh run, an oracle2 call does NOT count (it is cheap), a harness .rxt run counts
one per pattern block, a product_check run, a core.sh run, a perf stat run, a valgrind run each count one.

## 4. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e2b2_*` (the lane's report and rulings; deleted from the review tree's working copy, still in git:
  never `git show` them), `docs/dev/lanes/wclassfix_*`, any file under docs/dev/reviews/ about u2e2b2, the lane
  scratch dirs /var/tmp/pcrec-pcrec/scratch/u2e2b2/ and /var/tmp/pcrec-pcrec/scratch/wclassfix/, every worktree except
  `worktrees/crit-u2e2b2`, every other round dir under /var/tmp/pcrec-pcrec/scratch, `$R/.coord/`, other lenses'
  dirs in $R; `git log` message BODIES (subject lines OK); job logs, the box queue and its logs.
- Git pathspec exclude: `':!docs/dev/lanes/u2e2b2_*' ':!docs/dev/lanes/wclassfix_*'`. Plain grep:
  `--exclude='u2e2b2_*' --exclude='wclassfix_*' --exclude-dir=.coord`.
- Your deliver file and findings file are YOURS to append to; other lanes' deliver/lanes files are inputs, never
  written.

## 5. Output (findings file ALREADY CREATED with its headings — APPEND to it)

- Append with Edit or a shell `>>`; NEVER overwrite it with Write (a subagent's whole-file Write is refused). Append
  each finding THE MOMENT you have it, one append per finding. Write a one-line "started" note under `## Findings`
  within your first 10 minutes.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, exact
  command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance /
  doc / design); effort; blast radius; file:line or §. A lever-only wrong answer is still severity `answer` (say
  "dark: lever-only"). A finding against a ruled item cites the ruling and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, WITH CASE COUNTS, and the MINIMUM/MAXIMUM witness length your pool
  reached (a 0-wrong below the witness length is not evidence).
- Last: under `## End` write the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end only after
  it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names). If lanecheck cannot run,
  say so in your final reply.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in the findings file is the delivery.
