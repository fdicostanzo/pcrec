# COMMON brief, critic round r118 "predfind1" (design mode, a FINDINGS document)

Read this whole file first. You are a READ-ONLY critic in an adversarial review round.

## Scope mandate (binding)

- Work touches ONLY the pcrec repository (/home/pcrec/projects/pcrec) and its sibling pcrec-bench (no reason
  to read pcrec-bench). You do not modify either repository: no edits, no commits, no `git` writes, NO `make`.
- The ONLY place you may write is the round dir `/var/tmp/pcrec-pcrec/scratch/crit-predfind1/`, and inside it
  ONLY your own findings file and your own subdirectory `<lens>/` (named in your brief). Nothing anywhere else on
  the machine (no /tmp, no $HOME).
- DELETIONS only by ABSOLUTE path (`find /abs/path ... -delete`). NEVER `rm` over `$(ls glob)` or a glob (an
  earlier coordinator deleted the main tree's root CLAUDE.md that way).
- Processes: only your own. List with `ps -o pid,cmd`; stop with
  `/home/pcrec/projects/pcrec/scripts/safekill PID`. NEVER `pgrep -f` / `pkill -f`.
- Bound every command that might run long with `timeout`. Run python with `-I -B`, and set
  `PCREC_TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-predfind1/<lens>/tmp` for any evidence script you run.
- Do not `cd` into any `worktrees/` path (a hook blocks it). Use absolute paths; `(cd X && cmd)` subshells are fine.

## The subject (frozen)

- Document: `docs/dev/pred/graph_form_findings.md`, 737 lines, last changed in commit 9a600c65; branch
  `lane/pred-rev28` frozen at **4b9a3cfc686ae1afbcf2585a5e3a892c9df00627**. main HEAD at the freeze:
  85610ad5d (decisions.md and plan.md are byte-identical on the branch and main at the freeze).
- READ IT HERE (a read-only runnable copy of the frozen branch, denylisted files removed):
  `/var/tmp/pcrec-pcrec/scratch/crit-predfind1/R/tree/` (the subject is
  `R/tree/docs/dev/pred/graph_form_findings.md`). Read every source from `R/tree/`, never from the live repo or
  the worktree (they move). Evidence scripts run from `R/tree/` as their root (`(cd R/tree && python3 -I -B ...)`).
  `growth.py` reads main's `build/pcrec` read-only; that is expected.
- What it is: a FINDINGS document (requirements, evidence, open decisions) that the pcrec manager ("main") will
  start an ARCHITECTURE step from, for a graph form shared by pcrec and the predicate language. It must NOT be a
  design. Its own statement of purpose is its section 1. What main will do with it is described in
  `R/tree/.claude/skills/pcrec-architect/SKILL.md` and `R/tree/docs/dev/guide/architecture.md`.
- Its sources (all in R/tree): the owner's record `docs/design/plan_row_bodies/COND-FAMILY.md` (13,774 lines;
  the entries of 2026-11-28 to 2026-11-30 near its end; grep entry titles `^### 2026-11-30`), the spike reports
  `docs/dev/lanes/predgraph1_report.md`, `predgraph2_report.md`, `predblow1_report.md`, `capspike_report.md`,
  their evidence dirs `docs/dev/lanes/predgraph1_evidence/`, `predgraph2_evidence/`, `predblow1_evidence/`,
  `predfind1_evidence/` (lockstep.py, lockstep.out), `studies/dfacap_spike/`, `docs/dev/pred/literature.md`,
  `REFERENCES.md`, `APPROACH.md` §2, `docs/design/cond_family.md`, `docs/design/stream/manifesto.md` and
  `roadmap.md`, `docs/design/dfa_captures_research.md`, `docs/design/predicates/core.md`, and decisions D185/D193
  in `docs/dev/decisions.md` (grep `^## D185`, `^## D193` or the D-number). Plan rows: grep
  `R/tree/docs/dev/plan.md` for `^- \[TAG\]` only (never print neighbours).

## Denylist (D27 applied to review)

