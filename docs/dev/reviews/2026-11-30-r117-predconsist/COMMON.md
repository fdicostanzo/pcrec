# COMMON — critic round predconsist (design), review r117: a whole-definition CONSISTENCY audit

Read this whole file first. Then your own brief.

## Scope mandate (binding)

- Touch ONLY the pcrec repository (and pcrec-bench, which you have no reason to read). You are READ-ONLY: no edits
  to /home/pcrec/projects/pcrec or any worktree, no commits, no `make`, no suites, no box queue.
- Write ONLY under your own lens directory `/var/tmp/pcrec-pcrec/scratch/crit-predconsist/<LENS>/` (it exists) and
  APPEND to your pre-created findings file there. Never write elsewhere in the round dir, never in /tmp, never in TREE.
- DELETIONS: only by ABSOLUTE path inside your own lens directory (`find /abs/path ... -delete`). NEVER `rm` over
  `$(ls glob)` or any glob expansion (a glob matching a directory prints bare names that resolve against the cwd: a
  previous coordinator deleted the main tree's root CLAUDE.md that way).
- Never `cd X && ...` chains (a hook blocks them); use absolute paths or a `(cd X && ...)` subshell.
- Your `deliver.txt` is an INPUT, never written.
- Another round, r116 (crit-predfold1132), reviews the latest fold's CORRECTNESS at the same time: do not read or touch
  `/var/tmp/pcrec-pcrec/scratch/crit-predfold1132/`, and do not duplicate it (whether the fold applied its rulings
  correctly is r116's question, not ours).

## The owner's request (the round's purpose), verbatim from the record (COND-FAMILY.md line 13600 on)

"1. do we have any other inconsistencies in the definitions. my goal is rule consistency and general behavior appying
throughout. i know the regex base is going to make that tricky and i think thats what that was. but i'd like a review
to point out any more items like that where there is a special one-off, or rule that is not consistent with the
general semantics it "should have been". i understand this is a judgement call."

"That" = the 2026-11-28 case: a rule had an explicit `i` flag reach INSIDE an expression before it was evaluated (each
side of an `&` in a hole took the flag first); he unified it with how macro arguments work: an argument or a hole's
expression resolves to one pattern in its own environment, and that pattern is then sent or placed. Read it as the
model example of what we hunt: record entries "2026-11-28 OWNER PROPOSAL — resolve, then insert" (line 13505)
through "2026-11-28 OWNER RULING — resolve-then-insert" (line 13545), and the piece core/holes/resolve (core.md line
2280) with core/holes/flags/in-filter (line 2496). The launcher's summary (a paraphrase, check it against the record):
his own corrections across sessions have repeatedly been UNIFICATIONS (labels belong to placements; a label sets a
level; symbol and reference differ only by direction; macros are functions with local scope and a hole is the same).

## The ONE question of the round

Where does the definition hold a SPECIAL ONE-OFF — a rule for one construct, position, flag, operator or name kind
that departs from the general semantics the rest of the language implies — and what is the general rule it "should
have been"? Your lens restricts this to ONE root concept (your brief). The output is a list for the OWNER's judgement,
never fixes.

## The subject (frozen)

DESIGN ONLY (no product code exists for this language). Branch lane/pred-rev28 at FREEZE =
3c12244324ad2d2aa0302dff4a09c8b942fc6d76 (the predicate documents are unchanged since cf2c854a4, the merge of the
latest fold; the record gained only the 2026-11-30 request entry).

Read-only copies (use THESE, not the live repo):
- `SUB` = `/var/tmp/pcrec-pcrec/scratch/crit-predconsist/R/subject/`
  - `docs/design/predicates/core.md` (~3,450 lines, long lines: read in parts by line range), `library.md`,
    `parked.md`, their `_details.md` partners (his words, rejected candidates, readings, history), `CLAUDE.md`.
  - `docs/design/plan_row_bodies/COND-FAMILY.md` = the RULINGS RECORD (13,618 lines; append-only; his words verbatim;
    each entry classed RULING / LEAN / PROPOSAL / DISCUSSION / STATEMENT / MANAGER ...; ONLY an "OWNER RULING" entry
    rules; a `principle` piece cites a STATEMENT). Read rulings THERE, word for word, never from a paraphrase
    (including this file's).
  - `docs/dev/pred/doc_format.md` (the documents' format: status words, `by:` / `needs:` / `see:` lines, modes lines).
  - `pieces.txt`: every heading of core/library/parked with its line (piece tag in brackets, status word last:
    `ruled` / `principle` / `reading` / `open <slug>` / `under-construction`).
  - `record_index.txt`: every record entry heading with its line.
- Status words matter for your "RULED or a reading" field: a piece marked `reading` is the manager's or the draft's,
  not ruled; inside a `ruled` piece, individual lines may still say "(a reading)" or "(the manager's reading)".
- Earlier reviews of predicate revisions ARE allowed (they may show a one-off already argued and ruled):
  `TREE/docs/dev/reviews/*pred*.md` (r109..r115 the most recent).

## Running lines (every "answer moves" claim must be RUN)

- `TREE` = `/var/tmp/pcrec-pcrec/scratch/crit-predconsist/tree`: a SHARED NO-CHECKOUT CLONE checked out at FREEZE
  (not a plain copy; evidence models `git show` older commits by id through it). Denied files are removed from it.
  Never edit or commit there.
- Run kit `/var/tmp/pcrec-pcrec/scratch/crit-predconsist/R/run/` (read each file's docstring):
  - `predrun.py`: the frozen evidence engines in-process, ~0.3 s per call.
    `python3 -I -B .../R/run/predrun.py E 'twice(A) & (A.d: <5)' --bind 'twice(rx) := rx SEQ "," SEQ rx' --bind 'A := /(?<d>\d)/' --whole 7,3 --whole 3,7 --search '3,7 7,3' --findall '7,3 3,7 1,2'`
    (engine E = the in-force language engine; engine R = RESOLVE1132, one literal with one hole, e.g.
    `predrun.py R '/(?i)${/[abAB]{2}/ & ~/ab/}/' --whole aB` ; `--rbind 'C|BODY|0'` a binding in a file that sets
    nothing, `|1` one opening `@options(i)`; `--progi` the program file opens `@options(i)`; `--mode sides` the
    pre-fold rule, a CONTROL). Both reproduce printed rows of core.md (coordinator-checked).
  - `pcre2run.py`: the box's libpcre2-8 via ctypes: `python3 -I -B .../R/run/pcre2run.py '(?i)x(?!ab)..' --whole xAb --search 'xAb xcd' --findall '...'`.
  - python `re`: `python3 -I -c '...'` (the base tier; PCRE2 is the source of truth where they differ).
- An engine's REFUSAL is evidence of a ruled error only when its message names the ruled mechanism; an emulator's
  own `raise` (kind `unparsed` / `unruled`) is not evidence. When the engine cannot express a line, HAND-WORK it and say
  "hand-worked".
- Pass patterns in single quotes (shell quoting eats `\b`); check what you ran is what you report.
- The evidence model's committed and re-run verdicts at the freeze (coordinator, `.coord/`): LIGHT run
  `predfold1132_model: 9 checks, 0 failed`; committed full run `predfold1132_model: 10 checks, 0 failed`. A model's
  verdict is its LAST LINE; an exit code is not evidence. You do not need to run the models; use the run kit.
- Budget: up to ~400 predrun/pcre2run calls per critic; state your minimum and maximum witness length per claim
  (a 0-difference result below a witness's length is not evidence).

## Per finding (the format the owner's list needs)

`### <LENS>-n  <short title>` then these fields, in this order:
1. **One-off**: piece tag(s) + the sentence QUOTED (file:line).
2. **General semantics it departs from**: QUOTED, from a principle (core/principles/...) or from the ruled pieces
   that state the general rule (file:line). If the general rule is only implied, say which pieces imply it.
3. **Unified rule**: ONE sentence: what it "should have been".
4. **What moves**: the printed lines (file:line) and other programs whose answers change under the unified rule,
   each RUN (command + observed now vs under the unified rule, or the hand-working), or "nothing moves" (then it
   is a wording/structure simplification: say what text would be deleted).
5. **Forced?**: FORCED-BY-PCRE (quote or run the PCRE behaviour), FORCED-BY-LIMITATION (quote the stated limitation),
   or NOT FORCED.
6. **Ruled?**: RULED (cite the record entry heading + line, quote his words), RULED-BY-DERIVATION (a ruling whose
   consequence it is: say how), READING (the manager's/draft's choice; cite the piece's status word), or ALREADY OPEN
   (an `open <slug>` piece or an unanswered question in the record: one line only, no further work).
7. **Simplification**: what the unified rule would delete or merge (count pieces/lines/table cells), HIGH/MED/LOW.
8. **Proposed disposition**: OWNER-QUESTION | DOC | NOTED-FORCED | REJECTED, and a ONE-LINE plain-words question
   the manager could put to the owner (no tag ids in it; give it a short word slug, e.g. `flag-in-count-hole`).
9. CONFIRMED (with the runs) or SUSPECTED (what would confirm it).

Bugs and contradictions found on the way (two sentences of the subject that disagree, a printed line the engine
does not reproduce) go under a separate heading `## Contradictions` as `<LENS>-Cn`, quoted both sides, run.

A one-off that is FORCED or RULED is still reported (marked so, with its cost): the owner decides. Do NOT re-litigate:
a one-off he ruled AS a one-off knowingly (his words say so) is reported in one short paragraph with the quote.
"Positions have their own rules" (core/principles/positions-own-rules) is itself a ruled principle: a per-position
difference is a finding only when the difference is not what that position's own meaning implies (say why).

## Discipline

- Stay inside YOUR root concept. A one-off you meet outside it: one line under `## Other lenses' ground` (tag +
  quote), no development. Each drill topic belongs to one lens.
- Quotes: you QUOTE the subject and the record exactly; the round's verifier checks every quote and every "ruled"
  claim word for word, so you need not re-verify each other's.
- Rank your own findings at the end of `## Findings` by how much the unified rule would simplify (one line each).
- The documents are huge. Use `grep -n` on SUB and `sed -n 'A,Bp'` ranges; read the details entry of a piece
  (core_details.md, same tag) before calling it a reading or a ruling.

## Denylist (never read; exclude from every grep)

- `/var/tmp/pcrec-pcrec/scratch/crit-predconsist/.coord/` (coordinator only) and the other lenses' directories
  until the round ends; the r116 round dir `/var/tmp/pcrec-pcrec/scratch/crit-predfold1132/`.
- In the live repo and its worktrees: `docs/dev/pred/journal.md`, `docs/dev/pred/wake.md`, `docs/dev/pred/to_main.md`,
  `docs/dev/pred/owner.md`, `docs/dev/lanes/*_report.md`, the box queue, other worktrees. (TREE has them removed; for a
  plain grep of the live repo use `--exclude=journal.md --exclude=wake.md --exclude=to_main.md --exclude=owner.md
  --exclude='*_report.md'`; you should not need the live repo at all.)

## Output (binding)

- Your findings file `<LENS>/findings.md` ALREADY EXISTS with its headings `## Findings` and `## PROBED-AND-HELD`.
  APPEND to it (Edit inserting under the heading, or a shell `cat >> ` heredoc); NEVER overwrite it with Write (the
  harness refuses a subagent's whole-file Write and the file stays empty). Findings go ABOVE `## PROBED-AND-HELD`
  (use Edit to insert before that heading) or, if you append at the end, add a fresh `## Findings (cont.)` heading
  before them; never put findings under the held heading.
- Write each finding THE MOMENT you have it, one append per finding. Do not hold them for the end.
- `## PROBED-AND-HELD`: what you examined and found consistent (piece tags, with run counts).
- Last line of the file: `CRITIC COMPLETE <LENS> <n findings> <min..max witness length>`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predconsist --deliver /var/tmp/pcrec-pcrec/scratch/crit-predconsist/<LENS>/deliver.txt <LENS>`
  from `/home/pcrec/projects/pcrec` (in a subshell) and end only on `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a
  failure: fix the form and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery.
- Time: aim to finish within about 45 minutes. Breadth over polish: a SUSPECTED finding with a clear confirm step
  is worth more than nothing.
