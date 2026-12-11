# CRITIC checks: u3bb (r208)

## Findings

### CHECK-1 -- S4481 does not test C-B1: its named detector never runs in `prodemit`; the red is the state-count pin, identical on V1 (assertion deleted). C-B3/C-B4 are not committed checks.
CONFIRMED. Severity: design (check) / maintenance. Effort: small. Blast radius: C-B1 is unguarded by any re-runnable check; the sabotage matrix reports S4481 DETECTED for a reason unrelated to the assertion.
- Row text (tests/mech/sabotages/S4481_hybrid_lowered_from_product.sh:6-13): "Detector: the scope assertion in dfa_form_derive ... run_product_emit.sh's lever compiles go red". But every `run_product_emit.sh` compile that runs the emitter uses `LEVERS="--harness=product --engine=dfa"` (run_product_emit.sh:97, 341-350, 608). With the engine forced, `fit.chosen == ENGM_DFA`, so `exact_lo` is already `product` and the plant changes nothing. The only un-forced lever compiles are STATE COUNT (:570) and CHKBUILDS (:587). Both read only the `PCREC_DFA_BUILD_TRACE` line, which is printed before the emitter, and both ignore the exit status. So the scope assertion's refusal is never what makes the suite red.
- What is red: STATE COUNT, on the six capture rows of tests/lookaround/product_state_count.tsv (d27/matrix.rxt:1196 `((?<=abc)z)`, :1252, :1684, :1744, :2745, :2808). Measured with `PCREC_DFA_BUILD_TRACE=1 <tree>/build/pcrec-harness --harness=product -p rx --features all -o x.c --pattern '((?<=abc)z)'`: SUBJECT `minimized=2` (the pin is 2), S4481 `minimized=5`, V1 `minimized=5`. Both planted compiles exit 1. S4481 fails on the assertion. V1 fails on a different guard: "a primed machine's seed calls `rx_prime_fwd` but no walk was emitted" (seed_prime_call). On `((?<=xyz)a+xyz)` V1 fails on "a prefilter keeps a re-entry site at a negative K". So `prodemit` goes equally red on S4481 and V1, and nothing in the tree can tell whether the assertion is present. The REACH witness `((?<=xyz)a+xyz)` is in no `prodemit` population at all (K35: the REACH witness is not the witness that detects).
- The design's C-B1 row (two edits; the detector is "the witness's compile, expected to fail with the internal error, exits 0") was not built. Its named net, C-B4 ("no `vm` artifact moves", re-run with the build as the third arm), and C-B3 (the mover list) are not committed anywhere. `grep -rn 'C-B4\|C-B3'` over src/ tests/ scripts/ docs/spec finds 0 hits, so they exist as lane evidence only and cannot be re-run.
- Fix shape: re-point S4481's comment and REACH at the state-count rows, which is the true detector. If the assertion is meant to be guarded, add one `prodemit` cell: an un-forced lever compile of a lookbehind hybrid (e.g. `((?<=xyz)a+xyz)`) that must exit 0 and stamp `RX_VM_PREFILTER "hybrid"`. That cell makes S4481 red through the assertion's own refusal. On today's tree V1 stays caught by the state-count pins and by the two guards above, so the design's two-edit row is not needed.

### CHECK-2 -- S4253: its REACH witness does not move under the plant, and its mechanism text is wrong. The red comes from the other two `reseed` cells.
CONFIRMED. Severity: maintenance (check). Effort: trivial. Blast radius: one row's REACH and comment; detection itself holds.
- Repro (kit `ev.sh`, `--harness=product --engine=dfa`, every start offset, compared with libpcre2 10.46). On plant:S4253 the row's own named witness `(?<!bc)XYZ(?:bcXYZ)*d` on `XYZbcXYZd` stamps `handoff` and answers `0,9`, the same as libpcre2 and SUBJECT, so it does NOT move. The red cells are the other two `reseed` DECLINE cells:
  - `(?<=zq)(?<!bzq)X(?:bzqX)*c` on `?zqXbzqXc` from 0: got `-`, libpcre2 `3,9`.
  - `(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]` on `?YZQWbYZQWx`: got `-`, libpcre2 `5,11`.
