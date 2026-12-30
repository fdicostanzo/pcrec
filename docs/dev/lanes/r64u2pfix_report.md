# Lane r64u2pfix — review r415's fixes to R-64 U2' (the walk macro)

Lane r64u2pfix (opus), 2026-12-29, on the Mac, in worktree r64u2p, branch lane/memfn-r64u2p from ca369d2c6. The review is docs/dev/reviews/2026-12-29-r415-memfn-walkmacro-code.md on lane/memfn-r64; its Rulings section binds, with F14 as main ruled it: (a), correct the spec and accept the edge. Evidence: docs/dev/lanes/r64u2pfix_evidence/.

## Summary

- **Every FIX-NOW item is done** (F1, F2, F4, F5, F8, F10, F11, F13, F14), and so is **every DOC item** (F6, F7, F9, F12, F15, F17, F18, F19). F16 is main's and was not edited (below). F3 and F21 are PLAN items, named in OWED with their triggers. F20 is NOTED.
- **Main's stop check (F14): 0 rows cross the edge at default options.** The scan compiled every census population row (606), every pcrec-bench pattern (412, the review's clone, the x86 census's count) and every distinct corpus pattern at byte and at utf8 (7322 each): 15662 rows in all. Each row was compiled as NEW (the default) and as OLD (`--memfn=no-walk-vector`), under the same basename in two dirs. No row differs in refusal state or in any value stamp (`RX_ENGINE`, `RX_ENGINE_SEL`, `RX_ENGINE_WHY`, `RX_VM_PREFILTER` and every other). The script and its output are in `edge_scan.py` and `edge_scan.out`.
- **No emitted byte moved.** The code changes are comments in two kit files and the `walk-vector` caller line, which `--list-axes` prints and no artifact holds. So there is no (B) re-pin, and no abi step (D207). Measured in "Pins and identity" below.
- **The Mac census, re-run with the fixed tool, PASSES in all 4 cells.** Its rows.tsv and tokens.tsv are byte-identical to r64u2p's run 4. Both census verdicts stand: F10 and F11 change the TOOL, not the verdicts. r415 found no row of either kind, and the new headline reads one-arm-refused 0 and U2NOW deny-differs 0.
- **New sabotage row S5950** (main's id) plants the define side's parameter list. It is verified on a plant: BEFORE applies, REACH tells the two binaries apart, wrap shape reds, the ucp answers red (589 cases), and it has a shard line. S5951 is unused.

## Finding by finding

| F | disposition | what was done |
|---|---|---|
| F1 | FIX-NOW | `tests/codegen/run_facts_checks.sh` §5 gains two real walk witnesses, `walk\|\d{8}` (B-walk) and `walk\|\w` (B-walk-table), each required to hold a walk macro. The lines the exemption skips over all ten witnesses are counted, printed on the REACH line and floored at 1: the run shows 2 exempted and 547 stamps compared, PASS. The control gains a handle-2 macro, so a one-handle list reds, and a function-like non-walk line `RX_SPAN_WV(x)`, which must be kept, so `_WV[(]` and `[(]` red. Checked in `sab_reach.txt`: the shipped pattern passes, and the four mutants (one-handle, `_WV[(]`, `[(]`, S5899's AFTER) all red. walk_vector.md §0.7 item 12 now carries an erratum: its "RED on 2 of 8" premise was false (0 of 8; `/user\|/users` searches by B-memchr). |
| F2 | FIX-NOW | S5950 (`tests/mech/sabotages/S5950_walk_macro_params_reordered.sh`) writes `rc->S, rc->C, rc->N` at wf_fn_define's `kit_out` line. Its nets are simdfloor's `uses ['RX_MF1_WV'] vs definitions []` and the ucp answers. Verification is in "Pins and identity". |
| F3 | PLAN + DOC | DOC: wrap_shape_check.py's header and walk_vector.md §0.7 item 8 say the multi-site clauses and the +97 figure are unwitnessed and rest on the closed form. PLAN: in OWED. |
| F4 | FIX-NOW | WVCALL is now `(?<!#define )\b(...)`, so a match cannot start inside the define's name. `calls_in` on `\d{8}` returns 1 (it was 2). The comment now says what the two guards do. |
| F5 | FIX-NOW | Under `--every K` with K > 1 there is no floor in wrap_shape_check.py or in span_vector_identity.py's walk-vector cells (memfn_arm.py's rule), and the printed line says so. The witnesses still run at any K. Clean tree at `--every 100`: byte 3 movers, utf8 0, 18 passed and 0 failed (the old rule gave utf8 0 < floor 1, rc 1). |
| F6 | DOC | S5665's header quotes the red line as memfn_arm prints it: `WITNESS b'\\d{8}' ...`. |
| F7 | DOC | Comments in wf_fn_define and wf_find_define name the phase move: the find renders at DEFINE on the define's own rc, and no rc effect reaches the use. They also name the condition this rests on (E-find's open passes `s = 1`) and the change that would break it (opening on `rc->used & PARAM_S`). |
| F8 | FIX-NOW | options.def's `walk-vector` caller line drops "(its `abi` digits aside)". walk_vector.md §3.4.3's caller-line text gets the same fix as a dated erratum, which says U3 re-adds the caveat with its bump. No test pins the prose; test-registry ran (Checks run). |
| F9 | DOC | walk_vector.md §3.7 row 61 says the per-member costs are the FUNCTION form's (U3), and that as a macro B-memchr's and B-pair's finds carry no code risk (the trigger is kept, D77). It states both cautions: a body that holds `break` binds at the use, and B-memchr's effects would move to the define phase's order. |
| F10 | FIX-NOW (tool) | u2p_census.py: the headline counts `one-arm-refused` apart from refused, and any such row makes every cell STOP, with its ids printed. `--floor-source` is now required and printed in verdict.txt. The floor is checked against the population's own walk rows (rows whose NEW holds `_WV(`), and a lower floor gives VOID. The verdicts stand. The Mac re-check prints FLOOR 605 against 605 walk rows, one-arm-refused 0, PASS. |
| F11 | FIX-NOW (tool) | U2NOW's deny is written as `DIR/v/<id>.c`, under OLD's basename, and compared byte for byte with no rewrite. The headline counts `deny-differs` (Mac: 0). The x86 job keeps TOOL 7b3dc0f6b, the tool it ran, and its header says how a re-run bumps it (OWED). |
| F12 | DOC (tool output) | The TOKENS line says how many rows are byte-identical and so equal by construction (Mac: 1 of 606), and that the proof is the rest. The FUNC-vs-U2 line is labelled VACUOUS when it compared nothing (Mac: it is). |
| F13 | FIX-NOW (D80) | registry.md §6¶8a's `span-vector-q16` row and tuning.md §2.43¶3b now add "the walk macro aside (`walk-vector`, its own row)". The grep was widened to `build before` across docs/spec: the three other hits are about other things (the window-search deny removes the walk site with the search, and the two remaining are cap sentences). The CANDIDATE, tuning.md §2.58¶2 (the pres-ctx deny), was not left as a probe: it gets the same qualifier. That is the general form, true whether or not the two forms meet in one artifact. Main may strike it. |
| F14 | FIX-NOW (D80, contract; main's (a)) | See "F14 and the edge". |
| F15 | DOC | Stale "walk function" wording fixed at run_simd_floor.sh (two lines), span_vector_identity.py's floor comment, decider_census.tsv's ren_fn row and decider_census.py's two count notes (kept at U2'), tests/memfn/CLAUDE.md's wrap_shape_check line, S5667's SAB_DESC and its U2 header line, and wrap_shape_check.py's `Level` message (`span_vector_identity:` became `wrap_shape_check:`). |
| F16 | DOC, main's (PRE-EXISTING) | NOT edited. match_api.md §6¶17 says the abi "is `120` on every artifact pcrec emits today"; it is 121. Main's to fix. U3's abi grep for `121` will not find this sentence. |
| F17 | DOC | coding.md §2.6's "ONE derivation" sentence is scoped to pcrec (`src/`). It names the kit's own one derivation, `mf_art.up` (mf_art_begin, compose.c), the same `toupper`, under the same rule. |
| F18 | DOC | window_ren.c: the slot header's "Its predicate never re-asks the rows below it" is dropped. The predicate's comment now says that the last three conjuncts restate the search row's key, hold by construction, and are kept so the row states its whole fact. |
| F19 | DOC | u2p_census.py's docstring: a setup failure raises (rc 1) and writes no verdict.txt, and the job reads that absence. No rc 2 is promised. |
| F20 | NOTED | No action. |
| F21 | PLAN | In OWED. |

