# Lane k285lim: limits tests that make the compiler shrink its output late

## Result
One pair of growth cells, `memory/end_tail` (`tests/growth/cells.tsv`): `(?:a(b)c){3}` repeated, then `(\s+){2}$`.

| cell | n | kind | this build | build before the K285 fix (63e0dc1fe) |
|---|---|---|---|---|
| `memory/end_tail` | 499 | limit (with a main) | compiles, matcher runs | compiles |
| `memory/end_tail_past` | 501 | stability | refused, emitted code 500,668 of 500,000 | RED: `internal error: re-emitting at --unroll=8 ...` |
| `memory/end_tail_past` | 550 | stability (the K285 witness) | refused, 547,365 | RED: the same internal error |

At n = 500 the library driver still compiles the pattern without a main (the CLI's `--emit-main` build is refused
there), so the stability size is 501. No new defect was found. `cloud_growth_shards.tsv` is regenerated
(`make cloud-reweight KIND=growth`; the three new cells carry ESTIMATE weights).

## Rows reached and not reached after the unroll ladder
Reached: `drop-end-mark` only.

The other eight were not reached, and by reading the code they cannot follow the ladder. The ladder runs only for a VM
attempt (`size_term_applies`, `unroll_could_fit`: `fit.chosen == ENGM_VM`):

| row | why no ladder precedes it |
|---|---|
| `drop-anchored`, `drop-premul`, `decline-dfa-size` | their `applies` needs a DFA artifact (`anchored_ok`, or `fit.chosen == ENGM_DFA`) |
| `drop-compound` | compound conjunct A1: the DFA was chosen for the pattern (`src/core/compound.c:280`) |
| `decline-product` | needs `product.dfa`, set where the DFA is chosen (`select_engine.c:1952`) or for a split (`compile.c:4491`), and a split attempt takes `decline-split`, an earlier row. Every VM-hybrid arrival traced had a product node and `dfa=0` |
| `drop-landmark-walk` | the walk's machine is built with the DFA machines (`lmwalk_build`); every VM arrival traced had `lm_built=0`. The weakest of these arguments: no proof that no hybrid builds it |
| `sel1-collapse`, `sel1-drop` | a DFA state overflow happens while the machines are built, before anything is emitted, so it is met on the first attempt, not after a ladder |

What was tried (about 50 shapes at the shipped limits): a repeated unit (`(?:a(b)c){3}`, 200 to 550 times) combined
with a DFA-overflow part, a collapsed-prefilter part, the K177 `[ab]*a[ab]{13}...` shape, two landmark-walk shapes,
lookbehinds `(?<=a{30})`, `(?<=a{3000})`, a lookahead `(?=a{300}b)`, an `\s*$` tail, each with and without the
`(\s+){2}$` tail. Only the `drop-end-mark` shapes arrived after the ladder.

Method: a `-DPCREC_CAND_TRACE` build of a scratch copy of the tree with one added line after
`const FitRung *rung = fit_walk(&fs, labels);` in `compile.c`, printing `st_phase`, `rung->name`,
`cx.product.first`, `cx.product.dfa`, `fit.chosen`, `lm_built`. `st_phase == 2` is `ST_FINAL`.

Reached at the shipped limits but before any ladder, and NOT given cells (they are outside the task's "after the
ladder", and the fallback table's own witnesses already compile them): `sel1-collapse`, `sel1-drop`, `drop-premul`,
`decline-dfa-size`. A limit/stability pair at the emitted-size edge for those would be a separate, optional addition.

## Validation
- `run_growth.py --selftest` ok; `--pairs` lists `memory/end_tail` paired (499 / 501, 550); `--shard-check` PASS
  (1621 cells, each once).
- Every `PCREC_MAX_VM_EMIT_CODE_BYTES` cell of `cells.tsv`, the new ones included (41 cells), `-j 6`: 199 runs
  passed, 0 failed, 26 s wall.
- New cells alone, `-j 1`: 15 runs passed, 23 s wall.
- `make -s strict` rc 0; `make test-plan-lint test-doc-lint` rc 0.
- Not run on the box: the growth sweep's library (ASan) stage for the new cells; the cloud run covers it.
- `summary_lint.py --drift` names `docs/summary/search_kit.md` (D251): not from this lane.

## Cloud run
`scripts/cloudrun --owner main --kind growth --name k285lim --ref ef6c9ba87`; `git ls-remote origin`:

    ef6c9ba87220ca9430ac65cc0164f1504a34e8df	refs/heads/cloud/main/growth/k285lim

The verdict is owed (arrives to main as CLOUD-DONE).

## STATE AT HANDOFF
STATE: complete but for the cloud verdict. Branch lane/k285lim, not pushed. No ruling was given (no rulings file).
OWED: the cloud growth run above; no box job.
