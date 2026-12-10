# COMMON — critic round predfold1132 (design), review r116

Read this whole file first. Then your own brief.

## Scope mandate (binding)

- Touch ONLY the pcrec repository (and pcrec-bench, which you have no reason to read). You are READ-ONLY:
  no edits to /home/pcrec/projects/pcrec or any worktree, no commits, no `make`, no suites, no box queue.
- Write ONLY under your own lens directory `/var/tmp/pcrec-pcrec/scratch/crit-predfold1132/<LENS>/` (it exists)
  and APPEND to your pre-created findings file there. Never write elsewhere in the round dir, never in /tmp.
- DELETIONS: delete only by ABSOLUTE path inside your own lens directory. NEVER `rm` over `$(ls glob)` or any
  glob expansion (a glob matching a directory prints bare names that resolve against the cwd: a previous round's
  coordinator deleted the main tree's root CLAUDE.md that way). Never `cd X && ...` chains (a hook blocks them);
  use absolute paths or a `(cd X && ...)` subshell.
- Your deliver file (`<LENS>/deliver.txt`) is an INPUT, never written.

## The subject (frozen)

A DESIGN fold of the predicate language (design only; no product code exists for it). Branch lane/pred-rev28,
range af66eb13a..cf2c854a4 (SUBJECT = cf2c854a467b5e89222493b916917f6000ef389d, the merge of lane/predfold1132;
BASE = af66eb13a0ebf439103fe5a5307a7f81b21aaca2, where the record's last entry is the resolve-then-insert ruling).

What the fold is REQUIRED to do (from the launcher, not from the lane):
fold three owner rulings of 2026-11-28 night: settings-counted-where-set, reference-forms, resolve-then-insert
(a new piece core/holes/resolve; core/holes/flags/in-filter restated; a `pcrec.flags.filter` warning withdrawn;
`any_case` in library defined by its body); plus two simplification units from review r115's PLAN items:
(A) GENERAL-3 + GRID-5, one defining sentence for "a level and its names" in core/labels/rule/gates;
(B) GENERAL-6, "the last placement" stated once in core/labels/flow.

Read-only copies (use these, not the live repo):
- `R/subject/` = `/var/tmp/pcrec-pcrec/scratch/crit-predfold1132/R/subject/`
  - `core.md core_details.md library.md library_details.md parked.md parked_details.md CLAUDE.md` at SUBJECT
  - `base/` the same files at BASE
  - `fold.diff` = `git diff BASE SUBJECT -- docs/design/predicates/`
  - `doc_format.md` (docs/dev/pred/doc_format.md, the documents' format)
  - `COND-FAMILY.md` = the RULINGS RECORD (docs/design/plan_row_bodies/COND-FAMILY.md at SUBJECT). Tonight's
    entries are lines 13439..13598 (from "### 2026-11-28 OWNER RULING — settings-counted-where-set" to the end);
    `record_tonight.md` is exactly those lines. Read rulings THERE, word for word, never from a paraphrase
    (including this file's). Earlier rulings are in the same file above line 13439.
  - `r115.md` = review r115 (an EARLIER review of the PREVIOUS fold). Its GENERAL-3, GRID-5 and GENERAL-6 items
    are requirements of units (A) and (B); you may read them as such.
- Pieces the fold changed (by body diff): core.md: core/model/places core/labels/rule/gates
  core/labels/rule/argument-place core/labels/rule/caller-label core/labels/rule/forwarded-place core/labels/flow
  core/labels/paths/binding-prefix core/labels/paths/warning-count core/labels/paths/call-prefix
  core/labels/paths/argument-default core/labels/paths/one-use-read core/filters/operand-context
  core/filters/complement core/holes/resolve (NEW) core/holes/flags core/holes/flags/in-filter
  core/holes/and-in-hole core/operators/bindings core/operators/bindings/label-variables
  core/operators/bindings/two-caller-names core/operators/bindings/reference core/operators/bindings/reference-call
  core/diagnostics/warnings; library.md: lib/convention/argument-labels lib/modifiers/any-case; plus their
  `_details.md` entries (see fold.diff). parked*.md unchanged.

Build commit: main HEAD 85610ad5d. There is no product code for this language; the build tree matters only for
evidence scripts. Do not read src/.

## Runnable tree and evidence

- `TREE` = `/var/tmp/pcrec-pcrec/scratch/crit-predfold1132/tree` is a SHARED NO-CHECKOUT CLONE checked out at
  SUBJECT (not a plain copy; the evidence models `git show` older commits by id through it). Denied files are
  removed from it. Never commit or edit there.
- The subject's evidence: `TREE/docs/dev/lanes/predfold1132_evidence/` (CLAUDE.md, `predfold1132_model.py`, its
  committed outputs). The model is the successor of predfix115's (which loads predfold1131's and the chain
  before it). Evidence scripts' comments are fine to read.
- Run the model LIGHT (about 9 s; skips SUCCESSOR1132) with a fresh EMPTY dir of your own:
  `mkdir -p $D && (cd TREE && PCREC_TMPDIR=$D PREDFOLD1132_LIGHT=1 PREDFOLD1132_SUCCDIR=$D timeout 600 python3 -I -B docs/dev/lanes/predfold1132_evidence/predfold1132_model.py)`
  where `$D` is an empty subdirectory of YOUR lens dir. A model's verdict is its LAST LINE
  (`predfold1132_model: N checks, F failed`); an exit code is not evidence. Do not run the full (non-LIGHT)
  successor chain: the coordinator runs it.
- Coordinator's re-run verdicts at the freeze: LIGHT run: `predfold1132_model: 9 checks, 0 failed`. The committed
  full run reads `predfold1132_model: 10 checks, 0 failed` and the committed sabotage run
  `PASS PLANTS1132: 13 plants, caught 13`; the coordinator re-ran both at the freeze: full `predfold1132_model: 10 checks, 0 failed` (SUCCESSOR1132: 3 predecessor reds, all as declared in predfold1132_succ_decl.tsv), sabotage `PASS PLANTS1132: 13 plants, caught 13`.
- The model's switches (its CLAUDE.md): `X1132[0]` turns the reference-forms front end off (the control);
  RESOLVE1132 mode "sides" is the pre-fold rule (the control); `PREDFOLD1132_SABOTAGE=sN` plants one wrong rule.
  Ask of every ORDER/SWAP/control switch you use: can it fail? A switch that reverses nothing carrying meaning
  guards nothing.
- Lint: `python3 -I scripts/pred_doc_lint.py` run in TREE: `checks passed 11412, failed 0` (two WARN L7 size
  notes).
- Oracles: python3 `re` (run every python with `-I`). libpcre2: the ctypes three-mode harness with STRING
  CALLOUTS at `TREE/docs/dev/lanes/rxmodel_evidence/pcre2h.py` (header explains WHOLE / SEARCHED / FIND-ALL and
  callouts; it RUNS the installed libpcre2-8, never reads its source: D181. Never open PCRE2 source). Import it via
  `sys.path.insert(0, TREE + "/docs/dev/lanes/rxmodel_evidence")` from a script in YOUR lens dir.
- Modes: every answer has three modes, WHOLE (the whole value), SEARCHED (first match in a subject), FIND-ALL
  (every non-overlapping hit; also the mode of a place inside `occurrences`/`contains`/`records`). A property stated
  without its mode is a finding.

## Denylist (never read, never grep into)

- `docs/dev/lanes/predfold1132_report.md` and every other `docs/dev/lanes/predfold1132_*` file EXCEPT the
  directory `docs/dev/lanes/predfold1132_evidence/`.
- The lane's git commit BODIES (subject lines only: `git log --format=%s`).
- `docs/dev/pred/journal.md`, `docs/dev/pred/wake.md`, `docs/dev/pred/to_main.md`, `docs/dev/pred/owner.md`.
- Other worktrees (`/home/pcrec/projects/pcrec/worktrees/*`), job logs, the box queue.
- The coordinator's `.coord/` directory and other lenses' directories in the round dir.
- For git greps add `':!docs/dev/lanes/predfold1132_report.md' ':!docs/dev/pred/journal.md' ':!docs/dev/pred/wake.md' ':!docs/dev/pred/to_main.md' ':!docs/dev/pred/owner.md'`;
  for plain `grep -r` add `--exclude=predfold1132_report.md --exclude=journal.md --exclude=wake.md --exclude=to_main.md --exclude=owner.md --exclude-dir=.coord`.
  Most of your work should need only `R/subject/`.

## Division of labour (one lens per root concept)

- ONLY the RULING lens verifies owner quotes word for word against the record; the others cite quotes without
  re-checking them.
- ONLY the SIMULATE lens runs printed answer lines (every printed RULED example, every mode, oracle runs, the
  HOLDS/FAILS move audit).
- ONLY the FIXIND lens greps for readers of WITHDRAWN or REVERSED rules and diffs units (A)/(B)'s new sentences
  against the sentences they replace; it also carries the general form + unlocks and sibling-of-a-family.
- ONLY the NAMEGRID lens owns name resolution: what a reference argument, a symbol's name, a path, a passed-on
  parameter may name, and the "level and its names" definition's completeness.
If you see something in another lens's root, note it in ONE line as SUSPECTED and move on.

## Pass patterns safely

Pass patterns in single quotes or via a file (shell quoting eats `\b`, `\d`). State, for every pool you run,
the MINIMUM and MAXIMUM witness length it reached: a 0/0/0 below a witness's length is not evidence.

## Output format

Your findings file `<LENS>/findings.md` is PRE-CREATED with its headings. APPEND to it (the Edit tool, or a shell
`cat >> FILE <<'EOF'`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the
file stays empty). Append each finding THE MOMENT you have it, one append per finding, under `## Findings`
(ABOVE `## PROBED-AND-HELD`).

Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected; or for a text claim,
the quoted lines with file:line in R/subject/) or SUSPECTED (what would confirm it); class: answer / design / doc /
maintenance / OWNER QUESTION; effort; blast radius; file:line or piece id. A question only the owner can settle
(a cell the rulings do not decide, a reading the manager wrote with no ruling under it that matters) is class
OWNER QUESTION: state the question in plain words with a run example; do NOT propose a fix for it. A finding
against a ruling cites the ruling's record line and argues, or drops.

Under `## PROBED-AND-HELD`, list what you probed that held, with case counts. Last line of the file:
`CRITIC COMPLETE <LENS>`. Then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1132 --deliver /var/tmp/pcrec-pcrec/scratch/crit-predfold1132/<LENS>/deliver.txt <LENS>`
(it passes only on "lanecheck: DONE rc=0"; "DONE rc=1" is a failure: fix and re-run). Your final reply: at
most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE
line in the file is the delivery. If your findings-file append is REFUSED, SendMessage your findings to the
coordinator at once, marked relayed.
