# CRITIC CHECK: r224 memfn-neonn2

## Findings

### CHECK-1 — main's condition (b) has no STANDING cell: the only cell that shows `span-vector` still denies q16 is a delivery step
CONFIRMED. Severity: maintenance/design (check coverage). Effort: small. Blast radius: every later kit change at armv8-a.
- The one cell: `tests/memfn/span_vector_identity.py` layer `a64` (`LAYERS["a64"]`, `DENY = ["--memfn=no-span-vector"]`, :200-213), deny arm = subject+deny vs the REFERENCE (+deny under `--ref-deny`). Its docstring calls it "a DELIVERY step ..., not a make target"; "what repeats at make tier is tests/axes/memfn_arm.py's span-vector DIFFER rows", whose `simd` layer is x86-64-v3 on every host (memfn_arm.py :229-243, run_axes.sh :1337), so they never render q16. span_pins.py's pin cells read `V3_TARGET = 'x86-64-v3'` only; C18 never passes a deny; g1_span_vector.py's LAYERS are off/x86-64-v3.
- Repro (run on the Mac, PCREC_TMPDIR=check/w): `python3 -I tests/memfn/span_vector_identity.py --ref-bin base/build/pcrec --ref-abi 115 --bin <tree>/build/pcrec --abi 116 --levels check/w/simd_levels --ref-deny --cells seed4095 --layers a64` -> subject: `population=41 deny_differs=0 default_movers=31 floor=31`, PASS rc 0. So the cell EXISTS and holds at delivery.
- Can it fail? Yes: a plant that keeps the q16 block under `--memfn=no-span-vector` (e.g. the wrapper's `span-vector` read skipped where the art admits LV_A64_Q16) gives `deny_differs` > 0 against BASE+deny. Neither prebuilt plant is that plant (V1 and V2 both read deny_differs=0).
- Fix shape: two-three standing PIN CELLS at armv8-a in span_pins.py (it already counts selector calls and `__<s>(` calls per cell from the dumper's stamp): `[0-9a-f]{32}` at `-fmemfn-simd=armv8-a` -> 1/1 (and FORMS `span-vector@q16`); + `--memfn=no-span-vector` -> 0/0 (condition (b)); + `--memfn=no-span-vector-q16` -> 1/0 (the selector stays, calls `__body`: the new deny's own effect; also kills plant V2, CHECK-2). Text-only, host-independent, 3 compiles; LEVEL would then be read per pin layer, not from V3_TARGET alone.

### CHECK-2 — plant V2 (V level table's q16 deny column NULL: `--memfn=no-span-vector-q16` denies nothing) is green on EVERY N2 check on every host
CONFIRMED (plant behaviour by kit probe; check verdicts by run where marked, else by reading). Severity: design (D144 item 4: the change's own deny has no standing detector). Effort: small (CHECK-1's third pin cell). Blast radius: the deny's meaning, G1 alpha's population and C6-N's V-body arm (`--memfn=no-span-vector-q16`, kit-grid.tsv :136) all rest on it.
- Plant effect: `K/emit.sh subject` vs `plant:V2-deny-null`, `'[0-9a-f]{32}' -fmemfn-simd=armv8-a --memfn=no-span-vector-q16`: subject FORMS "none", V2 FORMS "span-vector@q16", abidiff DIFFER; V2 with vs without the deny: SAME (4 compiles incl. one wasted).
- Checks: span_vector_identity a64 (RUN) PASS rc 0, output byte-SAME as the subject's (it uses the OLD deny); memfn_arm.py's `("span-vector-q16", *)` rows are ASSERT_ZERO at SIMD-off and x86-64-v3 (:242-243), which V2 satisfies trivially (they can only fail if the deny moves x86/off bytes); C18, simd_guarded, libc_census, span_pins, run_g2_pres, check_targets, targets_check, finder_check, rows_check never pass the new deny.
- By design? Partly: neon_v.md §5 says test-axes does not cover NEON V and §8.3 puts the population in G1 alpha (N3's "G1's manifest and dry run", whose SPAN-SEED witness would read 0 movers at armv8-a under V2). §5 itself names this exact failure ("Without that column the row would register a name and deny nothing (V-body == V-N, G1's population empty)") but no N2 or N3 mech row plants it and no N2 standing cell reads it; the N2 gate's "armv8-a + <deny>: 0 movers" is a one-off delivery reading. Between N2's landing and N3, nothing standing holds the new deny. Recommend: CHECK-1's `--memfn=no-span-vector-q16` pin cell in N2 (or the fix), and a mech row "q16 deny column NULL" (detector: that cell) in N3's list.

### CHECK-3 — plant V1 (q16 block tests ANY member, `vmaxvq_u8`): only the delivery-step span_vector_identity a64 layer reds; no standing N2 check on either host sees it
CONFIRMED for span_vector_identity (run); by reading for the rest. Severity: answer (the plant is an answer bug, K/run.sh ORACLE-DIFFER) but BY DESIGN at N2: §8.3/§11 put vs_tbl_b's answer detector (G2-V at armv8-a, G2-N) and its mech rows in N3. No action on N2 beyond recording it.
- span_vector_identity a64 seed4095 (RUN on V1): LOUD, rc 1, `mover_not_vsite=31`, `V-site diff shape: __q16_b: line 3 '    return vmaxvq_u8(vtstq_u8(y, z)) == 255;' is not its arm64 block shape` on all 31 movers. This IS the §8.4 row's fix shape ("a NEON LEVEL_BODY transcribed from §3.3") doing its job, as a TEXT pin, host-independent (it would red on the dev box too).
- C18: green by reading. Its text legs never read a `_b` body (V head leg reads heads; (c)'s byte count is equal: `vmaxvq_u8` and `vminvq_u8` are the same length); the -O0 rule asks only for a `tbl` in the caller (still there); C9 compiles. simd_guarded: equal bytes. check_targets needs-suffice: `vmaxvq_u8` is NEON too, compiles under `+simd`. libc_census, finder_check (no hash VALUE pinned; the `i += 16` edit site is intact), span_pins (x86-64-v3 only), run_g2_pres (vrun only), memfn_arm (x86 layers): green.
- g2_vspan.py `--target armv8-a` (the only answer check that could see V1) cannot run on the Mac at N2: g2_vspan_drv.c/g2_vwhole_drv.c :96-106 call `__builtin_cpu_supports("ssse3")`, which gcc-16 aarch64 rejects (`implicit declaration of function '__builtin_cpu_supports'`, rc 1, check/w/cpu.c), so the unit reads "the driver with the kit's text does not compile" for subject and plant alike, and the arm64 floors are absent (LOUD by design, family_floors). Not discriminating; N3's. Doc nit: memfn/tests/CLAUDE.md now says G2-V runs "at `--target`" and g2_vspan.py's docstring "e.g. armv8-a", which today cannot reach its driver on arm64.

### CHECK-4 — the B rule's vw is READ from the dumper (levels.def), the same source the kit's B uses: a levels.def `vw` plant is invisible to every N2 check
SUSPECTED (by reading; building the plant needs `make`). Severity: answer (via a control sharing a source). Effort: trivial. Blast radius: span_vector_identity.py, g2_vspan.py, (span_pins via the stamp only).
- The kit's B: window_vform.c :281 `const unsigned b = st->k >= L->vw ? L->vw : WF_VBLK_MIN;` with L->vw from levels.def. The checks: span_vector_identity.py :140 `block_rule(vw, k)` with vw from the dumper (:466), g2_vspan.py :169-174 `block_b` with `LEVEL["vw"]` from the dumper. Before N2 both spelled x86's rule as a literal (`32 if K >= 32 else 16`, LEVEL_BODY's `(?:16|32)`), independent of levels.def.
- Plant: levels.def `MF_LEVEL(LV_A64_Q16, ..., 16, "armv8-a", ...)` vw 16 -> 32. vs_tbl_b still loads 16 bytes (`vld1q_u8(p)`) but the loop steps `i += 32`: bytes 16..31 of every block go untested (an answer bug for k >= 32). span_vector_identity's arm64 check_s reads B 32 = block_rule(32, k): green; C18 text legs: green; check_targets: compiles. Only N3's G2-V answers would see it (and its re-measured per-(row, B) floors only if a b32 key were missing; family_floors' want_keys are themselves built from the dumper's vw).
- neon_v.md §8.1 does say "B checked against the LEVEL'S vw rule (... vw from the dumper)", so this argues against a design sentence: §9 registers vw 16 as "DERIVED: the Q register", a design fact the check can spell. Fix shape: the arm64 BLOCK entry (span_vector_identity.py BLOCK["arm64"]) carries `vw: 16` (amd64 `32`) and the check FAILS when the dumper's vw differs, then uses its own; same one-line column in g2_vspan.py. Same class at x86 since N2 (amd64 vw now read too), where the dev box's (row, B) literal floors partly cover it.

### CHECK-5 — run_g2_pres.sh: the armv8-a pass (the design's "exactly-0 witness" on the Mac) can vanish silently; passes run per host family are not counted
CONFIRMED by reading (the runner is a full G2 run, not run here). Severity: maintenance (K35: a population nobody counts). Effort: small.
- SIMD_FLOORS' `armv8-a:0:0:0` row (:153) is read only inside `for tgt in $TARGETS` (:992-1004), and the level-list coverage (:868-893) skips q16 as "not served by vrun". So dropping `armv8-a` from the pass list (:88, or an edit of that line) leaves the Mac run with `generic` alone and GREEN: no SIMD_FLOORS row, CELL line or coverage line reads the missing pass. The x86 twin of this edit is S3104 (drops x86-64-v3 -> coverage reds); there is no arm64 twin, and none can be written against today's checks.
- The other-family SKIP is printed with counts (:1096 `other-family (host ...): N arm(s) and N level(s) SKIPPED`), never compared to anything; it is LOUD only by accident (a mis-detected family makes the other family's recording build hit the guard's `#error`), so I hold that half (PROBED-AND-HELD).
- Fix shape: a literal per host family of passes RUN (amd64 3: x86-64-v3, x86-64, generic; arm64 2: generic, armv8-a), or "every SIMD_FLOORS row whose target is the host family's or portable was read". Also note S3104 (`SAB_SUITES="g2pres"`, no family): since N2 its detector (coverage) skips amd64 levels on an arm64 host, so on the Mac it can only read MISSED; N3's `other-family` class is planned for NEON rows only and should also cover S3104.

### CHECK-6 — run_targets.sh's armv8-a consumer cells: "gcc-16 AND Apple clang" is not checked; under the Makefile's default CC both cells are Apple clang and the RAN floor holds
CONFIRMED by reading. Severity: maintenance. Effort: trivial.
- run_targets.sh :372-373 `ARM_CONSUMER_CELLS=2; arm_cc_gcc="${CC:-gcc}"; arm_cc_clang=/usr/bin/clang`; Makefile :13 `CC := gcc` passes `CC="$(CC)"`; on the Mac `gcc` is Apple clang (tests/lib/cc_resolve.sh's header). `make test-memfn-targets` without `CC=gcc-16` compiles the cell twice with clang, `aran` = 2 >= 2, green; the GNU half of §8.4's run_targets row (and rule 8) is never exercised and nothing says so. C18 names gcc-16 explicitly (C9_ARM64_COMPILERS); this cell should either do the same or source cc_resolve.sh and fail when the two compilers' `--version` first lines are equal.

### CHECK-7 — rows_check.py check F (fix cf212cb8f): a row's LEVELS are read from the very TSV being checked
CONFIRMED by reading; PRE-EXISTING (the `lv` line predates N2; the fix keyed the classes per level but kept it). Severity: maintenance (control sharing a source). Effort: small.
- rows_check.py :783 `lv = sorted({c[1] for c in lines})`: the levels a SIMD row must cover are the levels its own simd_accept.tsv lines name. So `span-vector-q16  w16 zen1` + `w16 zen4` (the row filed under the wrong level, with that level's classes) passes check F, as would a vrun row that silently drops its w32 lines. SIMD_LEVEL_CLASSES itself is a good independent column. Fix shape: the row -> level(s) map from a source the TSV does not write (e.g. the level stamps of the row's own MEMFN_FORMS tokens from a witness compile, or the kit's options listing joined to the V level table / vrun_levels), then the per-level classes as now.

### Note to the round (not a subject finding)
`scripts/m6read_check_sab_anchors.py` roots itself at ITS OWN file's directory, so the brief's spelling `( cd worktree && python3 -I /Users/claude/pcrec/scripts/m6read_check_sab_anchors.py )` checks the stale MAIN checkout (1404 rows), not the review tree; I ran the review tree's own copy (below).


## PROBED-AND-HELD

Plant table (the Mac; RUN = check script run against the plant binary, PCREC_TMPDIR=check/w, `timeout 600`, outputs deleted before each run, compared byte for byte with the subject's run; READ = verdict by reading the check's code against the plant's diff).

| check | V1-max-any | V2-deny-null | how |
|---|---|---|---|
| span_vector_identity.py, a64, seed4095 | **RED, LOUD** (rc 1, 31 `__q16_b` shape lines) | green, **SAME** (rc 0, identical output) | RUN: `python3 -I tests/memfn/span_vector_identity.py --ref-bin base/build/pcrec --ref-abi 115 --bin plants/<ID>/tree/build/pcrec --abi 116 --levels check/w/simd_levels --ref-deny --cells seed4095 --layers a64 --jobs 6`; subject control: PASS, 41 patterns, deny_differs 0, movers 31 |
| simd_floor_check.py (C18): text legs, V head, -O0 rule (`tbl`), C9, named q16 witness, floors | green | green | READ (a run needs the traced build, i.e. `make`) |
| simd_guarded_check.py (vspan-q16, bound 1300) | green (same byte count) | green (no deny read) | READ |
| span_pins.py | green (x86-64-v3 cells only) | green | READ |
| libc_census.py (C11, ON = armv8-a on the Mac, floor 4) | green (no libc call moves) | green | READ |
| check_targets.sh (needs-suffice q16 under `+simd`, NEEDS_FLOOR aarch64 1) | green (`vmaxvq_u8` is NEON) | green | READ |
| run_targets.sh (armv8-a consumer cells) | green (compiles) | green | READ |
| targets_check.c, simd_levels.c | green (vany untouched) | green | READ |
| finder_check.py (19 instances, 22 formdeps, no hash value pinned) | green | green | READ |
| rows_check.py F | green | green | READ |
| memfn_arm.py (q16 rows ASSERT_ZERO at off / x86-64-v3) | green (x86 layers) | green (trivially) | READ |
| run_g2_pres.sh (armv8-a exactly 0; vrun only) | green | green | READ |
| g2_vspan.py `--target armv8-a` | RED for subject and plant alike (driver does not compile on aarch64; arm64 floors absent): not discriminating, N3's | same | READ + `gcc-16 -c` of `__builtin_cpu_supports("ssse3")`: rc 1 |
| codegen ABI_EXPECT, S693 re-aim, cloud_axes_shards.tsv | untouched by either plant | untouched | READ |

Which N2 check SHOULD catch V1 by §8.4: the span_vector_identity row ("a NEON LEVEL_BODY transcribed from §3.3"); it does, as a text pin, at delivery only. Its answer detector is G2-V/G2-N at armv8-a in N3 (by design). Nothing in N2 or N3's list catches V2 except G1 alpha's SPAN-SEED witness at armv8-a (CHECK-2).

Probed and held:
- `scripts/m6read_check_sab_anchors.py`, the review tree's own copy run from the tree: `sabotages checked: 1708 (1787 anchor sites)`, `all anchors resolve`, `runner plants checked: 89 (97 edits, 5 runners, each at its pin)`, 39 twins, rc 0. The respelled kit text (vany.c, options.def, memfn.h, levels.def) moved no anchor; S3003/S3004/S2996 (vany.c) and S725/S726 (levels.def `"avx2", MF_INC_LEVEL_W32`) still resolve once.
- run_g2_pres.sh host-family misdetection is NOT silent: a wrong HOST_FAMILY runs the other family's text, whose recording build hits the family guard's `#error` (x86 host told arm64: the armv8-a pass fails; arm64 host told amd64: the x86-64 pass fails and the x86-64-v3 ISA skip is counted as a failure). level_table also refuses a family no kit target names.
- C18's per-family split: text legs, FLOORS (armv8-a 32/32/q16=32), NAMED q16 witness and SPAN_NAMED_FLOOR run on EVERY host; only toolchain legs are family-bound, with TOOL_FLOORS applied to the host family (arm64 230/29 measured less ~10%; amd64 1253/179 DERIVED = (74+105) x 7, measure OWED on the dev box, stated in the file). A red in the armv8-a text legs cannot hide on x86.
- C11's per-family ON arm: on the Mac bare `-fmemfn-simd` already resolves to armv8-a (`RX_TARGETS "arm64:armv8-a"`, 1 compile), so ON_FLAG = armv8-a is the same target; floors per family (4 of 6 measured / 1).
- run_g2_pres.sh's served set (parsed from vrun.c's one `vrun_levels` line) shares a source with vrun_render's gate by design (ENUM-2), but either half planted alone still reds (an unserved level rendered is `kit_fail`; a served level without CELL_FLOORS is a CELLFAIL).
- targets_check.c's armv8-a literal "no helpers" for vany holds under the SKIP; a vany_levels plant adding q16 is refused by the every-spelling check (`no form at level q16`).
- finder_check.py's FORM_INSTANCE_FLOOR 19 and CARD_FORMDEP_COUNT 22 are exact-set/exact-count checks naming the missing one.

Budget: 3 check-script runs (span_vector_identity: subject, V1, V2), each 41 x 3 + 3 = 126 compiles (378, inside the check-run allowance); 4 kit compiles; 1 dumper build and 1 gcc-16 probe. Witness size: patterns from `[0-9]{25}` (9 chars) to `[0-9a-f]{20}[g-z]{20}` (22 chars) and `[0-9a-f]{1001}`; window width 4095.

CRITIC COMPLETE
