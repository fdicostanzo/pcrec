# Lane u7design: [CHECKERS] unit U7, the exact-span row, design

## Summary

U7 has a build-ready design: `docs/design/checkers/span_row.md`, split into units U7a-U7e, with pointers from checkers.md
§1.3 and the U7 row. It is design only; nothing under src/, cli/, lib/ or memfn/ changed.

- **The rules hold in a model.** 541,456 enumerated cases (WHOLE, SEARCHED, FIND-ALL each) give 0 differences between the
  machine, a brute-force definition and libpcre2 with a callout. Two planted rule errors both go red.
- **Match order is already ruled** (D196 item 1, join-order): the left side decides. No owner question.
- **The complement needs no length bound.** The brief says "bounded bodies"; the accepted architecture note limits that to
  negative lookarounds. I followed the note.
- **A hazard the sketch missed:** pcrec deletes an atomic group when it is harmless to the first path. Under `&` it is not
  harmless: `(?>\d+) & /^\d$/` on `12` is (1,2), and without the group (0,1). It is a binding check and a plant in U7b.
- **The span row should need no new emitted code**, because nothing is pending when a match is accepted. This is read from
  the code, not built; U7c's gate tests it.
- **Anchors are resolved before lowering.** The sketch's PEEK member becomes a later unit, for anchors that are at the edge
  on only some paths; those are refused at first.
- `--engine=vm`, and `&` beside captures or backreferences, are refused until a VM route exists.

## Runs

From the worktree tree 2c26df114, `D=docs/design/checkers/checkers_model/span`; outputs in `D/out/`; all together 17 s.

| run | result |
|---|---|
| `python3 D/run_span.py named` | 14 programs, all three answers the same |
| `python3 D/run_span.py core` / `ctx` / `anch` | 289,304 / 82,560 / 169,592 cases, 0 differences; 1,176 anch programs refused by rule |
| `PLANT=dead-in P2=0 ... ctx`, `PLANT=revnotest P2=0 ... ctx` | 30,503 and 5,318 wrong cells: both red |
| `python3 D/count_span.py` | the state counts in the Size section |
| `grep -rnE "case A_LOOK" src \| wc -l`; `-rlE` | 85 lines, 29 files |
| `build/pcrec -p rx --features atomic-groups -o - --pattern '(?>a+)'` (main tree's binary) | `RX_ENGINE "dfa"`: the group is deleted |
| `build/pcrec -p rx -o - --pattern 'a.{16}'` (same binary) | VM, "dfa overflowed: >32000 states" |

The first core and anch runs had 14,310 and 359 mismatches from a bug in the model's own checker builder; fixed, all re-run.
The atomic witness and the libpcre2 spelling probes were one-off scripts and are not committed.

Not run: no pcrec build, no `make test`, no timing.

## Decisions for the owner

1. **first-writer**: what writes the first `&`: a test-only entry, an opt-in pcrec pattern syntax, or the predicate front end?
   Leaning: the test-only entry for the mechanism, then the opt-in syntax. Without a writer, U7 lands and nobody can use it.
2. **span-size-limit**: keep D206's 16,384-cell budget for `&`, where going over is a refusal, or use only the
   32,000-state cap? Leaning: keep it.
3. **filter-reads-outside** (carried, not needed for U7): may an operand piece look outside the stretch? U7 keeps the compile error.

For the manager: does D212 add. 1 cover building U7a-U7d before a writer exists? And the census stop rule in span_row.md is
mine; change it before the census runs, not after.

## Build units

| unit | content |
|---|---|
| U7a | five answer-identical refactors |
| U7b | the `A_BOOL` kind, every switch arm, the anchor resolver, refusals; dark |
| U7c | START/TEST rows in the product, all five machines, callout oracle; dark |
| U7d | engine selection, size refusal, facts, emitted code end to end; dark |
| U7e | the first writer, with its spec hunk |

Gates and plants per unit are in span_row.md "Build units, in landing order"; the fail-fast census comes before the go.

## Checks

- `make -s test-plan-lint`: rc 0. `make test-doc-lint`: rc 0.
- `python3 -I scripts/summary_lint.py --drift`: rc 0, 1 drift: `docs/summary/checkers_lookaround.md` cites checkers.md, which
  this lane edited (two pointers). The summary is outside this lane's edits; the manager re-verifies it at the merge.
- Premise test at the start: `grep -rnE "A_BOOL" src` gives 0 hits; U2's product and checker builder are present.

## STATE AT HANDOFF

- Branch lane/u7design, base 2c26df114; not merged or pushed. The base is behind main; I did not rebase.
- Rulings file: empty; no entry applied.
- Next: the critic round, the predicate manager's review, then the two owner questions and the census go.
- Owed: none.
