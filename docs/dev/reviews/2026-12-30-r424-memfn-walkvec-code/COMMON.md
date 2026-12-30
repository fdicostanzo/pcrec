# COMMON brief, critic round r424 memfn-walkvec-code (CODE mode)

Read this whole file first. Then read your own lens brief (`brief_<LENS>.md` beside this file).

## Scope mandate (root CLAUDE.md; binding)
- Work touches ONLY the pcrec and pcrec-bench repositories. You are READ-ONLY on both: no edits, no commits, no `git checkout`/`git worktree`, and you NEVER run `make` or a whole suite target. Never write in /Users/claude/pcrec, in any worktree, or in /tmp; never touch /Users/fdicostanzo.
- Write ONLY under your own lens directory `/var/tmp/pcrec-claude/scratch/crit-memfn-walkvec-code/<LENS>/` (create it) and APPEND to your pre-created findings file. In every shell: `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkvec-code/<LENS>/tmp` (mkdir it first).
- Never `cd` into a tree in a compound command: use `(cd DIR && ...)` subshells, `git -C`, absolute paths. Kill only with `scripts/safekill PID` (from the review tree). Never `pkill -f`. Never read PCRE2 source.
- A compile of a GENERATED or growth family runs under `/Users/claude/pcrec/worktrees/crit-memfn-walkvec-code/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd` (never bare timeout). Per-call loops may use GNU `timeout` (bare `timeout` is GNU on this Mac).
- Do not send cloud runs (the manager has already sent cloud mechrows for all the subject's rows). Do not start anything over ~10 minutes of wall time without saying so in your file first; the box is shared.

## The subject (frozen)
- SUBJECT = `405223737` (branch lane/memfn-r64u3; full 40522373792ad428d1ac51a386356a377bd0157e). BASE = `c18bf8e29` (the lane's PARENT = origin/main at the freeze, with U2' landed).
- It is R-64 unit U3: the window search's VECTOR WALK levels behind the walk macro, as `docs/design/memfn/walk_vector.md` revision 4.1 specifies (its §6 U3 rows, §3.4 incl. §3.4.4, §0.5, §9.3). Covered: the level rows walk-vector-w32, -w16, -q16 (mask writers, kernel columns, level denies, stamps, fit test); §0.5 (b)'s bracketed `#undef NAME` / `#define NAME(params) C = <stem>wv(..)` redefinition with C18's NARROW exclusivity amendment and legs (b), (c), (d) (`tests/memfn/simd_floor_check.py`, `tests/memfn/routing_shape.py`); the abi step 121 -> 122 with its readers and spec hunks; sabotage rows S5650-S5670 and S5892-S5898 and re-aims S3004, S4500, S4501, S4503, S729, S693; the G2-WV answer unit (`memfn/tests/run_g2_wv.py`); the timing rule `docs/dev/lanes/u3time_rule.md` (DRAFT) and its job `tests/memfn/timing/u3time_job.sh` (+ its tools in that dir).
- Diff it with: `git -C /Users/claude/pcrec diff c18bf8e29 405223737 -- . ':!docs/dev/lanes/r64u3_report.md' ':!docs/dev/lanes/r64u3_evidence' ':!docs/dev/lanes/r64u3_deliver.txt' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'` (narrow it with your own paths; ALWAYS keep those excludes). Subject commit subjects: `git -C /Users/claude/pcrec log --format='%h %s' c18bf8e29..405223737` (subject lines ONLY; never bodies).
- The design (as at the SUBJECT) is copied read-only at `R/subject/walk_vector.md` (R = /var/tmp/pcrec-claude/scratch/crit-memfn-walkvec-code). Its earlier reviews that bind where the design cites them: `git -C /Users/claude/pcrec show lane/memfn-r64:docs/dev/reviews/2026-12-29-r414-memfn-walkmacro-design.md` and `...:docs/dev/reviews/2026-12-29-r415-memfn-walkmacro-code.md` (check the exact names with `git -C /Users/claude/pcrec ls-tree --name-only lane/memfn-r64 docs/dev/reviews/ | grep r41[45]`).

## THE PROMISES TO TEST (the launcher's words)
1. The DEFAULT output (no -fmemfn-simd) does not move by a byte.
2. Each deny arm restores its base bytes.
3. The vector bodies' answers equal the scalar byte loop at both layers (kit and real artifact).
4. The C18 amendment admits exactly the one pair for the site's own name and nothing wider.
5. Every new path has a row that plants it.
6. The timing rule is fit to decide KEEP or DELETE before any data.

## Rulings in force (read via `git -C /Users/claude/pcrec show c18bf8e29:docs/dev/decisions.md`, never the live tree)
- D207 (the abi number marks the INTERFACE, not the program; decisions.md:10458 at the freeze), D210 (SIMD off by default; :10494), D212 and its addenda (:10514-10526), D239 (`vector-loop`; :10899), D240 (:10906) with addendum 1 (`walk-function-default`, :10915) and addendum 2 (`walk-macro-cap-edge`, :10923).
- FREEZE NOTE (no committed record): main ACCEPTED the C18 amendment as option (P), "exactly the pair", by message to the kit (the launcher's words: "Main ACCEPTED the C18 amendment as option (P), exactly the pair, by message"). The design's own record is walk_vector.md §0.5 "Main's ruling (2026-12-29, journal ~11:15): the amendment is ACCEPTED as (P), 'the #undef/#define pair for the site's own macro exactly as rev 4's two-line rule words it, nothing wider'". decisions.md at the freeze holds no entry for it.
- The kit manager's rulings TO the lane, R-1 .. R-6: `R/subject/r64u3_rulings.md` (a read-only copy; uncommitted at the freeze; R-6 is dated after hand-back and settles the timing rule's open choices 1-3 and 5-8, choice 4 stays OPEN). Critics MAY test the subject against them.

## Trees and binaries (all built with gcc-16 by the coordinator; never rebuild)
- SUBJECT review tree: `/Users/claude/pcrec/worktrees/crit-memfn-walkvec-code` (W). `W/build/pcrec`, `W/build/pcrec-harness`, `W/build/libpcrec.a`. Read-only for you.
- BASE tree: `R/base` (a `git archive c18bf8e29`, built clean): `R/base/build/pcrec`, `.../pcrec-harness`.
- PLANTS: `R/plants/<ID>/tree` for every subject row: S5650 S5651 S5653-S5659 S5661 S5662 S5666 S5668 S5669 S5670 S5892-S5898 S3004 S4500 S4501 S4503 S729 S693. Each is the SUBJECT archive with EVERY `SAB_FILEn` edit applied at its exact SAB_COUNT (`R/plants/<ID>/plant.log`, `apply*.log`); compiler plants are rebuilt (`build.log`), test-script plants (S5670, S5894-S5898) share the SUBJECT build and differ only in the edited script. `plant.log`'s REACH line shows only the LAST line of each side's REACH output: re-run a REACH yourself before citing it. Plant ASSIGNMENT: only the CHECKS lens runs plants against suites; others may use a plant binary as an input only if their brief says so.
- Encodings/targets: `-e utf8`; `-fmemfn-simd=x86-64`, `=x86-64-v3`, `=armv8-a` (bare `-fmemfn-simd` = the host family, arm64 here). Denies: `--memfn=no-walk-vector-w32,no-walk-vector-w16,no-walk-vector-q16`, U2's `--memfn=no-walk-vector`. `--features all` is needed for module patterns; several design witnesses need `--features all,bool-ops --no-captures` (e.g. S5668's `([a-z]{2})[0-9]`).
- The Mac: plain `gcc` is Apple clang; use `gcc-16` (GNU). x86 levels compile with `clang -target x86_64-apple-macos -O2 -march=x86-64|x86-64-v3` and RUN under Rosetta (AVX2 runs here; checked). `nm`/`objdump` per arch: `objdump -d --no-show-raw-insn` (llvm) works on both.

