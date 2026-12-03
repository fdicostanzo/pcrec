# COMMON brief — critic round r157, topic predfold1203b (DESIGN mode, predicate language)

Read this whole file first, then your own lens brief.

## Scope mandate (binding)
- Touch ONLY the pcrec repository (and never pcrec-bench). You are READ-ONLY: edit nothing in any repo, commit nothing, never run `make` or any suite.
- Write ONLY under `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/<your-lens>/` (it holds your pre-created findings file and your deliver file). Never under /tmp, never in $HOME, never in the repo, never in `R/`.
- Never `cd` into a directory in a chained command (a hook blocks it): use absolute paths, `git -C DIR`, or a `( cd X && ... )` subshell.
- Python: `python3 -I -B`. Bound anything slow with `timeout`.

## Subject (frozen)
- Branch lane/pred-rev28, the merge of lane predfold1203b at `fe46abdd4` (the documents last changed at 23b76a600). Under review: the change from `9d1d5d06c` (the cut: the documents as the previous review round's fixes left them) to `fe46abdd4` in `docs/design/predicates/` (core.md, core_details.md, library.md, library_details.md, parked.md, parked_details.md) and the new evidence `docs/dev/lanes/predfold1203b_evidence/`.
- Content: a fold lane folded two owner rulings of 2026-12-03 into the predicate documents: **no-shadowing** ("yes": no name in scope is reused; reverses naming-pass (2026-12-01) item (5) "users may shadow any name, the inner one winning") with its same-day DISCUSSION (the ban's scope), and **binding-names-own-group** ("error": `year := /(?<year>\d{4})/` is a compile error). It renamed printed programs that shadowed a provided name (`date` to `ymd` in 47 lines, program text), restated sentences, added details items (rulings/readings/history), and wrote a successor evidence model.
- READ-ONLY COPIES (use these first): `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/R/subject/`
  - `core.md`, `core_details.md`, `library.md`, `library_details.md`, `parked.md`, `parked_details.md` (at the freeze)
  - `fold.diff` — the whole change 9d1d5d06c..fe46abdd4 in docs/design/predicates/ and the record (~720 lines). START HERE.
  - `record_tail_2026-12-03.md` — every record entry of 2026-12-03 (126 lines), in order: named-group-binding-name (no, then REVERSED), its DISCUSSION, one-label-rule, bare-name-in-hole, the manager's r152 dispositions, one-kind-per-name, the no-shadowing DISCUSSION, no-shadowing, binding-names-own-group. The LAST THREE are the folded entries; the earlier ones are rulings in force. Every ruling is in its entry's "Asked:" and "His words, verbatim:" lines; the manager's readings in those entries are READINGS, not rulings.
  - `COND-FAMILY.md` — the whole record (15,603 lines) for earlier rulings (naming-pass, label-rhs-binding, clash-spread-names, bare-label-clash, bare-name-conditions, argument-kinds, label-needs-mark, symbol-two-names, binding-own-name, ...). grep it; do not read it whole. It is the ONLY source of rulings.
- One more manager ruling, to the lane (its file is denied; its content quoted here in full as given to the round): "R-1: FOLD a second owner ruling in this lane: '2026-12-03 OWNER RULING — binding-names-own-group: error …' … The example `year := /(?<year>\d{4})/` is a compile error. Fold: the UNDECIDED cells for it become the error, with a details ruling entry quoting the record title. The manager's readings: the binding's own name is in scope in its body for name clashes only (what a self-reference MEANS stays binding-own-name, under construction); a part label `[year = …]` in the body and a label-only group `(?<:year>…)` are the same error; the message names the binding and asks to rename. Add NAME-GRID rows; no printed answer should move."
- A RUNNABLE TREE: `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/R/tree/` is a shared clone checked out at `fe46abdd4` (denied files removed; `git status` shows them as staged deletions: expected). Every earlier lane's evidence is there. The evidence model runs from that tree in about 15-60 s:
  `( cd /var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/R/tree && PCREC_TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/<your-lens> timeout 900 python3 -I -B docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.py )`
  Its docstring lists its 9 checks and plants s1..s9 (env `PREDFOLD1203B_SABOTAGE=sN`). Committed runs: `predfold1203b_model.out`, `predfold1203b_sabotage.out` beside it. Its ORDER/SWAP switches: there are none; ask of each check you rely on whether it CAN FAIL (a check no mutation of its arm can move shares its source with what it checks). The chain's libpcre2 helper is `docs/dev/lanes/rxmodel_evidence/pcre2h.py` (import it with that dir on sys.path).
- Evidence verdict at the freeze (re-run by the coordinator): last line `predfold1203b_model: 9 checks, 0 failed`; each plant s1..s9 makes exactly its own check fail. A model's EXIT CODE is not evidence; its LAST LINE is.
- The predicate language is DESIGN ONLY: nothing is built; "compile error" cells are decided by SENTENCES, not by running a compiler. Runs of printed lines use python3 `re` (and libpcre2 via `pcre2h`) on the PCRE spelling the document gives. Printed answer lines read `WHOLE … / SEARCHED … / FIND-ALL …` followed by `(program, definitions)`; a `modes: a compile error` line states an error.
- In `git -C .../R/tree log`, read SUBJECT LINES only (`--format=%h %s`), never bodies.
- STATE THE MINIMUM WITNESS LENGTH your pool reached when you report a 0-differences result.

## The rulings folded (quoted from the record; cite these; only the RULING lens re-checks quotes word for word)
- no-shadowing (RULING): "no-shadowing: yes. It's a ruling that can be relaxed." — Asked: "within any scope, a binding, a parameter (symbols included) or a label may not reuse a name already in scope where it is written; names inside another definition (an imported function's parameters; a named argument at a call names the callee's parameter) are not in the caller's scope; an imported function's own name (`range` under `{*}`) is. Setting one label twice stays legal (one label, two settings, not shadowing). Reverses naming-pass (2026-12-01) item (5) …"
- no-shadowing (DISCUSSION): "no-shadowing: this does not include argument names provided by imported functions correct? It would include label symbols"
- binding-names-own-group (RULING): "binding-names-own-group: error" — Asked: may a binding's own pattern hold a group named after the binding, `year := /(?<year>\d{4})/`?
- In force from earlier the same day (see record_tail): one-label-rule ("one-label-rule: yes."), one-kind-per-name ("one-kind-per-name: yes. I can't think of a legitimate need for shadowing names"), bare-name-in-hole ("bare-name-in-hole: agree. the label would be a pattern in the hole").

## Drill ownership (each topic to ONE lens; do not spend effort on another lens's topic — note it in one line under PROBED-AND-HELD as "seen, for <lens>" if you trip over it)
- rul: every owner quote and record title word for word; asked-vs-folded lists; RULED vs manager's-reading marks; the reversed naming-pass (5) and every earlier ruling sharing a piece; consequences of each manager reading.
- ex: RUN every printed answer line the fold touched (the 47 `ymd` renames, the new/changed WHOLE/SEARCHED/FIND-ALL lines, the new `modes: a compile error` lines checked against their deciding sentence) and every printed line ANYWHERE in the six files whose program reuses a name now banned.
- grid: the ROOT CONCEPT "a name in scope where it is written" (definition completeness) and the name grid; ALL mutation of the evidence's checks (the round's plants: NAMEGRID1203B, SWEEP1203B, RETIRE1203B, READINGS1203B, RENAME1203B arms).
- gen: the fold census (stale shadowing text and readers of the reversed rule over all six files) and the general form + unlocks (with triggers) + sibling-of-a-family.

## Denylist (never open, grep, diff or cat; exclude from EVERY grep and diff)
- `docs/dev/lanes/predfold1203b_report.md`, `docs/dev/lanes/predfold1203b_deliver.txt`, `docs/dev/lanes/predfold1203b_rulings.md` (the lane's own files; removed from the clone)
- `docs/dev/pred/journal.md`, `docs/dev/pred/wake.md`, `docs/dev/pred/owner.md` (the manager's notes); do not read anything under `docs/dev/pred/`
- the scratch dirs `/var/tmp/pcrec-pcrec/scratch/predfold1203b/` and `/var/tmp/pcrec-pcrec/scratch/pred/`
- job logs, the box queue, other worktrees, `git log` bodies
- this round's `.coord/` directory, and other critics' directories and findings files
- In the main repo (/home/pcrec/projects/pcrec), if you must grep it at all: `git -C /home/pcrec/projects/pcrec grep ... fe46abdd4 -- ':!docs/dev/lanes/predfold1203b_*' ':!docs/dev/pred/'`; for plain grep add `--exclude=predfold1203b_report.md --exclude=predfold1203b_rulings.md --exclude=predfold1203b_deliver.txt --exclude-dir=pred`. Prefer R/subject and R/tree.
- NOT denied (context): the previous round on this subject's predecessor, `/home/pcrec/projects/pcrec/docs/dev/reviews/2026-12-03-r152-predfold1203.md` and its directory (what was fixed by lane predfix152).

## Output (strict)
- Your findings file EXISTS ALREADY with its headings: `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/<lens>/findings.md`. APPEND to it with the Edit tool, inserting each finding just ABOVE the `## PROBED-AND-HELD` heading (a shell `cat >>` lands below that heading: use it only for PROBED-AND-HELD items and the final line). NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n` (RUL-, EX-, GRID-, GEN-); CONFIRMED (with a repro: the program / the sentences quoted with file + section tag `[core/...]`, the command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / design / doc / maintenance); effort; blast radius. A finding against a RULED item cites the ruling and argues, or is dropped. A manager's reading is fair game; a ruling is not, except to show a collision between two rulings or a consequence.
- Under `## PROBED-AND-HELD` list what you checked that held, with counts.
- Last line of the file: `CRITIC COMPLETE` (that line IS your delivery).
- Your final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the CRITIC COMPLETE line is the delivery.
- Then run the gate: `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1203b --deliver /var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/<lens>/deliver.txt <lens>` — it PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix your file and re-run). Your deliver file is an INPUT: never write it.
- Pass patterns in single quotes or via a file.
