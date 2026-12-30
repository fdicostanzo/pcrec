# COMMON: critic round memfn-walkloop-code (r426, CODE review of R-67 unit U1)

## Scope mandate (binding)
Work touches ONLY the pcrec and pcrec-bench repositories, and you are READ-ONLY in both. Write ONLY under your own
directory `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code/loop/` (scratch, outputs, plant copies) and append to
your findings file. Never write in /Users/claude/pcrec, its worktrees, or /tmp; never touch /Users/fdicostanzo.
Start every shell with `mkdir -p /var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code/loop/tmp; export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code/loop/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code/loop`.
Never `cd` into worktrees/ in a compound command (a hook blocks it; use absolute paths, `git -C`, or `( cd X && .. )`).
Run NO `make`, no suite, no lane, no mech matrix. Kill only with `/Users/claude/pcrec/scripts/safekill PID`. Never read
PCRE2 source. The Mac suite lock `/Users/claude/pcrec/worktrees/.mac-suite.lock` is NOT yours: never take it (single
compiles and short loops need none). Any pcrec compile of a generated or growth family runs under
`/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S loop -- ...`. Pass patterns in single quotes or from a file, and
check the `Pattern:` header of every emitted file you cite. In zsh quote `"${REF}:path"`.

Compile budget: at most 4,000 invocations in total (pcrec + every C compiler call + every run), each matrix shown as a
product inside it (e.g. `40 patterns x 2 trees x 3 compilers = 240`).

## The subject (frozen)
- Branch lane/memfn-r67. CODE tip `fefe435e8` (the commit the night timing job times, its N_SHA); branch tip
  `4c57fae73` (adds only test-side edits: simd_floor_check.py, run_recursion_identity.sh, cli.md, CLAUDE.md, and the
  job's N_SHA line). BASE = `a8c7020f0` (origin/main at the lane's merge; the lane's code starts at 7bc3ad695).
- Review tree (SUBJECT, fefe435e8): `/Users/claude/pcrec/worktrees/crit-memfn-walkloop-code`, built with gcc-16:
  `build/pcrec`, `build/pcrec-harness`. BASE tree: `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code/base`
  (a `git archive` of a8c7020f0), built the same way. Read and run both; never rebuild them. If `build/pcrec` is not
  there yet, read the code first and poll every 5 min (`ls`) up to 2 h; the coordinator is waiting for the box lock.
  The coordinator's job status is in `STATUS.txt` in the round dir.
- The diff: `R/subject.diff` (BASE..fefe435e8, lane reports and CI shard tables cut), the kit part alone `R/kit_src.diff`.
  The code: `memfn/src/window_find.c` (wl_stop_byte, wl_bits, wl_stop, wf_loop_call, wf_loop_define, the loopslot
  branch in wf_find_expr and wf_find_define), `memfn/src/window_ren.c` (loop_walk_holds, ren_loop[], wf_looptable, the
  kit_walk of it in wf_find_decide), `window.h`, `window_text.c` (names), `window_efind.c`, `options.def` (walk-loop).
- The design: `docs/design/memfn/walk_loop.md` rev 2(.1) in the review tree (§2 the text, §2.2 the contract, §2.5 the
  bit test, §3 where it applies, §6 answers, §9 pins, §10a D252). Rulings to the lane: `R/rulings.md` (R-1..R-11,
  R-D252, R-D252b). D249, D252 and R-67 are in `docs/dev/decisions.md` / `memfn/docs/requests.md`: read them with
  `git -C /Users/claude/pcrec show a75e7dc30:PATH` (origin/main now), never the live tree.
- The lane's tools (read and run copies, writing only in your dir): `tests/memfn/timing/r67_census.py`,
  `tests/memfn/timing/r67_gdriver.c` (the two-sided guard-page find-all driver), `tests/memfn/wrap_shape_check.py
  --form walk-loop`, `tests/memfn/walkloop_mixed.rxt`, `tests/memfn/compiler_agnostic_check.py`.

## The Mac
gcc-16 is GNU gcc 16 (arm64 only): it takes the gcc arm `#if defined(__GNUC__) && !defined(__clang__)`. Plain `gcc` and
`clang` are Apple clang: they take the `#else` arm. x86 is `/usr/bin/clang -target x86_64-apple-macos` (x86 binaries
run under Rosetta). To force an arm, edit ONLY that `#if` line in the emitted file to `#if 1` / `#if 0` (never `-U`).
A pcrec compile: `build/pcrec -p rx --features all --no-captures -o OUT.c --pattern 'PAT'` (add `--emit-main` for a
runnable program, `--memfn=no-walk-loop` for today's text, `-fmemfn-simd=TARGET` for a target row,
`--list-cpu-targets` lists them, `-e utf8` for UTF-8). Compare BASE/SUBJECT texts under the SAME basename in two dirs.
Oracle: python3 `re` on bytes (ASCII tier); libpcre2 is not needed for this question.

## Denylist (never open, never grep into, exclude from every grep and git diff)
`docs/dev/lanes/r67u1_report.md`, `docs/dev/lanes/r67rev2_report.md`, `docs/dev/lanes/r67design_report.md`, every
`*_deliver.txt` except your own, `memfn/docs/journal.md`, `memfn/docs/responses.md`, every `wake.md`, the scratch dirs
`/var/tmp/pcrec-claude/scratch/r67u1/`, `.../r67rev2`, `.../r67design`, every other worktree under
/Users/claude/pcrec/worktrees/ except the review tree, `git log` bodies beyond subject lines, the box queue and job
logs, and the round dir's `.coord/`. In the review tree the denied files were deleted; in `git -C /Users/claude/pcrec`
greps and diffs add `':!docs/dev/lanes/*_report.md' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!*wake.md' ':!*_deliver.txt'`.

## Output
Your findings file EXISTS already (pre-created with its headings): APPEND to it (Edit, or a shell `>>`), never
overwrite it with Write. Append each finding the moment you have it, one append per finding, under `## Findings`
(ABOVE `## PROBED-AND-HELD`). Each finding: id `LOOP-n`; CONFIRMED (with a repro: input, command, observed vs
expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design);
effort; blast radius; file:line. A finding against a ruled item (R-n, D-row) cites it and argues, or drops. Fill
`## PROBED-AND-HELD` with case counts and the MINIMUM/MAXIMUM subject lengths your pools reached. Write `CRITIC
COMPLETE` last, under `## End`. Then run
`/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-code/loop_deliver.txt loop`
until it prints `lanecheck: DONE rc=0`. Your final reply (at most 150 words) may not reach the coordinator: the file
and its CRITIC COMPLETE line are the delivery.

URGENT: a timing job may run TONIGHT on fefe435e8's text. The moment you CONFIRM a finding that would change the
TIMED TEXT (the gcc arm, WT, WL's use, which sites get it) or the MATCHES, append it AND SendMessage the coordinator
(`to: "crit-memfn-walkloop-code"`) one line naming its id. Message nobody else.
