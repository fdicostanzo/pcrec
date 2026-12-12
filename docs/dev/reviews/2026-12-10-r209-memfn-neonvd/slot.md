# CRITIC slot: r209 memfn-neonvd

## Findings


### SLOT-1 — CONFIRMED (source) — answer/maintenance — N2 turns vany's find-any kernel into a REFUSAL at armv8-a; the site map omits vany.c, targets_check.c and memfn.h's kernel contract
- Subject: §2 (site map: no vany.c row; "`levels.def` (2 rows) | +1 row, the arm64 level"), §11 N2 ("moves bytes? yes (arm64 SIMD-on only)"), §0 Non-goals ("NEON forms of vrun, mfind, vany or fn-pair").
- Code (363235e87): `memfn/src/vany.c:96-101` `ops_of[MF_NLEVEL]` has rows only for LV_X86_W16/W32, and `vany.c:221-223`
  `for (lv..) if (levels & 1u << lv && !ops_of[lv].type) return vany_refuse(.., "find-any: no form at level %s", ..)`;
  `levels = kit_target_levels(t)` (:208). Today armv8-a admits no level (levels = 0), so the kernel renders body+selector.
  After N2 armv8-a admits the new level, `ops_of[LV_<arm64>].type == NULL` (designated-initializer zero), so
  `mf_kernel_find_any(.., tgt("armv8-a"), ..)` returns -1.
