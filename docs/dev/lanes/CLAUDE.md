# docs/dev/lanes/ — per-lane restart records and delivery reports

One `<lane>_report.md` (delivery, acceptance table with MEASURED values) and/or `<lane>_log.md` (running log) per
lane that chose to keep them, plus lane-owned evidence files.

## Standing rules

- `BOILERPLATE.md` is the standing rules every lane reads FIRST; briefs name only task, tier and deliverable. Change a rule there; do not grow briefs back. `RUNS.md` holds the rules for building, running, queueing and timing on the box, read by BOILERPLATE's trigger table (split 2026-11-07 so doc-only lanes skip it).
- `BRIEF_TEMPLATE.md` is the manager's brief field list. Point at these two; never restate them here.
- A lane's report MUST be added to the history index (per-lane entry list, in the history file) in the SAME change (N-1 / D149; pcrec and kit lanes).
- `_log.md` and `_report.md` are optional. `<lane>_brief.md` is the manager's, kept only for a parked lane; delete when its row merges.
- Lane files are the lane's voice; on disagreement the committed docs in docs/dev/ win. Never edited after merge.
- Lane-written files stay inside this directory; the root scope mandate applies.

## Files / subdirectories

- `BOILERPLATE.md`, `RUNS.md`, `BRIEF_TEMPLATE.md`.
- `<lane>_report.md` (about 480), `<lane>_log.md`, `<lane>_brief.md` (a `NAME_rulings.md` is polled by a running lane).
- `<name>_evidence/` and other per-lane instrument directories (`grid1/`, `costmodel/`, `rwquest/`, ...): data, drivers, logs cited by the matching report.
- Loose lane artifacts (`*.py`, `*.sh`, `*.c`, `*.patch`, `*.tsv`, `*.out`, `*.log`, `*.txt`) and lane notes/drafts.

## Pointers

`BOILERPLATE.md`, `RUNS.md`, `BRIEF_TEMPLATE.md`; `.claude/skills/pcrec-manager` section 3; `docs/dev/plan.md`, `dev_journal.md`, `decisions.md`, `reviews/`.

Full text and the complete directory list (verbatim): NOTES.md here.

History (not auto-injected): docs/dev/history/claude_md/docs__dev__lanes.md
- `i1build`/`i1tri*`/`s1300`/`i2design`/`i2build`/`iteropt`/`iteropt2`/`itertri`/`iterdoc`/`iterland` `_report.md` — [FINDALL-NEXT] iterator lanes (I0-I4); one-liners in NOTES.md.
- `predlint_report.md` — scripts/pred_doc_lint.py: the predicate-document L1-L11 lint, its selftest and reader (lane predlint).
- `cardsfix_report.md` — cards.py `c6selftest`: pool refusals name pool/round/rule, x86 host guard (counted SKIP), planted refusal-text control; the Linux refusal's cause still owed.
- `cardsfix2_report.md` — cards.py x86 pool layout collapse: `layout_of` read only the `rxa_search` wrapper (hot loops are in `rxa__search`); pool_proof names its inputs; failure_exit_text at the dry/deny sites; Linux proof list.
- `cardsfix3_report.md` — cards.py layout reader: each loop head measured from its OWN function (r261 FIDELITY-1: 13/36 a64 pools now refuse; the variants are the remedy), layout_of's argv bound, the real refusal exits driven (CHECKS-1/2); Linux proof list.
