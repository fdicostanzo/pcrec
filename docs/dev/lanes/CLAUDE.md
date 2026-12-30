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
- `r64rev3`/`r64rev31`/`r64rev4`/`r64rev41` `_report.md` (and `_evidence/`) — `docs/design/memfn/walk_vector.md` revs 3 to 4.1 (reviews r395, r396, D240 add. 1, r414); one-liners in the history index.
- `r64u2p_report.md`, `r64u2p_evidence/` — R-64 unit U2' built: the walk macro by default, proven equal in tokens and machine code (Mac census, U2NOW reference); the x86 census job (lane r64u2p).
- `r64u2pfix_report.md`, `r64u2pfix_evidence/` — review r415's fixes to U2': the facts walk witnesses, S5950, census-tool repairs, the F14 cap-edge spec in general (lane r64u2pfix).
- `r64u3_report.md`, `r64u3_evidence/`, `u3time_rule.md` — R-64 U3 built: the walk's vector levels behind the walk macro; the timing rule, DRAFT (lane r64u3).
- `r64u3fix_report.md`, `r64u3fix_evidence/` — review r424's fixes to U3: the timing job runnable (main's yardstick, the 2-row `--smoke`), EMIT-1/-2, the C18 lint by position, rows S5975-S5986 (lane r64u3fix).
- `r64u1_report.md`, `r64u1_evidence/` — R-64 unit U1 built: the ONE (form, level) table `formlevels.def`, V under `kit_walk`, H5/H6 writers, at 0 bytes (lane r64u1).
- `r64u1fix_report.md`, `r64u1fix_evidence/` — R-64 U1 fixes from code review r391 (every FIX-NOW and DOC item) and U1's two cloud reds, at 0 bytes (lane r64u1fix).
- `r62axfix_report.md` — classified R-62's `byte-table` kit row in `MEMFN_CLASS` (DIFFER), added the population check to `make test` and sabotage S5845 (lane r62axfix).
- `r62ident_report.md` — `byte-table` added to the identity sweep memfn arms with measured DIFFER_PINS (lane r62ident).
