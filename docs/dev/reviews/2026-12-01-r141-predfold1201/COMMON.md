# COMMON brief — critic round r141 predfold1201 (design mode)

Read this whole file first, then your own lens brief.

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories, and in practice READ-ONLY: no edits, no commits, no branches in
  either repo. Write ONLY under your own lens directory `/var/tmp/pcrec-pcrec/scratch/crit-predfold1201/<lens>/`
  (create it) and append to your own findings file. Nothing in /tmp, nothing in $HOME.
- Never `make`, never a box-queue job (`scripts/boxqueue`, `boxlock`), never `rm -rf`. Runs are single-process
  `python3 -I` scripts under `timeout` (e.g. `timeout 600 python3 -I ...`). libpcre2 only as a LIBRARY: ctypes via
  `R/tree/docs/dev/lanes/rxmodel_evidence/pcre2h.py` (import it with `sys.path.insert`), or python3 `re`.
- Do not read `/var/tmp/pcrec-pcrec/scratch/crit-predfold1201/.coord/` (coordinator notes) or other lenses' dirs.

## Subject (frozen)
Branch lane/pred-rev28 at commit **c491d5601** (the predicate-language design documents; design only, no code).
- Read-only copies in `R/subject/` (paths below are relative to `/var/tmp/pcrec-pcrec/scratch/crit-predfold1201/`):
  `core.md`, `core_details.md`, `library.md`, `library_details.md`, `parked.md`, `parked_details.md`
  (from docs/design/predicates/), `building_blocks.md` (docs/dev/pred/), `doc_format.md` (the documents' format).
- The diff of the fold: `R/subject/fold.diff` (baf904335 = the documents before the fold .. c491d5601), split as
  `fold_phase1_meaning.diff` (baf904335..aaf73756e: lane predfold1201, the meaning fold: r117 items, one-scope-rule,
  case-flag-by-spelling, case marks fixed/free/weak, a restrictions piece under options, building blocks, parked
  pieces) and `fold_phase2_respell.diff` (aaf73756e..c491d5601: lane predrespell1201, the respell of every printed
  program to the 2026-12-01 syntax and naming rulings, review r138's fold, the new pieces
  `core/spellings/syntax-summary` and `core/spellings/placeholders`, and the "A loop that can match empty"
  correction).
- A runnable read-only tree: `R/tree/` is a shared git clone, HEAD detached at c491d5601, with `docs/` and `scripts/`
  checked out and the denied files removed. Run evidence scripts FROM `R/tree` (they read ../../.. relative paths and
  `git show` older commits through this clone). Do not edit it; put outputs in your lens dir. A model's SUCCDIR env
  must be an EMPTY dir under your lens dir.
- Doc format and lint: `R/subject/doc_format.md`; `python3 -I scripts/pred_doc_lint.py` run from `R/tree`.
- The base files (core.md, library.md, parked.md) are the definition; the `_details.md` partners are the reasoning
  record. The respell lane states it respelled the BASE files only and left the details files in the old spellings as
  "the reasoning record" (its evidence CLAUDE.md, `R/tree/docs/dev/lanes/predrespell1201_evidence/CLAUDE.md`).

## The rulings (the ONLY source of rulings)
`R/subject/COND-FAMILY.md` = docs/design/plan_row_bodies/COND-FAMILY.md at c491d5601, the record of the owner's
words. The fold's range is the entry at **line 13639** ("2026-11-30 MANAGER — review r117 ...") through the end of
the file (last entry at line 14776, "2026-12-01 MANAGER — correction: a loop that can match empty ..."); 79 entries.
Read each entry WHOLE. Entry kinds: OWNER RULING (rules), OWNER PROPOSAL / LEAN / IDEA / OBSERVATION / DISCUSSION /
QUESTION (do NOT rule unless a later RULING adopts them), MANAGER entries ("no owner words": the manager's
dispositions, readings and corrections — a reading must be marked as the manager's wherever it is applied).
Earlier entries (before line 13639) are the rulings already in force before this fold; they may be cited.
Also allowed as requirements (what was ruled to be folded): `R/subject/r117_dispositions_RULED.md` and
`R/subject/r138_dispositions_RULED.md` (the "Dispositions RULED" sections of reviews r117 and r138, nothing else of
those reviews).
Main's tree at the freeze (for any cite into main's docs): main HEAD 3858b18f6; read main files with
`git -C /home/pcrec/projects/pcrec show 3858b18f6:PATH`, never the live tree. Its last plan.md commit filed
[PRED-CLI-OPTIONS] (an owner requirement relayed by the predicate manager: command line and source, the stricter
wins).

Quote checking: the two RULING lenses verify owner quotes word for word, each for the record entries in its own range;
every other lens cites quotes without re-checking them.

## Evidence (committed; re-run by the coordinator at the freeze)
- `docs/dev/lanes/predfold1201_evidence/` (meaning fold) and `docs/dev/lanes/predrespell1201_evidence/` (respell);
  read each dir's CLAUDE.md for the run commands. Earlier evidence dirs (`predfold*_evidence`, `predspec*_evidence`,
  `predfix*_evidence`, `rxmodel_evidence`) may be read and run.
