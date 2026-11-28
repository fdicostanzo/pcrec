# docs/dev/lanes/predfold1131_evidence/ — lane predfold1131's evidence

Evidence for docs/dev/lanes/predfold1131_report.md: the owner's 2026-11-28 rulings on argument kinds folded into the
predicate documents (argument-kinds, its line 3 withdrawn by symbol-two-names; chain-setting ruled then dropped,
parked; record docs/design/plan_row_bodies/COND-FAMILY.md, from "2026-11-28 OWNER, DISCUSSION and a PROPOSAL on
reference-call-mark" to the end). Design evidence only. Nothing here rules, and no check under `make` reads it.

## Files

- `predfold1131_model.py` is a STANDALONE python3 model, the successor of
  `../predfold1130_evidence/predfold1130_model.py`.
  - It LOADS predfold1130's model unchanged, up to its checks (`# ==== CHECKS1130`); the older models load through it.
  - It puts a FRONT END before the entry `prog`, switch `X1131[0]` (off: predfold1130 as merged, the control). The
    front end reads the ruled spellings and hands the in-force engine its own, built mechanically from the text:
    OLD1131 (the old `x:`, `l = x:`, `((=year))` refused), SYM1131 (`a=`, `x=`, `_=`; a mark at one end only refused),
    TWO1131 (symbol-two-names: a declined symbol the body reads is a fresh private name; a caller name sent to two
    symbols keeps the body's names inside), REFW1131 (`=date`: line 7's call errors, the body never places it, the
    call inlined with the body's name read as the caller's), LIST1131 (`=(=year)` handed on as `((=year))`). The
    docstring names each.
  - The checks: RULE1131 (26 programs, verdicts and texts typed from the ruled words and the record's runs),
    CENSUS1131, SWEEP1131 (keys respelled by `nkey1131`), ERRSWEEP1131, SPELL1131 (no current printed program keeps
    `x:)`, `x:,` or `((=`; its control the same search at the start commit), QUOTES1131, TAGS1131, READINGS1131,
    SUCCESSOR1131, PLANTS1131 (s1..s14).
  - SUCCESSOR1131 runs predfold1130 in full (which re-runs predfix114 and the 24 before it). Each red is keyed with
    predfix90's `red_key10` under predfold1130's CANON1130 (list literals sorted), declared in
    `predfold1131_succ_decl.tsv`. A traceback is never declarable.
  - Its verdict is its last line, `predfold1131_model: N checks, F failed`; it exits non-zero iff that line reports
    a failure.
  - Run: `timeout 14000 python3 -I -B <this dir>/predfold1131_model.py` from the worktree root, with
    `PREDFOLD1131_SUCCDIR=DIR` (an existing EMPTY scratch directory).
    - `PREDFOLD1131_LIGHT=1` skips SUCCESSOR1131. `PREDFOLD1131_READDUMP=1` reads DIR instead of re-running.
    - `PREDFOLD1131_WRITEDECL=F` writes the seen reds as a declaration draft.
    - `PREDFOLD1131_CENSUS=1` prints the census and exits 0 (`predfold1131_census.out`, committed before any edit).
    - `PREDFOLD1131_SABOTAGE=sN` plants one wrong rule, fact or text; `=all` runs every plant, one LIGHT subprocess
      each; s14 reads DIR.
- `predfold1131_census.out`: the census of the documents at the start commit, committed before the fold.
- `predfold1131_succ_decl.tsv`: SUCCESSOR1131's declarations (model, red check, class, reason, key).
- `predfold1131_model.out`, `predfold1131_sabotage.out`: the committed runs at the delivered tip.

## Pinned commits

START1131 = REC1131 = 10cc6fde1 (no rulings-file entry; the record's last entry applied is symbol-two-names).

## Known limits

- The front end is textual: TWO1131's shared-name case is modelled for a `[a = X]` placement only (an rx-text
  `(?<:${a}>...)` placement under a shared name is refused as unmodelled); REFW1131 models a call whose parameters
  are all `=date` references (a reference beside another kind is refused as unmodelled; no printed program has one).
- A path through a symbol's call (`S.a`) and `$a` on a symbol are not modelled (the evidence walker does not read a
  symbol's call; the fallback refuses both); the documents print neither.
- The predfold1130 limits stand (its CLAUDE.md).

Lane files are historical after merge; never edited then.
