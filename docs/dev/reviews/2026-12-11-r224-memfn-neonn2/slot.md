# CRITIC SLOT: r224 memfn-neonn2

## Findings

SLOT-1 .. SLOT-10 follow (appended under this section), then the N2 row walk, RULINGS (b), and PROBED-AND-HELD at the end.

### SLOT-1 — vs_tbl_b spells the V function head by hand, bypassing vs_head (the file's one head writer)
- CONFIRMED (code read, SUBJECT 61e7aeafa). memfn/src/window_vform.c:45-51 `vs_head` is the one writer of a V function's head
  (`static inline __attribute__((%s)) int %s(const unsigned char *%s[, size_t %s])`); its four other callers (:58 selector
  head, :113 vs_nib_b's block helper, :245 span function, :275 `__body`) all go through it. The new vs_tbl_b (:153-154)
  writes the same head as a literal: `kit_out(o, "static inline __attribute__((always_inline)) int %s(const unsigned char *p, %s t, %s b)\n{\n", ...)`.
  Grep: `grep -n 'static inline __attribute__' memfn/src/window_vform.c` -> :48 (vs_head) and :153 (the copy); 2 hits in all of memfn/src.
- Class: one fact (the V head family: qualifiers, attribute, return type, first parameter), two writers. The head is READ by
  checks: C18's HEAD/VHEAD regexes (tests/memfn/simd_floor_check.py, "THE HEAD FAMILY", CHECKS-8 "each with its declared
  head") — a change to vs_head (e.g. the attrs rule of D201 add. 2, or `unused`) moves four heads and silently not the fifth.
  Today's text is equal (witness `[0-9a-f]{32}` -mfmemfn-simd=armv8-a: rx.c:73 `static inline __attribute__((always_inline)) int rx_mf1_vs0__q16_b(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)`).
- Why it happened: vs_head's tail takes only an optional `size_t c`; the NEON helper needs two typed trailing parameters,
  and the writer composed its own instead of widening the one writer. Same shape as the design's own rule (§4.1 "One fact,
  one writer"; the writer returns `args` for the CALL side, but the DECLARATION side's parameter list has no slot).
- Fix shape: vs_head takes the trailing parameter text (a `const char *params`, "" / ", size_t <C>" / ", <T2> t, <T> b"),
  or the block writer returns its parameter declarations beside `*args` (one fact: the call's trailing args and the
  helper's trailing params are one pair, written by the writer that owns them). Bytes unchanged (no abi event).
- Severity: maintenance. Effort: small. Blast radius: window_vform.c only.

### SLOT-2 — `vrun_levels` is a second declaration of vrun's served levels beside the decl rows; its claimed mfind reader does not exist; its one kit read is unreachable
- CONFIRMED (code read). memfn/src/vrun.c:191-199 declares `vrun_levels = (1u << LV_X86_W16) | (1u << LV_X86_W32)` as
  "vrun's AND mfind's own declared fact ... Read by vrun_render ... and by the presence G2's cell population
  (run_g2_pres.sh, from this line)". Read sites by grep (`grep -n vrun_levels memfn/src/*.c`): vrun.c:355 only
  (vrun_render). mfind_render (vrun.c:666-671) indexes `mfind_simd[d->level]` with no `vrun_levels` test: the "mfind" half of
  the comment has no reader. And vrun.c:355's refusal cannot fire today: vrun_render is reached only through the four
  decls vrun_w16_decl/vrun_w32_decl (:452/:459, LV_X86_W16/W32) — the decl rows ARE the served set (§4.8 member (2)/(3):
  "one mf_formdecl per level ... vrun/mfind by row absence"), so the guard re-states the decls' own levels.
- So after N2 vrun.c answers "which levels does vrun serve" twice (decl rows + `vrun_levels`) and mfind once (decl rows +
  `mfind_simd[]`), the test population reads the copy that does NOT drive rendering, and the comment promises an mfind
  guard that is absent: an `mfind-q16` decl added later would render through a zero `mfind_simd[LV_A64_Q16]` (NULL type
  strings into `%s`) with no kit refusal; only run_g2_pres's exactly-0 cell would catch it, and only on an arm64 host.
- Against the ruling: §11's N2 row and r214 ENUM-2 asked for "vrun's declared `vrun_levels` (read by run_g2_pres)",
  "vany's `vany_levels` shape". vany_levels is a MASK the kernel applies (vany.c:230, it controls rendering); vrun_levels
  controls nothing (vrun's rows are offered by the gate's CM_NO_LEVEL on the decl, not by the mask). Same name shape,
  different role: the design's "shape" is satisfied in spelling only.
- Fix shape (smallest): either (a) make the mask the CONTROL (vrun/mfind offer a decl only where `vrun_levels` holds its
  level, one read in the shared decl/gate path, and mfind_render's missing guard comes free), or (b) derive the test's
  served set from the decl rows (a kit-side dump of the decls' levels, as simd_levels.c dumps mf_levels) and drop the
  mask + the unreachable refusal; and correct the comment's "and mfind's". (b) is §4.8's general form's first row.
- Severity: maintenance/design (no answer moves today). Effort: small. Blast radius: vrun.c, run_g2_pres.sh.

### SLOT-3 — the gate's `target` field: after N2 no target admits every level, so its NONE class is unreachable and x86-64-v3's named class becomes "does not admit level q16"
- CONFIRMED (code read; deterministic). memfn/src/gate.c:464-471 `target_classes` = NO_<lv> for every level the art's
  target does not admit, else NONE; cl_target (:474-478) names the LOWEST. fields.def:140-151 generates one NO_<level>
  class per levels.def row and documents "NONE: the target admits every level". levels.c `admits` is per FAMILY, and a
  target admits one family's levels only (levels.def's new ORDER text). So with LV_A64_Q16 added: x86-64-v3 (admits w16,
  w32) now carries {NO_LV_A64_Q16} where it carried NONE; armv8-a carries {NO_W16, NO_W32}; NONE is reached by no target
  of the table. Observable in MF_TRACE builds only (gate.c:925-929 `MFTRACE REACH ... field=target class=<name>`, and the
  R2 decline text :861) — `grep -rn 'field=target\|NO_LV' tests memfn/tests` = 0 readers, so nothing reds.
- Why it matters: the class vocabulary was written when one family existed; "does not admit level L" for L of ANOTHER family
  is a true-but-empty fact (no target of x86's family could ever admit q16), and the field's NONE class is now a population
  nobody counts (K35/learnings §3). A future row whose contract needs "admits every level" (or a REACH census keyed on
  target=NONE) silently matches nothing. Design §7 checked only that the renumbering reaches no pinned class number
  ("0 hits"); it did not ask what NONE means once a second family exists.
- General form: admission classes relative to the art's family (NO_<level> only for levels of the target's family; NONE =
  "admits every level of its family"), which is the same per-family reading levels.def's ORDER text now applies. Fix
  shape: target_classes masks by the target's family's levels (one helper beside kit_target_levels in levels.c); or
  document NONE as unreachable and file it. Bytes unchanged.
- Severity: design/maintenance (no answer, no byte). Effort: small. Blast radius: gate.c, fields.def doc, trace consumers.

### SLOT-4 — SIBLING OF A FAMILY: "which kit family is this host" is re-derived from `uname -m` in four NEW places, each its own spelling
- CONFIRMED (grep of the diff: `git diff acc98ced1 61e7aeafa -- tests memfn | grep -E '^\+.*(aarch64|platform\.machine|uname -m)'`).
  New in N2: tests/memfn/simd_floor_check.py:235 `HOST_FAMILY_OF = {'x86_64': 'amd64', 'amd64': 'amd64', 'arm64': 'arm64', 'aarch64': 'arm64'}`;
  tests/memfn/libc_census.py:135 `_ARM = platform.machine().lower() in ('arm64', 'aarch64')` (lower-cased; the others are not);
  memfn/tests/run_g2_pres.sh:471-474 `case "$(uname -m)" in ... arm64|aarch64) HOST_FAMILY=arm64 ;; *) unknown-...`;
  tests/memfn/run_targets.sh:364/:388 `[ "$host" = arm64 ] || [ "$host" = aarch64 ]`. Pre-existing siblings: targets_check.c:193
  (uname -> "armv8-a"), run_g2_any.py:281 / run_g2_mfind.py:361 / run_g2_simd.py:841 (`in ('x86_64', 'AMD64')`).
  Eight spellings, three different normalisations (case-folded or not; 'amd64' accepted in one, 'AMD64' in three others).
- The one table that already owns the fact: the kit's host chain (targets_c.def's `#if`, the kit's only one) and pcrec's
  bare `-fmemfn-simd` = "the host family's default list" (tuning.md §2.43¶3e, held to `uname -m` by targets_check.c). Evidence
  the copies are redundant: libc_census.py:136 `ON_FLAG = '-fmemfn-simd=armv8-a' if _ARM else '-fmemfn-simd'` — on an arm64
  host the bare flag already resolves to armv8-a, so the arm branch restates what the bare flag reads from the kit.
- Not a K35 "independent control" argument: these are not floors, they are dispatch (which legs run), and a mismatch between
  them is a skip/run disagreement nobody counts (e.g. a FreeBSD/Windows `AMD64` machine string: family amd64 in
  simd_floor_check? no -> "no family" FAIL; libc_census -> x86 arm; run_g2_pres -> unknown).
- General form + unlock: one host-family probe (the dumper simd_levels.c already compiled per run could print
  `host FAMILY` from the kit's host chain, or `pcrec --list-cpu-targets`'s default) read by every runner; unlocks a third
  family's host (riscv/ppc) as zero test edits. Trigger to build it: now (N2 is the change that made it a family of 4 new
  members); minimum: one shared tests/lib helper.
- Severity: maintenance. Effort: small-medium. Blast radius: 4 runners (+4 pre-existing).

### SLOT-5 — a check learns a kit fact by regex over C source: run_g2_pres.sh parses `vrun_levels` "from this line"
- CONFIRMED (code read). memfn/tests/run_g2_pres.sh:552-595 reads memfn/src/vrun.c with
  `re.findall(r"^static const unsigned vrun_levels = ([^;\n]*);$", ...)`, requires exactly one such line, splits on `|`,
  and maps each `(1u << LV_..)` to a stamp through the dumper's token column. Design-sanctioned (r214 ENUM-2: "from a fact
  vrun DECLARES"), and it fails loudly on a reformat (want exactly 1; a term not `(1u << LV_..)` exits) — so it is not a
  silent hazard. Sibling: simd_guarded_check.py's parse of vrun.c's `#define ..._GUARDED_MAX` / decl lines (pre-existing).
- What it costs: the source SPELLING is now contract for a test (a `static const unsigned` -> `enum`/`uint32_t`, a two-line
  initializer, or moving the mask into §4.8's relation, reds G2-pres for a no-mover edit), and what it reads is the copy
  that controls nothing (SLOT-2). The house's established way to hand a test a kit table is the dumper (tests/memfn/
  simd_levels.c: mf_levels()/mf_targets() through the public API), which a "served levels of form F" query would join.
- Fix shape: with SLOT-2 (b), dump the served set from the decl rows through a kit test entry; until then, state in the
  vrun.c comment that the line's SPELLING is read by a test (it says "from this line": keep that). No byte move.
- Severity: maintenance (low). Effort: small with SLOT-2. Blast radius: run_g2_pres.sh, vrun.c.

### SLOT-6 — d27.py's contradicting check: its re-aim "filed OWED by N2" (§7, §11 N2 row) has no durable filing I can find
- SUSPECTED. neon_v.md §7 ("N2 lists it beside the ¶3a hunk and files its re-aim OWED to a D27 author") and §11's N2 row
  ("the spec hunks (§7) with d27.py's re-aim filed OWED"). At SUBJECT, tests/memfn/d27_region/lib/d27.py:418-420 still
  asserts `forms == 'none'` at every non-amd64 target ("no level is admitted outside amd64"), citing tuning.md §2.43¶3a,
  which N2 amended. `git diff acc98ced1 61e7aeafa` touches neither docs/dev/plan.md nor memfn/docs/requests.md, and
  `git grep 'forms-none-other-family\|N0E-9\|d27\.py'` outside reviews/design finds only the check itself; d27_region's
  CLAUDE.md/REPORT.md are unchanged. If the OWED line lives only in the (denylisted) lane report, it is in no tracker a
  later reader greps (`scripts/entry --work`), and the check stays green while contradicting its cited paragraph (its 14
  patterns reach no V site).
- Confirm: the coordinator reads the lane report's OWED line; if it is the only record, the fix is a plan/requests row
  (one line) naming d27.py:418-420 and :410-413 (the 700 + 5,200-per-token bound, vrun's, also re-derived).
- Severity: doc/process. Effort: one line. Blast radius: the D27 contract check.

### SLOT-7 — main's condition (b) "a test cell shows `span-vector` still denies q16": shown only by the one-time DELIVERY gate, no standing cell
- CONFIRMED (read + 2 compiles). Condition (a) holds at the witness: BASE vs SUBJECT, `[0-9a-f]{32}` at
  `-fmemfn-simd=armv8-a --memfn=no-span-vector` -> K/abidiff SAME (Pattern line checked). Cells that exercise
  `--memfn=no-span-vector`: span_vector_identity.py's `a64` layer (its own header: "a DELIVERY step ... not a make
  target"); g1_span_vector.py and tests/axes/memfn_arm.py run only `-fno-memfn-simd` and `-fmemfn-simd=x86-64-v3`.
  So at make tier nothing would red if `span-vector` stopped un-wrapping at armv8-a (e.g. a q16 path that bypassed the
  wrap-deny). Design §5 FILED the armv8-a sweep cell with a trigger (a second NEON form), consciously.
- Disposition is main's: the launcher's condition reads "a test cell"; if a standing cell is meant, the smallest is one
  named witness in simd_floor_check.py's armv8-a set compiled under `--memfn=no-span-vector` and required to carry no
  `@q16` token and no `<arm_neon.h>` (the V_CONTROL_TARGETS row exists per family already).
- Severity: test coverage (low). Effort: small.

### SLOT-8 (doc, minor) — tests/memfn/NOTES.md's finder_check entry still reads "count EXACT 17"; the literal it describes is now 22
- CONFIRMED. tests/memfn/NOTES.md (run_finder.sh/finder_check.py entry): "the `kit:form.`-dep guard (named deps resolve;
  count EXACT 17)". finder_check.py CARD_FORMDEP_COUNT went 21 -> 22 in N2 (stale since 18; pre-existing, but N2 is a
  mover of that number and did not move this reader). Fix: drop the number from NOTES (point at the constant).

### SLOT-9 — GENERAL FORM (§4.8): after N2 the TESTS answer "which levels does form F serve" three more ways, none from the kit; the relation's trigger should count them
- CONFIRMED (code read). Kit side after N2 (§4.8's count, plus SLOT-2): vany_levels (mask, controls), vrun/mfind decl rows
  (control) + vrun_levels (copy), the V level table (control). Test side, each its own derivation:
  (1) run_g2_pres.sh: parses vrun_levels (SLOT-5); (2) tests/memfn/span_vector_identity.py:458-466: V's level at a layer
  = `max(admitted(target), key=vw)` — "widest ADMITTED", i.e. assumes V serves every admitted level, the very
  admitted-vs-served conflation ENUM-2 fixed for vrun (a future x86 w64 level admitted at x86-64-v4 with no V row would make
  this gate demand `@w64` tokens); (3) tests/memfn/simd_floor_check.py:164-190: hand lists of which targets each NAMED
  witness is a mover at, justified by the comment "no arm64 level serves those forms (vrun_levels / vany_levels)".
  Plus simd_bounds.tsv / simd_accept.tsv rows keyed `FORM-<stamp>` (one row per served (form, level), by hand).
- §4.8 sets the relation's trigger at "the first form OTHER than V that gains a second family's level ... or a fifth
  member of the family" and counts KIT spellings only. With vrun_levels the kit has a fifth spelling (two in vrun.c), and the
  served fact now has 3 test-side derivations that disagree in method. I do not argue the trigger has fired by its letter
  (vrun_levels sits inside member (2)); I argue the count it measures is the wrong population: the cost of NOT having the
  relation is paid in the tests, and N2 is where it doubled. Unlock if built: the dumper prints `serves FORM STAMP` rows,
  and all three test derivations + rows_check's per-level rows read one table; SLOT-2/5 vanish.
- Disposition asked: main rules whether test-side spellings count toward §4.8's "fifth member" trigger; at minimum file
  span_vector_identity's "widest admitted" assumption as the first thing that breaks when an x86 level V does not serve
  lands (trigger: any new amd64 level row).
- Severity: design. Effort: medium (the relation) / one line (the filing).

### SLOT-10 (minor, doc/data) — simd_accept.tsv's q16 line has a different shape from all 13 others: tier `unofficial` (others `-`), march `-` (others the recipe)
- CONFIRMED. `awk -F'\t' '!/^#/{print $1,$5,$16}' tests/memfn/simd_accept.tsv`: every vrun-* line reads tier `-` and march
  `-O2 -march=x86-64[-v3] -mtune=generic`; `span-vector-q16 q16 m1max-p` reads tier `unofficial` and march `-`. The header
  says pre-timing lines carry `-`; the q16 recipe exists (kit-grid ver 9: gcc-16 -O2 at -fmemfn-simd=armv8-a, i.e.
  `-O2 -march=armv8-a`). No check reads either column for a CANDIDATE (rows_check F tests state/tier only past
  CANDIDATE), so nothing reds: a population-shape drift in a hand table. Fix: `-` and the recipe, as the siblings.
- Severity: doc. Effort: trivial.

## N2 ROW WALK (neon_v.md §11, N2 row; SUBJECT 61e7aeafa, review tree paths)
- levels.def + ORDER text: PRESENT memfn/src/levels.def:45-64 (ORDER "ascending width WITHIN a family"; row :64-65 `LV_A64_Q16 "arm64" "neon" MF_INC_LEVEL_Q16 16 "armv8-a" 0 "q16"`).
- fields.def's class by the row: PRESENT, generated (fields.def:148-151; gate.c:455-460 _Static_assert holds the position). See SLOT-3 (NONE now unreachable).
- memfn.h bit: PRESENT :549 `MF_INC_LEVEL_Q16`. Five contract sentences: PRESENT — mf_sink :1014; bracket "REQUIRED where t admits a level the kernel serves" :2248; "one helper per level ... that the kernel serves" :2252; refusal list :2264-2265; "a target admitting no level this kernel serves (the portable one, and armv8-a)" :2261-2262. Plus mf_levels "within a family" :2051.
- includes_c.def: PRESENT :25 `<arm_neon.h>`.
- levels_c.def arm64 cells + ops: PRESENT ops :44-51 (6 NEON ops), cells :79-88 (10, matching vs_tbl_b's tbl_ops exactly).
- options.def deny, same commit: PRESENT :143-154 (MF_OPT_DENY, MF_B_ANY, MF_L_SIMD; doc string = §5's verbatim).
- span-vector doc string and comment: PRESENT options.def:124-142.
- vany SKIP mask from vany_levels + every-spelling refusal: PRESENT vany.c:107-111, :230, :243-246 (the refusal is unreachable today by construction; noted, not a finding).
- vrun's declared vrun_levels (read by run_g2_pres): PRESENT vrun.c:191-199, :355; run_g2_pres.sh:552-595 — see SLOT-2, SLOT-5.
- vs_tbl_b + V level table row with deny: PRESENT window_vform.c:132-171, :186 — see SLOT-1.
- formhash `span-vector-<s>`: PRESENT formhash.c:308-311 (doc), :367-372 (entry `span-vector-q16`, "-", armv8-a, k 31).
- finder_check's three literals, floor 19: PRESENT tests/memfn/finder_check.py FORM_IDS `span-vector-q16`, FORM_INSTANCE_FLOOR 19, CARD_FORMDEP_COUNT 22 (see SLOT-8 for a stale reader).
- kit-grid C6-N row UNMEASURED + c6n_rule.md: PRESENT memfn/data/cards/kit-grid.tsv (`span_vector_neon` ver 9, dep kit:form.span-vector-q16, comment "VISIBLY UNMEASURED"); memfn/tests/span_forms/c6n_rule.md (167 lines).
- simd_bounds.tsv: PRESENT `span-vector-q16 1300` with its construction; read by simd_guarded_check's NAMED `vspan-q16` + floor 'named-vspan-q16' 1.
- P1's check half (§3.8) + dumper needs column: PRESENT tests/memfn/simd_levels.c (needs appended last), target_text.py:21,:55-61,:72, simd_floor_check.py:37-38 (empty region legal exactly where needs are empty).
- §8.4 check amendments, C11's per-family ON arm included: PRESENT (simd_floor_check per host family; libc_census.py:135-137 ON_FLAG/MOVERS_FLOOR per family; check_targets.sh NEEDS_FLOOR aarch64 1, FLOOR_TARGETS 4; g2_vspan.py's `_b` trailing-args pattern; span_pins.py). MOVED-WITH-REASON: ENUM-5 said the ON arm "names its target per host family (=x86-64 / =armv8-a)"; the x86 arm stays bare `-fmemfn-simd` ("x86: unchanged"), equivalent by the host default list (SLOT-4).
- run_targets.sh armv8-a cell in its own host branch: PRESENT run_targets.sh:364-389 (own floor ARM_CONSUMER_CELLS 2, gcc=$CC and /usr/bin/clang; x86 cells skipped+counted there). On an x86 host the arm cell is not separately "SKIPPED and counted" (ENUM-1's words): the x86 branch runs, no skip line names the armv8-a cells. Minor; not filed.
- spec hunks (§7): PRESENT match_api.md (§6.3.10¶4,¶8,¶15, §10.7¶4 + abi), tuning.md §2.43¶3a/¶4, limits.md §8.3¶2-¶3, registry.md §6¶8a row + ¶8b floor 16.
- d27.py's re-aim filed OWED: ABSENT from every tracker this lens may read — SLOT-6 (SUSPECTED; may live in the denylisted lane report).
- abi package: PRESENT emit_dfa.c:55 116; readers moved: match_api.md:211-215,:1663; run_codegen_tests.sh:3261; run_recursion_identity.sh:1261 (self-pin, manager's); S693 :134-144; abi_changelog.md. Grep for un-moved live readers of 115 (src lib cli tests/codegen docs/spec scripts Makefile examples): 0 (remaining 115s are dated history comments).
- MEMFN_CLASS rows: PRESENT tests/axes/memfn_arm.py (two ASSERT_ZERO rows, comment arch-blind).
- registry floor +1: PRESENT registry.md §6¶8b 15 -> 16.

## RULINGS (b)
- D144 item 4 (own deny): HOLDS — `span-vector-q16` has a read site (v_levels deny column via vs_level_of); kit check SUBJECT armv8-a+deny == BASE armv8-a (coordinator) and my (a) witness SAME.
- D146/D147 (a kit byte move is a pcrec abi event; both layers): HOLDS — abi 115 -> 116 in the same unit; SIMD-off untouched (deny layer SIMD; art->levels 0 there). Add. 8.1: simd_accept q16 class m1max-p only, E-core refused in prose (no column records core class yet: N4). Add. 8.2: build go recorded; N2 content matches rev 2.2's row (walk above).
- D155 item 7 ((form, level) key, §5): HOLDS in code — deny keyed `span-vector-q16`, x86 w32 row deny NULL (§14 F-4 left as filed).
- D204 add. 1: HOLDS — v_levels/vs_level_of static in window_vform.c; level_c static in levels.c; tbl_ops a file-local list like nib_ops; `kit_level(` direct-member reads: window_vform 0 by §4.6's grep (one bound L).
- D207: no conflict found in the lens's files (abi package is one event, one number).
- House rules (coding/style/architecture): SLOT-1 (one writer bypassed); vany.c:243-246 six-way `||` over struct fields is acceptable (one refusal, fixed field set); vrun.c:355 one-line `if (...) return kit_fail(...)` matches the file's style; libc_census.py `import platform  # noqa: E402` mid-file after constants (style.md: imports at top) — trivial, not filed. C4: memfn/ is exempt by design (arch_blind_check.py scope); the pcrec-side added lines (tests/axes, tests/codegen, tests/mech, src/gen) carry no arch noun (grep of added lines: 0 hits beyond the filename memfn_arm.py).

## PROBED-AND-HELD
(The pre-created heading above sits before the findings; append-only, so the content is here.)
- Deny read site: v_levels' deny column read by vs_level_of (window_vform.c:190-197). The options.def row and the table column spell the same name (1 = 1), the same string-keyed shape as vrun-w16/w32. Held.
- SIMD-off inertness: art->levels is 0 at -fno-memfn-simd, so no v_levels row matches; the MF_L_SIMD deny is inert by construction. Held.
- Admission across families: levels.c admits() is per family, and kit_level_c's rung rule at q16 (vw 16 = b 16) returns q16 itself; no cross-family rung is possible. Held.
- vs_tbl_b's tbl_ops (10 ops) match levels_c.def's 10 q16 cells one to one; the writer spells no intrinsic. Held.
- Fixed local names in the emitted span function (`m`, `bb`, `t`, `b`, `p`, `i`) against host-named parameters: the params are `<prefix>_mf<h>_s/_c` (window_text.c:49-53), so no collision is possible. Held.
- abi readers: 0 live readers of 115 left unmoved (grep over src lib cli tests/codegen docs/spec scripts Makefile examples). Held.
- Bounds row naming: MEMFN_FORMS `span-vector@q16` -> row `span-vector-q16` = options.def deny name = formhash id. One string has three roles, consistent with vrun-w16/w32. Held.
- fields.def renumbering: the classes are generated and position-asserted (gate.c:455-460), q16 is appended last, and 0 tests read class indices or NO_LV names. Held (meaning: SLOT-3).
- C4 on the pcrec-side added lines: 0 arch nouns. Held.
- Main's condition (a): `[0-9a-f]{32}` at armv8-a + `--memfn=no-span-vector`, BASE vs SUBJECT -> SAME. Held (1 pair).
- Emitted witness `[0-9a-f]{32}` at armv8-a (Pattern line checked): `<arm_neon.h>` once, the `span-vector@q16` token, and the `__q16_b` + `__q16` shape of §3.3. Held.
- Compiles used: 5 pcrec compiles (budget 50). Witness pool: 1 pattern, `[0-9a-f]{32}` (MIN = MAX = 13 bytes).

CRITIC COMPLETE
