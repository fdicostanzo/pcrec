# docs/dev/lanes/predfold1202_evidence/ — lane predfold1202's evidence

Evidence for docs/dev/lanes/predfold1202_report.md: the five late 2026-12-01 record entries (default-equals,
tuple-brackets, the VM-verdict OBSERVATION, vm-switch-in-set-one, default-imports) folded into the predicate documents
and docs/dev/pred/building_blocks.md. Design evidence only; nothing here rules and no check under `make` reads it. The
model here is the predicate evidence CHAIN HEAD, successor of ../predfix141_evidence/predfix141_model.py.

## Files

- `predfold1202_model.py`: checks SUCC1202, BRACES1202 (libpcre2, the LABEL through a per-pass marker), ALT63,
  NAMEGRID1202, DEFEQ1202, TUPLE1202, VERDICT1202, VMSWITCH1202, IMPORTS1202, CITES1202, CENSUS1202, BLOCKS1202 (the
  docstring says each); plants s1..s12, one per check. Verdict: its last line; exit non-zero iff a check fails. Run
  from the worktree root: `timeout 900 python3 -I -B <this dir>/predfold1202_model.py`; `PREDFOLD1202_SABOTAGE=sN`.
- `predfold1202_succ_decl.tsv`: the successor declarations (the launch-tree CITES141 red, LAUNCH; the CENSUS141 red at
  this tip, DECLARED, caused by tuple-brackets).
- `fold1202_apply.py`: the document edits, each asserted to hit once; run once, then
  `../predfix141_evidence/add_rulings.py --apply`. Re-run on the launch tree it reproduces the delivered files.
- `blocks_fold1202.py` + `blocks/`: building_blocks.md's data carried from predfix141's (blocks.tsv, needs_waivers.tsv,
  a verbatim `blocks_check.py`, its output `blocks_check.out`) and the building_blocks.md edits.
- `census/`: a verbatim copy of predfix141's `census141.py` with its reasons file carried through tuple-brackets.
- `predfold1202_model.out`, `predfold1202_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- ALT63 is python `re` (ASCII); the Unicode `\w` size question and PCRE's UCP set are not run.
- BRACES1202's set membership and dictionary order are a hand model of the condition, run inside libpcre2 callouts.
- The fold checks are presence/absence of named sentences; they do not judge meaning.

Lane files are historical after merge; never edited then.