## F14 and the edge

- **Main's stop check:** 0 rows of 15662 (above). No pattern crosses the edge without a non-default option. Every edge row needs a raised window width, as the review's pattern does.
- **The three spec repairs, as the review words them:**
  - tuning.md §2.43¶3c (walk-vector): "the same answers" is replaced. Rung 4b's VM "never gives a wrong answer, but it can give up where the DFA answers (`limits.md` §8.4¶4a)". The paragraph opens "Answer-identical but at one edge, where it is never a wrong answer", and names the deny and `--size-cap=refuse` as the ways back.
  - tuning.md §2.43¶3d (the span-vector twin): the same repair.
  - registry.md §6¶8a, the `walk-vector` row: "Answer-identical" becomes "Never a wrong answer: answer-identical wherever both forms keep the same engine; at the cap edge above the VM rung 4b ships can give up where the deny's DFA answers (`limits.md` §8.4¶4a)". The `span-vector` row, which states the same edge, gets the same words.
- **limits.md §8.4¶4a's last sentence is now true IN GENERAL.**
  - Rung 4b itself moved no artifact. But ANY later default form that adds text can move a near-cap pattern that compiled to a DFA before onto rung 4b, because the bytes count toward the caps (§8.1). The walk macro and the vector span's call are named as the two such forms today.
  - The ways back are named: `--engine=dfa` or `--size-cap=refuse` for the refusal, and the form's own deny (`--memfn=no-walk-vector`, `--memfn=no-span-vector`) for the build before's DFA.
