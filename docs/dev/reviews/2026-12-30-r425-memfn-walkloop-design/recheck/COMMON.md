# COMMON: critic round memfn-walkloop-recheck (design RE-CHECK of review r425; filed as an addendum to r425)

## Scope mandate (binding)
Work touches ONLY the pcrec and pcrec-bench repositories, and you are READ-ONLY in both. Write ONLY under your own
directory `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/recheck/` (scratch, built variants, outputs) and
append to your findings file. Never write in /Users/claude/pcrec, its worktrees, or /tmp; never touch /Users/fdicostanzo.
Start every shell with `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/recheck/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/recheck`
(mkdir it first). Never `cd` into worktrees/ in a compound command (a hook blocks it; use absolute paths, `git -C`, or a
`( cd X && .. )` subshell). Run NO `make`, no suite, no lane. Kill only with `/Users/claude/pcrec/scripts/safekill PID`.
Never read PCRE2 source. The Mac suite lock `/Users/claude/pcrec/worktrees/.mac-suite.lock` is NOT yours: never take it.
Any pcrec compile of a generated or growth family runs under
`/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S recheck -- ...`. Pass patterns in single quotes or from a file, and
check the `Pattern:` header of every emitted file you cite.

Compile budget: at most 4,000 invocations in total (pcrec + every C compiler call + every run), shown as products
inside it (for example `91 sets x 256 bytes` is a pure-Python loop and costs 0; `40 rows x 3 cells = 120`).

## The subject (frozen)
- `docs/design/memfn/walk_loop.md` REV 2 at commit `47fad13cc` on lane/memfn-r67 (the branch MOVES under a build lane;
  read only the frozen copies). Read-only copies: `R/subject/walk_loop_rev2.md`, rev 1 `R/subject/walk_loop_rev1.md`,
  and the diff rev 1 -> rev 2 `R/subject/rev1_to_rev2.diff` (all paths relative to the round dir
  `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/`).
