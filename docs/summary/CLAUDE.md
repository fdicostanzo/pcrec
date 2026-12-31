# docs/summary/ — the summary tier

Tight, referential TOPIC summaries the manager reads in full at wake, to see the whole project and dive where
needed (owner 2026-12-15). Summary to source is n:m. Lint: `scripts/summary_lint.py` (in `make test-doc-lint`;
`--drift` for the heartbeat). Format and maintenance rules: NOTES.md; editing here: read NOTES.md first.

## Files

- `INDEX.md` — one `- [title](file.md) — hook` line per summary.
- `FRESH.md` — rolling timestamped current-issue entries (21-day life), committed.
- `pred_mapping.md` — predicate language <-> pcrec mechanism.
- `checkers_lookaround.md` — checkers, the lookaround default flip, [FLIP-LOSSES].
- `captures_tdfa.md` — [ENG-TDFA], DFA captures: what works by default, under `--engine=dfa`, not built.
- `intersection.md` — the `&`, `~` operators (module `bool-ops`).
- `dfa_code.md` — DFAs as code, the finisher table, the one writer, gcc's group-step work.
- `caret_scan.md` — the one-pass `^` search; compounds.
- `search_kit.md` — search sites, the memfn kit, D146/D147/D210, walk vs V1.
- `testing.md` — which tests run in the cloud, which on the box, how long, whose yes.
- `NOTES.md` — the format, references, budgets, drift and the maintenance rules.
