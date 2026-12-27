# r392 — code round on the search-code kit's three bug repairs (R-59, R-61, R-63), 2026-12-26

**RULED (main, 2026-12-26 23:4x).** All dispositions accepted, with these changes: F8 and F9 are FIX-NOW (small, and the plants need them);
F10 is FIX-NOW with F8, as K229's class: E-find states its three facts, and E-generic's `moved` is read and either fixed or shown harmless;
F11 FIX-NOW. All land together from one branch, lane/kitbugs.

**DONE (lane kitbugs, docs/dev/lanes/kitbugs_report.md).** One correction, to F3: S5213 did not lose its only witness. alloc_check's W9
plants an internal error at 60 points of `^abc|x+$` and was there since K235; with the plant and the mapping 45 of the 60 are swallowed
(red). The row now names it. E-generic's `moved` (F10) was the same defect: 11 of 11 sites, with its predicate as it was.

- **R-59 / K222** (a refused kit heap block answers `MF_NOMEM`) and **R-61 / K223** (`measures_check` no longer quadratic):
  lane/memfn-r59 7eaf4c4bd, base cc69499fe, with `docs/dev/lanes/r59oom_evidence/main_mapping.diff` (pcrec's side, main applies it).
- **R-63 / K229** (five row predicates held wider than their contracts): lane/memfn-r63 72370ae95, base 56149479f.
- Main at the freeze: 5870359cb. The patch applies to it and to R-59. The two branches merge without a conflict; R-59 into main
  conflicts in one document, `docs/dev/history/claude_md/docs__dev__lanes.md`.

## Verdict

| unit | code | may land |
|---|---|---|
| R-59, plain build | right: every refused kit block reads out of memory, no leak | after F2, F3, F4, F5 (main's commit) and F6, F7 (kit) |
| R-61 | right: same answers as the old scan | yes; F9 is wanted with it, not a condition |
| R-63 | right: no choice moves | NO, not before F1: `make test` goes red |

## Lenses as run (one coordinator, three critics, reports denied to them)

| lens | model | question | found |
|---|---|---|---|
| oom | opus | on which path is a refused block misread, leaked, or raised from an unsafe place? | F2 to F7 |
| rows | sonnet | is each predicate as wide as its contract, and does a choice move? | F8, F10 |
| checks | sonnet | which defect does each new check miss? | F1, F7, F8, F9, F11 |

## Findings ("verified": the coordinator ran it or read the lines itself)

**F1 (CHECKS-1, widened by the coordinator) — FIX-NOW, blocks R-63. Four check rows and one plant quote text that R-63 changed.**
`tests/memfn/purity_rows.tsv` rows A-model, A-mass, E_FUNC, E_STMT and `tests/memfn/run_finder.sh` (`purity_plant a-mass`) name the
old source lines; the branch changed no test. Verified: `run_purity_reach.sh` on the branch prints "its text does not occur exactly
once" for the four rows; the fifth is read only (the plant wants the whole old line, which is gone). Both run in
`make test-memfn-finder`, part of `make test`.
Fix: re-anchor all five in the same branch, then run `make test-memfn-finder` whole. For A-model, A-mass and the plant the new text is
the new `return entry_is(...) && ...` line; for the E rows it is `{ e_func_holds,` and `{ e_stmt_holds,`.

**F2 (OOM-3) — FIX-NOW, main's commit. The patch breaks sabotage row S3097.** Its BEFORE text,
`if (mf_wdecide(pcrec_memfn_art(cx), cs, NULL, MF_WCALL_NONE, &w,`, occurs once before the patch and not after. It is the only row
that moves, of 373 on the two files. Verified by grep. Fix: anchor on `refused = mf_wdecide(...)`.

**F3 (OOM-4) — FIX-NOW, main's commit. S5213 loses its only witness**, as K222's entry foresaw. `^abc|x+$`, each of 896 kit heap calls
refused: with the plant and no patch 896 compiles succeed (the red); with the plant and the patch all 896 say out of memory (no red).
The rule it holds (an internal error in a part refuses the whole compile) is then held by nothing. Critic's run; the row's text verified.
Fix: a planted internal error inside a part as its witness, and a corrected `SAB_DESC`.

**F4 (OOM-5, CHECKS-5) — FIX-NOW, main's commit. No test sees the mapping.** `tests/core/alloc_check.c` (`kit_nomem`, exit 8, `n_kit`, the
two NOTEs) and `tests/core/cli_alloc_check.py` (`KIT`) still accept "internal error: the memfn kit refused". So the mapping can be
deleted with everything green. R-59's own DONE WHEN asks for their removal. Verified by reading.
Fix: remove them; the same trials then demand "out of memory", and that is the test of the mapping.

**F5 (OOM-6) — FIX-NOW, main's commit (contract text).** match_api.md §8.1 still states K222 as a gap; so do the comment at
`PCREC_CAUSE_INTERNAL` in `src/core/internal.h` and K222 itself. Verified.

**F6 (OOM-1) — FIX-NOW, small, R-59. In a traced kit the form hash still answers -1 for out of memory.** `fh_render`
(`memfn/src/formhash.c`, five `if (mf_emit(...) ...) goto out;`) drops `mf_emit`'s `MF_NOMEM`. Verified by a run that refuses each heap
call once: 16 of 19 form instances answer -1 at least once; `mf_form_hash("span-vector")` 81 of 507, `"pair"` 28 of 124. The plain
build: 0 of 772. Nothing leaks. No shipped build is affected, but memfn.h promises it for the trace build too.
Fix: keep `mf_emit`'s answer at the five sites (one helper) and set `nomem` from it.

**F7 (OOM-2, CHECKS-3) — FIX-NOW with F6. The new check cannot see F6.** Its form-hash case uses `settest`, the one id whose renderer never
calls `mf_emit`; `st_set`/`st_tab` and `fh_vprintf`'s large buffer are not reached either. Two plants there (a silent `big`; no
`nomem = 1` at `st_set`) pass today and go red with `span-vector`. Fix: add cases for `pair` and `span-vector`, each with its floor.

