# docs/dev/lanes/predfold1130_evidence/ — lane predfold1130's evidence

Evidence for docs/dev/lanes/predfold1130_report.md: four owner rulings of 2026-11-28 folded into the predicate
documents (group-over-hole, gate-beside-direct-branch, reference-placed-twice, argument-level-names; record
docs/design/plan_row_bodies/COND-FAMILY.md, from "2026-11-28 OWNER RULING — group-over-hole" to the end). Design
evidence only. Nothing here rules, and no check under `make` reads it.

## Files

- `predfold1130_model.py` is a STANDALONE python3 model, the successor of `../predfix114_evidence/predfix114_model.py`.
  - It LOADS predfix114's model unchanged, up to its checks (`# ==== CHECKS114`). The older models load through it.
  - It amends the walker GATE129 and the entry `prog` (switch `X1130[0]`; off is predfix114 as merged, the control):
    GROUPHOLE1130 (a group exactly around a hole is `${[g = X]}`), BRANCH1130 (predfix114's BRANCH114 set to
    "error"), REFTWICE1130 (a reference argument over a name placed twice reads its last placement, as the
    explicit-label spelling), LEVEL1130 (a label written as a whole argument adds no level on a path through the
    call), PLACED1130 (rulings R-1, caller-reads-placed-part: a caller read of an argument never placed, or placed
    only in part by a path, is refused). The docstring names each.
  - The checks: RULE1130 (60 programs, verdicts typed from the ruled words, with predfix114's RULE114 rows, three
    re-typed), CENSUS1130 (every printed program at the start commit, each legality move declared), SWEEP1130,
    ERRSWEEP1130, QUOTES1130 (record pinned at d95e8dc83), STALE1130, TAGS1130, READINGS1130 (each reading, both
    sides run), SUCCESSOR1130, PLANTS1130 (s1..s15; s15 a real change inside a list item of a key, caught under
    CANON1130).
  - SUCCESSOR1130 runs predfix114 in full (its SUCCESSOR114 re-runs predfold1129 and the 23 before it). It keys every
    red with predfix90's `red_key10`, every list literal in the key read as a set (CANON1130), declared in
    `predfold1130_succ_decl.tsv`. A traceback is never declarable.
  - Its verdict is its last line, `predfold1130_model: N checks, F failed`; it exits non-zero iff that line reports a
    failure.
  - Run: `timeout 14000 python3 -I -B <this dir>/predfold1130_model.py` from the worktree root, with
    `PREDFOLD1130_SUCCDIR=DIR` (an existing EMPTY scratch directory).
    - `PREDFOLD1130_LIGHT=1` skips SUCCESSOR1130. `PREDFOLD1130_READDUMP=1` reads DIR instead of re-running.
    - `PREDFOLD1130_WRITEDECL=F` writes the seen reds as a declaration draft.
    - `PREDFOLD1130_CENSUS=1` prints the census and exits 0 (`predfold1130_census.out`, committed before any edit).
    - `PREDFOLD1130_SABOTAGE=sN` plants one wrong rule, fact or text; `=all` runs every plant, one LIGHT subprocess
      each; s13 and s15 read DIR.
- `predfold1130_census.out`: the census of the documents at the start commit, committed before the fold.
- `predfold1130_succ_decl.tsv`: SUCCESSOR1130's declarations (model, red check, class, reason, key).
- `predfold1130_model.out`, `predfold1130_sabotage.out`: the committed runs at the delivered tip.

## Pinned commits

START1130 = 8354e1746; REC1130 = d95e8dc83 (the record with R-1's two entries and R-2's one, cherry-picked). The older models keep their own pins; predfold1123_model.py still reads a branch by
NAME (`lane/pred-rev28:`); those lane files are historical and not edited.

## Known limits

- predfix113's SPECLINES113 prints a list built from a set; under `python3 -I` its order changes between runs, so
  its red key is compared under CANON1130 (sorted list literals), not verbatim.
- `pair([x = A])` is not parsed by GATE129: `pair.x.d` (printed nowhere) goes to the in-force engine, which answers
  it legal; the ruling makes it an error. Not judged here.
- `hits`' `(?<:hit>${[(=) = r]})`: only the walker's verdict on `H.hit.g` is checked; MECH129 cannot build `(?>`.
- Two path reads over one labelled argument in one program (`(B.p.h: <5) & (a.h: <5)`) are refused by MECH129 (T2);
  the documents print one read per line.
- "parentheses aside" read as any number of `(`/`(?:` pairs around the hole alone (GHRX1130); no printed program
  has the wrapped form.
- The predfix114 limits stand (its CLAUDE.md).

Lane files are historical after merge; never edited then.
