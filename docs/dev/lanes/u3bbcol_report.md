# u3bbcol report

## Summary
K186's second read of the candidate rows' `.decline` column now goes through ONE shared reader, `cand_row_declined` (src/gen/emit_dfa.c), which both askers call: `cand_select` (the walk) and `window_reseed_admitted` (K186). `tests/core/start_readers_check.py` is back to `COLREADS = 1`. Answer-identical: zero emitted-artifact differences BASE 6ac451878 vs this tip over 696 patterns on two arms (1392 compile pairs). lane/k185 rebased onto the new tip without conflicts.

## Change
- Defect class: a second hand asker of one question (the `.decline` column), spelled differently from the walk's (`&cx->job->dfa` for every role; `CDR_NONE` tested by hand), which can drift from the walk's role-to-machine mapping (`cand_decline_machine`). House rule broken: one question, one primitive (docs/dev/guide). Sibling sites by grep of `decline.site` outside the new reader: 0 (the census check counts it: 1 call).
- Fix (commit 0d34c1f38): `cand_decline_machine` moved above `window_reseed_admitted` and joined by `cand_row_declined(r, s)` = "does row `r`'s `.decline` rule it out for selection `s`" (the role's machine for `s`, asked its site; `CDR_NONE` or no machine declines nothing). `cand_select` calls it in place of its inline two lines; `window_reseed_admitted` builds the selection the keyed rows are selected under (`dfa_pf_of`'s: `.d = &cx->job->dfa`, route `CAND_ROUTE_DFA`) and asks it per row.
- Role handling: NO answer difference. The keyed rows (NEXT, route DFA, `PF_SCAN_OFS`: run-pinned-bounded, run-pinned, offset-set-bounded, offset-set) all carry `CAND_DECLINE_RESEED` = role `CDR_SEL` (the trace build's `table-reseed-decline` self-check forces every re-seeding NEXT row to `CDR_SEL`), and on the selection those rows are selected under (`dfa_pf_of`) `CDR_SEL` names `&cx->job->dfa`, the machine K186's hand read used. The old `role == CDR_NONE` admitted branch was unreachable for these rows and is the reader's own "no role declines nothing" rule. So `cx->job->dfa` regardless of role was equivalent, not a deliberate divergence; nothing to stop on.
- Check: `COLREADS = 1` (the check's purpose is "the column has one reader": counting the shared reader's single `pcrec_dfa_site_declines(... decline.site)` call matches it directly; no special counting of callers needed). Comment updated to name the reader and its two askers.

## Checks
- `python3 tests/core/start_readers_check.py` (worktree): all five PASS, "column is read by exactly 1 calls". Control: the same new check run on a BASE 6ac451878 export: `FAIL: decline sites: ... column reads 2 (want 1)`.
- `make strict`: clean. `python3 scripts/m6read_check_sab_anchors.py`: all runner plants apply (no anchor moved). Build warnings: 0.
- Identity (script `$PCREC_TMPDIR/scratch/u3bbcol/bin/ident.py`, log `.../u3bbcol/ident.log`; BASE = `git archive 6ac451878` built in scratch, NEW = this tip; per pattern compares rc, sha256 of the emitted `.c`, stderr; `-p rx --features all`; arms: `pcrec-harness --harness=product` and default `pcrec`):
  - lever movers (tests/lookaround/lever_movers_3db.tsv, 189 rows = 161 distinct patterns): product 161/161 identical, default 161/161 identical.
  - r208 K186 cousins (tests/lookaround/lever_ierr_cousins.txt, 425 distinct): product 425/425, default 425/425.
  - corpus sample (110 seeded-random patterns from tests/lookaround lookbehind/lookahead/lookbehind_variable, tests/offsetskip, tests/litscan, tests/base): product 103 identical artifacts + 7 identical refusals, default the same. diff = 0 everywhere.
- `tests/lookaround/lever_mover_check.py` has no small mode (whole corpus twice): not run (box hold); the mover and cousin populations above are its inputs, compared byte for byte instead of by stamp.
- lane/k185 rebase onto 0d34c1f38 (then onto this report commit): clean, 4 commits; `start_readers_check.py` on the rebased k185 tree: all PASS.

## STATE AT HANDOFF
- lane/u3bb tip: the report commit above 0d34c1f38 (code commit 0d34c1f38). lane/k185 rebased onto it (tip in the handback).
- Not run (box hold, owner until 01:00): make test, sweeps, lever_mover_check. Already queued against the worktree HEAD and now testing this change: `195-main-u3bbtri-sweep`, `200-main-u3bbfix-test` (and `192-main-u3bbtri-reach`); `200-main-k185tri-test` runs on the rebased k185.
- No rulings file named in the brief.
