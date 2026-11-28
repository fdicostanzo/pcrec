# docs/dev/lanes/predfix115_evidence/ — lane predfix115's evidence

Evidence for docs/dev/lanes/predfix115_report.md: review r115's ruled dispositions (the two 2026-11-28 evening folds,
lanes predfold1130 and predfold1131) applied to the predicate documents, and the owner's three answers that arrived
during the lane as rulings-file entries R-1..R-3 (symbol-through-call, two-caller-names, gate-beside-optional).
Design evidence only. Nothing here rules, and no check under `make` reads it.

## Files

- `predfix115_model.py` is a STANDALONE python3 model, the successor of
  `../predfold1131_evidence/predfold1131_model.py`.
  - It LOADS predfold1131's model unchanged, up to its checks (the line `if CENSUS1131:`), plus three of its later
    constants and `nkey1131` verbatim; the older models load through it.
  - It puts a FRONT END before the entry `prog`, switch `X115[0]` (off: predfold1131 as merged, the control):
    HITGATE115 (the group exactly around a hole in a provided body is the gate on that use, its name read
    mechanically from library.md; `hits.g` refused naming `hits.hit.g`), CALLERLABEL115 (`pair.x.d` refused),
    SYMCALL115 (R-1: `S.a`, `W.l.h` refused, naming the symbol sent), GATEOPT115 (R-3: a read past a gate beside an
    optional or a loop refused, naming `n.P.d`). The docstring names each.
  - The checks: RULE115 (32 programs, verdicts and texts typed from the ruled words and the record's pasted runs),
    CENSUS115 (every base program using one of the four constructs the review names: its judge counted, none
    unjudged), SWEEP115, ERRSWEEP115 (the moved errors legal under the control), HAND115 (the two lines the walker
    cannot build, against typed `re` translations), READINGS115, SPELL115 (every non-quote, non-history line of the
    six documents; its control the same search at the start commit), QUOTES115, TAGS115 (the five record entries
    applied), SUCCESSOR115, PLANTS115 (s1..s16).
  - SUCCESSOR115 runs predfold1131 in full (which re-runs predfold1130 and the 25 before it). Each red is keyed with
    predfix90's `red_key10` under predfold1130's CANON1130 (list literals sorted), declared in
    `predfix115_succ_decl.tsv`. A traceback is never declarable.
  - Its verdict is its last line, `predfix115_model: N checks, F failed`; it exits non-zero iff that line reports a
    failure.
  - Run: `timeout 3000 python3 -I -B <this dir>/predfix115_model.py` from the worktree root, with
    `PREDFIX115_SUCCDIR=DIR` (an existing EMPTY scratch directory).
    - `PREDFIX115_LIGHT=1` skips SUCCESSOR115. `PREDFIX115_READDUMP=1` reads DIR instead of re-running.
    - `PREDFIX115_WRITEDECL=F` writes the seen reds as a declaration draft.
    - `PREDFIX115_SABOTAGE=sN` plants one wrong rule, fact or text; `=all` runs every plant, one LIGHT subprocess
      each; s14 reads DIR.
- `predfix115_succ_decl.tsv`: SUCCESSOR115's declarations (model, red check, class, reason, key).
- `predfix115_model.out`, `predfix115_sabotage.out`: the committed runs at the delivered tip.

## Pinned commits

START115 = 7fd1c4f03 (the lane's start); REC115 = 99f837801 (the record's last entry applied, gate-beside-optional,
cherry-picked unchanged from the manager's 67c99d5f0 as R-3 asked).

## Known limits

- `&` between patterns is beyond the evidence engine: the gate-beside-optional `&` line (ruled legal, the direct
  `d`) is run by hand translation (HAND115), as is `$a` on a symbol (the in-force engine refuses `$` on a symbol).
- GRID-3's path and forwarded-reference cells are refused by the front end (unmodelled); their readings are run in
  their own spellings (READINGS115). The last-placement warning is not modelled (no evidence engine raises
  warnings; warning-count's answers are the same under both readings).
- The one-path count of a place with two caller names (R-2's reading) reaches no printed program.
- The predfold1131 limits stand (its CLAUDE.md).

Lane files are historical after merge; never edited then.
