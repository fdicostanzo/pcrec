# COMMON brief — critic round r142 predfold1202b (design mode, LIGHT)

## Scope mandate (binding)
Work touches ONLY the pcrec and pcrec-bench repos, and in this round you are READ-ONLY on both: no edits, no commits,
no `make`, no box-queue jobs, never `rm -rf`. Scratch ONLY under your own subdirectory
`/var/tmp/pcrec-pcrec/scratch/crit-predfold1202b/<lens>/`. Runs: single-process `python3 -I` scripts under `timeout`;
libpcre2 only as a library (ctypes, or the evidence's helper `docs/dev/lanes/rxmodel_evidence/pcre2h.py` in R/tree, the
callout model the evidence uses). A LABEL answer is certified through a per-pass marker group (a group set at the start
of each pass; a label counts only if its span starts at or after the marker), NEVER through the carried capture (PCRE
keeps a group's value from an earlier pass). Do not touch /tmp.

## Subject (frozen)
The predicate-language documents on branch lane/pred-rev28 at commit 07211d5b71bba606de4810f3979f06e62cb86032, as moved
by fold lane predfold1202b against base bd41c1d4e. Design only, no code.
- Read-only copies: `R/subject/` = core.md, library.md, parked.md, core_details.md, library_details.md,
  parked_details.md, building_blocks.md (docs/dev/pred/), doc_format.md (the doc format), `fold.diff` (bd41c1d4e..subject
  over the documents + the record), and `record_folded_entries.md` = the record entries folded (COND-FAMILY.md lines
  14864-14952 at the freeze, quoted verbatim).
- `R/tree/` = a runnable clone checked out at the freeze (denylisted files deleted). The rulings RECORD is
  `R/tree/docs/design/plan_row_bodies/COND-FAMILY.md` (the ONLY source of rulings; read each entry WHOLE; earlier
  entries are in the same file). Never use `scripts/entry` or the live repo for rulings.
- (All paths relative to `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202b/`.)

## What the fold folds (from the record; read the entries, this is only an index)
export-choice (explicit `pcrec.export(...)`, `_` bindings removed automatically); `pcrec.everything` (a filter matching
everything, usable wherever a filter is taken); condition-group and number-in-loop CLOSED; optional-general (a) refined
(`?:`: absent parts may be any value their group could match, decided once at compile time); `pcrec.rx` (the manager's
answer under default-imports (a)); nested-binding-list (low priority); and the 2026-12-02 MANAGER entry's settled
points and stated consequences.

## Evidence, re-run by the coordinator at the freeze (in R/tree)
- `docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py`: LAST LINE `predfold1202b_model: 8 checks, 0 failed`;
  each plant `PREDFOLD1202B_SABOTAGE=s1..s8` turns exactly its own check red.
- `docs/dev/lanes/predfold1202_evidence/blocks/blocks_check.py --root .` and the 1202b copy: `8 checks, 0 failed;
  plants 8/8 caught; OK`.
- `python3 -I scripts/pred_doc_lint.py`: `checks passed 12470, failed 0`.
A model's verdict is its LAST LINE; an exit code is not evidence. Run them FROM R/tree (`(cd R/tree && ...)` in a
subshell) with `PCREC_TMPDIR` set to your own lens dir. The chain `git show`s pinned commits, so it needs the clone.
The evidence's own "Known limits": its `?:`, export and name models are HAND models of the readings (they show the
documents agree with the reading, not that the reading is right); its fold checks are presence/absence of sentences.
The evidence has NO operand-order/swap switch: say whether any trap- or order-dependent rule in it could need one.

## Denylist (exclude from EVERY grep and diff; never open)
docs/dev/lanes/predfold1202b_report.md, docs/dev/lanes/predfold1202b_rulings.md, docs/dev/pred/journal.md,
docs/dev/pred/wake.md, docs/dev/pred/owner.md, docs/dev/reviews/2026-12-01-r141-predfold1201/ and
docs/dev/reviews/2026-12-01-r141-predfold1201.md (r141's critic files and finding bodies), `git log` bodies beyond
subject lines, other worktrees, the box queue, the coordinator's `.coord/` dir, other lenses' subdirectories.
They are deleted from R/tree, but the clone's git objects still hold them: never `git show`/`git log -p` them.
Plain grep: `grep -r --exclude=predfold1202b_report.md --exclude=journal.md --exclude=wake.md --exclude=owner.md
--exclude-dir=.coord ...`. Git: `':!docs/dev/pred/journal.md' ':!docs/dev/pred/wake.md' ':!docs/dev/pred/owner.md'
':!docs/dev/lanes/predfold1202b_*' ':!docs/dev/reviews/2026-12-01-r141-predfold1201*'`.

## Rules of the round
- Brief from the SUBJECT's text: where you test a rule, quote the subject's sentence with file:line.
- Modes: every printed example is judged in WHOLE, SEARCHED and FIND-ALL (core.md defines them; quote its lines), and
  every spelling must be legal under the 2026-12-01 rulings (`:=` binding, `=` labelling, `...` sequence, `math.*`
  calls, `$x` reads, `pcrec.` tree, etc. — the record says which).
- Pass patterns to tools in single quotes or via a file.
- State the MINIMUM/MAXIMUM witness length your pool reached; a 0-difference below the witness length is not evidence.
- The ONE lens that verifies the owner's quotes word for word against the record is RULING; others cite without
  re-checking.
- Drill topics are assigned ONE lens each (see your brief); do not spend effort on another lens's topic beyond noting
  a hit in one line.

## Output format
Your findings file ALREADY EXISTS (pre-created with headings): `<lens>/findings.md`. APPEND to it (Edit, or a shell
`cat >>`), NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write). Append each finding the
moment you have it, one append per finding, under `## Findings`, ABOVE `## PROBED-AND-HELD`.
Each finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm);
severity (answer / doc / design / maintenance); effort; blast radius; file:line or section. A finding against a ruled
entry cites the entry and argues, or drops. Mark "the manager's reading" where you attack one.
`## PROBED-AND-HELD` lists what you tested that held, with case counts.
Your LAST action: append the line `CRITIC COMPLETE` to the file, then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1202b --deliver
/var/tmp/pcrec-pcrec/scratch/crit-predfold1202b/<lens>/deliver.txt <lens>` (read-only on your file; it PASSES only on
"lanecheck: DONE rc=0"; fix and re-run on rc=1). Your deliver file is an INPUT, never edit it.
Final reply at most 150 words; a failed final reply is EXPECTED for a nested agent and needs no escalation: the
CRITIC COMPLETE line in the file is the delivery. If your file append is refused, SendMessage the findings to the
coordinator at once marked "relayed".
