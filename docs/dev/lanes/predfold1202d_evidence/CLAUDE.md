# docs/dev/lanes/predfold1202d_evidence/ — lane predfold1202d's evidence

Evidence for docs/dev/lanes/predfold1202d_report.md: source-terms-diagnostics folded as a principle piece, `eval`
moved into `pcrec`, `every`'s item-form `?:` line (review r142 GENFORM-7), two history-only lines, and the extractor
widened for the M-6 entry's words form (the manager's R-1). Design evidence only; nothing here rules and no check
under `make` reads it. The model here is the predicate evidence CHAIN HEAD, successor of
../predfold1202c_evidence/predfold1202c_model.py.

## Files

- `predfold1202d_model.py`: checks SUCC1202D, PRINCIPLE1202D, EVAL1202D, EVERY1202D, HISTORY1202D, CITES1202D,
  JOIN1202D, BLOCKS1202D (the docstring says each); plants s1..s8, one per check. Run from the worktree root:
  `timeout 900 python3 -I -B <this dir>/predfold1202d_model.py`; `PREDFOLD1202D_SABOTAGE=sN`.
- `predfold1202d_succ_decl.tsv`: the 36 lines of predfold1202c's re-run that differ from its committed .out, each
  with its reason (its reds SUCC1202C, MODULE1202C, BLOCKS1202C).
- `every1202d.py`: the run behind the every line: `every` by its definition (a hand path enumerator in PCRE's order)
  and the item form through libpcre2 (pcre2h, a per-pass marker group).
- `add_rulings.py`: predfix142's extractor carried and WIDENED (R-1): "His words <qualifier>, verbatim (<source>):",
  a quote closed by `". Class:`, the item's date from its entry title, NOWORDS reset per entries() call.
- `census.py`, `census.tsv`: the spellings of `eval` in the six predicate files, at 195549592 and at the tip.
- `fold1202d_apply.py`: the document edits as applied (record only; not re-runnable on the delivered tree).
- `blocks_fold1202d.py`, `blocks/`: building_blocks' data carried from predfold1202c's (the new principle piece in
  two blocks; the eval noblock row names `pcrec.eval`), a verbatim `blocks_check.py`, needs_waivers.tsv, its output.
- `predfold1202d_model.out`, `predfold1202d_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The equivalence run covers four loop shapes, three sets and every string to length 6 on `7`, `1`, `,`, `x`.
- The join emptiness is over every string to length 6 on `a`, `b`, `c`, `x`: evidence, not an automaton proof.
- Fold checks are presence/absence of named sentences.

Lane files are historical after merge; never edited then.
