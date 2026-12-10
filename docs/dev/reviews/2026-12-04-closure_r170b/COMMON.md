# COMMON — closure check r170b (topic u2e2b1c), CODE mode, ONE critic

## Scope mandate (binding)
Work ONLY inside /home/pcrec/projects/pcrec (read-only) and your own scratch dir
/var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c/memclose/ (write there ONLY; never /tmp; never the repo; never another repo,
never $HOME). You are a READ-ONLY critic: never edit either tree, never commit, never run `make` or any suite
(`make`, run_core_tests.sh, mech, batteries). EVERYTHING you run is under `nice -n 19` (the owner uses the box
tonight); every pcrec compile through the kit (it wraps scripts/watchdog). Kill nothing except by PID via
scripts/safekill, and only your own processes.

## Subject
- SUBJECT: branch lane/u2e2b1fix at 8ba158a7a1b35609e3678b4cbd5b71c7b913d94a — the FIX lane for review r170.
  Review tree (built): /home/pcrec/projects/pcrec/worktrees/crit-u2e2b1c (build/pcrec, build/pcrec-harness,
  build/product_check).
- BASE: e59931999 (the reviewed tree d9786acc8 + a merge touching only tests/mech rows and a lane report;
  src/ cli/ lib/ tests/core/ are BYTE-IDENTICAL to the reviewed tree d9786acc8). Built clean at
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c/base.
- The REQUIREMENT this check closes: docs/dev/reviews/2026-12-04-r170-u2e2b1.md (on main: its findings AND its
  "Manager rulings" section), and the r170 critic texts in docs/dev/reviews/2026-12-04-r170-u2e2b1/ (memstruct.md
  is yours). These are INPUTS.
- Read code with `git -C /home/pcrec/projects/pcrec show 8ba158a7a:PATH` / `git diff e59931999 8ba158a7a -- PATH`,
  or the review tree's files.
- Owner directions quoted verbatim (from the ruling record): frame-unwind — "I'd rather not have custom gotos
  everywhere"; setjmp-memory — the house form for heap use across a `pcrec_ctx_fail` longjmp is a Scope on the
  arena (docs/dev/guide/coding.md 1.6; r170's ruling 1 names "a Scope on `&cx->arena`, the house form").
- Guide: docs/dev/guide/README.md, coding.md (read the sections you cite).

## Kit (/var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c/kit/)
- `bin.sh TREE` -> compiler path (TREE = base | subject | subjecth | baseh | subjectp | basep).
- `cc.sh TREE OUTDIR 'PAT' [flags]` one compile (watchdog-wrapped); `pair.sh OUTDIR 'PAT' [flags]` base vs
  subject, prints IDENTICAL/DIFFER. Pass patterns in single quotes or a file.
- `vg.sh BIN TAG 'PAT' [flags]` valgrind one compile (writes under memclose/vg/TAG).
- `pc.sh TREE [PATTERN ALPHABET [mode]]` runs the tree's product_check (set PC_WALL if slow). Valgrind on
  product_check: `nice -n 19 valgrind --leak-check=full $(kit/tree.sh subject)/build/product_check ...` under
  `scripts/watchdog -s 900 -m 6g`.
- Compile budget: 400 compiles total (a pair = 2; a valgrind run = 1).
- The coordinator runs the plant/sweep evidence; do NOT build plants or run sweeps.

## Denylist (never read, never grep into; exclude from EVERY git diff/grep)
- docs/dev/lanes/u2e2b1fix_*, docs/dev/lanes/u2e2b1_*, docs/dev/lanes/rxtfix3_* (pathspec
  `':!docs/dev/lanes/u2e2b1fix_*' ':!docs/dev/lanes/u2e2b1_*' ':!docs/dev/lanes/rxtfix3_*'`; plain grep:
  `--exclude='u2e2b1fix_*' --exclude='u2e2b1_*' --exclude='rxtfix3_*'`)
- /var/tmp/pcrec-pcrec/scratch/u2e2b1fix/, /var/tmp/pcrec-pcrec/scratch/u2e2b1/
- /var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c/.coord/ and the previous round's .coord/
- `git log` bodies beyond subject lines; job logs; the box queue; other worktrees.

## Output
Your file /var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c/memclose/findings.md is PRE-CREATED with headings. APPEND to
it (Edit or shell `>>`), never overwrite it with Write. Append each item's verdict the moment you have it, one
append per item. Per r170 finding id: CLOSED / OPEN / REGRESSED with evidence (file:line at 8ba158a7a, the
command and observed output). New findings only if they block closure: id `MEMCLOSE-n`, CONFIRMED (repro) or
SUSPECTED, severity, file:line. Findings go under `## Verdicts` / `## New findings`, ABOVE
`## PROBED-AND-HELD` (with case counts). Write `CRITIC COMPLETE` under `## End` last. Final reply at most 150
words; a failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line is the delivery.
Before ending run: `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c
--deliver /var/tmp/pcrec-pcrec/scratch/crit-u2e2b1c/memclose/deliver.txt memclose` and end only on
"lanecheck: DONE rc=0". The deliver file is an INPUT, never written.