**F8 (ROWS-2, CHECKS-2) — PLAN, or with F1. The repaired predicates are only partly held, and by nothing in `make test`.** Whole-row reverts,
12 sample patterns, traced build (verified):

| row reverted to its old predicate | would_decline in the n2 sample | elsewhere |
|---|---|---|
| E-func / A-parked / A-mass | 9 / 11 / 2 | A-parked: 81 in the traced purity run |
| A-model | 0 | 11 in the traced purity run |
| E-stmt | 0 | no witness found |

(The rows critic counted A-mass as unseen: in the old tree A-parked's record hides it. Reverted alone, it shows.) No output byte moves for
any of them. The branch adds no make target for `run_n2_sample.sh`, so R-63's "run clean somewhere standing" is still open: the lane's
report holds the hunks, and they are main's to apply. Fix: apply them; and in `run_finder.sh`'s traced purity part demand zero
`table=wf[AE] ... would_decline=1` lines (0 today, red for A-parked and A-model).

**F9 (CHECKS-6) — PLAN, cheap, R-61. The growth test is the only test of "a key twice", and it misses three wrong twin tests**: the wrong one
of two equal rows marked (changes which refusal comes first), no tie-break in the sort, a two-row set not checked. All three pass today.
Fix: in `mf_begin_work.c` add `[a,a]`, `[a,a,bad value]` (both: twice) and `[a,bad value,a]` (the value's text).

**F10 (ROWS-1, confirmed by the coordinator) — PLAN. A sixth row has K229's defect: E-find.** `e_find_holds` states neither form, handoff nor
`moved`, which its contract keys. A FUNC / RETURN site with an expression floor, traced: `row=E-find verdict=DECLINED:PRED_HOLDS`,
`would_decline=1`, chosen E-generic. Answers are right (the gate asks first). 6,847 corpus patterns do not reach it. E-generic ignores
`moved` in the same way (read, not run). Fix: state the three facts, as R-63 does for its rows; record it under K229, whose class it is.

**F11 (CHECKS-4, CHECKS-5) — DOC / small, R-59.** The driver's header says a refusal leaves the art unpoisoned, but every call takes a fresh art,
so nothing tests it. `mf_form_hash_cls` can ignore a failure unseen (a plant survives). No case for the EMIT ask or a STMT frame; they use
the same allocator and the same last test. Fix: test `mf_art_error` after each refused ask; add one `mf_form_hash_cls` case.

**F12 (ROWS-3) — REJECTED.** `e_func_holds` tests `!= MF_WFLOOR_EXPR` where the contract says SUBJECT. An unstated floor passes both; an
unknown value is refused earlier, in `window_check.c`.

## The four questions, answered

1. **R-59.** Census by grep: `window_ask.c` (`wd_alloc`, `wf_agree`), `formhash.c`, `compose.c` (one traced block); all else is the caller's
   arena. All are mapped but F6. The patch covers all three `mf_wdecide` calls and, through `kit_check`, every define, use, call and emit;
   the calls outside it cannot answer `MF_NOMEM`. The longjmp is safe at all four places: `pcrec_frame_land` restores `pf.quiet` and the
   trace depth (`src/core/frame.c`), `req_run_at` raises after its `done:`, and no caller owns heap there.
2. **R-61.** Old against new on 600,000 random sets of 0 to 8 rows (empty, NULL and foreign keys, two faults in a row): 0 differences. Its two
   blocks are the caller's arena's, so a longjmp frees them with the compile.
3. **R-63.** Each predicate implies every field its contract keys (F12 the only gap in form). No choice moves: `walk_row` asks the gate before
   the predicate, and each added test is implied by the gate's pass. Another row with the defect: E-find (F10). The finder, precheck,
   generic and presence tables were checked by trace only, not row by row.
4. **Checks.** F1, F4, F7, F8, F9, F11; the rows are below.

## Owed sabotage rows

R-59 needs a new matrix arm that runs `tests/memfn/run_nomem.sh` (none does), here `memfnnomem`. "Red" = the critic planted it and saw the
suite's own driver go red.

| id | edit | suite | state |
|---|---|---|---|
| S5700 | `mf_wdecide`: last `if (hp.oom)` to `if (0)` | memfnnomem | red |
| S5701 | `wdecide_framed`: `return MF_NOMEM` to `return -1` | memfnnomem | red |
| S5702 | `mf_wdecide`: no `wd_free(&hp)` | memfnnomem | red |
| S5703 | `wf_agree`: `*nomem = asked_rc == MF_NOMEM` to `= 0` | memfnnomem | red |
| S5704 | `define_sel`: `kit_nomem` to `kit_fail` at `qr` | memfnnomem | red |
| S5705 | `fh_alloc`: no `else a->oom = 1` | memfnnomem | red |
| S5706 | `fh_vprintf`: a refused `big` says nothing | memfnnomem | after F7 |
| S5707 | `fh_render`: no `nomem = 1` at `st_set` | memfnnomem | after F7 |
| S5708 | `fh_render`: `mf_emit`'s answer dropped again | memfnnomem | after F6, F7; not run |
| S5709 | `window_reply_ask`: no `MF_NOMEM` branch | resource (alloc_check) | after F4; not run |
| S5720 | `key_twice_marks`: `k++` to `k += 2` | resource | red |
| S5721 | the per-row `strcmp` scan back | resource | not run |
| S5722 | `again[v[k].i]` to `again[v[k - 1].i]` | resource | after F9 |
| S5723 | `m < 2` to `m < 3` | resource | after F9 |
| S5730 | A-parked without its entry test | n2sample | red (11) |
| S5731 | A-mass without its entry test | n2sample | red (2) |
| S5732 | A-model without its entry test | memfnfinder | after F8's zero test |
| S5733 | E-func: `!= EXPR` to `== SUBJECT` (too narrow) | memfnfinder | red (its define count, 81) |
| S5734 | E-func back to `e_legacy_holds` | n2sample | red (9) |

No row for E-stmt until a witness exists, nor for `!hp.oom &&` in the framed guard (no effect on the site tested). Main also owes the repairs of S3097 (F2) and S5213 (F3).

## Probed and held

- pcrec with the patch, 14 patterns, 1,888 single refusals of the kit's heap: all "out of memory"; 0 internal errors, 0 successes, 0 leaks.
- The compile driver treats the two causes alike before any retry row, and a compound part passes out of memory on (K228 stands).
- R-63 against its base: 6,847 corpus patterns (6,232 compile) at the default, and 167 patterns under six option sets (default, `-i`,
  `no-window-search`, that with `no-window-skip`, `-fmemfn-simd=x86-64`, `no-span-loop`): 0 bytes differ.
- Fourteen plants in the kit's heap paths go red in the new driver. S3250's new anchor matches once; the 437 other rows on the files the
  two branches touch still match (counted, not run).

## Not read, not run

`make test-memfn-finder` whole and any `make test-*` section (the owner's evening); alloc_check on the patched tree; a pcrec built with
`-DMF_TRACE -DPCREC_CAND_TRACE`; the matrix, S668 and S689 included (the lane's cloud verdict was not read); denies and SIMD over the
whole corpus; the kit's G2 families against R-63's plants.
