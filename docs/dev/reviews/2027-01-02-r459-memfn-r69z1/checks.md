# Critic checks, round memfn-r69z1

## Findings

### CHECK-1 two controls of the walk-loop form run over an empty list, and nothing says so
CONFIRMED. tests/memfn/wrap_shape_check.py, main(): `for pat, fl, _h, _w, cls in [x for x in wits if x[4] == "0<d<w"]:` guards the controls "the bound cut" and "LIM written with w". The narrowing to class z made every witness `w=d=0` or `raise`, so the list is empty: neither control runs, neither is counted, and evidence/wrap_loop.log (98 passed, 0 failed) holds no line for them. The module header ("Then the bound cut and LIM written with w at the d > 0 witness") and the comment over the block still promise both.
Severity: maintenance. Effort: S. Fix: delete the loop, its header and comment sentences (the class has no text any more, D77), and keep "the bound cut" as a row of the per-clause table on `\b[A-Z]` if no row there already cuts it.

### CHECK-2 the opt-in RAISE check is red on the subject as built, at every row
CONFIRMED. `python3 -I SUBJECT/tests/memfn/walkloop_raise_check.py --pcrec SUBJECT/build/pcrec --out DIR --gcc gcc --clang clang` prints `walkloop raise: FAIL rows=0 failed=12` (g0008, g0026, g0040: `uses []: not one loop macro site`, no RAISE, no clamped start, condition line 0 times). Its three patterns (walkloop_raise.gen.py) have w > 0, so since the class-z narrowing none holds a loop macro. No answer arm of it runs at all. `make` never runs it, so nothing reports this; tests/memfn/CLAUDE.md, S6017's header ("outside mech, tests/memfn/walkloop_raise_check.py (SHAPE)") still credit it.
Severity: maintenance. Effort: S. Fix: add blocks at class-z RAISE sites to walkloop_raise.gen.py (`\b[\xc7-\xff]`, `\b[A-Z]`, `\b[\x10-\x15]`), regenerate the .rxt, and keep the three old rows as no-macro rows or drop them from BLOCKS' shape leg.

### CHECK-3 walkloop_raise.rxt reaches no loop macro
CONFIRMED. `k.py has subject` at its three patterns (default flags and --no-captures): none, none, none. The file's header says "the window search's loop macro at a RAISE site" and credits its cases with proving the answers there. Its 41 case lines run today's inline loop only, so they would stay green under any fault in the loop macro. Same fix as CHECK-2 (one change, one re-pin of the census lines).
Severity: maintenance. Effort: S.

### CHECK-4 S5995's witness no longer reaches its site: the plant changes nothing at it
CONFIRMED (reach half). S5995 (band 4 -> 5) probes and its null witness both use `[jkxzq][a-z]`, which has w = 1. loop_walk_holds now asks `w->chi == 0` too, so the site is refused with the band at 5 as well: SAB_REACH prints `FIVE-NO-WL FIVE-WALKS` on the clean compiler AND on plants/S5995/pcrec. wrap_shape_check.py's NULL_WITNESSES row "five compares, outside the band 1 to 4" is a null for the wrong reason (its w). What the suite then sees of the plant is measured below (CHECK-5).
Severity: maintenance. Effort: S. Fix: use `[jkxzq]` (d = w = 0, five compares) in the REACH lines, in the null list and in the header.