- Re-run verdicts at the freeze (a model's verdict is its LAST LINE; an exit code is NOT evidence):
  - `predrespell1201_model.py` (full): `predrespell1201_model: 6 checks, 0 failed`.
  - `predfold1201_model.py` light: `predfold1201_model: 3 checks, 0 failed`; full (its SUCCESSOR1201 runs the
    successor chain): `predfold1201_model: 4 checks, 1 failed (SUCCESSOR1201)`.
  - `census.py 9fb6eec59`: output identical to the committed `census.out`.
  - `predfold1201_evidence/blocks/blocks_check.py --root .`: `blocks_check: 8 checks, 2 failed; plants 8/8 caught; FAILURE`.
  - `pred_doc_lint.py`: `checks passed 12213, failed 0`.
- A red DECLARED in a successor declaration file (`*_succ_decl.tsv`) is a fact to check, not a pass.
- Each model has a sabotage switch (`PREDFOLD1201_SABOTAGE=sN`, `PREDRESPELL1201_SABOTAGE=sN`). Ask whether each
  plant reverses something that carries meaning; a plant that reverses nothing meaningful guards nothing.
- Every python regex model is a HAND TRANSLATION; libpcre2 10.46 via pcre2h.py is the oracle for PCRE behaviour.

## Denylist (excluded from EVERY read, grep and diff; for plain grep use the --exclude strings below)
- `docs/dev/lanes/predfold1201_report.md`, `docs/dev/lanes/predrespell1201_report.md`
- the lanes' rulings files `docs/dev/lanes/predfold1201_rulings.md`, `docs/dev/lanes/predrespell1201_rulings.md`
  (and any copy in a worktree)
- `docs/dev/pred/journal.md`, `docs/dev/pred/wake.md`, `docs/dev/pred/owner.md`
- `docs/dev/reviews/2026-12-01-r138-predsyntax.md` and dir `docs/dev/reviews/2026-12-01-r138-predsyntax/`,
  `docs/dev/reviews/2026-11-30-r117-predconsist.md` and dir `docs/dev/reviews/2026-11-30-r117-predconsist/`
  (only their RULED sections, copied in R/subject, are allowed)
- `git log` bodies beyond subject lines; job logs; the box queue; other worktrees (`/home/pcrec/projects/pcrec/worktrees/*`)
- this round's `.coord/` and other lenses' directories.
These are removed from `R/tree`. If you grep the main repo instead, add
`':!docs/dev/lanes/predfold1201_report.md' ':!docs/dev/lanes/predrespell1201_report.md' ':!docs/dev/pred/journal.md' ':!docs/dev/pred/wake.md' ':!docs/dev/pred/owner.md' ':!docs/dev/reviews/2026-12-01-r138-predsyntax*' ':!docs/dev/reviews/2026-11-30-r117-predconsist*' ':!worktrees'`
to every git grep / git diff, and for plain grep
`--exclude=predfold1201_report.md --exclude=predrespell1201_report.md --exclude=journal.md --exclude=wake.md --exclude=owner.md --exclude-dir=2026-12-01-r138-predsyntax --exclude=2026-12-01-r138-predsyntax.md --exclude-dir=2026-11-30-r117-predconsist --exclude=2026-11-30-r117-predconsist.md --exclude-dir=worktrees`.
Prefer `R/subject` and `R/tree`: they need no excludes.

## Working rules
- Pass patterns in single quotes or via a file (shell quoting eats `\b`). State, for each run family, the MINIMUM
  witness length your pool reached; a 0-disagreement result below the witness's length is not evidence.
- A mode line's answers: WHOLE = the whole value; SEARCHED = leftmost hit; FIND-ALL = successive hits (read
  core/model/modes for the exact rules). Run each in its REAL mode; a whole-value answer is not a searched one.
- Where you state a rule of the subject, QUOTE its sentence with file:line; never restate a paraphrase.
- Cite the subject by file:line or piece id (`[core/...]`); cite record entries by line + title.

## Output format (your findings file ALREADY EXISTS, pre-created: append, never overwrite)
Your findings file is `/var/tmp/pcrec-pcrec/scratch/crit-predfold1201/<lens>.md`. It is pre-created with its
headings. APPEND to it (Edit, or a shell `cat >> FILE <<'EOF'`); NEVER Write the whole file (the harness refuses a
subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per
finding, under `## Findings`, ABOVE `## PROBED-AND-HELD`.
Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would
confirm it); severity (answer / doc / design / maintenance); effort; blast radius; file:line or piece id; for a
finding against a ruling, cite the record entry and argue, or drop it. For each finding also give a one-line
PROPOSED disposition (FIX-NOW | PLAN | DOC | REJECTED | NOTED) and, where it fits, the general form.
Under `## PROBED-AND-HELD`: what you checked that held, with case counts.
Last line of the file: `CRITIC COMPLETE <lens>`.
Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1201 --deliver /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/<lens>_deliver.txt <lens>`
(the deliver file is an INPUT; never write it) and end once it prints `lanecheck: DONE rc=0` (it prints
`DONE rc=1` on a failure: fix the form and re-run). Your final reply: at most 150 words. A failed final reply is
EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery.
If the harness REFUSES your appends, SendMessage your findings to the coordinator (`crit-predfold1201`) at once,
marked relayed; do not route around the refusal otherwise.
