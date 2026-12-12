# memfn/docs/ — the kit's coordination and record files

Items in the ledger pair are numbered and never deleted; live coordination stays interprocess (SendMessage).

Editing here: read NOTES.md first (each file's writer rule and format).

- `NOTES.md` — the writer rules and file detail, moved out of this guide.
- `requests.md` — pcrec manager -> kit: requests `R-n` and defects `D-n` (ONE writer, the pcrec manager).
- `responses.md` — kit -> pcrec manager: `ack:`/`done:` per item (ONE writer, the kit session).
- `journal.md` — the kit's own append-only dated journal.
- `ideas.md` — the kit's raw ideas log, append-only, waiting for a measured trigger (D77).
- `trace_format.md` — the `MFTRACE` record format ([MEMFN-ROWCON] N1).
- `wake.md` — the kit session's orientation file, rewritten at every session end or pause.
- `finder_history.md` — the edit history of the kit's candidate-finder table rows (D161 add. 11/13).
- `arch_review_2026-11.md` — the kit's overall ARCHITECTURE REVIEW ([KIT-ARCH-STEP] stage 2, R-49).
