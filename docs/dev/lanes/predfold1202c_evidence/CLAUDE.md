# docs/dev/lanes/predfold1202c_evidence/ — lane predfold1202c's evidence

Evidence for docs/dev/lanes/predfold1202c_report.md: the manager's direct fold of absent-domain (a) re-greened,
`math`, `assert`, `json` moved into `pcrec` (the 2026-12-02 MANAGER entry's SETTLED item), and review r142's GENFORM-7
parked as parked/ideas/absent-set. Design evidence only; nothing here rules and no check under `make` reads it. The
model here is the predicate evidence CHAIN HEAD, successor of ../predfix142_evidence/predfix142_model.py.

## Files

- `predfold1202c_model.py`: checks SUCC1202C, DOMAIN1202C, MODULE1202C, GENFORM1202C, BLOCKS1202C (the docstring says
  each); plants s1..s5, one per check. Labels are read through a per-pass marker group. Verdict: its last line; exit
  non-zero iff a check fails. Run from the worktree root: `timeout 900 python3 -I -B <this dir>/predfold1202c_model.py`;
  `PREDFOLD1202C_SABOTAGE=sN`.
- `predfold1202c_succ_decl.tsv`: the 33 lines of predfix142's re-run that differ from its committed .out, each with its
  reason (its reds SUCC142, DOMAIN142, BLOCKS142).
- `census.py`, `census.tsv`: the spellings of `math`, `assert`, `json` in the six predicate files, at the launch commit
  and at the tip (MODULE1202C re-runs it and compares).
- `fold1202c_apply.py`: the document edits as applied (record only; not re-runnable on the delivered tree).
- `blocks_fold1202c.py`, `blocks/`: building_blocks' data carried from predfold1202b's (one noblock row for the new
  parked piece, `assert`'s reason cell), a verbatim `blocks_check.py`, needs_waivers.tsv, its output `blocks_check.out`.
- `predfold1202c_model.out`, `predfold1202c_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The domain is computed over a finite pool of subjects (every string up to length 2 or 3 on a small alphabet).
- The D-entry and the arithmetic are hand models run inside libpcre2 callouts: they show the documents agree with the
  readings, not that the readings are right. The fold checks are presence/absence of named sentences.

Lane files are historical after merge; never edited then.