- **The pinned test.** F14's pattern compiles in under 0.1 s, so it is pinned as a new section `[walk-cap-edge]` in tests/codegen/run_codegen_tests.sh (test-codegen, an existing script, so no new K37 or TT-9 entry). The section pins both arms' stamps at `--window-search-width=4095`:
  - the default is `RX_ENGINE "vm"`, `RX_ENGINE_SEL "size-cap-retry"`, `RX_VM_PREFILTER "none"`;
  - the deny is `"dfa"` and `"selected"`;
  - under `--size-cap=refuse` the default is refused and the deny compiles.

  A negative control (a binary that always denies) reds the section on two clauses. The section has no sabotage row of its own: it is a pin on a measured edge, and the first change that moves the edge reds it.

## Pins and identity

- **No emitted byte moved.** The src diff against de44e34dc is comments in memfn/src/window_find.c and window_ren.c and the caller-line string in options.def. Measured: the lane's build and r64u2p's de44e34dc build emit byte-identical text, default and deny, on all 15250 rows of the census population and the corpus (`text_identity.out`). So there is no (B) re-pin and no abi step. FILEPIN/ABASEPIN stay at de44e34dc, whose emitted text this tree reproduces. The landing merge re-runs the (B) gate on the merged tree anyway (r415 FN1, taken).
- **Pins moved:** `tests/ci/cloud_mech_shards.tsv`, regenerated by the brief's command (S5950 is on shard 83). `tests/ci/cloud_population.sh`: all kinds hold. No floor moved: the facts check's new floor is a new literal of 1, and the wrap and span floors are unchanged at `--every 1`.
- **S5950, verified** (sab_reach.txt):
  - BEFORE applies once, by replace.py;
  - REACH prints `WV-DEFINE-IN-ORDER` on the clean build and `NO-WV-DEFINE-IN-ORDER` on the plant;
  - wrap_shape_check at `--every 100` through the plant gives 73 FAILs, the first being `uses ['RX_MF1_WV'] vs definitions []: not one use per defined site`; the clean build gives 18/0;
  - harness tests/ucp gives 589 failed through the plant and 9147/0 clean;
  - VALIDATE_ONLY passes for S5950 and the five U2' rows;
  - m6read_check_sab_anchors: all anchors resolve. check_sab_reach_arms (plain and `--selftest`) and check_sab_after_idents are green.

  The row's simdfloor arm runs C18, which takes about 40 min, so this lane does not run it through the matrix. It joins main's cloud mechrows run.
- **borrowtree refuses on this Mac.** It printed `/var/tmp/pcrec-claude: Not a directory (a link, or not there)`, because /var is a link, and with `/private/var/...` it refuses the root as not the temp root. So the plant was applied in place to the worktree's committed file, built, copied out, reverted with `git checkout` and rebuilt. The restored binary emits the same text on three probes. This is reported as a tool finding for main (scripts/borrowtree on Darwin).

