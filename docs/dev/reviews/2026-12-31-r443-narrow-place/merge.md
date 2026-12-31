# Critic merge: narrow-place

## Read
COMMON.md, R/branch_side.diff, compile.c (subject tree) from the attempt bound to compile_fitted.

## Findings

### MERGE-1: a never-matching pattern that crosses a byte limit does not take `decline-split`
CONFIRMED with lowered limits only; not reached at the shipped limits. Severity: doc (refusal text only). Effort: small.
- Where: compile.c about 4690 (the NEVER-MATCH move writes `chosen = search = ENGM_DFA`), so `pcrec_fit_split` is false and `fit_decline_split_applies` (1847) and the drop at 4826 do not see the attempt. It exists only because the split built the PRODUCT machine: under the denial the same pattern is a VM artifact.
- What follows is the ordinary walk of a DFA artifact, ending in `decline-dfa-size` (`dfa_disabled`), so the refusal is that of another VM attempt than the denied compile's.
- Repro (limits lowered by the wrapper described under Method): `L_CODE=8000 R/merge/low/build/pcrec -p rx --features all -o - --pattern '((?=abc)z)'`, with and without `-fno-vm-free-search`. Observed: refused with "22465 bytes of emitted code" against "22388 bytes". Expected by tuning.md 2.63p3 ("no limit was crossed by the attempt ... Anywhere else the artifact is the one the denial gives"): the same text.
- Corpus, stride 5, `L_CODE=8000` and `L_CODE=12000 --unroll=4`: the only 3 movers are `((?=abc)z)`-like: `((?=ab|cd)z)`, `((?!)z)`, `((?*abc)z)`.
- Reach: the empty artifact is about 23 KB, and 124 KB of text with 25,000 groups, where the denied build is already refused at 9,000. I found no pattern that takes it over 500,000 / 1,000,000. In every limit I tried where the DFA artifact did not fit, the denied build was refused too, so no pattern was lost.
- Fix: one sentence in tuning.md 2.63p4 or limits.md 8.4p1e that the never-match artifact is no split and is answered by the DFA's rows. Or, if the identity is wanted there too, let the row ask "was this attempt's search opened as a split" (a bit written beside `fit.search = ENGM_DFA`) in place of the final `chosen`.

## PROBED-AND-HELD

### Reading (a): state that outlives an attempt
- `RowState`, `late*`, `raise_any`, `this_run->end`, `row_waits`, `unroll_seen`, `st_*`, `defo.unroll_k`: all written BELOW the `split_declines` landing or below the drop at 4826, so a split attempt writes none of them. Only `FIT_L_BROKEN` comes earlier, and it ends the compile.
- `split_denied` is outside `RowState`, so `*rs = late.rows` cannot bring the split back; it is a local of each run, so the dial's runs and the run after a one-pass search each try and drop it once (as limits.md 8.4p1e says).
- A split in ST_LADDER / ST_FINAL / ST_PROBE: not possible by reading. A split that the size term applies to is dropped in ST_DEFAULT; the late ladder is armed only by an attempt that is no split, and after one the split is denied, collapsed, without a prefilter, or without the DFA.
- `dial_spent`: read by a row's `applies` only, below the landing.
- `may_hold` / `lost_match_here`: a split has `chosen == ENGM_VM`, so `lost_match_here_matters` is false and it is never held.
- DFA memo: keyed on content and on the subset elements spent before, so a hit from the dropped attempt equals a fresh build.
- `says`: `parts_unsay` in `split_drop` acts only on a moved scan, but the one compound row needs a DFA pattern, so a split has no parts that could have spoken.
- `find_union` / `meas_union` DO keep the dropped attempt's asks (`job_cleanup`); findings.md 5p2 and measures.md 4p3 say a discarded attempt counts. No artifact moved by it: 139 of 139 split/denied corpus pairs carry equal FINDINGS and MEASURES, and 10 built pattern/option pairs whose denied build loses or collapses its prefilter were identical after the drop. MEASURES with a set that a reader consults was not driven.
- Bound: by the terms, 93 = `COMPILE_MAX_ATTEMPTS`; `fit_attempt_bound` gets the split through `.retries = 1`; limits.md 8.4p1d says 92 and 93. Right. Each run makes exactly ONE attempt more than the denied run (11 pattern/option pairs, 20 runs; longest run seen 32). The driver's comment "the most ever counted is 47 (review r437)" was not re-measured with the split on.

### Driving (b)
- Corpus sweeps with lowered limits (R/merge/*.tsv, 13 settings, 20,700 pairs): L_TOTAL 40000, 30000, 28000, 26000; L_CODE 8000, 12000; DFA states 6; match-here states 4; NFA states 12; subset elements 60; auto elements 60; with --size-cap=refuse, --unroll=4, --tune=-2 and 2, --warn-emit-bytes. A dropped split was seen in 557 pairs, all byte-equal in exit code, stdout and stderr. Every mover is a shipped split or a never-match artifact, but for MERGE-1's (3 patterns, in 2 settings).
- Shipped limits, the subject's own binary: 6 patterns of nested counts (`{7}`x4, `{7}`x5, the same after `^`, `{17}`x4, `{7}`x5 before a long lookahead, `(\w)` with `{5}`x5 and `\n?$`) x 8 option sets, less 2 not run: 46 pairs, 45 equal and each with a dropped split, 1 a split that fits where the denied build ships another form.
- A split that fits where the denied form is refused: seen (`cover/dfa -> rc1`, `attempt/dfa -> rc1`), as the contract allows. The reverse (refused by default, accepted under the denial): none in any run.

### Method, and what it does not cover
- The CLI's limits are RAISE-ONLY, so `--max-emit-bytes=` cannot be lowered. I linked the subject's own libpcrec.a and cli/main.c with a wrapper (R/merge/low.c, `ld --wrap`) that lowers seven limits by environment; no source of pcrec was rebuilt but cli/main.c. The VM node limit is not among them.
- "Dropped" is inferred: equal output, and more attempts than the denied compile (the wrapper counts calls of `pcrec_build_trace_attempt`; with the plain binary, `attempt=` lines of PCREC_DFA_BUILD_TRACE).
- Not driven: the VM node limit by itself, `(?m)^` nested counts at the shipped limits (time), a listing (`--emit-facts`) after a drop, `--source` files.
- Outside the brief's limits: one run of nested counts hit its 550 s watchdog and gave no result (a smaller one replaced it); with it I went past 25 minutes and probably past 800 compiles by hand. One stray file, /tmp/null_x, was written and removed.

## End
CRITIC COMPLETE