## The run kit (R/kit/)
- `kit/run.sh emit TREE OUTDIR 'PATTERN' [pcrec args]` -> `OUTDIR/<tree>/p.c` (same basename per tree; TREE = base | subject | plant:<ID>). Compare BASE/SUBJECT C under the same basename; the abi number moves 121 -> 122, so normalise ONLY lines that name the abi (`(abi N)` in line 1, `.abi = N,`, `PCREC_*_ABI_H`) and NOTHING else.
- `kit/run.sh fa TREE ARCH SUBJECTFILE post|pre 'PATTERN' [pcrec args]` -> find-all spans of group 0 (`s e` per match, `END n`) from a real artifact, the subject placed flush against a PROT_NONE guard page after (post) or before (pre) it; ARCH a64 (gcc-16 native) | x64 | v3 (clang x86 under Rosetta). `RUN-RC 124` = hang (60 s), 138/139 = fault.
- `kit/run.sh cmp ARCH SUBJECTFILE post|pre 'PATTERN' 'SUBARGS' 'BASEARGS'` -> SAME/DIFF of SUBJECT vs BASE find-all (BASE's default artifact is today's scalar loop = the answer reference for the walk).
- `kit/mksubj.py OUT [seed] [pieces]` writes a mixed subject (ASCII, digits, punctuation, high bytes, long runs). `kit/findall.c` is the driver.
- Oracle beyond BASE: libpcre2-8 is in /opt/homebrew/lib (headers /opt/homebrew/include) if you need an independent control; python `re` for simple classes.
- Pass patterns in single quotes or via a file, and check the `Pattern:` header (line 1) of every emitted file you cite.

