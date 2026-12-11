# COMMON — critic round r206 memfn-winbuild (code mode)

Round dir R = `/var/tmp/pcrec-claude/scratch/crit-memfn-winbuild/` (the round's temp root).

## Scope mandate (binding; restate it to any subagent you launch, though you should launch none)

- You may READ only the pcrec repository (/Users/claude/pcrec) and pcrec-bench. You EDIT NEITHER.
- You write ONLY under your own lens directory `R/<lens>/` and append to your findings file `R/<lens>.md`.
  Nothing anywhere else on this machine (no home dir, no /tmp, no other repo).
- You are READ-ONLY: never run `make`, a test suite, mech, a gate, `run_g2_*.sh`, or `scripts/boxqueue`/`boxlock`.
  You MAY run: the round kit (below), `build/pcrec` on single patterns, `gcc-16 -fsyntax-only`/`-S` on a COPY of a
  file in your dir, python checkers on a COPY of a tree you place in your own lens dir, `git -C ... show/grep/diff/log`.
- Never `cd` into a worktrees/ path in a chained command (a hook blocks it): use absolute paths, `git -C`, or a
  `(cd X && ...)` subshell.
- Bound any command that could hang with `gtimeout` (GNU timeout on this Mac).

## Subject (frozen)

- SUBJECT = `c77bb7fd6` (branch lane/memfn-winsplit; a merge of the lane over origin/main `edac5b629`).
- BASE = `edac5b629` (= merge-base with origin/main; the merge's main parent). The lane's own commits: C0b and
  U1..U24 over `8e1df8187` (`git -C /Users/claude/pcrec log --oneline 8e1df8187..f08232f4d`, subject lines only).
- The net change to review: `git -C /Users/claude/pcrec diff edac5b629 c77bb7fd6 -- <paths> ':!docs/dev/lanes' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!docs/dev/reviews'`
  ALWAYS with those exclusions (see the denylist).
- What it is: the memfn kit's window-family split. memfn/src/window.c (4,672 lines) becomes 22 files
  (`window_*.c`, `kit_pos.c`, `kit_pick.c`, `kit_kb.c`) plus the private header `memfn/src/window.h`; kit.h
  changes; ~58 tests/mech/sabotages rows, G2 runner plants, tests/memfn/purity_rows.tsv, decider_census.{py,tsv},
  rows_check.py, run_purity_reach.sh and run_finder.sh are re-aimed at the new files.
- THE CLAIMED PROPERTY: ZERO emitted-byte movers (a pure move/refactor, answer- and byte-identical at every commit).
- Design of record: `docs/design/memfn/window_split.md` rev 2.2, read at the SUBJECT
  (`git -C /Users/claude/pcrec show c77bb7fd6:docs/design/memfn/window_split.md`), with its instruments in
  `docs/design/memfn/window_split/` (own CLAUDE.md). Its §1 GOALS are ranked and measurable; review against them.

## Rulings in force (quoted; the D-row is at `c77bb7fd6:docs/dev/decisions.md`, heading `## D204`)

- D204 (owner, 2026-11-24, verbatim): (1) "Split: how do you plan to split? If you anticipate this file growing,
  splitting out once rather then multiple times would be best. I'd rather have many small concisely defined files
  than larger sprawling ones". (2) "Split: yes on trigger but once you do split, make it count. Consider where
  reasonable the interface of the file. If there is a table and functions that search it specifically, they belong
  together in that file. Then the public names are just those functions."
- R-50 build go (owner, verbatim): "winsplit-build-go: yes" (`c77bb7fd6:memfn/docs/requests.md`, `## R-50`). The go
  covers rev 2.2 "as designed, the seven shape choices unchanged".
- D207 (2026-12-09) may matter for any byte move you find: a kit byte move is an abi event only if it moves
  interface/scaffolding bytes. The subject claims NO byte move at all, so any move is a finding.
- Read ruling files via `git -C /Users/claude/pcrec show c77bb7fd6:<path>`, never the live tree.
- The guide you review against: `docs/dev/guide/coding.md`, `style.md`, `architecture.md`, `critics.md`; the kit's
  own rules: `memfn/CLAUDE.md`, `memfn/src/CLAUDE.md` (read them at the subject).
- Only the D204 lens verifies owner quotes word for word against the record; the others cite them.

## Trees and the run kit (built; do not rebuild)

- SUBJECT review tree (built, gcc-16): `/Users/claude/pcrec/worktrees/crit-memfn-winbuild/` (`build/pcrec`).
- BASE tree (git archive of edac5b629, built): `R/base/` (`R/base/build/pcrec`).
- Plants: for EACH of the 58 mech rows the subject changes (`R/kit/moved_rows.txt`), a planted compiler built from
  the row's OWN text on each side: `R/plants/<ROWID>/base/pcrec` (the row as it reads at BASE, applied to BASE) and
  `R/plants/<ROWID>/subject/pcrec` (the row as it reads at SUBJECT, applied to SUBJECT). Every SAB_FILE/SAB_FILE2 edit
  applied through the tree's own `tests/mech/lib/replace.py` with the row's SAB_COUNT; `rc` file beside each =
  BUILT | APPLY-FAILED | BUILD-FAILED; `apply.log`/`build.log` beside. `R/plants/NONE/{base,subject}/pcrec` are
  the unplanted binaries. The build logs: `R/.coord` is DENIED, so read status from each `rc` file.
- `R/kit/run.sh TREE OUT -- <pcrec args>`: TREE = base | subject | plant:<ROWID>:base | plant:<ROWID>:subject;
  writes the emitted C to OUT, prints rc. Runs from the tree's root so `-I` paths resolve.
- `R/kit/plant_compare.sh ROWID PATFILE OUTDIR -- <pcrec args>`: per pattern (one per line in PATFILE, raw),
  compiles with 4 binaries and prints `PB_vs_PS` (base plant vs subject plant: SAME expected for a pure move),
  `PB_vs_NB`/`PS_vs_NS` (does the plant MOVE the output at all on that side: the reach), and the 4 rcs. 4 compiles
  per pattern. Default args `--features all -p rxa`.
- Regimes, each checked with one compile: default; `-e utf8`; `-fmemfn-simd=x86-64`; `-fmemfn-simd=x86-64-v3`
  (emit only on this aarch64 Mac; the C is x86 text, you cannot run it). Always pass `--features all`.
- Compare BASE/SUBJECT emitted C under the SAME basename (use `-o -` or the same file name in two dirs).
- Pass patterns in single quotes or via a file; check the `Pattern:` header of any emitted file you cite.
- Box: Franks-MacBook-Pro, aarch64, 10 cores, `gcc-16` is GNU gcc (plain `gcc` is clang). No box queue here.
  Linux-only gate arms are OUT OF SCOPE.
- COMPILE BUDGET: 2,000 pcrec compiles for the whole round; check-adequacy 1,600 of them (e.g. 58 rows x
  6 patterns x 4 binaries = 1,392), D204 lens 400. A sweep is a product inside your cap; state it before running.

## Denylist (never open, grep or diff these; exclude them from EVERY git diff/grep you run)

- `docs/dev/lanes/winfin*`, `docs/dev/lanes/winbuild*`, `docs/dev/lanes/c0a*`, `docs/dev/lanes/wsplitd*`,
  `docs/dev/lanes/plantfix*`, `docs/dev/lanes/tt6fix*` — simplest: exclude all of `docs/dev/lanes/`.
- `memfn/docs/journal.md`, `memfn/docs/responses.md`.
- `docs/dev/reviews/*memfn-winsplit*` and their sibling dirs (r95/r98/r99), `docs/dev/reviews/*memfn-archrev*`
  (r91-r93) — simplest: exclude all of `docs/dev/reviews/`.
- The worktrees `winfin`, `winbuild`, `memfn-winsplit`, `memfn-wsplit`, `c0a`, `wsplitd*`, and every other worktree
  except `worktrees/crit-memfn-winbuild`; `/var/tmp/pcrec-claude/scratch/winfin/` and any other lane scratch.
- `git log` bodies beyond the subject lines; job logs; the box queue.
- `R/pw/` (the plant build workspaces: never touch) and `R/.coord/` (coordinator notes) and every other lens's directory and findings file.
- Plain-grep exclude string: `--exclude-dir=lanes --exclude-dir=reviews --exclude=journal.md --exclude=responses.md`;
  git pathspec: `':!docs/dev/lanes' ':!docs/dev/reviews' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md'`.
- The design doc's §R2.x/§13 cite reviews r95/r98/r99 by id; read the design's text, do not open the reviews.

## Output format

- Your findings file `R/<lens>.md` is PRE-CREATED with its headings. APPEND to it (Edit, or a shell `>>`); never
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding THE MOMENT you have it, one append per finding:
  `### <LENS>-n — <title>` then: CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what
  would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius;
  file:line or §. A finding against a ruled D-row cites it and argues, or drops.
- End with the `## PROBED-AND-HELD` section (what you checked that held, with case counts), state the MINIMUM
  WITNESS your probes reached where relevant, then the line `CRITIC COMPLETE`.
- Then run `scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-winbuild --deliver R/<lens>.deliver <lens>`
  (from /Users/claude/pcrec, absolute paths) until it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your file append is REFUSED, SendMessage your findings to
  the coordinator at once, marked relayed.
