# CLAUDE.md before the D209 reshape - notes

History, rationale and long per-file detail moved out of CLAUDE.md (D209 shape).

## CLAUDE.md before the D209 reshape (moved verbatim by lane kitguides, 2026-12-12; headings demoted one level; was the title line `# memfn/docs/ — the kit's coordination and record files`)

- `requests.md` — pcrec manager → kit: requests `R-n` and defects `D-n`.
  ONE writer, the pcrec manager, as a single-file `[requests]` commit on
  main (D78; integration.md §20.1, file names per lane memfnsetup). The
  kit never edits it.
- `responses.md` — kit → pcrec manager: `ack:`/`done:` per item and the
  kit's own durable notices. ONE writer, the kit session, as a single-
  file `[responses]` commit on its branch, merged by the manager. The
  manager never edits it.
- `journal.md` — the kit's own append-only dated journal (the kit
  session and kit lanes append; nothing is edited away).
- `ideas.md` — the kit's raw ideas log: unedited, dated observations of
  possible optimizations noticed in passing, waiting to be evaluated
  against a measured trigger (D77). Append-only; an evaluation adds a
  dated `-> evaluated:` line, never an edit. Not a request or a plan row.
- `trace_format.md` — the `MFTRACE` record format ([MEMFN-ROWCON] N1):
  the selection trace and reach counters gate.c writes to stderr under the
  compile-time switch `MF_TRACE`. The contract between the kit and any
  census that reads a trace build's stderr.
- `wake.md` — the kit session's orientation file. Born as a TEMPLATE; the
  kit session rewrites it from scratch at every session end or pause.

Items in the ledger pair are numbered and never deleted; a superseded
item says so in place. Live coordination stays interprocess
(SendMessage); these files carry what must survive a session boundary.
- `finder_history.md` — the edit history of the kit's candidate-finder table rows (D161 add. 11/13): one line per row edit with evidence and commit; main mirrors it in docs/design/regime_tables.md. Formal ruled diffs after LOCKDOWN.
- `arch_review_2026-11.md` — the kit's overall ARCHITECTURE REVIEW ([KIT-ARCH-STEP] stage 2, R-49; lane archrev, 2026-11-24): each kit section (planner, emitter and form tables, measurement cards, the pcrec seam) against docs/dev/guide/architecture.md's goals and register, with the consolidated suggestion list ARV-1..ARV-18 (filed, not built) and its design hand-offs. ACCEPTED rev 4 (lanes archrev..archrev4, reviews r91-r93); §9 asks the owner window-file-split in two parts.
