# docs/dev/lanes/predfold1132_evidence/ — lane predfold1132's evidence

Evidence for docs/dev/lanes/predfold1132_report.md: the fold of three owner rulings of 2026-11-28 (night) into the
predicate documents (settings-counted-where-set, reference-forms, resolve-then-insert) with review r115's
GENERAL-3 + GRID-5 (one sentence for "a level and its names", core/labels/rule/gates) and GENERAL-6 (one sentence
for "the last placement", core/labels/flow). Design evidence only. Nothing here rules, and no check under `make`
reads it.

## Files

- `predfold1132_model.py` is a STANDALONE python3 model, the successor of
  `../predfix115_evidence/predfix115_model.py`.
  - It LOADS predfix115's model unchanged, up to its checks (the line `RULE115 = [`), plus its readers
    `parse_modes115`, `spell115` and `OLDSP115` verbatim; the older models load through it.
  - REF1132 (reference-forms): a front end before the entry `prog`, switch `X1132[0]` (off: predfix115 as merged,
    the control). A call of a `=n` macro is inlined where the argument is a path or the body passes `n` on.
  - RESOLVE1132 (resolve-then-insert): a brute-force engine for a place holding the result of `&`/`~` (a hole, or
    `any_case` through its body). Mode "result" resolves once, then widens under an explicit `i` by every re-casing
    of the text (exhaustive, up to 18 letters); mode "sides" is the rule before the fold (the control).
  - The checks: RULE1132 (23 programs, typed verdicts and texts), RECORD1132 (the record's pasted
    result-first/sides-first table, the 781-text cost counts, the 820-text count), CENSUS1132 (the census at the
    start: the moves against the typed MOVES1132), SWEEP1132 and ERRSWEEP1132 (a ratchet: a line kept verbatim
    keeps its start-commit verdict; a new or changed line is run), RESOLVESWEEP1132 (the control reproduces the
    start's lines, the rulings the fold's), SPELL1132, QUOTES1132, TAGS1132 (the eight record entries applied),
    SUCCESSOR1132, PLANTS1132 (s1..s13).
  - SUCCESSOR1132 runs predfix115 in full (it re-runs predfold1131 and the 26 before it). Each red is keyed with
    predfix90's `red_key10` under predfold1130's CANON1130 and declared in `predfold1132_succ_decl.tsv`.
  - Its verdict is its last line, `predfold1132_model: N checks, F failed`; it exits non-zero iff that line reports
    a failure.
  - Run: `timeout 15000 python3 -I -B <this dir>/predfold1132_model.py` from the worktree root, with
    `PREDFOLD1132_SUCCDIR=DIR` (an existing EMPTY scratch directory).
    - `PREDFOLD1132_LIGHT=1` skips SUCCESSOR1132. `PREDFOLD1132_READDUMP=1` reads DIR instead of re-running.
    - `PREDFOLD1132_WRITEDECL=F` writes the seen reds as a declaration draft.
    - `PREDFOLD1132_CENSUS=1` prints the census at the start commit and exits 0.
    - `PREDFOLD1132_SABOTAGE=sN` plants one wrong rule, fact or text; `=all` runs every plant, one LIGHT subprocess
      each; s12 reads DIR.
- `predfold1132_census.out`: the census at the start commit, committed before any document edit.
- `predfold1132_succ_decl.tsv`: SUCCESSOR1132's declarations (model, red check, class, reason, key).
- `predfold1132_model.out`, `predfold1132_sabotage.out`: the committed runs at the delivered tip.

## Pinned commits

START1132 = REC1132 = af66eb13a (the lane's start; the record's last entry applied is resolve-then-insert).

## Known limits

- The in-force engine cannot build `&` between patterns in a hole; RESOLVE1132 judges those places by brute force
  over the printed texts only, and it does not carry labels (labels in a widened result: UNTESTED).
- "Regular" (line 4) is modelled for the backreference only; a test on a label's value and a lookaround that
  prevents an automaton are not built.
- An explicit `-i` over a resolved `&`/`~` is NOT RULED; RESOLVE1132 refuses it as such.
- The warning (last placement, warning-count) is not modelled: no evidence engine raises warnings.
- The predfix115 limits stand (its CLAUDE.md).

Lane files are historical after merge; never edited then.