## Coordinator jobs (results posted in R/STATUS.md as they land; read it, do not re-run them)
- The DUAL identity sweep (`kit/idsweep.py`, output `R/jobs/idsweep.log`, movers in `R/jobs/idsweep/movers.tsv`): every distinct corpus pattern (~7,378), SUBJECT vs BASE with the abi-only normalisation, arms: default, default `-e utf8`, all-three-denies at x86-64-v3 / x86-64 / armv8-a (and utf8 at v3), q16-deny at armv8-a, w16-deny at x86-64, `--memfn=no-walk-vector` at v3 and armv8-a (all expected SAME); and informational ON arms (v3, x86-64, armv8-a, v3 with only w32 denied) whose MOVERS list is the vector-ON population. Use the movers list as your population of vector-level walk sites.
- `make test-memfn-simdfloor` and `make test-memfn-g2` at SUBJECT and at BASE (logs `R/jobs/<target>.<side>.log`). A make verdict is its `*** [...test-X] Error` lines, never a grep for FAIL.

## Budgets
- TOTAL per critic: 4,000 pcrec compiles (a BASE/SUBJECT pair counts 2) and 2 hours of wall time. Any matrix you set: state its PRODUCT beside the cap in your file before running it.

## Denylist (exclude from EVERY git diff and grep; plain grep needs `--exclude`/`--exclude-dir` per path)
`docs/dev/lanes/r64u3_report.md`, `docs/dev/lanes/r64u3_evidence/`, `docs/dev/lanes/r64u3_deliver.txt`, `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`, the lane scratch `/var/tmp/pcrec-claude/scratch/r64u3/`, every other worktree under /Users/claude/pcrec/worktrees/ except the review tree (in particular worktrees/r64u3), `R/.coord/`, git log bodies beyond subject lines, job logs other than R/jobs/, the box queue. They have been removed from W, R/base and the plant trees; do not fetch them from git. A ready plain-grep exclude: `--exclude=r64u3_report.md --exclude=r64u3_deliver.txt --exclude-dir=r64u3_evidence --exclude=journal.md --exclude=responses.md --exclude=wake.md`.
Your deliver file and `lanecheck` record are INPUTS you never edit except as the DELIVER says.

## Output format
- Your findings file `R/<LENS>/findings.md` is PRE-CREATED with headings. APPEND to it (Edit, or a shell `>>`); never overwrite it with Write. Append each finding the MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A finding against a ruled D-row cites the row and argues, or is dropped. Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`.
- `## PROBED-AND-HELD`: what you probed that held, with case counts, and the MINIMUM WITNESS LENGTH your pool reached where it matters.
- Last, under `## End`, the line `CRITIC COMPLETE <LENS>`.
- Then run `/Users/claude/pcrec/worktrees/crit-memfn-walkvec-code/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkvec-code --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkvec-code/<LENS>/deliver.txt <LENS>`; it PASSES only on `lanecheck: DONE rc=0`. Fix the form and re-run until it does.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line is the delivery. If a Write/append to your findings file is REFUSED, SendMessage your findings to the coordinator (name: the agent that launched you) at once, marked relayed.