- Witness: `tests/memfn/targets_check.c:317` `admission("armv8-a", 0, 0, "body");` asserts rc == 0 and a body-only selector
  (:253-258). It goes RED at N2 (pcrec's `make test`, suite memfntargets), and `run_g2_any.py` at an armv8-a build
  (if any) likewise. memfn.h:2246-2259 (the PUBLIC kernel's contract) lists its refusals ("a bad sink, .. or `t` not a
  row of the table") and promises "a target admitting no level (the portable one) renders the body and selector alone";
  a refusal at a listed target is a contract change (D80) the subject never names.
- The defect CLASS: a per-level `ops_of[MF_NLEVEL]` table keyed by level whose missing row means "refuse" rather than
  "skip": adding a level to levels.def silently changes every such table's behaviour at the new level's targets.
  Sibling grep: `git grep -n 'ops_of\[MF_NLEVEL\]\|mfind_simd\[MF_NLEVEL\]' 363235e87 -- memfn/src` = 3 tables (vany
  ops_of, vrun ops_of, mfind_simd); vrun/mfind rows name their level explicitly (vrun.c:441-448, :706-711), so only
  vany's admission loop refuses. This is exactly the "one fact (which levels a form serves), several walks" ARV-11/B-s2
  was meant to retire; the subject decides "which levels serve V" for V only and leaves vany's own implicit answer
  ("every admitted level, or refuse") in force.
- Fix shape: N2 (or N1, as part of ARV-11 touching vany's spelling table) must decide vany at arm64: either "a level
  with no vany row is SKIPPED" (vany renders the body at armv8-a, the test's literal holds; one-line change at
  vany.c:221-223 + memfn.h sentence), or the test literal + contract change to a refusal. Add vany.c, targets_check.c
  :317 and memfn.h:2246-2259 to §2 and §11 N2's gates.
- Severity: answer (a public entry's result at a supported target flips) + maintenance; effort: small; blast radius:
  `make test` on every box (targets_check is host-independent: it calls the kit directly).

### SLOT-2 — CONFIRMED (source) — maintenance/check — appending the arm64 row LAST breaks levels.def's declared ORDER fact, and check_targets.sh's needs-suffice cell reads "the last row = the widest level, whose target admits every level" from that order: it goes RED on the x86 dev box at N2
- Subject: §2 fields.def row ("appended last among the levels"), §2 levels.def row, §11 N0 (fixes check_targets only for "the
  aarch64 vocabulary .., the per-family spelling of 'enable one need' .., and level admission compared on an arm64 host"),
  §11 N2 gate "`make test` on the Mac and the dev box".
- Code (363235e87): `memfn/src/levels.def` header: "ORDER: ascending width. The seam writes level blocks in this order ..
  and calls the top admitted one. A target admitting the w32 level admits the w16 level too". An arm64 row (vw 16)
  after LV_X86_W32 (vw 32) makes the global order 16, 32, 16: the sentence is false as written (true only per family).
  The order is READ as a fact by `memfn/tests/check_targets.sh:376-377,416`:
  `top="${lvl_march[${lvls[${#lvls[@]}-1]}]}"` ("at the last level's test_march (the widest level, whose target admits
  every level)"), then G2's SIMD generator is run at `$top` and every level's helpers are extracted from that output
  (:420-441). With the arm64 row last, `top` = `armv8-a`: on an x86 host (floor present, cell runs) the generator renders
  no x86 helper there, so :436 fires "level LV_X86_W16 .. the kit rendered no helper of stamp w16 at armv8-a" for both
  x86 levels, and the loop (:420, over ALL levels, not the host's family) also tries the arm level with
  `mflags="-m<need>"` = `-mneon`. NEEDS_FLOOR (:391) is then unmet. Separately, at an arm64 host the arm level has NO
  helper in g2_simd_gen's text at all (vrun/mfind have no NEON rows, §0 non-goal), so the cell cannot pass there either.
- So the "widest level / every level's target" fact has two homes (levels.def's order comment, check_targets.sh's
  last-row read) and neither is per-family; N0's scope does not include it.
- Fix shape (N0 or N2): make the needs-suffice cell per host family (top = the widest level OF THE HOST'S FAMILY,
  levels filtered by `lvl_fam == fam_name[host]`), state levels.def's ORDER as "ascending width WITHIN a family"
  (or insert the row so the comment stays true), and say what the cell compiles for a level whose only helpers are V's
  (g2_simd_gen renders none): skip-with-count or a V generator. Add check_targets.sh's needs-suffice to N2's site list.
- Severity: maintenance (a check red on the dev box; `make strict` fails, §14 F-1's own mechanism); effort: small;
  blast radius: every x86 `make strict`/`make test-memfn-targets` after N2.
- Not run: would be confirmed by `LEVELS_DEF=<copy with the row> TARGETS_GCC=gcc bash memfn/tests/check_targets.sh` on an
  x86 host with libpcrec.a built (no x86 host or built library available to this lens).

### SLOT-3 — CONFIRMED — doc/check — G-4's checkable form does not check G-4: none of its three greps can see whether a writer reads ARV-11, and the NEON spelling regex misses 7 of the 10 spellings §3.3 emits
- Subject §0 G-4: "a level's C spellings come from ARV-11's one table; one selector writer" | checkable form:
  "`grep -n 'LV_' memfn/src/window_vform.c` finds level names ONLY in the V level table's rows; `grep -c kit_selector
  memfn/src/vany.c` >= 1 (ARV-6); no `_mm`/`v[a-z]*q_u8` spelling in window_vform.c outside its algorithm writers (§4.3)".
- (a) The spelling grep exempts exactly the place spellings live: §4.1 lets each algorithm writer "spell its
  algorithm-specific ops itself", and the exemption is "outside its algorithm writers", so today's x86 writer
  (window_vform.c:100-101 `b == 32 ? "__m256i" : "__m128i"`, `"_mm256" : "_mm"`, `"si256" : "si128"`), left unchanged by
  N1, PASSES G-4. Nothing checks "the x86 writer reads type/load/and/or/broadcast through `kit_level_c`" (e.g. a
  count of `kit_level_c(` in window_vform.c >= the vocabulary ops the writer uses, or 0 `__m128i`/`__m256i`/`_loadu_`
  literals in the file). "Outside its algorithm writers" is also not a grep (it needs function scoping).
- (b) Repro: `printf '%s\n' vld1q_u8 vqtbl2q_u8 vqtbl1q_u8 vshrq_n_u8 vandq_u8 vdupq_n_u8 vtstq_u8 vminvq_u8
  uint8x16_t uint8x16x2_t | grep -c -E 'v[a-z]*q_u8'` -> 3 (only vandq_u8, vtstq_u8, vminvq_u8): digits and `_n_`
  defeat `[a-z]*`, and the types are not matched at all. 10 spellings of §3.3's text, 3 caught.
- (c) `grep -c kit_selector memfn/src/vany.c >= 1` passes with vany_selector's own call-line writer still present
  (a comment naming kit_selector suffices); ARV-6's claim "one selector writer" needs the negative: vany.c no longer
  writes `return %s__%s(` itself (the S2996 anchor line, vany.c:195) — e.g. `grep -c 'return %s__%s(subject' vany.c` = 0.
- Severity: doc/check (a goal ranked above nothing else in the doc whose control shares nothing with it); effort: small
  (rewrite three greps); blast radius: N1/N2 acceptance.

### SLOT-4 — CONFIRMED (ruling text) — design/ruling — G-3's acceptance path skips D147 addendum 8: an aarch64 SIMD-on form is not ACCEPTED until the owner admits Mac measurements as verdict-grade; the note neither cites it nor asks it
- Subject §0 G-3: "card C6-N .. then the pcrec-bench verdict on the Mac via main (official, D144 add. 4) .. until then
  CANDIDATE behind the OFF switch"; §6.5: "The official verdict is a pcrec-bench run on the Mac via main (D144 add. 4)
  .. The Mac is the only arm64 box that runs V, so 'every box' (D155 item 2) is this one". §12 has no question on it;
  `grep -n -E 'add\. ?8|addendum 8' neon_v.md` = 0.
- Rulings (R/subject/docs_dev_decisions.md): D147 add. 8 (:9078) "SIMD-on forms tuned for aarch64 are not ACCEPTED until
  Frank admits Mac measurements as verdict-grade for those cells, or an aarch64 Linux box exists. x86 Linux gives the
  verdicts." D144 add. 4 itself, the subject's cited ground, says (:8994) "the Mac (arm64/NEON; D147 addendum 8's
  aarch64 rule still governs what a Mac reading may accept)"; D147 add. 11 (:9160) repeats "D147 addendum 8's aarch64
  rule unchanged"; R-48's own ASK history (requests.md:239) lists "the aarch64 rule of D147 addendum 8" in the regime.
- R-48's owner words ("a Mac version"; main's plan "built and timed there", "agree with your plan") ARGUABLY admit Mac
  timing for this form, but nobody has said so: the CONSTRAINTS line says only "The official per-box verdict is still
  a pcrec-bench run on the targeted hardware". Whether that is the add. 8 admission is the owner's reading to give,
  not the design's to assume.
- Consequence: without it, a NO-LOSS bench verdict on the Mac does not lift CANDIDATE, and G-3 as written cannot be met
  by any measurement the plan schedules. Also §6.5's "D144 add. 1" use of a Mac card: add. 1 says alpha timing is
  "never the loaded Mac" and "Mac scratch numbers are directional only" — fine for C6-N as unofficial, which the note
  says; but the note should state that C6-N can never be the alpha tier either.
- Fix shape: cite D147 add. 8 in §6.5/G-3 and add §12 Q-7 (owner): "does R-48 admit Mac pcrec-bench readings as
  verdict-grade for NEON V's cells (D147 add. 8)?", recommendation yes for the C6-N/F2-N cells named.
- Severity: design (acceptance unreachable as written); effort: trivial (one question); blast radius: G-3, §6.5, §11 timing.

### SLOT-5 — CONFIRMED (ruling text) — design/ruling — the unit order ships the NEON form (N2) two units before its measurement card (N4), against R-48's constraint and the owner's standing card rule
- Subject §11: N2 = "The NEON row: levels.def, .. `vs_tbl_block` + its V level table row, .. the abi package" (moves
  bytes); N4 = "Card C6-N: `c6n_rule.md` committed first, cards.py's Darwin box path and layer rows .., the form hash's
  NEON instance"; "N2 waits for N0 and N1; N3 and N4 may share a lane after N2". §6.1 places the card's
  `kit-grid.tsv` row with C6-N, i.e. N4.
- Rulings: R-48 CONSTRAINTS (requests.md, `## R-48`): "A kit byte move is a pcrec abi event (D146/D147). The
  measurement card ships in the same change." The owner's standing rule (decisions.md:9987, filed with the
  stop-ranking rulings; guide addenda/kit.md): "going forwards, update measurement scripts when new methods appear. Any
  new find/scan/skip/verify method adds its measurement card in the same change; until a box is re-measured the row
  reads UNMEASURED visibly." x86 V obeyed it: block_span.md §8 is titled "The measurement card (same change; Frank
  2026-10-23)".
- Consequence: between N2 and N4 the tree carries a rendered form (and a stamp token `span-vector@<s>`) with no card
  row, no form-hash instance (§10 item 3 says the hash "gains a NEON instance" — at N4, so N2's text is unhashed and a
  later §3.3 edit cannot stale anything), and no visible UNMEASURED line. The design's split rationale (N4 needs a
  Darwin box path for timing) does not need the ROW to wait: the row and the hash instance are data, the timing is not.
- Fix shape: move the `kit-grid.tsv` C6-N row (UNMEASURED), the form-hash NEON instance and `c6n_rule.md` into N2;
  leave only cards.py's Darwin timing path and selftest to N4. Or argue explicitly why R-48's constraint does not
  bind a level row of an existing form (it reads as binding: "The measurement card ships in the same change").
- Severity: design (ruling conflict); effort: small (unit re-cut); blast radius: §11, §6.1, §10 item 3.

### SLOT-6 — CONFIRMED (probe on the regexes, source) — answer-of-a-check/maintenance — the level's WIDTH has a second home: the test suite parses it out of the stamp's spelling `w<VW>` (and the literal `w32`); Q-2's recommended opaque stamp (`q16`) makes C18, the identity gate and G2-V blind at arm64, and the site map does not list the amendments
- Subject §12 Q-2: "a stamp distinct from every other level's .., opaque and arch-blind, e.g. `q16`"; §3.3 names
  `rx_mf1_vs0__<s>_b`, `rx_mf1_vs0__<s>`; §2 lists only "`simd_bounds.tsv`, `simd_guarded_check.py` NAMED,
  `simd_floor_check.py` | +1 bound row, +1 NAMED witness at armv8-a | N2, N3"; §0 G-2's control is "the identity gate
  (`span_vector_identity.py` shape)"; G-5 "C18 .. with an `armv8-a` NAMED witness".
- levels.def (363235e87) declares the stamp "opaque and arch-blind", yet the width is READ from it:
  `tests/memfn/simd_floor_check.py:164` SELECTOR `(?P<callee>\w+)__w(?P<vw>\d+)\(`, `:165` HELPER `(\w+)__w(\d+)(?:_b)?\(`,
  `:176` LEVEL_CALL `__w(\d+)`, and `:573` maps the parsed vw back to a stamp by `next(l['stamp'] for l in levels if
  l['vw'] == vw)` over ALL levels (cross-family: an arm64 16-wide helper would be counted as x86's `w16`). Literal `w32`
  readers: `tests/memfn/span_vector_identity.py:94` LEVEL_HEAD `__w32(_b)?`, `:210` `__w32\(`; `memfn/tests/g2_vspan.py:220,
  223, 225, 670` (`vs0__w32`, `vs0__w32_b`); `tests/memfn/span_pins.py:103`; `memfn/tests/span_forms/cards.py:794`.
  Grep: `git grep -n -E '__w\(' 363235e87 -- tests memfn/tests` + the `__w32` literals = 3 parse sites + 8 literal sites.
- Probe (`slot/probe/re_probe.py`, the three regexes copied verbatim from simd_floor_check.py:162-165 and
  span_vector_identity.py:94, run on §3.3's three heads + selector with s = q16 / w16 / w32):
  `q16 SELECTOR [] HELPER [] LEVEL_HEAD 0`; `w16 SELECTOR [('rx_mf1_vs0','16')] HELPER [2 hits] LEVEL_HEAD 0`;
  `w32 SELECTOR [..'32'] HELPER [2] LEVEL_HEAD 2`. So under `q16`: C18 sees no SIMD FUNC selector at armv8-a (the NAMED
  witness reads "NOT a mover", and leg (c) reads the replaced `__body` call as "a deleted line that is no SIMD FUNC's floor
  call" — block_span.md §10.2 records exactly this failure for U3), the exclusivity lint (HELPER) cannot see NEON helpers
  (S3535's catch is x86-only), and the identity gate's LEVEL_HEAD never matches. Under `w16` (Q-2 rejects it) the regexes
  match but :573 and the MEMFN_FORMS token collide with x86's w16.
- The fact "a helper's level/width" thus lives in levels.def (vw, stamp) AND in the stamp's spelling as parsed by tests.
  block_span.md §10.2's own lesson ("a unit order is a check order; an amendment lands in the first unit whose output the
  old check reads wrongly") puts the amendment in N2, which lists none of it.
- Fix shape: the checks read the level of a helper from `mf_levels()` (stamp -> vw, family) via the `simd_levels` dumper
  they already run (`--levels`), i.e. `__(<any admitted stamp>)(_b)?\(` built from the table, never `w(\d+)`; the
  `__w32` literals become the level-table stamp; :573 filters by the target's family. List all 11 sites in §2 under N2.
- Severity: check/maintenance (C18 is the floor-rule contract's control, G-5); effort: small-medium; blast radius:
  C18, identity gate, G2-V, span_pins, cards.py at arm64.

### SLOT-7 — SUSPECTED (ruling reading) — design — the new deny is keyed by LEVEL (V x arm64), while D155 item 7 keys denies by (form, WIDTH) and x86's own 16-byte V blocks are the same (form, width) with no SIMD-layer deny
- Subject §5: "**One deny per (form, width)** (D155 item 7): this row is V's 16-byte arm64 block's; the name is arch-blind"
  and the row's doc "tested 16 bytes per step with the target's 16-byte vector table lookups (arm64)".
- D155 item 7 (decisions.md): "one deny per (form, width), carried by one `--memfn=` flag". The kit's precedent names
  denies by width, arch-blind (`vrun-w16`, `vrun-w32`, options.def:31-36; "names kit-owned and arch-blind",
  memfn/CLAUDE.md:16, options.def:13). x86 V (363235e87) renders 16-byte blocks at every K in 16..31 inside the w32
  level (window_vform.c:99 `b = k >= WF_VBLK_MAX ? WF_VBLK_MAX : WF_VBLK_MIN`) — every real V site (K 31) is a
  (V, 16) block on x86 too — and has NO SIMD-layer deny at all: only `span-vector` (MF_L_SCALAR, options.def:138,
  which also un-wraps).
- So after N2 the pair (V, 16 bytes) has a deny that acts on one family only, and (V, 32) and x86's (V, 16) have none:
  the deny's real key is (form, level), which is neither D155 item 7's key nor stated. Either (a) the key is
  (form, level) and the note says why D155 item 7 reads that way (and files x86 V's missing level deny, trigger the
  dev-box x86 V development R-48 files), or (b) the row is the arch-blind (V, 16) deny and also denies x86's 16-byte
  blocks (x86 bytes move only under the new flag, so G-2's default identity holds, but G-2's "x86 artifacts ..
  byte-identical" then needs "at the default options" and `memfn_arm.py` gets an x86 DIFFER row).
- Not confirmed: whether a ruled reading of item 7 already equates width with level (none found in decisions.md,
  block_span.md §7 or options.def's header). Severity: design; effort: one paragraph + possibly one row semantics;
  blast radius: §5, §6.2's V-body arm, `memfn_arm.py` classes, registry §6¶8a.

### SLOT-8 — CONFIRMED (source + ruling words) — design/maintenance — N1's three new accessors (`kit_level_stamp/includes/vw`) wrap a PUBLISHED struct, leave 12 direct reads of the same fields, and are the "refactor to save theoretical work" the owner's addendum declines
- Subject §4.6: "today window_vform.c reads `kit_level(LV_X86_W32)->stamp` and `->includes` directly .. another file
  reading levels.c's layout. N1 EDITS those lines .. so by R-1 (3) the edited reads are findings fixed in N1: levels.c
  gains `kit_level_stamp(lv)`, `kit_level_includes(lv)` and `kit_level_vw(lv)` .. vrun.c's, vany.c's and ofsskip.c's
  existing `kit_level(..)->` reads are NOT refactored". Its R-1 paraphrase widens the adopted usage: "a table's OR
  STRUCT'S layout is read or written only in its owning file"; COMMON's adopted usage reads "a table's layout is read
  only in its owning file; cross-file function names need no reason".
- Code: `mf_level` is not levels.c's representation; it is the PUBLIC header's struct (memfn/include/memfn.h:2055-2067,
  `} mf_level;`, returned by the public `mf_levels()`, read by tests/memfn/simd_levels.c:29). levels.c's table
  (`level_table[]`) is already file-static and reached only through `kit_level()`/`mf_levels()` — D204's shape holds
  today. The fields are a published contract (D1 "the header as the one contract"), so changing them already "requires
  fixes all over" whatever window_vform.c does; three accessors encapsulate nothing the header does not export.
- Count: `git grep -n -E 'kit_level\(.*\)->|->stamp|->vw\b' 363235e87 -- memfn/src` = 15 lines; after N1, 12 stay
  (vany.c:195, :223, :235, :242 + `l->` at :161-182; vrun.c:344; ofsskip.c:715, :733, :766), so the same fact has two
  interfaces (accessor and field) by file, indefinitely ("fixed when their file next changes").
- Owner's words (COMMON, verbatim): "I don't want a blind rule that causes more trouble than it's worth .. don't
  refactor just to save theoretical work later". D77: build under a measured need. The need named is the rule itself,
  not a change it saves.
- Fix shape: drop the three accessors; window_vform.c reads `kit_level(row->level)->stamp/includes/vw` (one read site
  in `wf_span_v_define`, through the V level table's row) — the representation rule's object is ARV-11's NEW row
  struct (§4.6 bullet 1, kept static: agree) and the V level table (static: agree). §4.6's "table's or struct's"
  should quote the adopted usage's words.
- Severity: design/maintenance (a second interface for one fact); effort: trivial (delete); blast radius: N1 only.

### SLOT-9 — CONFIRMED (doc vs arch note) — design — §4.3 says it makes H4's choices "here", then hands two of H4's five items to the build lane and omits one; the B-s2 "later unit" (level choice + block-open/include report, same event) is neither taken nor filed
- Subject §4.3: "N1 is the arch note's unit as filed (B-s2; H4's choices made here because NEON V is the event that
  needs them)"; then "**Fact columns** (`npos`, `vw`, `shift`) go to the facts half (B-s2): their home is H4's and
  N1's, not this note's." H4's home for `kit_selector` is not mentioned anywhere (`grep -n 'kit_selector' neon_v.md`:
  §3.3, §4.2, §0 G-4, §4.3 ARV-6 — none says where it lives).
- Arch note H4 (R/subject/memfn_docs_arch_review_2026-11.md:809-814) lists the design step's choices: "The spelling
  table's key ((level) or (level, width)); its vocabulary (the V form's ops beyond the shared set); its file (..);
  where the fact columns `npos`, `vw` and `shift` go in the facts half; where `kit_selector` lives (ARV-7's leaf, the
  family's file, or ofsskip.c)". The note answers key (level), vocabulary (shared ops only), file (`levels_c.def`);
  it defers the fact columns to N1 (a BUILD unit, so a design decision lands with no critic round — the exact thing
  §11's "The critic round reads this note before any unit" is meant to prevent) and skips kit_selector's home.
  The fact columns bind mech rows S815, S816, S817 (arch note :414-416, C-68), so their home decides which anchors N1
  re-aims; §11 N1 lists only "S3535 and S2996 re-aimed".
- B-s2 (:422-431): level CHOICE (vany.c:193's top bit, fn_rows' row order, window's admission block) and block-OPEN with
  its include report are "LEFT, with the family's one event below: level choice is tied to the admission fact R-48
  decides"; H4: "For the LATER unit that takes level choice and the block-open (left by B-s2, same event) ..: the shape
  of the include report". The note takes V's instance of both (§4.2: `vs_level_of` chooses, `wf_span_v_define` opens and
  ORs `art->includes`) and is silent on the other two spellings of choice and the other two block-opens
  (ofsskip.c:733 area, vany.c:162/:235): neither "taken here" nor "filed, trigger X". After N2 level choice is still
  spelled three ways (vany top bit, fn_rows order + rungs, the V level table).
- Fix shape: decide the fact columns' home and kit_selector's home in §4.3 (or state "unchanged: vrun.c keeps
  npos/vw/shift because .." with the binding rows), and add one line filing B-s2's later unit with its trigger.
- Severity: design; effort: small; blast radius: N1's scope and its mech re-aims.

### SLOT-10 — CONFIRMED (source census) — design (standing questions) — the V level table is the FOURTH dispersed member of "which levels does form X serve, and with what writer"; the note does not name the family, its general form, or what it unlocks (and SLOT-1 is that family's live bug)
- Subject §4.2: "The table is the one place the 'which levels serve V' fact lives"; §4.1 ground 1 argues a hard-coded
  renderer "would make the level choice (B6's three spellings) a fourth"; §10 answers only the three measurement
  questions. Neither section asks "is this table a sibling of an existing family?" (docs/dev/guide/architecture.md
  "Notice siblings of a decision family": "at about three dispersed members, propose the unified table").
- The family at 363235e87 (each answers "is form F rendered at level L, and by what"):
  1. vany: presence of `ops_of[lv]` (vany.c:96-101), absence = REFUSE the whole kernel (:221-223);
  2. vrun: one `mf_formdecl` per level naming `LV_X86_W16/W32` + a `rungs` list (vrun.c:440-449), gated by
     `CM_NO_LEVEL(..)` classes (vrun.c:778-802);
  3. mfind: the same decl shape (vrun.c:706-711) plus `mfind_simd[MF_NLEVEL]` keyed by level (:548-550);
  4. NEW: the V level table (level -> writer, B rule, k bounds), first match over admitted levels.
  Plus the level-ORDER fact read by vany_selector's top bit (:193), ofsskip's rungs (:589) and check_targets.sh (SLOT-2).
  Four spellings, three different "absent" semantics (refuse / not offered / skip-to-body).
- General form (what the note should state): one declared (form, level) -> writer/spelling relation, owned beside
  levels.def (ARV-11's `levels_c.def` is the natural home: B-s2's stated unlock is "a new level FAMILY becomes one
  facts row plus one spelling row"), with ONE absent-row semantics (not served: the form renders its body). Unlocks:
  (a) adding a level no longer changes vany's answer at the new family's targets (SLOT-1 disappears by construction);
  (b) a NEON vrun/mfind/vany later is one row each, not a new table per form; (c) `--list-axes`/REACH could list "form
  F at level L" from one table. Trigger if not built now: the next form gaining a second family's level, or the first
  NEON vany/vrun row (the note's own non-goal list).
- The note's leaning (§4.2, Q-5 "plain first-match array" static in window_vform.c) is defensible for N2 alone (D77:
  build the general form when the third member is real — it is), but the standing question must be answered in the
  note with that leaning and a trigger, not left unasked. Its B-rule column ("vw (32) / 16", "vw (16)") is also a
  restatement of §3.4's one rule ("B = the level's vw where K >= vw, else 16") per row: a derived value with two homes;
  the k-bounds column is "no narrowing" in both rows (built ahead of a measured need: D77; §4.4 itself says no reading
  gives a reason to narrow — add it with the first narrowing C6-N measures).
- Severity: design; effort: small (a section) or medium (the unified table); blast radius: §4.1-§4.2, Q-5, SLOT-1.

### SLOT-11 — CONFIRMED (source; outcome depends on N2's text) — maintenance/design — the span loop, its flush-last block and the K >= 16 refusal are ONE fact for both algorithms, but the note gives each "algorithm writer" its own copy; identical copies break 4 mech anchors (SAB_COUNT 1), differing copies give the fact two homes
- Subject §3.3: "The function `__<s>`'s body is x86's `__w32` with B = 16: the same loop shape, the same flush-last
  block"; §3.4 "K >= 16 | safety floor | .. the renderer keeps its `kit_fail`"; §4.1: "the V level table's row names
  an ALGORITHM WRITER (two today: `vs_nib_block` .., `vs_tbl_block`, NEON's)"; §8.3: "sabotage rows with reach for
  the NEON writer's load-bearing lines (the `>> 3` shift, the table index order, the `== 255` test, the flush-last
  block, the K >= 16 refusal)" — i.e. the NEON writer carries its OWN flush-last and refusal lines.
- Code (window_vform.c at 363235e87): the per-algorithm part is only the block helper `_b` (:119-132); the K-span
  function (:133-136: head, `p = ..`, the loop, the flush-last `return blk(p + (K - B))`) and the refusal (:96-98) do
  not depend on the algorithm, only on B. Mech rows anchored there with the default SAB_COUNT 1
  (tests/mech/run_sabotage_matrix.sh:954 "occurrences SAB_BEFORE must have (default 1)"):
  S3526 `kit_out(o, "    return %s(p + (%u - %u));\n}\n\n", blk, k, b);`; S3515 and S3534
  `    vs_head(o, "always_inline", fn, rc->S, rc->C);`; S3525 `        if (kit_pos_in(w->set[st->i], x)) {` (the set
  walk the NEON bitmap also needs, §3.1 "computed .. exactly as the x86 writer computes its nibble tables").
- If `vs_tbl_block` repeats those lines verbatim, 4 rows go to 2 occurrences ([SABANCHOR] red at N2; §11 N2's gates do
  not list a mech re-anchor, only N1's S3535/S2996). If it re-spells them, the loop/flush-last/K-floor (§3.5's whole
  over-read argument) lives twice, and S3526's catch covers only x86's copy — the sabotage §8.3 then adds for NEON is a
  parallel mechanism for one fact.
- Fix shape (general form): split V's level block into a shared `vs_span_fn(rc, st, blk, fn, b, o)` (refusal + loop +
  flush-last, read by both rows) and per-algorithm block writers `vs_nib_b`/`vs_tbl_b`; the bitmap and the nibble tables
  both come from one set walk (or kit_pos.c, as window_split.md §6 W9 already anticipates "NEON V's lane masks, if they
  need a set query, join kit_pos.c"). Then S3526/S3515/S3534 keep one anchor and reach both families; NEON's own
  sabotage rows are only the `_b` lines. State it in §4.1/§4.2 and list the anchor moves under N1 (where the split is
  answer-identical at x86) rather than N2.
- Severity: maintenance/design; effort: small; blast radius: N1/N2, the mech matrix.

### SLOT-12 — CONFIRMED (doc) — design/doc — ARV-11's lookup has two signatures in the note, its op enum is a second declaration of the `.def`'s columns, and the "(level, width) as a rule" has no home that can apply it
- Subject §4.3: "its lookup `kit_level_c(lv)` the only public name (window_split.md §9)"; §4.6: "`kit_level_c(lv, op)`
  returns the C text of vocabulary entry `op` (an enum in kit.h) .. adding a vocabulary column touches levels.c and the
  enum only. (The rev-1 wording of §4.3 .. stands; its SHAPE is this one.)" — §4.3's text still says `kit_level_c(lv)`
  and §4.5 lists `kit_level_c` as levels.c's searcher. A build lane reading §4.3 builds the other shape.
- (a) Two homes for the vocabulary: if `levels_c.def` is an X-macro with one positional column per op (its siblings'
  shape: `MF_FAMILY_C(id, guard)`, `MF_INCLUDE_C(bit, line)`), the kit.h enum of ops must be kept in the columns' order
  by hand ("touches levels.c and the enum" — and every row of the `.def`). The general form is one X-macro list of ops
  that generates both the enum and the column accessors (or rows keyed `(level, op, text)`, so a row is a fact and the
  enum is generated). Not stated.
- (b) The C-spelling family's third member takes a third lookup shape: `mf_target_c_of(t)` returns a row struct
  (memfn.h:2106/2133), `mf_include_c(bit)` one string (memfn.h:1660), `kit_level_c(lv, op)` one string per (row, op).
  B-s2 calls this "D146 add. 1's facts/C-spellings split, applied a third time" — the note should say why the third
  application differs from the first two (R-1: the row struct stays private because it is kit-internal, whereas
  mf_target_c is published; fine, but say it), or §4.6's argument also indicts the published two.
- (c) §4.3 "A width-B block inside level L takes the spellings of L's family row whose vw = B" needs a search over levels
  by (family, vw). With `kit_level_c(lv, op)` taking a level only, that search runs in the CALLER (window_vform.c reading
  each level's family and vw — the layout §4.6 forbids, or a 4th accessor), and vrun/mfind repeat it. The rule needs a
  home: e.g. `kit_level_c(lv, b, op)` resolving the rung inside levels.c, or a `kit_level_rung(lv, b)` beside it.
  Note simd_floor_check.py:573 already does this search WITHOUT the family filter (SLOT-6).
- Severity: design/doc; effort: small; blast radius: N1.

### SLOT-13 — CONFIRMED (re-run) — doc — two §1 "today" rows do not reproduce from their own commands
- §1 "levels named outside levels.*": command `grep -n "LV_X86" $W/memfn/src/*.c | grep -v levels | wc -l`, seen
  "21 (vany 2, vrun 13, window_vform 6)". Re-run at 363235e87 (`git grep -n LV_X86 363235e87 -- 'memfn/src/*.c'`):
  22 lines = vany 2, vrun 14, window_vform 6. The `grep -v levels` filter (meant to drop levels.*) also drops
  window_vform.c:164 (`if (art->levels >> LV_X86_W32 ..`), giving 21; the per-file split then mis-assigns the loss to
  vrun. The neighbouring row ("6 lines: 117, 118, 164, 165, 170, 173") itself counts :164, so the two rows disagree.
  The census matters: it is the population N1's "levels named in renderers" remodel is measured against (G-4).
- §1 "arm64 target exists": command `grep -n neon $W/memfn/src/targets.def`, seen ":51 (comment), :94". Re-run: only
  :94 — line 51 spells "NEON" (upper case; `armv8-a: NEON is the baseline`), which the case-sensitive grep misses.
- Fix: `grep -n LV_X86 memfn/src/*.c | grep -v '^memfn/src/levels\.' | wc -l` (22) with the right split; `grep -n -i neon`.
- Severity: doc; effort: trivial.

### SLOT-14 — CONFIRMED (source) — check/maintenance — C18 (`simd_floor_check.py`) auto-enrols armv8-a once it admits a level, and four of its legs are x86 facts: N2 turns `make test-memfn-simdfloor` red on the x86 dev box; §2/§8.3 list only "+1 NAMED witness" and a bounds row
- Subject §2: "`tests/memfn/simd_bounds.tsv`, `simd_guarded_check.py` NAMED, `simd_floor_check.py` | +1 bound row, +1
  NAMED witness at armv8-a | N2, N3"; §0 G-5 "green on the Mac"; §11 N2 gate "`make test` on the Mac and the dev box".
- Code (tests/memfn/simd_floor_check.py at 363235e87): the population is "every target T whose family has a level (read
  from the dumper, so a new target joins)" (docstring :19-22; `targets = [t for t in alltargets if .. admitted(t,
  levels)]`, :445). After N2 armv8-a joins on EVERY host. Then:
  (1) FLOORS (:116-119) has rows for x86-64 and x86-64-v3 only -> `bad('%s: a target with a level and no floor row')`
      (:599) — a K35 floor row for armv8-a, measured, is owed in N2;
  (2) C9 (:534-545) compiles every ON mover with host `gcc` at `C9_MARCH` = x86 `-march` cells only (:177-178): on the
      x86 dev box an armv8-a artifact hits its family guard `#error` -> "C9 .. does not compile -Werror" on every
      arm64 mover; the leg's arm64 counterpart (which -march cells, which compiler) is undesigned;
  (3) the -O0 rule's evidence is x86's instruction: `PSHUFB = re.compile(r'\bv?pshufb\b')` (:173, used :356) and the control
      expects "holds no pshufb" (:662); NEON's block has no pshufb (`tbl`/`uminv`, §3.3), so at arm64 the rule
      cannot tell inlined from not;
  (4) the V -O0 control compiles `gcc -O0 -c -march=<target>` (:657): `-march=armv8-a` on an x86 gcc fails -> "did not
      compile at -O0".
  Plus the name-form regexes of SLOT-6. TARGETS_FLOOR/LEVELS_FLOOR (:125-126) still pass (>=).
- So C18 needs a per-family split (cells run only for targets of the HOST's family, the other family's counted as
  SKIPPED, as check_targets.sh does), an arm64 C9 cell list, and a per-family "level instruction" for the -O0 rule.
  block_span.md §10.2's lesson applies: these land in N2, the first unit whose output the old check reads wrongly.
- Severity: check (the floor-rule contract's control, G-5); effort: medium; blast radius: `make test` on the dev box
  from N2 on, and the Mac's C18 run (G-5).

### Addenda to earlier findings
- SLOT-2 (+): a third reader of the global ORDER fact: memfn/include/memfn.h:2050 documents `mf_levels()` as "(ascending
  width)" — a published-header sentence (D80: contract text) false after an appended vw-16 row; list it with the fix.
- SLOT-7 (+, now CONFIRMED by artifact): `build/pcrec -p rx -fmemfn-simd=x86-64-v3 --pattern '[0-9a-f]{32}'` (review tree,
  `Pattern: [0-9a-f]{32}`, abi 115) writes `rx_mf1_vs0__w32_b` as a 16-byte block (`for (; i + 16 < 31; i += 16)`, :94-95)
  under `RX_MEMFN_FORMS "span-vector@w32"`: the real site's x86 block IS (V, 16 bytes), the same (form, width) as the NEON
  row's deny, with no SIMD-layer deny of its own. It also shows the stamp names the LEVEL, not the block width, so C18's
  SELECTOR `__w(?P<vw>\d+)` (SLOT-6) reads vw 32 for a 16-byte block — the parsed "width" was never the block's.

## PROBED-AND-HELD
- Owner quotes: R-48's ruling (requests.md `## R-48`) matches COMMON's quote word for word ("yes. Kits timings are enough
  .. 3. a Mac version"), and the subject's §0/inputs fragment "I view those two architectures as independent from a simd
  perspective" is verbatim. The D204 addendum (the subject's "rulings file R-1") has NO record on any branch I may read:
  not verifiable here; COMMON's words are used as given (and SLOT-8 notes the subject's paraphrase widens "a table's
  layout" to "a table's or struct's layout").
- §1 "V's level is hard-coded": `LV_X86_W32` at window_vform.c 117, 118, 164, 165, 170, 173 — HELD (6 of 6).
- §1 "V at arm64 TODAY" — HELD by artifact (review tree build/pcrec, 1 compile, `Pattern: [0-9a-f]{32}`): wrapper
  `rx_mf1_vs0` returns `rx_mf1_vs0__body(..)` (:74), `RX_MEMFN_FORMS "none"` (:333), `RX_TARGETS "arm64:armv8-a"` (:17),
  guard `#if !(defined(__aarch64__))` (:18).
- §4.2 "A target admits at most one family's levels (levels.c `admits`)": HELD (levels.c:53-63 family compare first).
- §4.2/§4.3 vs the arch note: N1 = ARV-6 + ARV-11 fired by "R-48's architecture note" (B-s2 trigger, :432): AGREE; S3535's
  anchor `        const char *stamp = kit_level(LV_X86_W32)->stamp;` (tests/mech/sabotages/S3535_*.sh:12) is the line
  N1 rewrites, so its re-aim in N1 is right; B-s2's "S3535 binds the admission change" is honoured.
- window_split.md §9 / Goal 2: NEON V adds 0 window.h lines (B derived, bounds stay) — within "at most one": AGREE; the
  text lands in window_vform.c as §9 says (but see SLOT-11 on a shared loop writer and window_split §6 W9's kit_pos.c).
- D207 (§7): a new MEMFN_FORMS token (a new member of a stamp's value set) and a new file-scope `#include` line are
  interface/scaffolding -> N2 is a real abi step; the block text alone would be program-only; a later k-range narrowing is
  program-only (§10 item 3) since it adds no value-set member: AGREE with all three readings. D94's ritual stated: AGREE.
- D155 item 6 / add. 1 / add. 3 (no `#if` in a function that does work): §3.3's text has none; the region is pcrec's: AGREE.
- D147 (both layers): §6.2 reports SIMD-off arms and defines "current best scalar" per cell as the faster of V-body/H64:
  AGREE (stricter than D147 add. 13's twin). D149 labels (§9): B 16 DERIVED, vminv MEASURED-EQUAL then CHOSEN: AGREE.
- D144 item 4 (the change's own deny, same commit, N2): AGREE (but see SLOT-7 on its key).
- NO_<level> class renumbering (§2, §7): class names, not numbers, are printed (gate.c:839-842 `class_names[]`); kit_set is
  `unsigned __int128` (kit.h:88) with 70 MF_CLASS rows today, 71 after: no overflow; `git grep` for printed class indices in
  memfn/src and src/ found none — HELD from source (the lane's re-check §7 asks is still cheap).
- Compiles used: 2 of 40 (the arm64 and x86-64-v3 `[0-9a-f]{32}` artifacts). Regex probe: 3 stamps (q16, w16, w32) x 3
  regexes copied verbatim. No answer-identity probe was run (this lens's question is slot tracing): minimum witness
  length K = n/a.
CRITIC COMPLETE