Do not read, grep or open: `docs/dev/lanes/predfind1_report.md` (the writer's report), `docs/dev/pred/journal.md`,
`docs/dev/pred/wake.md`, `docs/dev/pred/to_main.md`, any owner.md, any wake.md; any other worktree under
`/home/pcrec/projects/pcrec/worktrees/`; the box queue; job logs; `git log` bodies; and the round's `.coord/`
directory. They are already removed from R/tree; for a plain `grep -r` over R/tree that is enough. Do not grep the
live repo.

NOTE ON THE JOURNAL. The subject cites `docs/dev/pred/journal.md` as a source in §6.3 (the six JSONL numbers
63..3,618 and the Myhill-Nerode argument), §9.1 (the "built-vs-minimal slip" quote "minimal a+ is 3, .*a.{12}
8,193; conclusions unchanged") and §10. The journal is denied to you. Check each such claim against the OTHER
source the subject names beside it (lockstep.out's PREMISE check; predblow1_report.md's PREMISE section). A claim
whose ONLY source is the journal is reportable as such (a findings document handed to main citing a manager's
journal as its only source); say which.

## Evidence re-runs (coordinator, before briefing)

The coordinator re-runs every committed evidence script and records each LAST LINE. An exit code is not
evidence; the last line is. Verdicts (filled in before launch):

- `pgraph.py quick`: last line `RESULT: PASS`.
- `ptags.py quick`: last line `RESULT: PASS`.
- `lockstep.py` (full mode): last line `RESULT: PASS`; output identical to the committed `lockstep.out` except
  timings and the absolute path in one SyntaxWarning line.
- `growth.py quick`: STILL RUNNING at launch (all CHECK lines so far `ok`, through CHECK STEER; its sabotage
  matrix pending). Do not re-run it yourself; read the committed `growth.out`. The coordinator adds its verdict
  to the draft.

The scripts have plant (sabotage) switches: `PGRAPH_SABOTAGE`, `PTAGS_SABOTAGE`, `GROWTH_SABOTAGE`,
`LOCKSTEP_SABOTAGE=dropop|easylines|nominprod|tsday|lazyskip`. Ask of any check the subject cites as support:
can it fail? A switch that reverses nothing carrying meaning guards nothing.

## Rules of the round

- Owner quotes: the CLAIMS-RECORD lens verifies every owner quote word for word against the record; other lenses
  cite them without re-checking.
- Where you state a rule of the subject, QUOTE the subject's sentence with its section; never paraphrase.
- Pass regex patterns in single quotes or via a file.
- A finding against a ruled D-row cites the row and argues, or drops.
- This is a findings document: "it pre-decides main's design" (a layout, an algorithm, a schedule) is a finding;
  "it does not propose a design" is not.
- Budget: python/evidence runs total at most ~20 minutes CPU per critic; no compiles needed (you may run main's
  `build/pcrec` read-only on single patterns, at most 50 calls, output under your own dir).

## Output format

Your findings file is PRE-CREATED by the coordinator with its headings. APPEND to it (Edit, or a shell `>>`);
NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
Append each finding THE MOMENT you have it, one append per finding.

Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`, never under it):

    ### <LENS>-n  <one-line title>
    - status: CONFIRMED (with the repro: the exact quote, file:line or section, command, observed vs expected)
      | SUSPECTED (what would confirm it)
    - severity: answer | design | doc | maintenance
    - effort: small | medium | large ; blast radius: which section(s) / which reader is misled
    - where: subject section, and the source file:line
    - proposed disposition: FIX-NOW | DOC | PLAN | NOTED | REJECTED | OWNER-QUESTION, one-line reason

Then `## PROBED-AND-HELD`: what you checked that held, with counts (e.g. "42 of 45 numbers in §6 match
growth.out"). Your LAST line is exactly `CRITIC COMPLETE`.

A failed final reply is EXPECTED for a nested agent and needs no escalation: the `CRITIC COMPLETE` line in your
findings file is the delivery. Final reply at most 150 words. If a harness rule refuses your findings-file append,
do not route around it: SendMessage your findings to the coordinator at once marked "relayed" (or return them as
your final text).

Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfind1
--deliver /var/tmp/pcrec-pcrec/scratch/crit-predfind1/<LENS>.deliver.txt <LENS>` and end only when it prints
`lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names and re-run). Your deliver file is an
INPUT; never write it.
