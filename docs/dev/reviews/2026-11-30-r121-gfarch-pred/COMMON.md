# COMMON brief: critic round r121 gfarch-pred (ARCHITECTURE mode, a PREDICATE-NEEDS review)

Round dir: R=/var/tmp/pcrec-pcrec/scratch/crit-gfarch-pred . Read this whole file first.

## Scope mandate, deletion rule, process rule (binding)
- Work touches ONLY the pcrec repository (/home/pcrec/projects/pcrec) and pcrec-bench (no reason to read it). You
  write ONLY under your own lens subdirectory `$R/<lens>/` and append to your own findings file `$R/<lens>.md`.
  No other file anywhere on this machine is created, modified or deleted. No edits to either repo, no commits,
  no `make`, no box-queue jobs.
- DELETIONS only by ABSOLUTE path (`find /abs/path ... -delete`), only inside `$R/<lens>/`. NEVER `rm` over
  `$(ls glob)`; NEVER `rm -rf`.
- Processes: only your own; list with `ps -o pid,cmd`, stop with `/home/pcrec/projects/pcrec/scripts/safekill PID`.
  NEVER `pgrep -f` / `pkill -f`.
- Shell hook: a `cd X && ...` chain is BLOCKED; use absolute paths or a `(cd X && ...)` subshell.
- Python that reads the copies: `python3 -I -B`. Set `PCREC_TMPDIR=$R/<lens>/tmp` and
  `ANDSPIKE_PCRE2=/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0` for every evidence run (the oracle lib; the
  default path in p2cb.py does not exist on this box).
- Pass patterns in single quotes or via a file.

## What this round is
A PREDICATE-NEEDS review of main's ARCHITECTURE NOTE for the shared graph form ([GRAPH-FORM]). Launched by the
predicate-language manager at the owner's request ("keep in communication with main on its designs. review its
designs and provide feedback to make sure its satisfying predicate needs", record line 13863ff). It is input to
main's own round (r120, separate). Do NOT repeat general architecture lenses (aggregation, register, site-map
completeness) except where a predicate need is at stake. An architecture note designs no algorithm, layout or
schedule; a finding that the note OMITS a need is "the design step must decide X / the note must name X", not
"the note must design X".

## Subject (frozen)
- `$R/R/subject/graph_form_arch.md` = docs/design/graph_form_arch.md on lane/graphform-arch at
  cde2d3a5fb632bec0ec114c3e98514bcbc54e00e (commit 8cfab27f5 holds the file, 2026-11-30 23:42). Cite it as
  `NOTE:<line>`. Key places: REQ-OPEN items 63-66; site map 74-103 (S4 case mark :81, S5 fold :82, S6 lookaround
  table :83, S9 state identity :86, S15 tags :92, S17 composer/holes :94, S21 fallback ladder :98, S24 front end
  :101); R2 :204; R6 :208; R8 :210; R-1 paragraph :212; general form :216ff; seams :252ff; design-step list
  :272ff; dependencies :288ff; owner questions :306-312.
- The note's TREE commit T = 4af8b6a77 (main). Code at T, read-only: `$R/R/codeT/` (src/, docs/design/,
  docs/dev/decisions.md, docs/dev/guide/architecture.md). No code has moved between T and main HEAD b298d71c4.

## Requirements (the predicate needs), frozen at lane/pred-rev28 b3e55d3fe
- `$R/R/req/COND-FAMILY.md` = the RECORD (docs/design/plan_row_bodies/COND-FAMILY.md). Cite as `REC:<line>`.
  The 2026-11-30 entries start at REC:13600. Rulings and where they are:
  - one-scope-rule: REC:13675 (with his two checks REC:13657, REC:13667)
  - case-flag-by-spelling: REC:13713 (the graph-form PROPOSAL just before it, REC:13698)
  - graph-form-order: REC:13755; first-set-test: REC:13801; first-build-engine (b): REC:13814
  - explicit-case-category: category 2, REC:13872 (his question back REC:13841)
  - hole-flags: asked 2026-11-18 (REC:4093ff), ruled "yes to all" 2026-11-22, REC:7809
  - resolve-then-insert: ruled 2026-11-28, REC:13545 (statement of principle REC:13528)
  - the owner's request to main (relayed M-4) with "graph-arch-start: yes. lookaround-pause: yes": REC:13847
