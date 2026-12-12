# dirmove3 report ([DESIGN-DIRS] checkers, backtracking_vm, dfa_engine; R-5, R-6)

STATE: done except the owed make test. Last ruling applied: R-6. Branch lane/dirmove1.

## Moves
- checkers (pre-move 30996a81d, move 483b761b2): R-1 pre-commit redone (src/core/limits.def:167 description now names docs/design/checkers/checkers.md; limits-dump text only, no test or spec quotes it). Dry run rc3 then rc4; apply --allow-hand rc4. Real hand edits: none. False positives: `..` in checkers_model data (122 lines: 108 .out, 5 .txt = regex text `x(?!ab)..`; 9 .py = docstring/usage `proj=..`, `(?<=..)`, `L("..")`), globs (`*_d27_extract.md` CLAUDE.md:41, `docs/design/**` start_table/reader_grep.sh:11, `check**` vlookbehind.md:203, scripts/design_move:21 docstring), `memfn/` ambiguous x3 (resolve from repo root), "possible path join" x6 (tests/core/product_check.c:2363 and sabotages S3684/S3685/S3686/S3688/S3689: bare `checkers.md §N` prose in a printf / SAB_DOC_FIGURE, no join).
- backtracking_vm (pre-move 83816b9f9 already on branch, move 772a89915). Hand edits: docs/dev/decisions.md:4369 wrapped k23_impl path, lib/pcrec.h:1801 wrapped match_api_m4.md path (both rewritten). src/gen/emit_vm.c:12068 read: a static string literal in the --trace artifact comment, "DD-8/engine_m4.md S10": a bare file name after a DD label, not a path and not joined at run time; the name stays unique and valid, so the emitted bytes are unchanged (no STOP). Listed with tools/review/out/literal_census.tsv:7131 and literal_value_freq.tsv:3206 (generated census rows of that same unchanged string; not edited). False positives: globs `match**`/`design**`/`engine**`/`**callout**` (about 30 design-doc lines), `*_impl/`, `*_measurements/`, `docs/design/**`, scripts/design_move:21, `memfn/` ambiguous x4, `..` data.
- dfa_engine (pre-move 0cb83d764 already on branch, move after it). Hand edit: docs/dev/ph3_reassessment_2026-09-28.md:184 wrapped premultiplied_dfa_table.md. False positives: globs (`**captures**`, `**seed**`, `**cap`, `**anchored**`, `**match**`, `**all**`, `*table*`, `docs/design/**`, scripts/design_move:21), `memfn/` ambiguous x3. min_fast.md and min_fast/ both moved.

## Gates
For each family tip (tree = the committed content): `make -j16`, `make strict`, `make test-codegen` (23/23 groups), `make -s test-plan-lint`, `scripts/check_claudemd_size.sh --all`: all rc 0 (logs scratch/dirmove3/gates_{checkers,bv,df}.log). Suites naming a moved path were not run separately; the full make test below covers them.

## Owed runs
make test at the branch tip: boxqueue job `200-dirmove3-test` (tree worktrees/dirmove1, log job.log.make, completion line `sections ran: 89/89`, hours guard 01:00-18:40, cap 4500 s). Replaces the cancelled 200-dirmove2-test.

## Refusals
kit_notes and literal_scan not touched (R-3/R-5: decisions census generator fails on main; manager routes it). R-6 satisfied: both pre-commits now have their families created.
