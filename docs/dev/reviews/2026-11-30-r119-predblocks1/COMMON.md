# COMMON brief, critic round r119 "predblocks1" (design mode, a PROPOSAL document)

Read this whole file first. You are a READ-ONLY critic in an adversarial review round.

## Scope mandate (binding)

- Work touches ONLY the pcrec repository (/home/pcrec/projects/pcrec) and its sibling pcrec-bench (no reason
  to read pcrec-bench). You do not modify either repository: no edits, no commits, no `git` writes, NO `make`.
- The ONLY place you may write is the round dir `/var/tmp/pcrec-pcrec/scratch/crit-predblocks1/`, and inside it
  ONLY your own findings file `<LENS>.md` and your own subdirectory `<lens>/` (named in your brief). Nothing
  anywhere else on the machine (no /tmp, no $HOME).
- DELETIONS only by ABSOLUTE path (`find /abs/path ... -delete`). NEVER `rm` over `$(ls glob)` or a glob; never
  `rm -rf`.
- Processes: only your own. List with `ps -o pid,cmd`; stop with
  `/home/pcrec/projects/pcrec/scripts/safekill PID`. NEVER `pgrep -f` / `pkill -f`.
- Bound every command that might run long with `timeout`. Run python with `-I -B`.
- Do not `cd` into any `worktrees/` path (a hook blocks it). Use absolute paths; `(cd X && cmd)` subshells are fine.

## The subject (frozen)

- Document: `docs/dev/pred/building_blocks.md` (368 lines) and its evidence `docs/dev/lanes/predblocks1_evidence/`
  (`blocks.tsv` the data, `blocks_check.py` the checker, `blocks_check.out` its committed output), last changed in
  commit 6742f54d; branch `lane/pred-rev28` frozen at **1702e844d738c96f42e5990d9d2e4d215b744433**. main HEAD at
  the freeze: 85610ad5d (decisions.md, plan.md and src/ cli/ lib/ are byte-identical on the branch and main).
- READ IT HERE: `/var/tmp/pcrec-pcrec/scratch/crit-predblocks1/R/tree/` is a read-only `git archive` of the
  frozen branch with the denylisted files removed. Read every source from `R/tree/`, never from the live repo or
  the worktree (they move). The subject: `R/tree/docs/dev/pred/building_blocks.md`.
- What it is: a PROPOSAL for the owner (Frank) to rule. It decomposes the predicate language (the three design
  documents `R/tree/docs/design/predicates/core.md`, `library.md`, `parked.md`; their `*_details.md` companions
  hold detail) into BUILDING BLOCKS with dependencies, proposes three categories (1 core built together; 2 core
  added later as units; 3 the rest / definable in the language), and derives the core's phases and first
  candidates. Its own statement of method is its section 2.
- The method is the owner's ruling; the grouping itself is NOT ruled. Record:
  `R/tree/docs/design/plan_row_bodies/COND-FAMILY.md` (13,812 lines; the owner's words, verbatim, by dated entry;
  grep entry titles with `grep -n '^### 2026-11-30' ...`). The two method entries: "2026-11-30 OWNER PROPOSAL —
  proposal-to-proceed" (line ~13786) and "2026-11-30 OWNER RULING — first-set-test" (line ~13801).
- Other sources: `R/tree/docs/dev/pred/graph_form_findings.md` (the graph form and its shared pieces; its §4.5
  sites, §8.1-8.3 questions/rows), `R/tree/docs/design/cond_family.md` (C3, C4, M6), plan rows in
  `R/tree/docs/dev/plan.md` (grep `^- \[TAG\]` only; never print neighbours), decisions
  `R/tree/docs/dev/decisions.md` (grep `^## D23`, etc.), code in `R/tree/src/`.
- Piece tags: a piece is a heading line carrying `[core/...]`, `[lib/...]` or `[parked/...]` in core.md,
  library.md, parked.md (`grep -n '^#.*\[core/' R/tree/docs/design/predicates/core.md`).

## Denylist (D27 applied to review)

Do not read, grep or open: `docs/dev/lanes/predblocks1_report.md` (the writer's report), `docs/dev/pred/journal.md`,
`docs/dev/pred/wake.md`, `docs/dev/pred/to_main.md`, `docs/dev/owner.md`, any wake.md; any review file on this
subject; any other worktree under `/home/pcrec/projects/pcrec/worktrees/`; the box queue; job logs; `git log`
bodies; and the round's `.coord/` directory. They are already removed from R/tree; for a plain `grep -r` over
R/tree that is enough. Do not grep the live repo or run git against it.

## Evidence re-run (coordinator, before briefing)

`blocks_check.py` re-run from R/tree: last line `blocks_check: 7 checks, 0 failed; plants 7/7 caught; OK`;
output identical to the committed `blocks_check.out`. An exit code is not evidence; the last line is. If you re-run
it: `(cd /var/tmp/pcrec-pcrec/scratch/crit-predblocks1/R/tree && python3 -I -B docs/dev/lanes/predblocks1_evidence/blocks_check.py)`
(it writes nothing). To try a modified TSV, copy the evidence dir into your own `<lens>/` dir and pass
`--root /var/tmp/pcrec-pcrec/scratch/crit-predblocks1/R/tree`. Its plants are its one sabotage switch: ask of
every check the subject relies on whether it can fail on the defect that matters (the checker tests STRUCTURE;
ask what it cannot see).

## Rules of the round

- Owner quotes: ONLY the RULING lens verifies owner quotes word for word against the record; other lenses cite
  them without re-checking.
- Where you state a rule of the subject, QUOTE the subject's sentence with its section; never paraphrase.
- This is a PROPOSAL the owner will rule from: a place where it departs from his words or from a ruling without
  NAMING the departure as a choice for him (its §8) is a finding; a choice presented as settled that is not ruled is
  a finding. "I would group it differently" is a finding only with the reason the subject's OWN stated test
  (§2 item 4) gives a different answer, or a ruling/owner word that does.
- It must not pre-decide main's architecture (where a block lives in src/); that is a finding if it does.
- No compiles needed. Python runs at most ~10 minutes CPU per critic.

## Output format

Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-predblocks1/<LENS>.md` is PRE-CREATED by the coordinator
with its headings. APPEND to it (Edit, or a shell `>>`); NEVER overwrite it with Write (the harness refuses a
subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per
finding.

Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`, never under it):

    ### <LENS>-n  <one-line title>
    - status: CONFIRMED (with the repro: the exact quote, file:line or section, command, observed vs expected)
      | SUSPECTED (what would confirm it)
    - severity: answer | design | doc | maintenance
    - effort: small | medium | large ; blast radius: which section(s) / which reader is misled
    - where: subject section / TSV row, and the source file:line
    - proposed disposition: FIX-NOW | DOC | PLAN | NOTED | REJECTED | OWNER-QUESTION, one-line reason

Then `## PROBED-AND-HELD`: what you checked that held, with counts. Your LAST line is exactly `CRITIC COMPLETE`.

A failed final reply is EXPECTED for a nested agent and needs no escalation: the `CRITIC COMPLETE` line in your
findings file is the delivery. Final reply at most 150 words. If a harness rule refuses your findings-file append,
do not route around it: return your findings as your final text, marked "relayed".

Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predblocks1
--deliver /var/tmp/pcrec-pcrec/scratch/crit-predblocks1/<LENS>.deliver.txt <LENS>` and end only when it prints
`lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names and re-run). Your deliver file is an
INPUT; never write it.