- FREEZE NOTE: the note says it read the requirements AT T. The record at T lacks REC:13847-13884 (three entries:
  M-4, the review-main's-designs direction, explicit-case-category RULED). `$R/R/req/AT_T_*` are the at-T
  copies (building_blocks.md and graph_form_findings.md are byte-identical at T and at b3e55d3fe). The note lists
  explicit-case-category as REQ-OPEN (NOTE:65); it was ruled at 23:39, after T, before the note's commit.
- `$R/R/req/building_blocks.md` (cite `BB:<line>`): category-1 blocks §3.1 (BB:121), builder column, §7 what
  pcrec gains (BB:320), §8-§10 (choices, owner questions, main's questions BB:489).
- `$R/R/req/graph_form_findings.md` = "GFF" in the note (cite `GFF:<line>`): requirements §2 (GFF:56), the
  rulings the form must honour §3 (GFF:133), the form §4 (GFF:192; §4.2 operations GFF:226, §4.3 the product
  and the two tag-changed operations GFF:248), lockstep §6.4 (GFF:433), open decisions §8 (GFF:567: owner §8.1
  GFF:573, main §8.2 GFF:702, family §8.3 GFF:820), contradictions §9.3 (GFF:878).
- Scratch reference: `$R/R/scratchref/caseflag.out` (the manager's run cited by case-flag-by-spelling).

## Evidence (runnable, read-only copy)
`$R/R/tree/` mirrors the repo paths (docs/dev/lanes/predgraph1_evidence/pgraph.py, predgraph2_evidence/ptags.py,
predfind1_evidence/lockstep.py, predblow1_evidence/, studies/andspike/). Run from a subshell in `$R/R/tree`,
e.g. `(cd $R/R/tree && PCREC_TMPDIR=$R/<lens>/tmp ANDSPIKE_PCRE2=/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0
python3 -I -B docs/dev/lanes/predgraph1_evidence/pgraph.py quick)`. Each lane dir's CLAUDE.md describes the
script. To build a model, IMPORT pgraph.py/ptags.py from your own script in `$R/<lens>/` (sys.path insert of the
evidence dir) rather than copying them; never write into `$R/R/`.
Re-run verdicts at the freeze (the scripts' LAST LINE; an exit code is not evidence): see "VERDICTS" at the end
of this file. The sabotage switches (`PGRAPH_SABOTAGE`, `PTAGS_SABOTAGE`, `LOCKSTEP_SABOTAGE`) and
`PGRAPH_MARK=left|either` (the and-edge-mark rule, NOT ruled) are the evidence's order/variant switches; ask
whether each can move the answer you test.

## Denylist (never open, grep or diff)
- docs/dev/lanes/graphform-arch* (the writer's lane files, including its rulings file; R-1 is known to you only
  as the note quotes it, NOTE:212)
- any file of main's round r120: /var/tmp/pcrec-pcrec/scratch/crit-graph_form*
- docs/dev/pred/journal.md, wake.md, to_main.md, owner.md
- `$R/.coord/` (coordinator notes), other critics' files and dirs in `$R/`, other worktrees' uncommitted files,
  the box queue, git log bodies beyond subject lines.
You should not need the repository at all: everything is in `$R/R/`. If you must, read only by
`git -C /home/pcrec/projects/pcrec show <commit>:<path>` for a path not on the denylist. Plain-grep excludes, if
you ever grep a repo checkout: `--exclude-dir=lanes --exclude=journal.md --exclude=wake.md --exclude=to_main.md
--exclude=owner.md`.

## Owner quotes
The RULING lens alone verifies the owner's quotes word for word against the record (the note's and GFF's copies).
Other lenses cite them without re-checking.

## Output format (binding)
- Your findings file `$R/<lens>.md` ALREADY EXISTS with its headings. APPEND to it (Edit, or a shell `>>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding THE MOMENT you have it, one append per finding, under `## Findings`, ABOVE
  `## PROBED-AND-HELD`.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected; or the exact NOTE:/REC:
  lines) or SUSPECTED (what would confirm it); severity (answer / design / doc / maintenance); blast radius; the
  NOTE line; a PROPOSED disposition (FIX-NOW for main's note | DOC | PLAN | NOTED | REJECTED | OWNER-QUESTION).
  Owner questions are their own class: they go to the owner through the predicate manager; give each a word slug.
- A finding against a ruled D-row or an owner ruling cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you checked that holds, with case counts. State the minimum witness length your
  pool reached where you ran models.
- Last line of the file: `CRITIC COMPLETE <lens>`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>.deliver <lens>` and end
  only when it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix what it says and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation:
  the CRITIC COMPLETE line in your file is the delivery.

VERDICTS (coordinator re-run at the freeze, last lines):
- predgraph1 `pgraph.py all`: `RESULT: PASS` (35 s)
- predgraph2 `ptags.py all`: `RESULT: PASS` (after the copy was completed with its transitive imports:
  studies/dfacap_spike and docs/design/eng_brep_measurements/probes; both now in `$R/R/tree`)
- predfind1 `lockstep.py` (full): `RESULT: PASS`
