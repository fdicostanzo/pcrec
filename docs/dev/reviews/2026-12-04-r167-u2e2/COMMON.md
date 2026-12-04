# COMMON brief: critic round u2e2 (DESIGN mode), review r167

You are ONE read-only critic in an adversarial DESIGN review on pcrec (an ahead-of-time PCRE-to-C regex compiler).
R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2. Read this file fully, then your brief `$R/<lens>/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed here). NO edits to either repo:
  no Write/Edit/sed -i/git command that changes any file, index, branch or worktree there. You are READ-ONLY there.
- Scratch ONLY under your own `$R/<lens>/` (make `$R/<lens>/tmp`; `export TMPDIR=$R/<lens>/tmp
  PCREC_TMPDIR=$R/<lens>/tmp LENS=<lens>` before running anything). Never /tmp. Never another lens's dir.
- NO `make`, no test suites (`make test`, `tests/**/run_*.sh`, mech, `scripts/emit_sweep.py`, cloudrun), no
  `scripts/boxlock`/`boxqueue`/queue files or logs. You MAY run the prebuilt binaries below and the kit; `gcc` on
  single emitted files (and HAND-EDITED copies of them in your dir); a single gcc build of a MODIFIED COPY of
  tests/core/product_check.c (in your dir; kit/mkpc.sh has the flags) against a prebuilt libpcrec.a; a MODIFIED COPY
  of one src/ file compiled into your dir and swapped into a COPY of libpcrec.a with `ar`, then linked (read the gcc
  lines in the Makefile; never run make); `perf stat`; `/usr/bin/time`.
- The OWNER USES THIS BOX: EVERY process runs under `nice -n 19` (the kit's wrappers do this), builds included.
  Any compile or product_check run of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (kit/cc.sh, kit/pc.sh do this; a bare
  number after -m is BYTES), never bare `timeout`, never detached (`&`, setsid, nohup). ONE process at a time.
  Probes on SINGLE patterns.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- Never `pkill -f`/`pgrep -f`.

## 2. The subject

- DESIGN subject: `docs/design/checkers.md` REVISION 5 on branch `lane/u2e2design` (frozen at
  44b448dd687e8467cf837620a12fee145511af82; the doc's commit e7e8b1871faebc52d9f5f116be455a84714ad365).
  READ-ONLY COPY: `$R/R/subject/checkers.md`. Your scope: the REVISION 5 header (line 9) and the section
  "## U2e-2: the emitter (REVISION 5 ...)" (lines 783-1033), plus the two carried-table rows it changed (the
  PROJECTION-NONMONOTONE row line 771, the U2e-2 row line 776). The rev-5 diff vs main: `$R/R/subject/rev5_diff_vs_main.diff`.
  Earlier sections (§3.2, §3.6 priming, §3.9 reverse/RESOLVE, §3.10 seed sites, §3.11 bounds) are CONTEXT the
  section relies on; they were reviewed in earlier rounds (r126..r165).
- The unit's REQUIREMENTS: the U2e-2 row (line 776; items (a)-(j)) and the r164/r165 "Manager rulings"
  (`$R/R/subject/2026-12-04-r164-u2ecode.md` lines 66-75, `$R/R/subject/2026-12-04-r165-u2stack.md` lines ~150-156).
- BUILD TREE (the commit a build would land on): main HEAD 300be5e2850e7e96be41ebced796c7f247a347f1. The design's
  runs say "base b8bc11baf"; main..b8bc11baf differs only in a ledger file (no src/tests/cli/lib change), so every
  cite must hold at main HEAD; a cited site that does not is a finding.
- Review tree (built): W=/home/pcrec/projects/pcrec/worktrees/crit-u2e2 (main HEAD; build/{pcrec,pcrec-harness,
  libpcrec.a,product_check}). Read code there (`grep -n` with absolute paths) or with `git -C /home/pcrec/projects/pcrec
  show 300be5e28:path`.
- SCRATCH TREE `nodecline` ($R/nodecline): a git-archive of main HEAD with exactly ONE line deleted, the
  `{ "product-unemitted", forces_product_unemitted, true },` row of `analyses[]` (src/opt/select_engine.c:525): the
  design's E-1 scratch shape. Under the lever its product machines reach TODAY's emitter (expected wrong answers:
  that is E-1's premise). Built: $R/nodecline/build/{pcrec-harness,libpcrec.a,product_check}.
- THE LEVER: `build/pcrec-harness --harness=product` (pcrec-harness only; build/pcrec refuses it). Lever-off
  compiles are today's default.

## 3. Rulings in force (quote; do not re-litigate except by argued finding)

- RULINGS FILES: read decisions.md / plan.md / known_issues.md as of the freeze: `$R/R/subject/{decisions,plan,
  known_issues}.md` (main 300be5e28), never the live tree.
- The manager's rulings on the design's three open items (made 2026-12-04 by message to this round; FREEZE NOTE:
  no file record at the freeze), IN FORCE:
  - **projection-first: ACCEPTED** (the projection fix lands first, as the design's first build unit, R1).
  - **dist-fact-fail**: "the product_check FAIL on `ab(?=cd)$|abcd` (dist_accepts 1 while a nonzero adist reads 0)
    is a defect in landed code: it gets a known_issues entry and is the build lane's first binding check."
  - **k172-order**: "K172 is fixed separately (lane/k172fix, one gate over the whole harness options struct, merging
    soon); the design's one-lever-table item (h) builds on top of that and later supersedes it." (The K172 fix lane's
    review is docs/dev/reviews/2026-12-04-r166-k172fix.md; branch lane/k172fix, NOT on main at the freeze.)
- r158 (compile/emit cost within 1% on default builds), r164 R-3/R-5/R-7/R-14/R-15, r165 R-4/R-11: in the files above.
- Owner quote used by the design: frame-unwind, "I'd rather not have custom gotos everywhere" (record: decisions.md
  and the r160 review). The AGGREGATION lens alone verifies owner quotes word for word; others cite without re-checking.
- Memory-style rules the owner holds: "decisions are declared first-match tables, one table per slot"; "general
  mechanisms, not special cases"; "a flag follows its caller effect: wrongness-risk changes get a TEST-ONLY lever".
- House rules: docs/dev/guide/{coding,style,architecture,critics}.md; the owning dirs' CLAUDE.md (src/ir, src/opt,
  src/gen, src/parse, src/core, cli).

## 4. The run kit ($R/kit; TREE names: main | nodecline | mainp | nodeclinep; the p forms carry the lever)

- `kit/cc.sh TREE OUTDIR 'PAT' [pcrec flags]` one compile to OUTDIR/gen.c (+gen.h), nice + watchdog; prints rc, wall,
  `RX_ENGINE`/`RX_ENGINE_WHY` and stderr. Adds `--features lookaround,assertions` unless FEATS=... is set.
- `kit/run.sh TREE OUTDIR 'PAT' 'SUBJECT' [STARTPOS] [-- pcrec flags]` compile + link with tests/backrefs/bref_batch.c
  + run ONE `_search` cell from STARTPOS + libpcre2's answer beside it. SUBJECT goes through printf '%b'.
  Sanity (coordinator, at the freeze): `nodeclinep '(?<=ab)c' abcabc 0` -> pcrec `5 6`, pcre2 `2 3` (E-1 holds);
  `nodeclinep 'bar(?=baz)' barbaz` -> `3 6` vs `0 3`; `nodeclinep '(?<=ab)c+' abcc` -> nomatch vs `2 4`;
  `mainp '(?<=ab)c'` -> RX_ENGINE "vm" with the product-unemitted WHY.
  `_match`, `__retry` and find-all are NOT driven by run.sh: write your own small driver in your dir (read
  bref_batch.c and docs/spec/match_api.md) or use a `.rxt` file with `pcrec-harness` (read docs/spec/rxt_format.md).
- `kit/pc.sh TREE ['PATTERN' 'ALPHABET']` the tree's product_check (no args: the whole case list, long; one pattern:
  PATTERN over subjects generated from ALPHABET). `PCREC_DFA_BUILD_TRACE=1` prints one DFABUILD line per build.
  Sanity: `kit/pc.sh main 'ab(?=cd)$|abcd' abcd` -> 12 passed, 1 failed (E-5 / dist-fact-fail holds).
- `kit/pcre2_oracle 'PAT' SUBJECTFILE START` libpcre2 10.46, BYTE mode.
- `kit/mkpc.sh TREE_ROOT` the exact gcc line product_check is built with (use it on a COPY in your dir).
- `kit/bin.sh TREE`, `kit/tree.sh TREE` (paths).
- `pcrec-harness --list-axes` prints the axes dump (E-6). `--emit-facts` prints to stdout and takes no `-o`.

COMPILE BUDGET (stated once): about 2,000 runs for the whole round. A CLI compile, a product_check run, a gcc link,
a perf stat run each count as one. Your brief states your share; a probe matrix states its PRODUCT beside the cap.
STATE THE MINIMUM AND MAXIMUM WITNESS LENGTH your pool reached in PROBED-AND-HELD.

## 5. Drill topics are assigned to ONE lens each (do not duplicate another lens's topic)

- premise: the E-0..E-6 runs and every "today the tree does X" sentence; PROJECTION's cause and exactness.
- identity: default byte identity of every item and remodel R1-R6; compile/emit cost; complexity (O(n^2)) of new loops.
- checks: the gate items 1-9, every PLANT (gate item 7, (i)'s eight deletion plants, (j)'s pin), the binding checks;
  and HAND-EXECUTION of the design's emitted-C sketches (a)-(d) with every kept guard. ONLY checks builds plants.
- aggregation: one home per question, second mechanisms, hand lists, gotos; the record-site and start-reader
  censuses BY ROLE; owner-quote verification; rulings relied on.
- unlocks: sibling-of-a-family and general form + unlocks (with triggers).

## 6. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e2design*` (the lane's report, deliver and rulings files; ALSO on the branch: never
  `git show lane/u2e2design:docs/dev/lanes/...`), the lane's scratch `/var/tmp/pcrec-pcrec/scratch/u2e2design/`,
  every worktree except `worktrees/crit-u2e2` (in particular worktrees/u2e2design), every other round dir under
  /var/tmp/pcrec-pcrec/scratch except your own `$R/<lens>/`, `$R/.coord/`, other lenses' dirs in $R, `git log`
  message BODIES (subject lines OK), job logs, the box queue and its logs, docs/dev/reviews/*r167*.
- Git pathspec exclude: `':!docs/dev/lanes/u2e2design*'`. Plain grep: `--exclude='u2e2design*' --exclude-dir=.coord`.
- Your deliver file and findings file are YOURS to append to; deliver/lanes files elsewhere are inputs, never written.

## 7. Output (findings file ALREADY CREATED with its headings: APPEND to it)

- Append with Edit or a shell `>>`; NEVER overwrite it with Write (a subagent's whole-file Write is refused). Append
  each finding THE MOMENT you have it, one append per finding. Write a one-line "started" note under `## Findings`
  within your first 10 minutes.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, exact
  command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance /
  doc / design); effort; blast radius; checkers.md line or section, code file:line. An answer finding here means
  "a build of the design AS WRITTEN would answer wrong" (say whether under the lever only or by default). A finding
  against a ruled item cites the ruling and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, WITH CASE COUNTS, min/max witness length.
- Last: under `## End` write the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end only after
  it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in the findings file is the delivery. If a harness rule refuses your findings-file append, do
  not route around it: return the findings as your final text.
