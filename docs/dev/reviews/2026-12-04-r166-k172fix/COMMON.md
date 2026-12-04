# COMMON brief: critic round r166 k172fix (code mode, light, 2 critics)

## Scope mandate (binding)
Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and, not needed here, pcrec-bench. You are READ-ONLY on both repos:
no edits, no commits, no `make` (anywhere), no `git worktree`, no box queue (`scripts/boxqueue`, `boxlock`), never `scripts/cloudrun`.
Scratch ONLY under YOUR OWN dir /var/tmp/pcrec-pcrec/scratch/crit-k172fix/<lens>/ (never /tmp: set TMPDIR to your dir for any
script that uses mktemp). The owner uses this box: EVERY process runs under `nice -n 19` (the kit does this for you).
Kill only your own processes, by PID, with `scripts/safekill PID` (never pkill -f).

## Subject
Branch lane/k172fix = SUBJECT 312335efc29d6940b06697231ecf7608cefd6f62; BASE (the lane's parent) = b8bc11baf.
Two bug fixes (see the K172 and K173 entries in docs/dev/known_issues.md AT SUBJECT):
- K172: a `.rxt` compile passed the emit input (the only carrier of the harness levers, `PcrecHarnessOptions` in
  src/core/internal.h) only when `walk_arms` was set, so every other `--harness=` lever was silently dropped.
  Fix: `harness_any()` in cli/main.c (memcmp of the whole record against a zero record), used at the
  `pcrec_compile_defs` call in `compile_sources`.
- K173: tests/ci/cloud_kinds.sh `suite-kinds` exited 1 after printing (loop ending in a bare test).
- Witnesses: tests/compound/run_shell_checks.sh section (5) `k172row` (8 rows), tests/ci/cloud_kinds.test new rows,
  sabotage rows tests/mech/sabotages/S3974_*.sh and S3975_*.sh.
See the whole diff with:
  git -C /home/pcrec/projects/pcrec diff b8bc11baf 312335efc29d -- . ':!docs/dev/lanes/k172fix*'

## Trees (built for you; never build)
- SUBJECT review tree: /home/pcrec/projects/pcrec/worktrees/crit-k172fix (build/pcrec, build/pcrec-harness)
- BASE tree: /var/tmp/pcrec-pcrec/scratch/crit-k172fix/base (a git archive of b8bc11baf, built) = the PRE-FIX shape
- Plants: /var/tmp/pcrec-pcrec/scratch/crit-k172fix/plants/S3974/tree and .../S3975/tree (SUBJECT with that row's
  SAB_BEFORE->SAB_AFTER applied, rebuilt)
Never `cd` into a worktrees/ path (a hook blocks it): use absolute paths or `( cd X && ... )` subshells.

## Run kit: /var/tmp/pcrec-pcrec/scratch/crit-k172fix/kit/
- `run.sh TREE BIN args...`  TREE = base|subject|plant:S3974|plant:S3975, BIN = pcrec|pcrec-harness. Niced, under
  scripts/watchdog (120 s, 4g). Example:
  kit/run.sh subject pcrec-harness --harness=product --features all -o OUT/x.c FILE.rxt
- `tree.sh TREE` prints the tree root.
- `shellchecks.sh TREE OUTDIR` runs the SUBJECT's tests/compound/run_shell_checks.sh against TREE's binaries
  (TMPDIR=OUTDIR). Read its ok/bad lines and its rc.
Levers (cli/main.c `--harness=` parse): no-compound, measures=FILE, arm-reach, kit-proof, run-tie-left, no-min-width,
mfind, product, span-head=N, restore=ARM[+ARM] (arms: src/facts/walk_arms.def).
A minimal .rxt block: printf 'target rx = t\npattern %s\nname t\n' 'PAT' > f.rxt  (docs/spec/rxt_format.md).
When comparing BASE vs SUBJECT emitted C, write both under the SAME basename in two dirs (the C names its basename),
pass patterns in single quotes or via a file, and check the `Pattern:` header of any emitted file you cite.
Compile budget: stated in your lens prompt (a BASE/SUBJECT pair counts 2).

## Denylist (never read, grep or diff)
docs/dev/lanes/k172fix* (the lane's report/deliver/rulings), any docs/dev/reviews/ file on this subject, `git log` bodies
beyond subject lines, job logs, other worktrees under worktrees/ (except crit-k172fix), the box queue,
/var/tmp/pcrec-pcrec/scratch/crit-k172fix/.coord/ and the other lens's dir. Exclude them from every diff and grep
(git: `':!docs/dev/lanes/k172fix*'`; plain grep: `--exclude='k172fix*'`).
Your deliver.txt and the kit are INPUTS: never write them.
Read rulings (docs/dev/decisions.md, plan.md) via `git show 312335efc29d:path`, never the live tree.

## Output format
Your findings file ALREADY EXISTS (pre-created with headings). APPEND to it (Edit, or a shell `>>`/heredoc); never
overwrite it with Write. Append each finding the moment you have it, one append per finding, under `## Findings`
(ABOVE `## PROBED-AND-HELD`). Each finding: id `<LENS>-n`, CONFIRMED (repro: input, exact command, observed vs
expected) or SUSPECTED (what would confirm it), severity (answer/speed/size/maintenance/doc/design), effort, blast
radius, file:line. PROBED-AND-HELD: what you probed that held, with case counts. Finally append a line
`CRITIC COMPLETE` under `## End`, then run
  /home/pcrec/projects/pcrec/worktrees/crit-k172fix/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-k172fix --deliver <your deliver.txt> <lens>
It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix and re-run). Then END with a reply of at
most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the file is the delivery.
If a harness rule refuses your findings-file write, do not route around it: return the findings as your final text.