### CHECK-5 S5995 is UNDETECTED: the band clause is not asked at one-arm sites, and no witness or null has five compares at class z
CONFIRMED. The whole walk-loop form at --every 1 (wrap_shape_check.py's own main(), every compile answered in process by the kit built with S5995's plant; the in-process texts are byte-equal to the CLI's on 5 probes) ends `checks passed: 98 / checks failed: 0` on the plant: movers 219 byte / 74 utf8 against floors 190 / 73. 30 (encoding, pattern) texts move, so the plant is NOT equivalent: five-compare walks such as `[jkxzq]` now hold the loop macro. Same result with the plant's own binary at --every 400. Two reasons: (a) in wl_shape, `if one: pass` stands before `elif want is None: probs.append(folded)`, and folded is where wl_gcc_arm reports "a loop macro at a walk of N compares"; every new site is one-arm (test `(1)`), so the band is computed and its refusal dropped; the same order also drops "the walk macro's body is not B-walk's" and "not a compare chain" there, at 183 of 190 byte movers; (b) the null `[jkxzq][a-z]` is refused by w = 1 (CHECK-4). The floors are one-sided, so 29 extra movers pass. The row says SAB_EXPECT=DETECTED and its only suite is simdfloor.
Severity: maintenance (a gate that no longer gates a judged boundary: five compares FAILED the first rule). Effort: S. Fix: report `folded` whenever `want is None`, one-arm or not; compare the literal only when a gcc arm stands; add nulls `[jkxzq]` (one-arm) and `(?<![a-c])[jkxzq]` (two-arm); give the "band" control a one-arm case; make the walk-loop mover count exact, not a floor.

### CHECK-6 both opt-in axes tables still hold the pre-narrowing floors and a witness that no longer moves
CONFIRMED. tests/axes/memfn_arm.py MEMFN_CLASS `walk-loop` (both layers) and scripts/emit_sweep.py DIFFER_PINS `--memfn=no-walk-loop` pin 214 byte / 104 utf8 with witness `\d{8}`. On the subject the movers are 190 / 73 (the coordinator's whole-corpus sweep; wrap_shape_check.py's own re-pinned floors), and `\d{8}` has w = 7: `k.py has subject '\d{8}'` = none, its default and deny artifacts are one text. So `make test-axes` goes red at 4 cells by floor and 4 by witness, and the sweep's `--arms start` at 2 floors and its manifest. wrap_shape_check.py was re-pinned in the same change; these two readers of the same number were not. tests/memfn/run_class_population.sh compares row names only, so `make test` stays green.
Severity: maintenance. Effort: S. Fix: 190 / 73, witness `\b[A-Z]` (and keep `(?:[.!?])`), the comments with them.

### CHECK-7 S5389's anchor is gone: the subject moved its line and did not re-anchor the row
CONFIRMED. tests/mech/sabotages/S5389_front_before_text.sh (suite memfnreach, EXPECT DETECTED, COUNT 1) edits `                (w->text_first && run != (pass == 0))) {` in memfn/src/window_test.c. Occurrences: 1 in BASE, 0 in the SUBJECT (the line is now wf_entry_skipped's `return ...;`). The row cannot be planted, so nothing plants the text-first order. Found by counting SAB_BEFORE of every row whose file the subject changed: 526 anchors, this one bad. Note for the re-anchor: the rule now feeds wf_test_is_true as well, so re-run the row's detector and do not only fix the spelling.
Severity: maintenance. Effort: S. Fix: anchor on `           (w->text_first && run != (pass == 0));` and plant `==`.

### CHECK-8 the facts exemption for `_WL` / `_WT` is reached by no real artifact
CONFIRMED by reading and `k.py has`. run_facts_checks.sh exempts `_MF<h>_W[VLT](`; its two walk witnesses are `\d{8}` (w = 7) and `\w` (a table walk), and neither holds a loop macro now. The reach count nwalk is one sum with floor 1, met by `_WV` alone, so the L and T halves rest on the two hand-written control lines. A spelling change of WL or WT in the kit would not red here before a user's pattern did.
Severity: maintenance. Effort: S. Fix: add `walk|\b[A-Z]|--no-captures` to the spec list and floor the `_WL(` lines on their own.

### CHECK-9 the gcc arm's answers rest on 8 corpus blocks, 76 cases, none of them a RAISE site
CONFIRMED. Every .rxt block compiled with its own flags, features and encoding (9749 blocks, 9114 compile; a block's `pcrec`/`tune`/`engine` columns not applied): 135 hold the one-arm text, 8 the two-arm text: multiline.rxt:350 (25 cases), b3_rows.rxt:981 (4), composition_d27.rxt:3398 (11, all no-match) and :10135 (11), group_shapes.rxt:1009 and :1020 (7 + 7), search_loops.rxt:206 (7), ctxnode.rxt:162 (4). None has RAISE before its use, so the clamped start `S + (C < N ? C : N)` is run by no answer case anywhere in `make test`; the two files written for this (walkloop_raise.rxt, walkloop_mixed.rxt) hold none and one-arm only. S6017 is red through one witness alone (8 failures, all `[wrap-shape-witness]`, no corpus pattern moves).
Severity: maintenance. Effort: S. Fix: with CHECK-2/3's re-aimed blocks; add `\b[\xc7-\xff]` and two or three two-arm patterns with starts 0..N and subjects of 0, 1 and 40+ bytes.

### CHECK-10 S6075's first edit does nothing at any admitted site
CONFIRMED. Edit 1 is `if (w->chi) .. else <today's line>`, and loop_walk_holds requires chi == 0. plants/S6075a (edit 1 alone) moves no byte over 5388 generated patterns x 3 flag sets (1099 loop-macro texts); the corpus run is in the table below. Detection is edit 2's alone. The header says as much, but the row still carries SAB_FILE2/BEFORE2, and its REACH line WL-STOP-LIMIT-D0 prints on clean and plant alike. At w = 0 edit 2 is itself equivalent in answers by construction (P < L is C < N), so the row guards text only, as it states.
Severity: maintenance. Effort: S. Fix: make edit 2 the row's one edit, drop the D0 reach line.

### CHECK-11 two widened readers have no reach left: the `_WT` half
CONFIRMED on the sample. memfn/tests/g2_vspan.py's expanded_calls follows `_W[VLT]` macros to count span-selector calls, and simd_floor_check.py's callers_of says WL's arms name WT and WT names the span helper. At class z no WT calls any helper: 0 of 588 WT lines (1/4 of the generated family, 7 hand patterns with 20 to 40 byte spans, and the 190 byte movers, at x86-64-v3 and armv8-a). Both would pass with that code removed. Not wrong, but nothing tests it.
Severity: maintenance. Effort: S. Fix: a small in-script control for each (a hand text whose WT calls the helper), or return both to the base spelling with the w > 0 text (D77).

### CHECK-12 the D252 check's macro list misses common compiler tests
CONFIRMED by calling check_reads on a one-line source: `#if __clang_minor__`, `__apple_build_version__`, `__GNUC_STDC_INLINE__` and `__has_builtin(__builtin_expect)` each give no problem in clause (b); clause (c) uses the same MACROS list for emitted literals. The header promises "no compiler macro appears outside a string literal".
Severity: maintenance (small). Effort: S. Fix: match `__(GNUC|clang|apple_build|INTEL|llvm)\w*` and `__has_(builtin|attribute|feature|extension)`, with a control per family.

### CHECK-13 a compiler that drops the gcc arm at the control witness kills the checker instead of reporting
CONFIRMED. With ALWAYS1 (one arm everywhere) wrap_shape_check.py --form walk-loop ends in `TypeError: expected string or bytes-like object, got 'NoneType'` (wl_clause_controls, `re.sub(.., g, ..)` with g None). main() prints its FAIL lines only at the end, so the good diagnosis (the one-arm clause, red at all 24 moved texts) is lost and no trailer is written; run_simd_floor.sh still goes red, without the reason, and a mech row of this shape would read as an anomaly rather than a catch.
Severity: maintenance. Effort: S. Fix: return a "did not apply" row when `g is None`, as the function already does for a missing block.

### Table 1: each check item
Columns: item | asserts | on the subject | what reds it | after the narrowing.
- wrap_shape_check walk-loop, corpus leg | mover = declared shape, floors 190/73 | green at --every 1 (in process; 190/73) | S5990, S5991, S5992, S5996, S5997, S6075, NOPAIR, ALWAYS1/2 | band, B-walk and chain clauses unread at 183 of 190 byte movers (CHECK-5); floors one-sided
- its 7 witnesses x 4 targets | class, holds, moves | green | the same, and S6017 / NOCLAMPFLAG through the raise witness only | reach the site
- its 6 nulls | default = deny text | green | NOCHI through `\d{8}` and the w = 1 raise null | `[jkxzq][a-z]` null for another reason (CHECK-4)
- its per-clause controls (23 clauses) | each clause red by its own plant | green, 98 passed | a deleted clause | host `\b[A-Z]` is two-arm, no one-arm control; the 0<d<w loop is empty (CHECK-1)
- DEFAULT_EXTRA, memfn_one | walk-vector form read with the loop denied | green (coordinator's log) | two --memfn flags | live
- simd_floor_check WL witness and WL_PLANTS 1 to 3 | pair admitted, 3 plants red | green at x86-64, x86-64-v3, armv8-a (--every 900; the only FAILs are population floors, the same four on any sample) | NOPAIR (no clean mover with a pair) | live, one NAMED host; callers_of's WT path unreached (CHECK-11)
- compiler_agnostic_check | D252 clauses a to d, readers | 15/0 (coordinator's log) | S5999 through (b), run here on the planted source | live; macro list short (CHECK-12)
- walkloop_raise_check.py | clamp text, 5 arms | RED, 12 failures | - | dead (CHECK-2)
- walkloop_raise.rxt (45 lines) | answers at RAISE | answers stand | no loop-macro fault | watches nothing of its subject (CHECK-3)
- walkloop_mixed.rxt (26 lines) | mixed-set answers | 3 of 3 one-arm | a wrong chain in the walk macro | the gcc arm it was written for is not in it
- memfn_arm.py, emit_sweep.py pins | floors 214/104, `\d{8}` | RED when run | - | stale (CHECK-6); the c-vm zero cells stand
- IDENT_MEMFN `walk-loop` | name list | present | a missing row | live
- decider_census 86 / 91 | deciders listed | 126/0, run here | S2985-type plants | live
- populations.tsv kit_include_h 1 | one header | 1 file | an added header | live
- d3_floor / d3_census | compiles +6, one new vm member | not run (a suite); +6 = the 6 new blocks | a lost block | live
- g2_vspan expanded_calls | selector calls counted through macros | not run | - | macro path unreached (CHECK-11)
- run_facts_checks exemption | `_W[VLT](` skipped | not run; anchor and reach of S5899 stand | S5899 through the control | L and T without a real artifact (CHECK-8)
- identity pins 36aa7da3b (A and B) | emitted bytes = pin's | `git diff 36aa7da3b SUBJECT -- src cli lib memfn/src memfn/include` is empty | any later src change | a self-pin: it cannot see a fault in this change, only after it
- rxtsource pins +2 files, +6 blocks, +71 lines; startset +6 rows | census | 26 + 45 = 71 counted, 6 blocks | a lost line | live, and move again with CHECK-2's fix
- ABI_EXPECT 126, S693 126 -> 124 | abi | anchor count 1 | an unbumped abi | live

### Table 2: planted rows and single-clause plants
Full walk-loop form at --every 1 in process (`*` = all 555 walk-macro sites at two layouts plus the witness legs). Texts moved counts (flags, pattern) pairs.
- S5990: RED, 101 failures: no declared block found (uses, stray). REACH differs on the plant.
- S5991: RED, 42: literal. REACH differs.
- S5992: RED, 40: literal. REACH differs.
- S5995: GREEN, 30 texts moved. REACH the same on the plant. SURVIVOR, not equivalent; `[jkxzq]` shows it.
- S5996: RED, 355: move-call. REACH differs (first line).
- S5997: RED, 926: place, uses, stray. REACH differs.
- S5999: RED through (b), run on the planted source; REACH prints its lines on clean.
- S6017: RED, 8, the raise witness alone. REACH differs.
- S6075: RED, 42: bound-folded. First REACH line the same on the plant, second differs.
- S6075a: GREEN, 0 texts: equivalent (CHECK-10). S6075b*: RED, bound-folded.
- NOCHI: RED, 8: null-text at 2 nulls x 4 targets; 27 more byte and 35 more utf8 movers pass the floors.
- NOOFF, NORESTART, NOSTONE, NOWALK (corpus at --every 1) and NOKLO*, NOPASS*: GREEN, 0 texts moved over the corpus; also 0 over 5388 generated patterns x 3 flag sets and 1320 directed compiles. Equivalent by reading: chi == 0 with a stop offset never negative; a WALK pick renders under S-restart alone; a table walk needs 6 compares and k <= 4; k = 0 is a full or empty stop, refused earlier; no run compare was seen in a class-z test (0 directed cases), so the text-first pass has nothing to skip. These clauses are restatements, not guards. No witness shows them; none is owed.
- NOCLAMPFLAG*: RED, 8, raise witness. ALWAYS1*: RED (one-arm), then the checker dies (CHECK-13). ALWAYS2*: RED, one-arm at 502 texts. NOPAIR*: RED, pair-dropped.
- S5892, S5899: REACH prints its line on the clean tree; anchors stand; their suites were not run on the plant. S693: anchor stands.

## PROBED-AND-HELD

- Anchors: 526 SAB_BEFORE texts of rows whose file the subject changed, each counted against the subject: 525 match SAB_COUNT, 1 does not (CHECK-7). Own counter, not m6read_check_sab_anchors.py; whether each plant still compiles was not checked.
- REACH of 11 rows run on the clean compiler: all print the expected lines. On the plant: 8 rows run.
- In-process driver (checks/drv): the subject's libpcrec.a with the planted kit file linked ahead of it; byte-equal to the CLI on 5 probes, and the whole form on the unplanted build gives the coordinator's 98/0 and 190/73.
- Corpus sweeps at --every 1: the subject and 14 plants, 6906 byte + 6977 utf8 patterns, default and deny, plus 52 witness cells each.
- Generated family: 5388 patterns x 3 flag sets, 16164 compiles accepted, 737 two-arm, 362 one-arm, 235 RAISE sites, 315 pairs.
- simd_floor_check at --every 900 on the subject and on S5995's binary: same lines; C18 does not see S5995 on that sample.
- pcrec and cc runs each under 2000. No answers were compared, so no subject pool and no minimum length to state.
- NOT done: make, whole suites, mech itself; the landwalk, facts, g2, d3 and rxtsource suites on any plant.

## End
CRITIC COMPLETE
