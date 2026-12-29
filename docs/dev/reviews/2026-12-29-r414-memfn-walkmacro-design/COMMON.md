# COMMON brief, critic round r414 `memfn-walkmacro-design` (DESIGN mode)

You are a READ-ONLY critic. Read this whole file first, then your lens brief.

## Scope mandate (root CLAUDE.md MANDATE; binding)
- Work touches ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench (/Users/claude/pcrec-bench), READ-ONLY. You edit NEITHER repo. Never touch /Users/fdicostanzo.
- Your scratch goes ONLY under your own lens dir `/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design/<lens>/`. Never let a command's output land in /Users/claude/pcrec or in /tmp.
- In EVERY shell: `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design/<lens>/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design/<lens>` (mkdir the tmp first).
- Never `cd` into worktrees/ in a compound command: use `(cd X && ...)` subshells, `git -C`, absolute paths. Never run `make`. Kill only with `/Users/claude/pcrec/scripts/safekill PID`; never pkill -f / pgrep -f.
- Any pcrec compile of a GENERATED or growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`. Bare `timeout` (GNU on this Mac) is fine for single compiles.
- PCRE2 source is not needed; if it were, it is read only through a pcre2-reader agent (do not spawn one; report the question).
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## The subject (frozen)
- Design: `docs/design/memfn/walk_vector.md` REVISION 4 on branch lane/memfn-r64rev4, tip 554f8e0a63c9, last touched by 0c31380d47d3. READ THE FROZEN COPY: `R/subject/walk_vector.md` (all `R/` paths are under /var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design/). The rev 4 material is §0 (whole) and the passages marked "rev 4" in §§1-11. Rev 3.1 text kept "for the record" is context, not the subject.
- What rev 4 answers: D240 addendum 1 (`R/subject/decisions.md`, the D240 block starting near line 10906) and "R-64: `walk-function-default` ANSWERED" (`R/subject/requests.md`, near line 1373). Both are copies of origin/main 3a139fb2d and are in force.
- The lane's rulings file `R/subject/r64rev4_rulings.md` (R-1, R-2: the kit manager's rulings to the lane, relayed from main). R-2 makes the C18 exclusivity amendment a PROPOSAL for main to rule, narrow by intent: review it as a PROPOSED CONTRACT CHANGE.
- Also in force, from main by message (their only record is denied; quoted verbatim):
  1. "A loop macro reads its arguments on EVERY turn, not once, so the rule is: every argument is a plain variable name, never an expression, and rev 4 says so and checks it."
  2. "token equality holds only if the body does not put parentheses round its parameters ... With plain names as arguments you can leave them out; if you keep them, the first check compares with those parentheses removed, or the census alone decides. Your choice, stated in rev 4."
- Sabotage ids S5671-S5674 in the design are the lane's placeholders; ids are main's to assign. Treat them as unnumbered rows (cite them by the design's placeholder only for location).
- Plans/rulings: read only the copies in R/subject/ (or `git -C /Users/claude/pcrec show 3a139fb2d:PATH`), never the live tree.

## Trees and code
- BUILD TREE (where a build would land): origin/main 3a139fb2d, checked out at `/Users/claude/pcrec/worktrees/crit-memfn-walkmacro-design` and BUILT with gcc-16 (`build/pcrec`, `build/pcrec-harness`, `build/libpcrec.a`). Use `build/pcrec` there for every compile. Do not build.
- U2's code (the rejected predecessor, the function default; rev 4 builds U2' ON its branch): lane/memfn-r64u2, code d0382ee93 with fixes to 2ec23723d. Its base is 794c3c778, an ancestor of 3a139fb2d; `memfn/src` is identical between 794c3c778 and 3a139fb2d. Read with `git -C /Users/claude/pcrec diff 794c3c778 2ec23723d -- memfn/src src tests scripts` or `git show 2ec23723d:PATH`. There is no built U2 binary; you do not need one.
- Mac facts: plain `gcc` is Apple clang; `gcc-16` is GNU gcc 16 for arm64; `clang` is Apple clang 21; objdump is LLVM's. x86 gcc 15.2 / x86 clang are NOT on this Mac: say so where a cell needs them, do not substitute.
- `--emit-facts` prints to stdout and takes no `-o`.

## Evidence (re-run by the coordinator before briefing)
- The lane's evidence, read-only copy: `R/evidence/docs/dev/lanes/r64rev4_evidence/` (macro_proto.py, von_proto.py, paren_control.py, their outputs, sample/). Usage lines are in each script's docstring. The coordinator's re-run outputs (same scripts, this build tree) are under `rerun/` in the round dir: `rerun/macro_proto.out`, `rerun/paren.out`, `rerun/von.out`, per-pattern work dirs `rerun/mac/<id>/` and `rerun/von/<id>/`. Its verdicts: see `rerun/VERDICT.txt` (written when the re-run finishes; if absent, it is still running). A model's EXIT CODE is not evidence: read its last lines.
- U2's evidence (readable, for reference): `R/u2tip/docs/dev/lanes/u2time_evidence/` (x86/verdict.txt = the timing verdict; mac_census.tsv/summary), `R/u2tip/docs/dev/lanes/u2cause_evidence/` (x86/verdict.txt = the cause verdict), `R/u2tip/tests/memfn/timing/` (u2time_pop.tsv, the 606-row census population, and u2time_census.py etc.).
- Earlier R-64 evidence dirs the subject cites (r64des_evidence, r64des2_evidence, r64cut_evidence, r64rev3_evidence, r64rev31_evidence) are readable on the branch: `git -C /Users/claude/pcrec show 554f8e0a6:docs/dev/lanes/<dir>/<file>`.

## DENYLIST (never open, grep or diff these; exclude them from every git diff / grep)
- `docs/dev/lanes/r64rev4_report.md`, `docs/dev/lanes/r64rev4_deliver.txt`, and every other `docs/dev/lanes/*_report.md` / `*_deliver.txt` of the R-64/U2 lanes (names starting r64, u2, u25). Their `*_evidence/` dirs are readable.
- `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`.
- ALL of `docs/dev/reviews/` (you need no review file).
- `/var/tmp/pcrec-claude/scratch/u2page/`; other worktrees under /Users/claude/pcrec/worktrees/ except the build tree named above; the box queue; job logs; `git log` bodies beyond subject lines.
- The round dir's `.coord/` and other lenses' dirs.
- Git pathspec excludes: `':!docs/dev/reviews' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md' ':!docs/dev/lanes/*_report.md' ':!docs/dev/lanes/*_deliver.txt'`. Plain grep -r: `--exclude-dir=reviews --exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude='*_report.md' --exclude='*_deliver.txt' --exclude-dir=worktrees`.
- Your findings file and deliver file are yours; the lane's deliver/report files are INPUTS you may not read, never write anything into the repo.

## Budgets
- Compile budget per critic, unless your lens brief says otherwise: 600 calls total (a pcrec compile, a gcc/clang compile or preprocess, an objdump each count 1; a BASE/variant compare pair counts 2). State the product of any matrix before running it.
- The Mac suite lock is held by the coordinator for this round; you may use up to 4 parallel jobs.
- Aim to finish in about 45-60 minutes.

## Output (REQUIRED shape)
- Your findings file ALREADY EXISTS (pre-created with headings): `<lens>/findings.md`. APPEND to it (Edit, or a shell `cat >>`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's § (cite sections, never spec LINE numbers; never `plan.md:N`). A finding against a ruled D-row cites it and argues, or drops.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with case counts. State the MINIMUM WITNESS size your probes reached where relevant.
- Last: write the line `CRITIC COMPLETE` under `## End`, then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design/<lens>/deliver.txt <lens>`; it PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line in the file is the delivery. If your findings-file write is REFUSED, SendMessage your findings to the coordinator at once (marked relayed), or return them as your final text; do not route around the refusal.

## Assignments across lenses (do not duplicate)
- Owner and main QUOTES are verified word for word by the RULING lens only; others cite them.
- PLANTS (sabotage rows as text mutations, mutation of the lint and the argument rule) belong to the CHECKS lens only.
- The scaled machine-code census over the 606-row population belongs to the SIMULATE lens only.
- The reader list (who reads the artifact text the macro moves) belongs to the READERS lens only; others cite §0.7.
