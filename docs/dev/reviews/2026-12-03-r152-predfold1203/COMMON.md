# COMMON brief — critic round r152, topic predfold1203 (DESIGN mode, predicate language)

Read this whole file first, then your own lens brief.

## Scope mandate (binding)
- Touch ONLY the pcrec repository, and never pcrec-bench. You are READ-ONLY: edit nothing in any repo, commit nothing, never run `make` or any suite.
- Write ONLY under `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203/<your-lens>/` (your lens directory holds your pre-created findings file and deliver file). Never under /tmp, never in $HOME, never in the repo.
- Never `cd` into a worktree in a chained command: use absolute paths, `git -C DIR`, or a `( cd X && ... )` subshell.
- Python: `python3 -I -B`. Bound anything slow with `timeout`.

## Subject (frozen)
- Branch lane/pred-rev28 at `3563fd4db692cccfed7720e278e47a37a5e06606` (the merge of lane predfold1203). Under review: the change from `1c4f3a57d` (the last reviewed delivery) to that tip in `docs/design/predicates/` (core.md, core_details.md, library.md, library_details.md) and the new evidence `docs/dev/lanes/predfold1203_evidence/`.
- Content: three direct folds by the predicate manager of three owner rulings of 2026-12-03 (named-group-binding-name "no", REVERSED the same day by one-label-rule "yes"; bare-name-in-hole "agree"), then lane predfold1203: the manager's readings of one-label-rule and bare-name-in-hole tested and folded, a successor evidence model, a NAME-GRID extension (by spelling of the label setting), a sweep of printed programs.
- READ-ONLY COPIES (use these first): `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203/R/subject/`
  - `core.md`, `core_details.md`, `library.md`, `library_details.md` (at the freeze)
  - `subject.diff` — the whole change 1c4f3a57d..tip in docs/design/predicates/ (~320 lines). START HERE.
  - `record_tail_2026-12-03.md` — the in-scope record of the owner's words: the LAST FOUR entries of COND-FAMILY.md (from "2026-12-03 OWNER RULING — named-group-binding-name: no" to the end). Every ruling is in its entry's "Asked:" and "His words, verbatim:" lines. The manager's readings in those entries are READINGS, not rulings.
  - `COND-FAMILY.md` — the whole record (15,527 lines) for earlier rulings (label-rhs-binding, clash-spread-names, bare-label-clash, bare-label-pattern, bare-name-conditions, argument-kinds, label-needs-mark, symbol-two-names, ...). grep it; do not read it whole.
- A RUNNABLE TREE: `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203/tree/` is a shared clone checked out at the freeze (denied files removed; `git status` shows them as staged deletions: expected). parked.md / parked_details.md and every earlier lane's evidence are there. The evidence model runs from that tree:
  `( cd /var/tmp/pcrec-pcrec/scratch/crit-predfold1203/tree && PCREC_TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-predfold1203/<your-lens> timeout 1200 python3 -I -B docs/dev/lanes/predfold1203_evidence/predfold1203_model.py )` (several minutes: it re-runs the whole chain of predecessor models). Plants: env `PREDFOLD1203_SABOTAGE=sN` (s1..s9; the docstring lists them). The committed runs are `predfold1203_model.out` and `predfold1203_sabotage.out` beside it; you may read those instead of re-running.
- Evidence verdict at the freeze (re-run by the coordinator): last line `predfold1203_model: 9 checks, 0 failed`. A model's EXIT CODE is not evidence; its LAST LINE is. Ask of each check you rely on whether it CAN FAIL (a check no mutation of its arm can move shares its source with what it checks).
- The predicate language is DESIGN ONLY: nothing is built; "compile error" cells are decided by sentences, not by running a compiler. Runs of printed lines use python3 `re` (and libpcre2 via the chain's `pcre2h` helper) on the PCRE spelling the document gives.
- In `git -C .../tree log`, read SUBJECT LINES only (`--format=%h %s`), never bodies.

## The rulings in scope (quoted from the record; cite these, only the RULING lens re-checks them word for word)
- named-group-binding-name: "named-group-binding-name: no" — RULED, then REVERSED the same day.
- (DISCUSSION) "named-group-binding-name: I admit I have reservations about this one. It means the behavior depends on how you spell the label setting"
- one-label-rule: "one-label-rule: yes." — Asked: should label-rhs-binding read "a label may not share a binding's name in scope, however the label is set", covering the named group `(?<x>…)` in rx text as well as the part label `[x = …]`?
- bare-name-in-hole: "bare-name-in-hole: agree. the label would be a pattern in the hole" — Asked: is a bare label (no binding of the name) inside a pattern-position hole `${x}` its pattern? NOT ruled by it: the other hole positions (the manager's reading).
- The earlier ruling one-label-rule extends, label-rhs-binding (2026-12-02): "label rhs binding: proposal: we just say you can't _set_ a label to the same name as a current binding. it would solve several problems. you can use a placed binding as a label but its not actually set as the label."

## Denylist (never open, grep, diff or cat; exclude from EVERY grep and diff)
- `docs/dev/lanes/predfold1203_report.md`, `docs/dev/lanes/predfold1203_deliver.txt`, `docs/dev/lanes/predfold1203_rulings.md` (the lane's own files; removed from the clone)
- `docs/dev/pred/journal.md`, `docs/dev/pred/to_main.md`, `docs/dev/pred/owner.md`, `docs/dev/pred/wake.md` (the manager's notes)
- any `docs/dev/reviews/` file about this subject (none exists), job logs, the box queue, other worktrees, `git log` bodies
- the round's `.coord/` directory and other critics' directories and findings files
- In the main repo (/home/pcrec/projects/pcrec), if you must grep it at all: `git -C /home/pcrec/projects/pcrec grep ... 3563fd4db -- ':!docs/dev/lanes/predfold1203_*' ':!docs/dev/pred/'`; for plain grep add `--exclude=predfold1203_report.md --exclude-dir=pred`. Prefer R/subject and the clone.

## Output (strict)
- Your findings file is ALREADY CREATED with its headings: `/var/tmp/pcrec-pcrec/scratch/crit-predfold1203/<lens>/findings.md`. APPEND to it with the Edit tool, inserting each finding just ABOVE the `## PROBED-AND-HELD` heading (a shell `cat >>` lands below that heading: use it only for the PROBED-AND-HELD items and the final line); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: the program / the sentences quoted with file + section tag, the command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / design / doc / maintenance); effort; blast radius; the section tag (cite sections by tag `[core/...]`, plus a line number in R/subject if useful). A finding against a RULED item cites the ruling and argues, or is dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. Under `## PROBED-AND-HELD` list what you checked that held, with counts.
- Last line of the file: `CRITIC COMPLETE` (that line IS your delivery).
- Your final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the CRITIC COMPLETE line is the delivery.
- Then run the gate: `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1203 --deliver /var/tmp/pcrec-pcrec/scratch/crit-predfold1203/<lens>/deliver.txt <lens>` — it PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix your file and re-run). Your deliver file is an INPUT: never write it.
- Pass patterns in single quotes or via a file.
