# docs/dev/lanes/predfix141_evidence/ — lane predfix141's evidence

Evidence for docs/dev/lanes/predfix141_report.md: review r141's ruled fixes applied to the predicate documents
(docs/design/predicates/, docs/dev/pred/building_blocks.md, doc_format.md). Design evidence only; nothing here rules
and no check under `make` reads it. The model here is the predicate evidence CHAIN HEAD (review r141 C24).

## Files

- `predfix141_model.py`: checks P2RUN141, R1LOOP141 (the LABEL through a per-pass marker group, libpcre2), XBRACE141,
  ANSWERS141, NAMEGRID141, CENSUS141, ELIDE141, CITES141, BLOCKS141, SUCCESSOR141 (the docstring says each); plants
  s1..s10, one per check. Verdict: its last line; exit non-zero iff a check fails. Run from the worktree root:
  `timeout 900 python3 -I -B <this dir>/predfix141_model.py`; `PREDFIX141_SABOTAGE=sN` plants one fault.
- `predfix141_answers_decl.tsv`: every mode-line answer new or gone since the branch point ab8ba7598, declared.
- `predfix141_succ_decl.tsv`: the chain declarations: the successor chain before predrespell1201 RETIRED and
  predrespell1201's model SUPERSEDED, both the manager's ruling (r141 C24); no declared line may hold a
  non-declarable class (`traceback`, `UNDECLARED`, `NOT AS DECLARED`), transitively over the predecessors' files.
- `census141.py` + `census141_reasons.tsv`: the old-spelling census, OLD rows derived from the ruling entries'
  as-put text (each row's literal must stand in its entry), every remaining occurrence classed (r141 C25).
- `add_rulings.py`: predrespell1201's script, copied and fixed (r141 C15: the phrase matched across a line wrap; a
  RULING entry with no words reported, exit 1). `--apply` writes.
- `elide.py`: the code-span ellipsis pass (r141 C18, doc_format's ELISION IN CODE); `--apply` writes.
- `blocks_fix141.py` + `blocks/`: building_blocks.md's data carried from predfold1201's (r141 C23): blocks.tsv,
  needs_waivers.tsv, a verbatim copy of `blocks_check.py`, its output `blocks_check.out`.
- `readings141.py` / `.out`: the manager's readings a run can touch (C3, C11).
- `predfix141_model.out`, `predfix141_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- P2RUN141's rows are hand translations to python `re`; R1LOOP141 and XBRACE141 are libpcre2 10.46 through
  ../rxmodel_evidence/pcre2h.py.
- The census searches literals in inline code spans only; prose mentions are not counted.
- The lint row for `..` in a code span is proposed, not built (scripts/ is outside this lane's scope).

Lane files are historical after merge; never edited then.