- Mechanism. The row says "a re-seeding row serves it and the moved reseed drops the in-flight match". Under the plant, `pcrec_dfa_reseed_writes` (src/ir/dfa.c `pcrec_dfa_reseed_writes`: `needs_seed || (primed && !pcrec_dfa_site_declines(d, PCREC_DSITE_RESEED))`) still reads the RESEED row, which declines on fact-FAILS machines. So `pf_emit_ofs_reseed` emits NO reseed at all (the artifact has 0 primed-reseed lines). The restart keeps a stale state: ADMIT's `move, STALE`, not a fresh one.
- K35: SAB_REACH (`XYZbcXYZd`'s `byte-class` + `primed_seed_state` on the clean tree) is not the cell that goes red. Fix: re-aim REACH at the zq or YZQW cell and correct the comment's mechanism and its "ACTUAL red cell" line.

### CHECK-3 -- V2 (window-reseed emptied) moves no answer, but it is LOUD, so retiring S4254/S4416 drops a killable plant. The `cost` row also has no net and is the only thing keeping offset-set/run-pinned rows off primed machines.
CONFIRMED. Severity: maintenance (check coverage). Effort: small. Blast radius: run_product_emit.sh DECLINE_PLANTS comment, decline_rows[] window-reseed comment (src/ir/dfa.c), the S4254 retirement.
- Answers: 0 diffs on V2.
  - The 156 distinct lever movers ($R/sweep/lever_movers.txt), `--harness=product`, 150 random subjects each from the pattern's own alphabet (23,244 subjects; 3,019 matching; 98 patterns with at least one match), every start offset plus find-all, against libpcre2.
  - The 8 product_reseed.rxt blocks, the 12 DECLINE cells and F-4's controls under `--engine=dfa`.
  - So the retirement's answer claim holds.
- Not silent. On V2 three fact-FAILS compiles REFUSE with "internal error: the window family's reply sets RE-SEED (path reseed) and NEXT took `byte-class`[-bounded], which does not re-seed":
  - `(?<!bc)XYZ(?:bcXYZ)*d`: the `reseed` DECLINE cell 3.
  - `(?<!bc)\bXYZ(?:bcXYZ)*d`: the `hat-reseed` cell.
  - `(?<!-x)XY(?:-xXY)*!`.
  - In `prodemit` the first two are `bad "decline reseed ...: does not compile"` and `bad "decline hat-reseed ..."` lines, so a hand row of S4254's shape with SAB_SUITES=prodemit would be DETECTED. The retirement text ("the emptied row moved no answer", run_product_emit.sh DECLINE_PLANTS comment) omits that the plant is still killed.
- Coverage. Among the 156 movers, V2 moves 33 primed artifacts from `handoff` to `offset-set` (25), `offset-set-bounded` (2), `run-pinned` (5) or `run-pinned-bounded` (1). RESEED (s0-stale) admits those rows on primed machines. Only WINDOW_RESEED, a `cost` row with no named net, keeps them away (landmark, the other `cost` row, names S3998/S4000). The design's "offset-set rows UNREACHABLE on primed machines" therefore rests on an unplanted price row. Answers on V2 were right on that population, so this is a coverage gap, not a wrong answer.
- Fix shape: keep an S4254-shape hand row on `prodemit`, whose red is the refusal on DECLINE cell 3, or name the window-reseed price row's net beside landmark's.

### CHECK-4 -- S186's header still claims a corpus answer detector. On today's tree the corpus §6 rows do not reach the skip, and with the reach flag the plant moves no §6 answer. Only §2b's text grep catches it, though `prodemit` now has answer reds.
CONFIRMED (pre-existing in substance; touched by this lane's re-anchor). Severity: maintenance (check). Effort: trivial. Blast radius: tests/mech/sabotages/S186_ofsskip_no_reseed.sh header and SAB_SUITES.
- Default compile of `\b[0-9]{2}-[0-9]{2}` and `\bat [a-z]` (offset_skip.rxt §6, the harness's default flags) stamps `DFA_PREFILTER none`, so the skip is not reached.
- With run_offset_skip.sh's own `--memfn=no-window-search` both stamp `offset-set-bounded`. plant:S186 drops both reseed lines, yet every §6 subject (`a12-34`, `z12-34`, `912-34`, `_12-34`, `bat x`, `_at x`, `9at x`, ...) answers as libpcre2 at every start offset (diff 0). So "the corpus rows ... would survive a rewrite of the emitter" no longer holds; run_offset_skip.sh §2b's text grep (:263) is the only net in its suites.
- Under the lever S186 now moves answers: `(?<!item )done` on `item done x item done`: got `17 21`, libpcre2 `-` (product_reseed.rxt block 1). That cell is the same one S4483 uses. Fix: add `prodemit` to S186's SAB_SUITES and update its figure line.

### CHECK-5 -- the generated plant S4482 (hat-reseed emptied) is red only because the artifact fails to compile in gcc; pcrec emits C that does not compile, with no internal error
CONFIRMED. Severity: nit/maintenance. Effort: trivial (comment), small (a guard). Blast radius: decline_rows[] hat-reseed comment (src/ir/dfa.c), `dfa_reseed_exact`.
- Repro: plant:V4, `--harness=product --engine=dfa --pattern '(?<!bc)\bXYZ(?:bcXYZ)*d'` exits 0 and stamps `first-memchr-bounded`. rx.c:261 reads `rx_forward_seed_state[...]`, a table that is never emitted on a primed machine, so gcc fails with "undeclared". The `prodemit` DECLINE cell reports "the driver does not build or run", which matches the `--plants` grep, so the row is red.
- But the comment's claim ("the hat is what a deleted row would reach", implying an answer red) is not what happens. A premise breach here should be pcrec's internal error, as `seed_prime_call` already does for a missing walk, rather than an uncompilable artifact.

## PROBED-AND-HELD

Method. Kit `emit.sh`, plus my evaluator `$R/checks/ev.sh`: emit once, then compare every start offset and find-all with libpcre2 10.46. It ran over 25 patterns: the 8 product_reseed.rxt blocks with their subjects, the 12 DECLINE cells (all but rev-end, whose subject has a newline), F-4's four controls, and the S3405/S468/S186 witnesses. These were run under `--harness=product --engine=dfa` on SUBJECT, BASE and the 18 plants: 475 compiles. Extra runs:
- 15 lever-hybrid patterns on SUBJECT, S4481 and V1: 45 compiles.
- V5 over the 156 lever movers: 156 compiles.
- V2 over the same 156 with random subjects: 156 compiles.
- State-count rows on SUBJECT and S4481: 102 compiles.
- Default-arm checks: about 30 compiles.

Total about 965 compiles. The shortest detecting witness is 5 bytes (`xyxac`, `acabc`); the random pool reached length 1.

(a) Per row. SAME = no answer moves. LOUD = something goes red.
- S4483: LOUD in `prodemit`. `(?<!item )done` on `item done x item done`: got `17 21`, libpcre2 `-` (block 1, line `n "item done x item done"`). The YZQW, `y*`, `(?<=ab)c\b` and run-pinned blocks are red too. Each block also fails the FILES REACH text, because the plant rewrites the walk call to `0 *`. REACH and the detecting witness are the same.
- S4484: LOUD. `(?<=abc)(?<!xabc)y*` on `xabccabc` from 0: got `-`, libpcre2 `8 8` (line `m "xabccabc" 8 8`). It is the only red cell; REACH is the same witness.
- S4485: LOUD. `(?<=abc)\b` on `abcbabca`: got `7 7`, libpcre2 `-` (line `n "abcbabca"`). REACH is the same.
- S4486: LOUD. `(?<=xy)x(?!ab)ac` on `xyxac`: got `-`, libpcre2 `2 5`. The bounded twin (`xyxabxyxac`) and the users block are red too. REACH is the same. ADMIT `move, STALE`: the landing keeps the old state.
- S4487 and S4488: LOUD. Both are refused on `(?<=abc)(?<!xabc)y*` with "state 3 carries a scan edge and is named by seed family seed[0] (column row 2)". Row 2 is past 0, so the old `s1u`/`s1g`-only loop could not have seen it, which is the design's C-B2 control. Both rows have one detector, the agreement check. No two-edit control shows that S4487 would be caught if that check were gone; not pursued.
- S3405: LOUD. The default `(?<=xyz)a+xyz` is refused with "a prefilter keeps a re-entry site at a negative K" (prechecks). SUBJECT stamps VM hybrid, `memchr`, K -3, which matches SAB_REACH. It moves nothing under the lever, as expected.
- S468: LOUD. `\bcat\b --memfn=no-window-search` on `zcat cat` from 0: got `1 4`, libpcre2 `5 8`. It is red on 13 lever cells too.
- S3884: core. I cannot run product_check (suite). In `prodemit` it is LOUD on all four F-4 controls (for example `XYZbcXYZd`: `-` against `0,9`), and the `run-pinned` blocks fall back to BASE's refusal.
- S4480: core. Traces show the fact `s0_fresh=1` on all four controls' search machines under the plant, against 0 on SUBJECT. product_check's letter reads the minimized machine, which is SUBJECT's 0, so they disagree and core goes red. It is also red on 4 answer cells in `prodemit`, which is not in its SAB_SUITES.
- S4253: CHECK-2. S4481: CHECK-1. S186: CHECK-4 (its §2b text check holds it).
- V3 (S4415): LOUD on all three reseed cells and the YZQW control.
- V4 (S4482): LOUD through gcc (CHECK-5).
- V6 (fact always HOLDS): LOUD. In `prodemit`, the three reseed DECLINE cells and the `(?<!-x)` control move. In core, the build's fact 1 against the letter's 0 on F-4's four rows gives a `s0-fresh: N disagree` FAIL.

(b) Retirement and coverage.
- V2: CHECK-3.
- V5: the tripwire fires on exactly 3 inputs, product_reseed.rxt's `(?<=xy)x(?!ab)ac` (run-pinned), `(?<=xy)x(?!ab)a[bc]` (run-pinned-bounded) and `(?<=xy)xy/users\d+` (run-pinned). All 153 other lever movers are `handoff`, and V5 compiles them clean. On SUBJECT, the primed landing of the offset-set rows is reached by no input, as the design says; run-pinned is reached only by the 3 constructed blocks.
- Decision points with no plant:
  - `req_k_reentry_sound`'s primed term. Dropping it would only revert the K < 0 blocks (YZQW -4, `y*` -3, `\b` -3) to non-handoff rows. No answer moves; only product_reseed.rxt's FILES REACH (each block must carry the primed reseed text) would go red, and I did not plant it.
  - `reseed_cell_accepts` answering false is S4484's effect, so it is covered. Answering true is benign: the replayed statement re-tests the cell.
  - The agreement check's `s1g` pass (`row == rows`): no plant and no `\G` witness. This was pre-existing in shape.
  - `seed_cell_at`'s one-row branch on a primed machine: no plant. S4483 covers the wrong row in the `> 1` branch.
  - The HAT_RESEED split: V4, plus the `table-reseed-decline` self-check.
  - The s0-fresh charge cap: it answers false, which declines and is safe.

(c) Re-pins.
- d3_census.tsv (+1 c-vm row `(?<=xy)xy/users\d+`, byte and utf8) and d3_floor.tsv (compiles +8, records +5/+8/+7/+8): chosen by the tool, `D3FLOOR_REPIN` pinregen at d6e36c964. They move with the new .rxt file, not with the code.
- manifest_s2_vm_forced.tsv (+5 rows, product_reseed.rxt lines 30/69/78/88/97): `census_s1.py`, corpus growth.
- rxtsource: +1 file, +8 blocks, +38 lines. I counted the file by hand: 5+5+5+5+4+5+5+4 = 38 case lines. C3 PASS/VERIFIABLE +38. pinregen.
- product_check 894/91 and 870/91: chosen by hand from the lane's run, with the floors S0F_HOLDS_MIN 36/31 and FAILS_MIN 4 (FAILS_MIN equals exactly the four control cases). These count lines; the letter's disagreement is its own FAIL line, so the pins are not what detects V6 or S4480.
- cloud_mech_shards.tsv: generated by `cloud_units_plan.py`. It has +7 rows (S4480, S4481, S4483-S4488 in; S4254 out; 1,707 rows for 1,708 files). The churn is the planner's re-packing.
- m6read_check_sab_anchors.py: a comment only. The pin 8 = 7 kept generated plants + S4482, which matches DECLINE_PLANTS. `prodemit` pins 12 cells (3+1+2+1+1+2+1+1) and 10 sites, both checked by hand against decline_witnesses.py's output.

## End
CRITIC COMPLETE
