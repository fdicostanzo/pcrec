# docs/dev/lanes/predfix148_evidence/ — lane predfix148's evidence

Evidence for docs/dev/lanes/predfix148_report.md: review r148's ruled dispositions (the absent-domain fold and
predfold1202c) and the predicate manager's three form calls, applied to the predicate documents; the review filed;
the block `label-domain` carried into building_blocks' data. Design evidence only; nothing here rules and no check
under `make` reads it. The model here is the predicate evidence CHAIN HEAD, successor of
../predfold1202d_evidence/predfold1202d_model.py.

## Files

- `predfix148_model.py`: checks SUCC148, FIX148, FORM148, DOMAIN148, COND148, IDENT148, TWODEPTH148, PARKED148,
  ANSWERS148, CITES148, REVIEW148, BLOCKS148 (the docstring says each); plants s1..s12, one per check. Run from the
  worktree root: `timeout 900 python3 -I -B <this dir>/predfix148_model.py`; `PREDFIX148_SABOTAGE=sN`.
- `predfix148_succ_decl.tsv`: the FAIL lines of predfold1202d_model's re-run, each declared by its own text with its
  reason, and the run's expected last line.
- `runs148.py`: the libpcre2 runs (pcre2h, the callout model: `&` operands whole on the stretch, `~` operands, the
  conditions; a per-pass marker group) behind every printed line this lane adds, and the alternative readings.
- `fold148_apply.py`: the document edits as applied (record only; not re-runnable on the delivered tree).
- `blocks_fix148.py`, `blocks/`: building_blocks' data carried from predfold1202d's with the block `label-domain`, a
  verbatim `blocks_check.py`, needs_waivers.tsv, its output.
- `predfix148_model.out`, `predfix148_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- MODEL LIMIT (review r148 GENFORM-8): a label is read through libpcre2's capture. libpcre2 cannot compile a
  duplicate name without `(?J)`, and pcre2h cannot read one with it, so "a label at two depths" is run with the
  outer setting named apart (`o`) and the read taking the loop's group: pcrec's loop rule (core/labels/one-rule)
  applied by hand, not by the engine. A pcrec-semantics domain (per-pass reset) would remove the limit.
- Domains are over a finite pool: every string to length 3 on the pattern's alphabet.
- The `?:` absent test is the hand model of core/conditions/form/optional-entry's sentence (runs148.py docstring).
- Fix checks are presence/absence of named sentences.

Lane files are historical after merge; never edited then.
