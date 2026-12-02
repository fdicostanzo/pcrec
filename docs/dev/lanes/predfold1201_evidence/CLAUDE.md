# docs/dev/lanes/predfold1201_evidence/ — lane predfold1201's evidence

Evidence for docs/dev/lanes/predfold1201_report.md: the fold of the owner's 2026-11-30/12-01 rulings into the
predicate documents (phase 1, the meaning folds, with rulings-file R4; phase 4, the parked pieces). Design evidence
only; nothing here rules and no check under `make` reads it. Phases 2 and 3 (the respell and the syntax summary)
were NOT done by this lane: see the report's STATE AT HANDOFF.

## Files

- `predfold1201_model.py`: a STANDALONE python3 model. Checks P1RUN1201 (every example line the lane added or
  whose answer it restates, run by python3 -I `re` hand translation or libpcre2 via ../rxmodel_evidence/pcre2h.py,
  formatted as printed and found verbatim in the document), MARKS1201 (the case-mark set rule over code points,
  PCRE's `(?^)`), TAGS1201 (the applied record entries' tagged pieces and citations), SUCCESSOR1201 (predfix116 in
  full; each FAIL line declared verbatim in `predfold1201_succ_decl.tsv`). Plants s1..s7, one or more per check.
  Its verdict is its last line, `predfold1201_model: N checks, F failed`; exit non-zero iff F > 0.
  Run from the worktree root: `PREDFOLD1201_SUCCDIR=DIR timeout 15000 python3 -I -B <this dir>/predfold1201_model.py`
  (DIR an existing EMPTY scratch directory); `PREDFOLD1201_LIGHT=1` skips SUCCESSOR1201; `PREDFOLD1201_READDUMP=1`
  reads DIR/predfix116.out; `PREDFOLD1201_SABOTAGE=sN` plants one fault.
- `predfold1201_succ_decl.tsv`: SUCCESSOR1201's declarations (model, FAIL-line text, reason).
- `predfold1201_model.out`, `predfold1201_sabotage.out`: the committed runs at the delivered tip.
- `blocks_fold1201.py` and `blocks/`: building_blocks.md's data re-derived under the rulings (blocks.tsv,
  needs_waivers.tsv from predblocks1's, never edited there) with a verbatim copy of predblocks1's
  `blocks_check.py` and its output `blocks_check.out`. Run: `python3 -I <this dir>/blocks_fold1201.py` then
  `python3 -I <this dir>/blocks/blocks_check.py --root .` from the worktree root.

## Known limits

- The `&`-in-a-hole rows are a hand translation (longest stretch first); the case-mark rows a brute-force model of
  the ruled marks over the printed texts only; neither carries labels.
- The `occurs`/`count` equivalence row is definitional (the same count read two ways), not an engine run.
- The evidence engine E's documented gaps (review r117 Contradictions): no `^`/`\b`, `s` inherited into a hole, an
  unscoped leading `(?i)` carried into a program-level condition; no later lane uses E for anchors, boundaries or
  flags across a hole. FLAGS-C3's searched/find-all certification of "A loop that can match empty" is NOT done here.

Lane files are historical after merge; never edited then.