- The review tree: `/Users/claude/pcrec/worktrees/crit-memfn-walkloop-recheck` = 47fad13cc (its `src/`, `memfn/src/`,
  `tests/` are origin/main a8c7020f0's code: the branch only adds docs). `build/pcrec` and `build/pcrec-harness` are
  BUILT there with gcc-16 (read and run them; never rebuild in the tree). The base is origin/main a8c7020f0 (the local
  `main` is behind it).
- Rev 2's evidence (re-run by its lane, all throwaway prototypes made BY TEXT): in the review tree,
  `docs/dev/lanes/r67rev2_evidence/` (census2.py stage 1, stage2b.py the full census, fold2.py the static fold scan,
  u3place.py the place lint and controls, the .out files, movers.tsv, emit/). Rev 1's: `docs/dev/lanes/r67design_evidence/`.
  These scripts default to other lanes' paths (`/Users/claude/pcrec/worktrees/r67design`, `/var/tmp/.../r67rev2`). To run
  one, COPY it into your own dir and point it with env/args (census2.py reads `R67_TREE` / `R67_PCREC`; set
  `R67_TREE=/Users/claude/pcrec/worktrees/crit-memfn-walkloop-recheck`). Never run one with its defaults (they would
  write into another lane's scratch).
- The coordinator re-ran stage 1 (census2.py) at the review tree: `R/rerun/stage1.out`, per-row texts in `R/rerun/pop/<id>/` (a.c = default, r.c = rev 2 text). Status of coordinator jobs: `STATUS.txt`.

## What r425 found and what was ruled (the INPUT of a re-check; you are not blind to it)
- r425 (rev 1's review): `R/r425/review.md` (its findings LOOP-1..LOOP-12, its RULINGS section at the end),
  `R/r425/loop.md` (the critic's file), `R/r425/verify.md`.
- The rulings TO the lanes: `R/rulings.md` (R-1..R-6, R-D252, R-D252b). Quoted here because they bind:
  - R-2 (3), main: "walk-loop-u3-pair: ACCEPTED, only for a _WL name the SIMD-off text defines plus a byte copy of that
    text's own #else line, outside function bodies. The check must refuse a pair that is not such a copy."
  - R-4: table walks keep today's text; R-67's DONE-WHEN is loopwhy part 2 on main's frozen list ALONE.
  - R-5: list and rule frozen on origin lane/r67list c36d60faf (copies below; sha256 checked by the coordinator: both match).
  - R-D252 (owner, standing rule D252): "kit can output a macro set that works differently on different compilers but the
    output shouldn't depend on the compiler, it should be the same agnostic to compiler." (1) No option, probe or
    environment read names a compiler, in pcrec or in the kit. (2) Sizes, stamps, listings and refusals read the WHOLE
    text, all arms, never one arm. (3) Matches are equal under every arm. (4) A check of (1) and (2) lands with the first
    such row, which is R-67.
  - R-D252b (owner): "It can still say "#if clang". I just don't want kit using a compiler in its decision tables". No
    row, condition, cost or limit in the kit's tables names a compiler or carries one value per compiler; a row picks a
    FORM from the site's FACTS alone, and the form's own MACRO holds the #if; the D252 check adds: no compiler's name in
    any table of the kit. R-67: confirm its row reads facts only, and that the #if is only in the WL macro.
  - R-6 (kit manager): rev 2 is ACCEPTED for the build (a lane is building it NOW); walk-loop-bittest = YES, in the gcc arm
    of WL only; d252-desc = YES (re-word targets.def's descriptions; spec hunk if printed to a caller).
- Main's frozen rule and list (read-only copies, `R/rule/`): `r67time_rule.md`, `fresh3.tsv` (190 rows), `verdict3.py`,
  `texts3.py`, `check.txt`, `fresh3.py`, and `loopwhy_rule.md`.
- r425's own kit (read-only; reuse, do not write there): `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-design/loop/`
  holds `gdriver.c` (two-sided guard-page find-all driver), `exdriver.c` (exhaustive short strings at every start),
  `fold.py`/`fold2`, and more. The U3 tree r425 built (lane/memfn-r64u3 f3584b24e, gcc-16, `build/pcrec` present):
  `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-design/u3tree` (read and run only).

## The Mac
gcc-16 is GNU gcc 16 (arm64 only). Plain `gcc` is Apple clang. x86 is `/usr/bin/clang -target x86_64-apple-macos`
(compile and objdump; x86 binaries run under Rosetta). There is no x86 gcc on the Mac.

## Denylist (never open, never grep into, exclude from every grep and git diff)
`docs/dev/lanes/r67rev2_report.md`, `docs/dev/lanes/r67design_report.md`, every `*_deliver.txt` except your own,
`memfn/docs/journal.md`, `memfn/docs/responses.md`, every `wake.md`, the scratch dirs of r67rev2, r67design and r67u1
(`/var/tmp/pcrec-claude/scratch/r67rev2`, `.../r67design`, `.../r67u1`), every other worktree under
/Users/claude/pcrec/worktrees/ except the review tree, `git log` bodies beyond subject lines, the box queue and job logs,
and the round dir's `.coord/`. In the review tree these files were deleted; in `git -C /Users/claude/pcrec` greps add
`':!docs/dev/lanes/r67rev2_report.md' ':!docs/dev/lanes/r67design_report.md' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!*wake.md' ':!*_deliver.txt'`.
Rulings files (decisions.md, plan.md, memfn/docs/requests.md) are read with `git -C /Users/claude/pcrec show 47fad13cc:PATH`
(or the review tree's copy), never the live tree.

## Output
Your findings file EXISTS already (pre-created with its headings): APPEND to it (Edit, or a shell `>>`), never
overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding
the moment you have it, one append per finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`, never under it).
Each finding: id `RECHECK-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would
confirm it); severity (answer / speed / size / maintenance / doc / design / build-blocking); effort; blast radius;
the § of rev 2 (and file:line of code where it applies). A finding against a ruled item (R-n, D-row) cites it and argues,
or drops. Also fill `## r425 by id` (one line per LOOP-1..LOOP-12: ANSWERED / PARTLY / NOT, with the § and one reason)
and `## PROBED-AND-HELD` (with case counts and the MINIMUM/MAXIMUM witness sizes your pools reached). Write the line
`CRITIC COMPLETE` last, under `## End`. Then run
`/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/recheck_deliver.txt recheck`
until it prints `lanecheck: DONE rc=0` (rc=1 is a failure). Your final reply (at most 150 words) may fail to reach the
coordinator: that is expected for a nested agent; the file and its CRITIC COMPLETE line are the delivery.

URGENT findings: a build lane is coding rev 2 NOW. The moment you CONFIRM a finding that would change what the build
writes (the text, the predicate, the U3 check, the D252 check, a sabotage row's net), append it AND SendMessage the
coordinator (`to: "crit-memfn-walkloop-recheck"`) one line naming its id. Do not message anyone else.
