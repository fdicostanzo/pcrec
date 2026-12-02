# docs/dev/lanes/predfix150_evidence/ — lane predfix150's evidence

Evidence for docs/dev/lanes/predfix150_report.md: review r150's ruled dispositions folded into the predicate documents,
then point-scope (RULED confined, the lane's R-1) and the manager's reading R-2 (a `|` operand confines a point too).
Design evidence only; nothing here rules and no check under `make` reads it. The model here is the predicate evidence
CHAIN HEAD, successor of ../predfold1202g_evidence/predfold1202g_model.py.

## Files

- `fold.py`, `details_fold.py`: the r150 dispositions' base and details edits (each run once at the cut, in order).
- `fold2.py`, `details_fold2.py`: R-1, point-scope confined, replacing the OPEN marks and the attempt-wide readings.
- `fold3.py`: R-2 (the `|` operand; the skip-fail idiom not expressible with a confined `::`).
- `predfix150_model.py`: checks SUCC150, NOGOBACK150, AND150, LOOK150, DOMAIN150, SORT150, SKIPFAIL150, LEX150,
  MARKS150, SHADOW150, CITES150, REVIEW150, HELD150, LINT150 (its docstring says each); plants s1..s14, one per
  check, `PREDFIX150_SABOTAGE=sN`. Run from the worktree root: `timeout 900 python3 -I -B <this dir>/predfix150_model.py`.
  It re-runs predfold1202g_model twice (as committed, and with its NOGOBACK1202G entry removed from the run list, a
  scratch copy) and restores that model's census.out after each run.
- `predfix150_succ_decl.tsv`: predfold1202g_model's FAIL lines and last lines, by their own text, with reasons.
- `predfix150_model.out`, `predfix150_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The program translator covers the printed programs' grammar only (rx/string atoms, `..`, `::`, `|`, `&`, `+`,
  `^`, `!^`, `atomic(…)`, a binding read from the line, `(h ?: <n)` / `(h ?: "s")`); every line's program must also
  equal a declared PCRE text (DECLARED), so a translator change cannot silently move an answer.
- Point-scope CONFINED is emulated as a PCRE subroutine call (the record's method); `&` and conditions by callouts,
  which need no-auto-possess (under default options a callout after `c?` reads it as possessive).
- A domain is computed over subjects of length <= 5 on the line's own alphabet.

Lane files are historical after merge; never edited then.
