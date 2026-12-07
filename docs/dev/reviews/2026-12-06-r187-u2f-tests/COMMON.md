# COMMON brief — review r187, topic u2f-tests, mode CODE (LIGHT round, 3 critics)

## Scope mandate (read first)
- You may touch ONLY: the pcrec repo at /home/pcrec/projects/pcrec (READ-ONLY for you) and the round dir
  /var/tmp/pcrec-pcrec/scratch/crit-u2f-tests/ — and inside it ONLY your own subdirectory `<round>/<lens>/`.
  Do not touch pcrec-bench. Do not create, modify or delete files anywhere else (no home dir, no /tmp, no system).
- You are READ-ONLY on both repos. NEVER run `make` (any target). No git commands that write (commit, checkout,
  worktree, stash, reset). No edits in the review tree.
- Long or fan-out commands: `nice`, bounded (`scripts/watchdog -s WALL -m MEM -S <lens> -- cmd`; never bare timeout
  for anything that can allocate). Never `pkill -f`/`pgrep -f`. The box is shared with the owner this evening:
  keep generator runs at `-j 4` (max 8) and prefer `--only PREFIX` subsets.
- Files under docs/dev/lanes/ and your deliver.txt are INPUTS, never written.

## Subject (frozen)
- SUBJECT = 08cc6ed532ce0fd79ab3634d218984c03cb7a8ae (branch u2fd27). Lane BASE (the lane's parent) = 37d630cd5.
  The branch carries a merge of main 1087f49cc; the lane's OWN change is exactly `git diff 1087f49cc 08cc6ed53`
  (excluding denied paths below). Main at the freeze = 1087f49cc.
- Review tree (built, use it): /home/pcrec/projects/pcrec/worktrees/crit-u2f-tests  (detached at SUBJECT;
  `build/pcrec`, `build/pcrec-harness` exist). libpcre2-8.so.0 on this box is 10.46.
- The subject: tests/checkers_d27/{gen.py, lib.py, cases.py, run_checkers_d27.sh, CLAUDE.md, summary.txt,
  findings.tsv}; and its wiring: Makefile (TEST_SECTIONS member + target `test-checkers-d27`), .gitignore,
  tests/ci/cloud_test_shards.tsv (shard row), tests/CLAUDE.md, docs/testing.md section `test-checkers-d27`.
- What it is: a D27 spec-first test generator for [CHECKERS]' caller-visible promises, written by BLINDED authors
  (denied src/ and tests/) from docs/design/checkers_d27_extract.md, comparing pcrec against libpcre2 10.46
  (ctypes). ~140k cells; the committed summary.txt says 0 not holding.
- The test EXPECTATIONS in cases.py are the blinded authors' derivation from the extract. Their rule
  (tests/checkers_d27/CLAUDE.md): never edit a case to match the compiler. An expectation that does NOT follow
  from the extract's text is reportable (cite the extract sentence). The round's chief subject is the
  generator/harness code and its wiring.

## Questions every lens keeps in mind (only your own lens's question is your job)
Does it test what it claims; can it fail; does it fail loudly and promptly; does it write only where allowed;
is it bounded; is it parallel and deterministic; does the make/CI wiring hold.

## Read for context
- docs/design/checkers_d27_extract.md (the promises, P1..P12, R, S1) — at SUBJECT (the review tree's copy).
- docs/testing.md (the new section; also "The boxes", timeout rules), tests/CLAUDE.md, tests/checkers_d27/CLAUDE.md.
- Sibling D27 corpus already in make test: tests/subst/d27/ and the Makefile target `test-subst-d27`.
- docs/dev/learnings.md §3 (check design), scripts/tmpdir.sh, tests/lib/timeout_bin.sh, tests/lib/procs_default.sh,
  tests/ci/check_shards.sh, tests/ci/CLAUDE.md.
- Rulings: read decisions.md / plan.md ONLY via `git -C /home/pcrec/projects/pcrec show 1087f49cc:docs/dev/decisions.md`
  (never the live tree). Relevant: D27 (blinded tests), R5-Q1 (no stranger's make failing), the [CHECKERS] plan row
  (`git show 1087f49cc:docs/dev/plan.md | grep -n '^- \[CHECKERS\]'`, that line only).
- Ruling quoted (its record is the Makefile comment at SUBJECT): the section is a TEST_SECTIONS member, "ruled
  2026-12-06, ~1-4 min" (not opt-in).

## DENYLIST (D27 applied to review) — never open, grep or diff these
- docs/dev/lanes/u2fd27_report.md, u2fd27b_report.md, u2fwire_report.md, u2fcut_report.md, u2fextract_report.md,
  u2fwire_test_job, every docs/dev/lanes/*u2f* file (deleted from the review tree; still in git history and the
  main tree: do not read them there either).
- worktrees/u2fd27-cell/ and every other worktree except worktrees/crit-u2f-tests.
- docs/dev/dev_journal.md (all of it), docs/dev/wake.md, docs/dev/owner.md, docs/dev/reviews/ files on this subject,
  `git log` bodies beyond subject lines, job logs, the box queue (scripts/boxqueue), the round dir's `.coord/`
  and the other critics' subdirectories.
- In every git diff/grep add pathspec excludes: `':!docs/dev/lanes' ':!docs/dev/dev_journal.md'`.
  For plain grep -r: `--exclude-dir=lanes --exclude=dev_journal.md --exclude-dir=.coord`.

## Run kit (in the round dir; use it, do not build tools)
- `kit/run_gen.sh OUTDIR [BUILD_DIR] [--only PREFIX] [-j N]` — runs the review tree's gen.py niced and watchdog
  bounded, all output + scratch under OUTDIR (use a dir under YOUR lens subdir). The full run is ~20-40 s at -j 8;
  a `--only P6` run is ~3 s. BUILD_DIR defaults to the review build; pass a plant dir to run against a plant.
- `kit/mkplant.sh PLANTDIR 'SED-ON-EMITTED-C' ['SED-ON-STDERR' [EXIT_CODE]]` — makes a fake build dir whose
  `pcrec`/`pcrec-harness` run the real binary then sed-transform the emitted `-o` .c/.h, the stderr, and/or force
  the exit code. For other behaviour edit PLANTDIR/wrap.sh. Put plants under YOUR lens subdir.
  Verified: plant `'s/#define RX_ENGINE "dfa"/#define RX_ENGINE "vm"/'` with `--only P6` -> 21 cells not holding, exit 1.
- Emitted-C plants change answers only through the emitted text; a plant can also edit the matcher's C body.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of any emitted file you cite.
- Classify every plant run as RED (exit 1 with the right cells) / SILENT (exit 0, plant took effect) /
  NO-EFFECT (plant did not take: show it did, e.g. grep the emitted file in the work dir — note gen.py deletes its
  WORK dir at the end on success; inspect cells.tsv `observed` instead, or edit wrap.sh to copy).
- Budget: at most 60 generator runs per lens, each `--only` unless the question needs the whole set; full runs
  at most 5 per lens.

## Output format
- Your findings file ALREADY EXISTS (pre-created): `<round>/<lens>/findings.md` with headings `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit tool or a shell `>>`/heredoc insert); NEVER overwrite it with
  Write (the harness refuses a subagent's whole-file Write). Findings go under `## Findings`, ABOVE
  `## PROBED-AND-HELD`. Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n` (CHECK-n / WIRE-n / EXTRACT-n); CONFIRMED (with a repro: input, command, observed vs
  expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design);
  effort; blast radius; file:line or §. A finding against a ruled D-row cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- Last: under `## End` write the line `CRITIC COMPLETE`, then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2f-tests --deliver <round>/<lens>/deliver.txt <lens>`
  and end only when it prints "lanecheck: DONE rc=0" (rc=1 = a form failure: fix and re-run).
- If a findings-file write is REFUSED, SendMessage your findings to the coordinator at once, marked relayed.
- Your final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no
  escalation: the CRITIC COMPLETE line in the findings file is the delivery.
