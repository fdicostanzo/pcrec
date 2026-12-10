# COMMON brief: critic round r159 u2c2opt (DESIGN mode, light)

## Scope mandate (binding)
Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec), and only READ it. You make NO edits to any repo file
(no git commit, no git worktree, no make in the repo or in worktrees/). Your ONLY writable places: your own
subdirectory `/var/tmp/pcrec-pcrec/scratch/crit-u2c2opt/<lens>/` and the append target named below. Never /tmp,
never $HOME, nothing else on the machine. Set `export PCREC_TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2c2opt/<lens>`
for anything you run.

## Box rules tonight (owner ruling, hold-nice)
EVERY process you run is prefixed `nice -n 19` (gcc, make, product_check, pcrec, scripts). Any run of the
k-optional-lookahead GROWTH family (or any other growth family) runs under
`nice -n 19 /home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- CMD` in the FOREGROUND, never
detached (no `&`, `setsid`, `nohup`). At most 2 parallel jobs (`make -j2`). Kill only your own processes, by PID.
Never run `make test`, the suites or the box queue.

## Subject (frozen)
- Document: docs/design/checkers.md at commit ca0a9ea62 (branch lane/u2c2opt). READ the copy:
  `R/subject/checkers.md` (read-only); the subject's diff vs main is `R/subject/subject.diff`.
  The subject is ONLY: section 3.11's new paragraph "**The ONE decline exit, mandatory and optional**" (directly
  below the 3.11 bounds table), the edited last cell of the table row "k OPTIONAL lookaheads on one epsilon path",
  and the carried-table row "CHARGE-UNTESTED, optional half" (now marked DESIGNED). The rest of checkers.md is
  context in force.
- The requirement it answers: the row's pre-subject text ("an OPTIONAL machine's over-budget exit MID-CLOSURE
  ... Needs design: the closure's own exit and what the partial view is"; trigger "before ANY row admits the
  product") and r153 CHARGE-UNTESTED / r154 DECLINE-ROW: `R/subject/r153.md`, `R/subject/r154.md` (inputs).
- BUILD tree (where the build would land) = main 603d7f3fc. A built clean review tree of it:
  `/home/pcrec/projects/pcrec/worktrees/crit-u2c2opt` (READ ONLY; build/pcrec, build/libpcrec.a exist; never
  run make there). Read code there (src/ir/dfa.c, src/opt/dfamemo.c, src/core/compile.c, select_engine.c,
  tests/core/product_check.c, tests/lib/heapcap.h ...). Any code the subject cites that does not say what the
  subject claims at the build tree is a finding.
- Rulings: read `R/subject/decisions.md` and `R/subject/plan.md` (frozen copies of main's), never the live tree.
  D109 is at decisions.md "## D109". Guides: docs/dev/guide/coding.md (§1.4 setjmp locals), architecture.md,
  critics.md, in the review tree. The paragraph's own open ruling is `build-catch` (a second setjmp).
  The MECHANISM lens alone checks quotes of rulings word for word; the others cite without re-checking.

## Run kit (`/var/tmp/pcrec-pcrec/scratch/crit-u2c2opt/kit/`, read-only for you; copy into your dir to modify)
- `kpat.sh K` prints the family pattern `(?:(?=a{1}b)|)...(?:(?=a{K}b)|)a`. Pass patterns via "$(kpat.sh K)" or
  single quotes; check what actually ran.
- `build_pc.sh TREE OUTBIN` builds TREE's tests/core/product_check.c against TREE/build/libpcrec.a (as the suite
  does). The coordinator's sanity run on the build tree: `product_check "$(kpat.sh 26)" ab decline` -> PASS
  (mandatory K7 refusal; 0.18 s, 233 MB). `product_check PAT SUBJ [plain|decline]` runs one case.
- `mk_proto.sh DEST` makes a git-archive copy of the build tree OUTSIDE the repo with `build/` seeded, for a
  prototype of the design text: edit DEST/src/..., then `(cd DEST && nice -n 19 make -j2)`, then build_pc.sh DEST.
- `PCREC_DFA_BUILD_TRACE=1` prints one stderr line per `pcrec_build_min_dfa` (site, interned, charged, minimized).
- An exit code is not evidence; read the PASS/FAIL/DECLINE lines and the trace.

## Denylist (never open, grep or diff)
docs/dev/lanes/u2c2opt* (the design lane's report/deliver/rulings), docs/dev/history/claude_md/ lane-index line
for u2c2opt, any docs/dev/reviews/ file about u2c2opt, `git log` bodies beyond subject lines, job logs, the box
queue, other worktrees (only worktrees/crit-u2c2opt is yours to read), and `.coord/` in the round dir. Exclude in
every grep: `git grep ... -- ':!docs/dev/lanes/u2c2opt*'`; plain grep: `--exclude='u2c2opt*'`.

## Output
Your findings file EXISTS already (pre-created): `/var/tmp/pcrec-pcrec/scratch/crit-u2c2opt/<lens>/findings.md`.
APPEND to it (Edit tool or `cat >>`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file
Write). Append each finding the moment you have it, one append per finding, under `## Findings` (above
`## PROBED-AND-HELD`). Finding shape: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or
SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast
radius; § or file:line. A finding against a ruled D-row cites it and argues, or drops. Fill `## PROBED-AND-HELD`
with case counts and state the largest k / witness size your probes reached. Last, under `## End`, write the
line `CRITIC COMPLETE`. Final reply at most 150 words; a failed final reply is EXPECTED for a nested agent: the
CRITIC COMPLETE line is the delivery.
