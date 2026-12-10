# COMMON brief -- critic round r163 u2c2fix (code, fix-up, LIGHT)

## Scope mandate (binding)
Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and, if ever needed, pcrec-bench. You are READ-ONLY on both:
no edits, no commits, no `make`, no suites (`make test`, mech, run_*.sh batteries), no box queue (`scripts/boxqueue`,
`scripts/boxlock`): the box is LOADED and under an owner hold-nice. Scratch ONLY under YOUR OWN dir
`/var/tmp/pcrec-pcrec/scratch/crit-u2c2fix/<lens>/` (never /tmp). Every process you start runs under `nice -n 19`;
every pcrec compile of a growth/generated family runs under
`/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit's pc.sh does this), never detached
(no setsid, no `&`, no nohup). Kill only your own processes, by PID (`scripts/safekill PID`), never pkill -f.
Write notes with a QUOTED heredoc (<<'EOF') so backticks never execute. Never `cd` in a compound command (a hook
blocks it): use absolute paths, `git -C`, or a `( cd X && ... )` subshell.

## Subject
- SUBJECT = lane/u2c2fix at 4bf5d6080bd1661977c52891016346f8d5e82914 (a FIX-UP of r160's FIX-NOW list).
- BASE = REVIEWED = lane/u2c2 at 0acf42a4677618aa50dad0a371462c0b5d9ab395 (reviewed by r160). Review ONLY 0acf42a46..SUBJECT.
  The range contains a docs-only merge of main (d7af55666) which brought in the r160 review itself; the lane's own
  commits are 6eebaf833, 724cbd3b6, 6b6562728, efe54e76d, 4bf5d6080 (subject lines only; do not read commit bodies).
- Diff command (USE THIS EXCLUDE on every git diff/grep):
  `git -C /home/pcrec/projects/pcrec diff 0acf42a46 4bf5d6080 -- . ':!docs/dev/lanes/u2c2*'`
  src/ changes: src/core/{arena.c,frame.c,internal.h,compile.c,CLAUDE.md}, src/ir/{dfa.c,CLAUDE.md}, src/gen/emit_dfa.c,
  src/facts/{facts.c,facts.h}, src/parse/CLAUDE.md. tests: tests/core/{scope_check.c,product_check.c,alloc_check.c,
  run_core_tests.sh}, tests/codegen/run_anchored_match.sh, sabotage rows S3797/S3798/S3834/S3836/S3837/S3838 changed and
  S3854..S3862 new. docs: decisions.md (D109 addendum), docs/design/checkers.md §3.11, docs/testing.md.
- INPUTS you SHOULD read: the r160 review that this subject fixes, INCLUDING its "Manager rulings" and "Fix-lane
  questions" sections: /home/pcrec/projects/pcrec/docs/dev/reviews/2026-12-03-r160-u2c2code.md (and its dir
  2026-12-03-r160-u2c2code/ for the r160 critics' texts). Rulings files: read decisions.md and plan.md AT THE FREEZE via
  `git -C /home/pcrec/projects/pcrec show 4bf5d6080:docs/dev/decisions.md` (main was a82269ef7 at the freeze).
- Owner quotes (2026-12-03), verbatim; the REGISTRY lens is the ONE lens that checks the subject's copies word for word:
  (1) "If you're putting another setjmp path be sure the memory management is solid."
  (2) "Can we standardize the policy like (illustrative not proscribed) the target knows to unwrap the arenas to that point. I'd rather not have custom gotos everywhere"
- FREEZE NOTE: frame.c's arena-top comment says the row's precondition "is proved by reading in
  docs/dev/lanes/u2c2fix_report.md". That report is DENIED to you. Re-derive the precondition yourself; the proof's
  absence from the committed tree may itself be a doc finding.

## Trees and the run kit (all built; NEVER rebuild them; never run make)
Kit dir: /var/tmp/pcrec-pcrec/scratch/crit-u2c2fix/kit/. Tree selectors (kit/tree.sh):
- `subject`  = the review worktree /home/pcrec/projects/pcrec/worktrees/crit-u2c2fix (build/pcrec, build/libpcrec.a). Read source here.
- `reviewed` = 0acf42a46 (r160's tree, clean build): to tell a fix's move from the original change's.
- `poison`   = SUBJECT + ASan(+LSan) + a coordinator POISON patch in `pcrec_arena_top` (src/core/arena.c): at every
               arena-top mark the current block is CLOSED, so every allocation after the mark goes into a NEW block,
               and the release frees it. Any read/write of arena memory above a decline mark after the landing is an
               ASan heap-use-after-free. Binary: trees/poison/build-asan/pcrec. Default ASAN_OPTIONS in pc.sh:
               detect_leaks=1:quarantine_size_mb=1024.
- `trace`    = SUBJECT built -DPCREC_CAND_TRACE (the trace-only rows cand-eval, comp-reading). Trace lines go to
               STDERR and are long: redirect 2> a file.
- `plant:<ID>` for ID in S3836 S3837 S3838 S3854 S3855 S3856 S3857 S3858 S3859 S3860 S3861 S3862: SUBJECT with that
               sabotage row's edit applied (exact SAB_COUNT verified), compiler + libpcrec.a rebuilt. PLANTS BELONG TO
               THE REGISTRY LENS ONLY.
Tools:
- `kit/pc.sh SEL LABEL -- <pcrec args>`: runs that tree's pcrec under watchdog (120 s, 4 GB), niced.
  e.g. `kit/pc.sh poison memory -- -p rx -o OUT.c --pattern '[ab]*a[ab]{12}c'` (a default-reachable optional
  state-cap decline). `--emit-facts` prints to stdout (no -o) and runs the FIT_FORCE_NEXT force loop.
  `--engine=dfa|vm|auto` picks the engine. `build/pcrec --help` lists flags.
- `kit/unit.sh SEL CHECK.c OUTBIN`: builds tests/core/CHECK.c (scope_check.c, product_check.c, alloc_check.c) of that
  tree against that tree's libpcrec.a (poison: with ASan; product_check: -ldl + heapcap wraps). Run the binary under
  `scripts/watchdog -s 300 -m 4g -S <lens> --`; for product_check on a NON-poison tree also `ulimit -v 2000000` in a
  subshell. scope_check prints PASS/FAIL lines; SUBJECT = 48 PASS.
- valgrind is installed (`valgrind --leak-check=full --error-exitcode=9`); run it on `subject` binaries, niced, under watchdog
  with -s 600.
- Patterns: pass in SINGLE QUOTES or via a file; check the `Pattern:` header of any emitted file you cite.
- Budget: at most 400 pcrec compiles per critic in total (a BASE/SUBJECT pair counts 2); any sweep you run is shown
  as a product INSIDE that cap.
- `scripts/lanecheck` PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure).

## Denylist (D27 applied to review) -- never open, grep or diff these
- docs/dev/lanes/u2c2* (every u2c2, u2c2opt, u2c2fix report, deliver and rulings file; already deleted from the review
  worktree, but present in the main tree and in git history: exclude with ':!docs/dev/lanes/u2c2*' in every git command,
  and `--exclude='u2c2*'` on plain grep -r over docs/dev/lanes).
- every other worktree under /home/pcrec/projects/pcrec/worktrees/ except crit-u2c2fix (u2e, u2c2fix, u2c3, u2d, ...).
- /var/tmp/pcrec-pcrec/scratch/crit-u2c2fix/.coord/ (coordinator notes) and other critics' lens dirs.
- git log BODIES (subject lines only), job logs, the box queue, scratch dirs of other lanes.
- Your own deliver file is an INPUT: never write it.

## Output format
Your findings file ALREADY EXISTS (pre-created with headings). APPEND to it (Edit tool, or a shell `cat >> FILE <<'EOF'`);
NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
Append each finding THE MOMENT you have it, one append per finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`):
- id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would confirm it);
  severity (answer / memory-safety / speed / size / maintenance / doc / design); effort; blast radius; file:line or §.
- A finding against a ruled item (the r160 "Manager rulings") cites the ruling and argues, or drops.
Under `## PROBED-AND-HELD` list what you probed that held, WITH case counts; state the minimum/maximum witness size your
probes reached. Last, under `## End`, write the line `CRITIC COMPLETE`.
Then run: `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2c2fix --deliver <your deliver file> <lens>`
and end only when it prints "lanecheck: DONE rc=0". Final reply: at most 150 words. A failed final reply is EXPECTED
for a nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery. If a findings-file
append is REFUSED, SendMessage your findings to the coordinator at once (marked relayed).
