# docs/dev/lanes/predfold1202b_evidence/ — lane predfold1202b's evidence

Evidence for docs/dev/lanes/predfold1202b_report.md: the six last 2026-12-01 record entries (export-choice,
`pcrec.everything`, condition-group and number-in-loop closed, optional-general (a) refined, `pcrec.rx` and
nested-binding-list) folded into the predicate documents and docs/dev/pred/building_blocks.md. Design evidence only;
nothing here rules and no check under `make` reads it. The model here is the predicate evidence CHAIN HEAD, successor
of ../predfold1202_evidence/predfold1202_model.py.

## Files

- `predfold1202b_model.py`: checks SUCC1202B, OPTIONAL1202B (libpcre2, the LABEL through a per-pass marker),
  INLOOP1202B, EXPORT1202B, NAMEGRID1202B, FOLDS1202B, CITES1202B, BLOCKS1202B (the docstring says each); plants
  s1..s8, one per check. Verdict: its last line; exit non-zero iff a check fails. Run from the worktree root:
  `timeout 900 python3 -I -B <this dir>/predfold1202b_model.py`; `PREDFOLD1202B_SABOTAGE=sN`.
- `predfold1202b_succ_decl.tsv`: the successor declarations (the launch-tree red, LAUNCH; the 26 lines that differ
  at this tip, DECLARED: predfix141's ANSWERS141 red by the answer lines the rulings moved).
- `fold1202b_details.py`: the details-file edits as applied (record only; not re-runnable on the delivered tree).
- `blocks/`: building_blocks' data carried from predfold1202's (blocks.tsv with four status cells moved, a verbatim
  `blocks_check.py`, needs_waivers.tsv, its output `blocks_check.out`).
- `predfold1202b_model.out`, `predfold1202b_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The arithmetic, the compile-time absent case and the export/name models are hand models of the readings, run inside
  libpcre2 callouts (OPTIONAL1202B) or in plain Python (EXPORT1202B, NAMEGRID1202B): they show the documents agree
  with the reading, not that the reading is right.
- The fold checks are presence/absence of named sentences; they do not judge meaning.

Lane files are historical after merge; never edited then.