## Checks run

On the Mac, with CC=gcc-16, each section run ALONE (the run lines are in `checks_mac.txt`):
- `make CC=gcc-16`: rc 0. `make strict CC=gcc-16`: rc 0 (40 s).
- `make test-codegen CC=gcc-16`: rc 2 with 37 FAIL lines, every one of them in r64u2p's tip set, which r64u2p showed equal to base 1c85db268 by section (the Mac's own: empty `.text` on Mach-O, SABCOMPILE's three pre-existing rows S-U11, S3912 and S3602, K100, the twins pair). 0 new. The new `[walk-cap-edge]` passes, and `[facts-decisions]` passes with 547 stamps and 2 exempted walk lines. SABANCHOR: all 2550 rows resolve, S5950 included.
- `tests/codegen/run_facts_checks.sh` alone: 27 passed, 0 failed.
- `make test-registry CC=gcc-16`: rc 0. The caller line `--list-axes` prints moved, and nothing pins it.
- `make test-rxtsource CC=gcc-16`: rc 2 with 343 passed and 2 failed (C3 verify_rxt; K255's `/var/tmp`). These are the same 2 as base (r64u2p's cmpfail.out: tip-only 0).
- `tests/memfn/decider_census.py`: 122 passed, 0 failed.
- `tests/memfn/wrap_shape_check.py` in full (`--every 1`): byte 411 movers against floor 411, utf8 122 against 122, 16 witness cells, 18 passed and 0 failed. At `--every 100` on the clean build: 18/0.
- `make -s test-plan-lint`: 2/0. `make -s test-spec-history`: 11/0.
- Text identity (`text_identity.py`): the lane's build against r64u2p's de44e34dc build, default and deny, over 15250 rows (the census population plus every distinct corpus pattern at byte and utf8): **0 rows differ**.
- Edge scan (`edge_scan.py`): 0 of 15662 rows (above).
- Mac census with the fixed tool: PASS, 4 cells (`census_mac/verdict.txt`).
- Sabotage tripwires: cloud_units_plan mech `--write`, cloud_population.sh, m6read_check_sab_anchors, check_sab_reach_arms (plain and `--selftest`), check_sab_after_idents and VALIDATE_ONLY are all green (`sab_reach.txt`).
- `scripts/summary_lint.py --drift`: rc 0, five summaries drifted, none by this lane. search_kit.md's drift on `[WALK-VECTOR]` and tuning.md §2.65 is U2''s own, from the r64u2p lane; the others cite rows this lane did not touch. They are left to their owners.
- Not run: the whole make test (the cloud test is the landing gate) and test-memfn-simdfloor's C18 leg (about 40 min; this lane changed only the wrap arm, which was run alone above).

## OWED

- **F3 (PLAN):** a crafted two-site in-script control for wv_shape's multi-site clauses (name uniqueness, the stem's handle tied to the name's). Trigger: the first artifact with two walk sites, or U3, whichever comes first.
- **F21 (PLAN):** run_simd_floor.sh's wrap_shape_check pool sized to the box and run beside C18, not serially after it with a fixed `--jobs 4`. A serial control is cheap, since ex.map is order-independent. Trigger: the next change to run_simd_floor.sh, or U3, which adds C18 legs.
- **Main's:** F16 (match_api §6¶17's abi `120`), the cloud mechrows run (S5950 with S5665, S5667, S5890, S5891, S5899), the cloud test, and the x86 job re-run only if main wants the fixed tool's lines there. The verdicts stand, so no re-run is required. Also: scripts/borrowtree refuses to run on the Mac.

## STATE AT HANDOFF

- **Tip:** lane/memfn-r64u2p, pushed (the sha is in the handback). The rulings file r64u2pfix_rulings.md is EMPTY at every checkpoint, so no entry was applied.
- **Stops:** none fired. 0 rows cross the edge at default options, and no census row's machine code can move, because no emitted byte moved (text identity 0 of 15250).
- **Scratch:** /var/tmp/pcrec-claude/scratch/r64u2pfix holds the edge scan, the census re-run, the S5950 plant binary and the check logs. All of it can be reproduced from the commits. The Mac suite lock is released.
- **OWED:** none of the lane's own. Main's items are listed above.
