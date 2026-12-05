# checks (critic round r175, u2e2b6)

## Findings

### CHECKS-1 (CONFIRMED; severity: check/doc, the (j) claim "no answer-level red" is false; effort: small; blast: S4259 header, SAB_SUITES, checkers.md (j) AS BUILT, COMMON claim (6))
S4259's plant (accept-only `pcrec_dstate_accept_uniform`) DOES change answers, and an EXISTING `prodemit` cell catches it; the row
declares `SAB_SUITES="core"` and its header says "NO ANSWER-LEVEL red".
- Emitted-C sweep plant S4259 vs SUBJECT harness, `--harness=product -p rx --features all` (+ the row's flags), r172 population
  (159 rows) + 20 crafted dist-only patterns (358 compiles): 178 SAME (modulo the `#include` basename), 1 ERR on both
  (`(?<=ab)\bc`, the island refusal), **1 DIFF: r172 g20 `^(?:abcd\b|ab(?=cd))`**: the plant replaces a state's per-class
  `accept_cell` decode (`last_accept_position = scan_position - (accept_cell - 1)`) by `last_accept_position = scan_position`.
- Answers: `LIMIT=20 HARN=1 kit/mdrv.sh plant:S4259 OUT '^(?:abcd\b|ab(?=cd))' - 'abcde ' 6 -- --harness=product --features all`
  -> `SUMMARY cells=817413 diff=105` (e.g. `DIFF s 'abcde' 0 pcrec=0,4 pcre2=0,2`, also m and find-all); SUBJECT
  (`subjectpe`) same cells: diff=0.
- `kit/prodemit.sh plant:S4259` (TMPDIR=checks/tmp): rc 1, `FAIL: product-emit: tests/lookaround/product_value.rxt: passed 57
  failed 2` (product_value.rxt:77-83 is exactly this pattern: `m "abcde" 0 2`, `m "abcdx" 0 2`), checks failed: 1.
- product_check is BLIND to this answer move (it answers from the in-process machines, not the emitted stay/scan code):
  `kit/pc.sh plant:S4259 '^(?:abcd\b|ab(?=cd))' abcde` -> only `facts: search: state 8 accept uniformity`, no answer FAIL.
So the plant is an ANSWER bug the row mis-describes as structure-only, and its strongest, independent net (a libpcre2 answer
on emitted code) is not in the row's arm. Fix: S4259 `SAB_SUITES="core prodemit"`, header ACTUAL lists the prodemit red
(product_value.rxt `^(?:abcd\b|ab(?=cd))` "abcde"/"abcdx" want 0,2, plant 0,4), drop "NO ANSWER-LEVEL red"; same sentence in
checkers.md (j) AS BUILT. The header's two tried patterns are unanchored (no `^`), where the state with the per-class
distance is not on the decoded path; the anchored form reaches it.

### CHECKS-2 (CONFIRMED by emulation in product_check; the answer half SUSPECTED; severity: check; effort: small (one case + split the pin); blast: tests/core/product_check.c (j) pin, S4259's sibling arm)
The (j) net is independent of the accessor (the `uni` at product_check.c:1416-1422 reads `accept`/`adist`/`edge` from the
DState by hand, not through `pcrec_dstate_accept_uniform`/`pcrec_dview_accept_cmp`), but it witnesses only ONE of the
uniformity rule's two position arms. The `> 0` pin counts "differ in distance OR edge" as one number (`dist_only`), and all
3 counted states are distance witnesses: no case-list state agrees in accept and adist and differs in EDGE alone.
Emulation (product_check.c built from a scratch copy of SUBJECT's headers, linked to SUBJECT build/libpcrec.a; the edit is in
the inline accessor product_check compares against, exactly where S4259 bites):
- E1 `pcrec_dstate_accept_uniform` compares `accept` and `adist` only (EDGE arm dropped): whole product_check **rc 0, 819
  passed, 0 failed, 79 notes**, and the pin still prints `PASS: accept-uniform: 3 states ...`: GREEN.
- E2 (adist arm dropped, edge kept): red, `abcd\b|ab(?=cd): facts: search: state 7 accept uniformity` (= S4259's cell).
- E3 (loop from `u = 2`): red on 3 cases. Control (unmutated, same build recipe): 819/0, rc 0.
- An edge-only witness EXISTS outside the case list: one-pattern mode `pc_E1 '(?<!ab)c\b' abc` -> `FAIL: (?<!ab)c\b: facts:
  reverse: state 2 accept uniformity` (control: 13 passed, 0 failed); same for `(?<!ab)c|abc\b` (reverse state 2).
So dropping the EDGE member from the uniformity compare (a `pcrec_dview_dist_cmp` that forgets `edge`, or an accept_uniform
that spells two members) passes every check the subject runs in `core`. Fix: add `{ "(?<!ab)c\\b", "abc", CK_PRODUCT }` (or
`(?<!ab)c|abc\b`) to cases[] and split the pin into two `> 0` counts (accept-same-and-adist-differs; accept-and-adist-same-
and-edge-differs). SUSPECTED for the coordinator to build: plant `src/core/internal.h` accessor line ->
`if (st->up[u].accept != st->up[0].accept || st->up[u].adist != st->up[0].adist) return false;`, run core + prodemit +
`kit/mdrv.sh` on `(?<!ab)c\b` (alphabet `abc `, len 6) under the lever: whether it also moves an ANSWER (the reverse machine's
scan-edge/stay skip on state 2) is unmeasured.

### CHECKS-3 (CONFIRMED by emulation; severity: check (K35, a population nobody counts); effort: trivial; blast: run_product_emit.sh DECLINE section ~l.364-383, S4254/S4255/S4256's only per-commit net)
run_product_emit.sh's DECLINE list has no count pin and no tie to `PcrecDeclineSite`: a DELETED row is green and an
INVENTED row naming a site that does not exist is green. Its siblings in the same change are pinned (state count `-eq 51`,
EDGE_FOLDS `nfolds == listed`); DECLINE only requires `ndecl > 0`.
Emulation: a symlink farm of the SUBJECT tree with run_product_emit.sh COPIED and edited (scratch `checks/emu/V*`), run as
`PCREC=<SUBJECT>/build/pcrec-harness CC=gcc bash <farm>/tests/lookaround/run_product_emit.sh`:
- V0 (unedited copy, the control): checks failed 0, `decline: 6 decline-site witnesses`.
- V1 deletes `pinned|s|abc|2|3,3|(?<!ab)c*`: `PASS: product-emit: decline: 5 decline-site witnesses answer libpcre2's` (the
  run's other reds are V1's other planted lines, each on its own message).
- V2 adds `bogus-site|s|abc|0|2,3|(?<=ab)c`: `PASS: ... decline: 7 decline-site witnesses` (the `site` column is never read
  except in messages).
Consequence: S4255 (`pinned`) and S4256 (`scan-head`) are red ONLY on their DECLINE cell (prodemit runs above: 1 FAIL line
each, nothing else) and S4254's red is the two DECLINE compile failures alone, so deleting one of those rows silently turns
its deletion plant UNDETECTED until the next mech run. Fix: pin the row count (`[ "$ndecl" -eq 6 ]`), or better, check the
`site` column against the declared site list (the `decline_rows[]` names in src/ir/dfa.c minus the three named as
unwitnessed/cost: landing, cover-entry, landmark), so a new site without a cell or a cell for a non-site is red.

### CHECKS-4 (CONFIRMED; severity: doc (a row header's ACTUAL red-cell list); effort: small; blast: 6 headers)
Headers whose stated red cells differ from the plant's actual reds through the row's own SAB_SUITES net (each run once with
`kit/prodemit.sh` / `kit/core.sh plant:<ID>`, TMPDIR=checks/tmp; logs `checks/logs/`):
- **S3999** (edited by this subject, still stale): it says the composed witness is two `decline set ... revend_dist 4 (want
  0)` lines and S3997's reds are "98 product_check lines and two decline-set rows". Actual: 118 `reads the wrong fact` lines
  (59 per product_check run x 2 runs), THREE S3997 decline-set rows (`x(?=a\n)a$`, `[a-z]+@(?=x\n)x$` and the new
  `(?<=ab)c\s*$ LOCATE 'unanchored' (rule '=rev-end')`), and the two composed rows are now **`did not compile: pcrec:
  internal error: a machine carries a start-index column (3 rows) that no machine role maps to a priming table
  (prime_pool_emit)`**, not revend_dist. So SAB_DESC's "(the swap reaches a product artifact)" is also false now: the swap
  reaches prime_pool_emit's internal error (same shape as S4250).
- **S4251**: lists RESOLVE ANSWER cells (`(?<!ab)c+` "cc"/0 got 1,2 ...) that the net never prints: the RESOLVE loop
  `continue`s on the missing reach text (run_product_emit.sh l.418-419) before it runs the driver. Actual reds: 16 =
  `product_edge.rxt: passed 94 failed 44`, 9 blocks `carries no rx_reverse_is_accepting_at_edge\[`, `1 of 10 blocks
  reach`, 5 RESOLVE `the artifact carries no ...` lines.
- **S4253 / S4257 / S4258**: each says its red is the DECLINE cell; each is ALSO red on a .rxt file under the lever:
  `product_prime.rxt: passed 77 failed 3` (S4253), `product_value.rxt: passed 55 failed 4` (S4257), `product_value.rxt:
  passed 47 failed 12` (S4258). Not a weakness (two nets), but the header understates and readers deciding which cell is
  "the net" (CHECKS-3) are misled. S4254/S4255/S4256 headers match exactly.
- **S4252**: lists the "should FOLD" and `0 of 1` lines, omits the third red `9 of 10 blocks reach` (nit).
- **S4259**: see CHECKS-1 (the answer half and the prodemit arm).

## PROBED-AND-HELD

- Unplanted SUBJECT green on both arms: `kit/core.sh subject` checks failed 0 (24 passed); `kit/prodemit.sh subject`
  checks failed 0 (19 passed; decline 6, state count 51, 1 edge fold).
- Every plant equals its row's SAB edit(s) exactly (`git -C plants/<ID>/tree diff` holds SAB_AFTER[/2], the named file(s)),
  and every one is RED through its own SAB_SUITES arm. Plant compare classification: all 15 LOUD, none SAME, none
  SILENT-MOVE in its own arm: S4250 core 1 (the `(?<=ab)c\s*$` row, prime_pool_emit internal error; header exact);
  S4251 prodemit 16; S4252 prodemit 3 (cost plant, answers unmoved); S4253 2; S4254 2 (two DECLINE compile failures);
  S4255 1; S4256 1; S4257 2; S4258 2; S4259 core 2 (product_check + collide, `state 7 accept uniformity`, 818/819; header
  exact on core) and prodemit 1 (CHECKS-1); S3994 core 11 (incl. `harness_levers: dead lever: BIT row PRODUCT`); S3896
  core 1 (island row compiles to `char-step`, header exact); S3997 core 5; S3999 core 7; S3992 core 1 (`member
  planted_s3992: 0 lever rows`, header exact). S4254/S4255/S4256 headers match their reds exactly.
- REACH: all 8 SAB_REACH lines (S4251-S4258) print their SAB_REACH_EXPECT on the SUBJECT harness; the 7 SAB_REACH_POP rows
  (S4250, S4259, S3994, S3896, S3997, S3999, S3992) each hold >= their floor, parsed the runner's way (S4259's regex holds a
  `[|]`; the runner's `##*|`/`%|*`/`%%|*` split reads it right: 1 match, product_check.c:395).
- `python3 -I scripts/m6read_check_sab_anchors.py` on the review tree: rc 0, 1661 sabotages (1734 anchor sites) resolve,
  81 runner plants / 39 twins OK.
- S3889's retirement leaves no class unguarded: its plant (set reduced to `primed`) IS today's code; the replace class is
  S3997 (red, 59 cases x2 + 3 rows); the emptied-role class is S4257 (red); and the INVERSE (GENERAL-4 reverted, set back to
  `primed | resolves`), emulated by linking a mutated src/ir/dfa.c object ahead of SUBJECT libpcrec.a into product_check:
  rc 1, 59 `decline site rev-end reads the wrong fact` (760/819), so the hand-stated `want[]` row `p` catches it (no mech
  row, but caught per-commit; the core `(?<=ab)c\s*$ =rev-end 0` row is red on the same shape per S3997's run).
- (a) S4259's net is independent of the accessor (hand-stated `uni`, DState members read directly). Mutating the
  uniformity rule's other arms in product_check's TU (control 819/0): adist arm dropped RED (= S4259); loop from u=2 RED
  (3 cases); EDGE arm dropped GREEN (CHECKS-2). "No answer-level red" is false (CHECKS-1).
- (b) EDGE_FOLDS: a DELETED line is red (the block falls to the file table: `carries no rx_reverse_is_accepting_at_edge\[`
  + `9 of 10 blocks reach`); an INVENTED line (`(?<!ab)c+`, a real non-folding block) is red twice (`should FOLD` +
  `edge folds: 1 of 2`). State count: DELETED row red (`50 rows, pinned 51`), INVENTED row with a correct pin red (`52 rows`);
  the pin is two-sided (pin+1 red `minimized 4, pinned 5`; pin-1 red `minimized 6, pinned 5`) and the ceiling is a live
  third side (ceil below the count red `minimized 7 > the census n_after 6`). The TSV equals the census's
  forward_sigma_star rows minus exactly the 3 named multi-occurrence ids, ceilings equal n_after (51/54 by `comm`). A
  delete+invent SWAP with a correct pin stays green (the TSV is not re-derived from the census): accepted, a real measured
  row either way. DECLINE: CHECKS-3.
- Pool: emitted-C sweep S4259-plant vs SUBJECT 179 patterns (r172 159 + crafted 20), pattern length 6..37; mdrv answer
  subjects length 0..6 over `abcde ` (817,413 cells per tree); product_check one-pattern probes 19 patterns over `abc`.
- Counts: ~400 compiles (358 sweep, 2 mdrv, 8 REACH, 1 trace, ~29 product_check one-pattern runs) of 1,200; suite-wrapper
  runs 22 of 26 (core x8, prodemit x10, emulated run_product_emit.sh copies x4); 5 whole product_check runs (emulations).

## End

CRITIC COMPLETE
