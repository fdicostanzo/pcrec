# NEON V: the vector span on arm64 (R-48), design note

STATUS: ACCEPTED, rev 2.2 (build go: owner "NEON V: go", 2026-12-10, recorded at D147 add. 8.2) (lane neonvd4, 2026-12-10; base 32fe52d3f on lane/neonvd4; the kit code it cites is
fe541e182's, unchanged through r214). Rev 2.1: lane neonvd3, base 1d059ce10, reviewed by r214
(`docs/dev/reviews/2026-12-10-r214-memfn-neonvd3.md`, NOT READY narrowly: N0 and §8.4; N4 READY WITH LISTED TEXT
FIXES; RULING by the kit manager). Rev 2: lane neonvd2, base 9295a785f, reviewed by r212
(`docs/dev/reviews/2026-12-10-r212-memfn-neonvd2.md`). Rev 1: lane neonvd, base 363235e87, reviewed by r209
(`docs/dev/reviews/2026-12-10-r209-memfn-neonvd.md`). Design note; the build go is recorded in the status above (history: no go was asked when rev 2.2 was written). Next (as written at rev 2.2): the kit
manager checks rev 2.2 against r214's list by id (no new round: the N0-1 re-drill did NOT change rules 4/5 beyond
r214's proposal, §R2.2), then a build go via main (R-48's ASK). P1's request (the one line plus its comment) is
main's now (§3.8; notice 8b4cb6c82). **Read §R2.2 first**, then §R2.1, §R2, §0, §3, §4, §6.3, §8.4, §11.

Inputs: R-48 (memfn/docs/requests.md); `block_span.md` (the x86 V form, rev 4.2: §3-§5, §8, §12-§14);
`window_split.md` §9 (NEON V's places; its IFACE-4 bullet corrected by this lane, §4.4) and §R2.3 (R-1's
reading); the kit's accepted architecture note `memfn/docs/arch_review_2026-11.md` rev 4 (B-s2: ARV-6 +
ARV-11, H4); D144 (add. 1, 4), D147 (add. 8), D149, D155, D204 (R-1's reading), D207. The x86 V numbers (job
710, C6 job 760) say nothing about ARM (R-48: "I view those two architectures as independent from a simd
perspective").

Every number carries its command (§13). `$W` is the worktree root; `$E` = `$W/docs/design/memfn/neon_v`, the
committed probe sources (r209 C-1); `$S` a scratch dir under `$PCREC_TMPDIR` the probes are built into. Every
probe number is **MEASURED, directional (Mac M1 Max, D144 add. 1)** unless it says otherwise.

## §R2.2 — what rev 2.2 changes, by review id (r214)

r214's RULING is applied EXACTLY: every FIX-NOW as proposed (N0-1..6, N0-3 = ENUM-3, ENUM-1/2/4/5/6, N4-3..11),
every DOC item (N4-1, N4-2, N0-7, ENUM-7, N4-12), and the two choices (Q-9; N0-3/ENUM-3's Linux arms). 25
consolidated findings (26 ids counting the alias ENUM-3 = N0-3): every one answered as ruled; nothing ARGUED.
Changed text carries `[r214 <id>]`. **Every changed check or rule clause was RE-DRILLED before it was written**
(§13 items 10-12): `$E/n0_drill.sh` gains rows (4)-(5), run on the GENERATOR-RENDERED text through rule 5's own
extraction (r214's lesson 1), and `$E/c6n_drill.py` gains the N4-3..N4-9 clauses, N4-5's rows and a MUTANT pass
(each modelled branch's mutant must turn a row FAIL, or is declared EQUIVALENT with its reason).

**Rules 4 and 5 after the re-drill: NO change beyond r214's proposal.** The cell instantiates what it keeps (one
extern use per kept function, written `__typeof__(&f) g2n_use_f = &f;`: an address use needs no signature), rule 5
reads names by a grammar (attributes stripped) and drops the kit's V selector by its name, both as r214 N0-1/N0-2
proposed. Two details the proposal left to the builder, stated so the manager can check them: (i) the extern use
covers every kept FUNCTION (the `__<stamp>` helpers r214 named, plus `__body` and g2_simd_gen's loaders, which
instantiate harmlessly: drilled GREEN on both generators' real x86 text); (ii) `-fkeep-inline-functions
-fkeep-static-functions` leave the compile line, since the extern use does their work (r214 N0-3's "drops or
conditions" choice: dropped, so Apple clang can run the same line).

**The ruled choices**
| choice | answer | where |
|---|---|---|
| **Q-9** | ANSWERED: REACHABLE, directional (r214 V12 re-measured: the window real sites read V-N/H64 0.20-0.32 at hit-dense and near-miss-in; hexb32 near-miss-in 0.81-0.84 is the THIN cell). The acceptance rule stands unweakened; N4-9 (arm adoption) and N4-3 (k range first) are written here BEFORE data. Drill A now runs on these numbers: FIRES at 2 (dig32 random, miss-heavy) -> arm 1 -> NARROWED -> ACCEPTED (4 real-site WIN) | §6.3, §10 (v), §12 Q-9, §13 item 12 |
| **N0-3 / ENUM-3** | C18's toolchain-bound legs (the `nm` symbol reads, the `objdump --disassemble=` read, the bare-`gcc` default) are LINUX arms. The Mac column lists only the legs whose BASE run is green on the Mac (r98's rule: an arm red at the base is not a gate on that box); they are NAMED in §8.4's C18 row from this lane's base run (§13 item 13), never "C18 green on the Mac" | §8.4, §11 N2 |
| FREEZE NOTE | D147 add. 8.1 is main-local (8b4bf4569); the owner's words stand as quoted ("SLOT-4: agree with lean") | §6.5, §12 Q-7 |

**N0 and §8.4 (the enumerating checks)**
- **N0-1** [re-drilled]: rule 5's cell INSTANTIATES what it keeps (one extern use per kept function); rule 4's
  plant is drilled on the GENERATOR-RENDERED text through rule 5's own extraction, needs-suffice alone (no
  admission leg, so a RED is rule 4's): q16 cell (the generator's real armv8-a text + N2's §3.3 helpers) needs
  `neon` GREEN, plant needs `""` RED under gcc-16 (`vminvq_u8`) AND Apple clang; rev 2.1's cell (no instantiation,
  `-fkeep-*`) under the same plant GREEN, i.e. blind (r214's finding reproduced); the same three rows on the REAL
  x86-64-v3 text (Apple clang `-target x86_64-apple-macos11`). The needs-`""` mech row moves to N3 (ENUM-4).
- **N0-2** [re-drilled]: rule 5 states the NAME GRAMMAR (strip `__attribute__((...))`; the name is the identifier
  before the parameter list; a stamped helper is `__<stamp>` or `__<stamp>_b`) and drops the kit's V selector by
  its name (`<pfx>_mf<N>_vs<i>`, block_span.md §4.1). Drilled: the grammar reads `__body __q16_b __q16` off the V
  text; the plant "today's capture" reads `__attribute__` four times and the q16 cell MISMATCH (no helper of stamp
  q16); the plant "selector kept" reds the x86 w16 cell (`call to undeclared function 'g2vu1_mf1_vs0__w32'`).
- **N0-3 = ENUM-3**: one TOOL-RESOLUTION rule (§8.4 rule 8) for check_targets.sh and C18: the compiler per cell
  comes from the CALLER (`make test-memfn-targets` passes `TARGETS_GCC="$(CC)"`; the Mac's house build is
  `CC=gcc-16`); C18's arm64 cells name gcc-16 AND Apple clang; symbols are read through ONE helper that strips the
  object format's global prefix (Mach-O `_`); disassembly is a whole-object `objdump -d` then a per-symbol cut (no
  `--disassemble=`); any tool rc other than 0 is a FAIL, never an empty listing. Per the RULING the toolchain-bound
  legs are LINUX arms and the Mac column is named (§8.4 C18 row).
- **N0-4**: rule 6's per-family floors are the check's OWN column and apply UNCONDITIONALLY to the host family; a
  SKIP on a family whose floor > 0 is a MISMATCH (rule 3), so the SKIP needs no witness of its own.
- **N0-5**: the ONE diff primitive returns ORDERED (op, line) records (` `, `-`, `+`), from GNU diff's three line
  formats or from git's `-U0` hunks re-assembled with the old text by the `@@ -s,n` positions; `diff_lines` and
  `moved_out` both derive from it. The six call sites are listed: simd_floor_check.py :264, :297, :503, :528;
  libc_census.py :317 (C11); emit_sweep.py :2006.
- **N0-6**: the git branch pins `--no-color --no-ext-diff --no-textconv --diff-algorithm=myers` under
  `GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null`; the x86-64-v3 `(?i)cat` mover control is a STANDING row of
  the check (every run). The GNU-vs-git comparison over C18's population is a ONE-OFF on the dev box, a PLAN step
  inside N0 (forced git branch vs GNU branch, the (op, line) records diffed).
- **N0-7** (DOC): (a) needs-suffice iterates the HOST family's levels only, another family's counted SKIPPED;
  (b) the cell's headers are the `#include` lines above each generator's BEGIN marker, never "everything above
  BEGIN" (that holds x86's region open); (c) the spec line the check writes is `1 31 none <SETHEX>` (no k field:
  NPOS 31 renders K 30, LO 1); (d) aarch64's enable token appends `+<ext>` to whichever `-march=` word is the
  base: `-march=armv8-a+simd` at a target, `-march=armv8-a+nosimd+simd` at the floor; (e) Makefile's
  `targets.check` stamp (:161) gains levels.def, includes_c.def, the library and both G2 generators as deps.
- **ENUM-1**: P1's runtime witness is an armv8-a consumer-TU cell in run_targets.sh's OWN `arm64|aarch64` host
  branch (gcc-16 AND Apple clang), with its own RAN floor literal, SKIPPED-and-counted on an x86 host; reverting
  P1 reds it (the N3 mech row's detector).
- **ENUM-2**: run_g2_pres.sh's cell population is "admitted AND SERVED", from a fact vrun DECLARES (`vrun_levels`,
  vany's `vany_levels` shape, N2-4); a served-nothing level reads EXACTLY 0 at every pass (the Mac's armv8-a pass is
  the exactly-0 witness: vrun renders no arm64 arm); coverage asks a target only for served levels; the driver
  books arm entries through a (family, vw) -> stamp map handed to it, never by load size alone.
- **ENUM-4**: the needs-`""` mech row lands in N3 with the other arm64 rows (`SAB_FAMILY=arm64`, the
  `other-family` skip class, its C4 allowlist row, C4_ALLOW_FLOOR reviewed); it witnesses rule 4 because rule 5's
  cell instantiates (N0-1), not through admission.
- **ENUM-5**: C11 (libc_census.py, `make test-memfn-stamps`) joins §8.4: its ON arm names its target PER HOST FAMILY
  (`-fmemfn-simd=x86-64` / `=armv8-a`, as emit_sweep's U3 arm), its movers floor per family; the Mac's
  `0 SIMD-on movers < floor 1` is PRE-EXISTING (r214 V10) and cleared by N2's row; the `<arm_neon.h>` line at a
  region-less target rides a mover (target_text.aside sets nothing aside there; stated).
- **ENUM-6**: N2's identity gate spells `--dumps-declared-rows --list-axes:span-vector` and
  `--dumps-declared-new --list-axes:<deny>` (emit_sweep's registry-dump stream).
- **ENUM-7** (DOC): finder_check's floor is RE-PINNED to 19 by its comment's own census rule (it was "stays 18");
  memfn.h's "(ascending width)" is :2050.

**N4 (the c6n clauses), each drilled (§13 item 10)**
- **N4-3** [drilled]: NARROW takes the NARROWEST narrowing that covers every standing LOSS and still serves a real
  site, tried in order (a) a k RANGE (the widest range around a real site's k holding no LOSS cell's k), (b) one
  ROLE; none -> BLOCK. A LOSS only at synthetic k 1000 narrows to k 0..999 and ACCEPTS (12 real-site WIN), where
  rev 2.1's role-first order narrowed the window role away (mutant m6 KILLED by 4 rows).
- **N4-4** [drilled]: a real-site cell whose V-body arm is short of LAUNCHES valid launches is UNREAD (fail
  closed); a re-time re-times all FOUR arms; a re-time with V-body short FIRES; V-body joins C6_DISJOINT (its pool
  pairs `(Vbody, 0)`/`(Vbody, 1)` and `(H64, p)`/`(Vbody, p)`). r214's case (a) now reads NOT ACCEPTED (4 UNREAD),
  and with V-body read on the re-read FIRES (mutant m4 KILLED).
- **N4-5**: N4's c6selftest gate lists one row per mutant, each naming it (§11 N4); the design drill carries them
  and a mutant pass: 12 killed, 0 survive, 2 EQUIVALENT with reasons (m5: unreachable in C6's population; m8: a
  NOT-RUN cell always truncates the verdict).
- **N4-6**: a launch attempt whose spin rate is below 0.7x the P-core reference is a VOID attempt under the
  CPU-QUIET clause (re-launched up to 2 more times, rule_710's); the run is REFUSED when more than SPIN_VOID_MAX
  (0.05, CHOSEN) of its attempts void on spin, or every attempt does. Drilled (4/100 void: run; 6/100: REFUSED;
  all: REFUSED).
- **N4-7**: an UNREAD real-site cell is RE-READ once in the same run on a fresh pool; the re-read's reading stands
  under C6's `_standing` with no second pass (a single-pass WIN reads TIE, a LOSS stands); a re-read above TRIGGER
  FIRES; still unread -> NOT ACCEPTED, never BLOCK.
- **N4-8**: NARROW-OR-BLOCK reads the verdict WITHOUT its TRUNCATED prefix; ACCEPTANCE needs an UNTRUNCATED NO LOSS.
- **N4-9**: on a fire with NO standing LOSS, arm 1 (the scan-role narrowing) is ADOPTED under NARROW-OR-BLOCK's
  terms (admissible iff every fired cell is scan-role and the narrowed row still serves a real site); its
  re-measure is the FINAL record; inadmissible -> NOT ACCEPTED, and arm 2 is a build lane (D77), never "measured"
  before it is built.
- **N4-10**: the P-core spin reference moves to N4, measured by N4's own warm-up spin (the function that times),
  written into `c6n_rule.md`'s fenced block in N4's commit, BEFORE any timing.
- **N4-11**: N4's row names (a) the V-body ARM in cards.py (`arm_flags`, C6_DISJOINT, the launch order) and the
  V-off/H64-off and clang arms, (b) the RECORD's added fields and their reader (`c6_read`, `c6_header_check`), (c)
  the failing-depth histogram's NEW instrumented build (a counter at `__body`'s / the block's failure point), and
  the readers N4 updates (`memfn/tests/CLAUDE.md`, `memfn/data/cards/CLAUDE.md`).
- **N4-1 / N4-2** (DOC): drill A runs on N4-1's measured, directional ratios in C6's own regimes (§13 item 12),
  replacing rev 2.1's assumed 0.95; arm 1's give-back is stated in C6's cells (the scan site's hit-dense 2.7x and
  near-miss 3.3x WINs), not the probe's `dlog`/`nmi_short`.
- **N4-12** (DOC): "protects REPRESENTATIONS, not names" is the KIT's chosen usage under the owner's delegation (D204
  add. 1), never the owner's words; §R2.1 and §4.6 say so and quote him verbatim.

## §R2.1 — what rev 2.1 changes, by review id (r212)

r212's RULING is applied EXACTLY: every FIX-NOW and DOC item as proposed, and the eight decisions (N1-2, N1-3,
N34-1, N34-2, N34-3, N0E-1, P1, Q-7) as ruled. 46 consolidated findings (50 ids counting the aliases N0E-6 = P1-3,
N0E-7 = P1-1, N2-7 = N34-7, N2-2 = P1-7) plus C-3: every one answered as ruled; nothing ARGUED. Changed text below
carries `[r212 <id>]`. Every changed MEASUREMENT or CHECK rule was drilled before it was written here (§13 items
10-11: `$E/c6n_drill.py`, `$E/n0_drill.sh`, outputs committed beside them). The owner's two rulings this lane
carries: R-1 (D204 add. 1: the owner's words "The spirit of the rule is modularity and encapsulation", with the
KIT's chosen usage under his delegation, "protects REPRESENTATIONS, not names" [r214 N4-12]) and R-2 (Q-7 answered, D147 add. 8.1), both
quoted from `docs/dev/lanes/neonvd3_rulings.md` (neither addendum is in this branch's decisions.md yet).

**The rulings (decisions)**
| id | answer | where |
|---|---|---|
| **N1-2** | ARV-11's table (levels_c.def) serves the V form ONLY. vany's and vrun's `ops_of`, `mfind_simd` and V's x86 prefix composition outside the V writer do NOT move (D204 add. 1 (3)); each moves when its file next changes for a reason. vany's served-ness is its OWN declared form fact `vany_levels`, never "has a spelling". window_split.md §9's "vform and vrun.c call it" is corrected to "vform calls it" (this branch) | §4.3, §4.7, §4.8 |
| **N1-3** | Each level's row spells EVERY op its V block writer uses IN FULL, as per-level row cells: the two-form vocabulary (type, set1, load, and, or, cmpeq, movemask), x86's width-dependent algorithm ops (shuffle_epi8, set_epi8, xor, srli_epi16, setzero), and NEON's own (the x2 type, tbl2, tbl1, shr, tst, minv). No prefix/suffix fragment op, no `b == 32 ?` in the writer. G-4 (b) widened to every intrinsic spelling, the `_mm256`/`si256` fragments included | §4.3, §0 G-4 |
| **N34-1** | c6n_rule.md's RE-TIME adds "every READABLE real-site cell whose trigger ratio exceeds TRIGGER". DRILLED: C6's own `c6_owes` on a 1.06 real-site TIE reads NO RE-TIME, c6n's OWES, reproduced FIRES, not reproduced does not fire | §6.3; §13 item 10 |
| **N34-2** | ACCEPTANCE, written before data: after the arms, every real site reads no LOSS and no TIE above TRIGGER (the trigger fires nowhere), no real-site cell unread, AND at least one real-site cell reads a standing WIN; synthetic WINs alone never accept. DRILLED: drill B (1.06 at every real site) reads NOT ACCEPTED before and after arm 1 | §6.3; §13 item 10 |
| **N34-3** | First match on a standing LOSS: NARROW (role or k) if the narrowed row still serves a real site, and NARROWED only if the narrowed row re-measures 0 LOSS where it was narrowed, else BLOCK; any other standing LOSS blocks. DRILLED: drill G (1.17 at the scan site) takes NARROW, then NARROWED -> ACCEPTED; G' (still losing) BLOCK; G'' (LOSS in both roles) BLOCK | §6.3; §13 item 10 |
| **N0E-1** | N0 states the no-needs-family compiler control (floor + enable(each FEATURE) = `-march=<target>`, the floor `-march=armv8-a+nosimd`), admission's FLOOR cell, and "host family has no level: SKIPPED, counted" for admission and needs-suffice. N0's Mac gate is then reachable at N0 (§8.4; drilled with gcc-16, §13 item 11); it does not move to N2 | §8.4, §11 |
| **P1** | The request (the one line plus its comment, text in §3.8) goes to main now (notice 8b4cb6c82); the check half rides N2 | §3.8, §11, §12 Q-8 |
| **Q-7** | ANSWERED (R-2: owner "SLOT-4: agree with lean", D147 add. 8.1): Mac pcrec-bench readings are verdict-grade for NEON V's own cells only; the RECORD carries the core class; E-core runs are refused. The "owed under NO" branch is dropped | §6.5, §12 |

**N0 and §8.4 (the enumerating checks)**
- **N0E-1**: above. **N0E-2**: needs-suffice compiles at the FLOOR plus enable(each NEED) (`-march=armv8-a+nosimd`
  `+simd`), so the needs column is in the command. DRILLED with gcc-16: needs `neon` GREEN; the plant needs `""` RED
  (`vminvq_u8` always_inline mismatch); rev 2's `-march=armv8-a`-alone rule under the same plant GREEN (blind)
  (§13 item 11). **N0E-3**: no level -> generator selector is needed: the cell renders EVERY G2 generator's text at
  the family's top target (g2_simd_gen for vrun/mfind, g2_vspan_gen for V), the extraction keyed on the generators'
  own `G2V KIT TEXT BEGIN/END` markers (g2_vspan_gen gains them at N0), never on a region's first line and never
  `head -n -1`; a level NO generator renders a helper for stays a MISMATCH. **N0E-4**: `NEEDS_FLOOR` and
  `FLOOR_VOCAB` per host family (x86 2 / 20; aarch64 1 / 1). **N0E-5**: the no-floor and no-level branches print
  and count SKIPPED. **N0E-10**: every level's stamp distinct and a token, beside the one-include-bit rule.
- **N0E-6 = P1-3**: one diff primitive for both boxes (GNU diff where `diff --version` says GNU, else
  `git diff --no-index --minimal -U0`), an rc other than 0/1 is a FAIL; N0's FIRST, separable commit, before any
  Mac C18 reading or the armv8-a FLOORS row. **N0E-7 = P1-1**: C18's placement leg (:241-260) and its PLANTS keyed
  on "the target declares a region" (N/A and counted where it does not); an arm64 -O0 control plant (a `vqtbl`
  swap). **N0E-8**: run_g2_pres.sh's cells keyed by STAMP, CELL_FLOORS per family. **N0E-9**: d27.py's
  `forms-none-other-family` listed in N2 beside the tuning.md hunk; its re-aim is a D27 author's, filed OWED by N2,
  never edited by the build lane. **N0E-11**: G2-N's section joins TEST_SECTIONS, cloud_test_shards.tsv and the
  trailer (N3). **N0E-12**: simd_floor_check.py's `__w%s` synthesis sites (:272, :291, :295, :552) and NAMED's x86
  tuples (:146-148, :677) join §8.4's list.

**N1**
- **N1-1**: C4 allowlist rows of the re-aimed files in N1's commit (S3535 class 6: 2 -> 1; S3534 per its re-written
  AFTER), C4_ALLOW_FLOOR reviewed; N1's gates name `run_arch_blind.sh`. **N1-4**: S3536 anchors `vs_sel_call`, does
  not move, and after N2 plants the SHARED selector line; no mech row anchors x86's block test (G2-V is its control).
  **N1-5**: `WF_VBLK_MIN` has three reader sites; window_span.c's comment drops "and the widest". **N1-6**: a
  `skip_arm ... other-family` class keyed on a row field `SAB_FAMILY`, counted; the hoisted-loads row planted as an
  ANSWER bug (`m + 16` -> `m + 8`). **N1-7**: one signature `vs_span_fn(o, rc, st, row, b)`; `vs_span_fn` builds
  the bitmap; `kit_level_c`'s resolution and its failure = `kit_fail`, never NULL text. **N1-8**: one bound
  `const mf_level *L = kit_level(row->level)`; the accessor grep's ceiling holds at 10. **N1-9**: run_g2_pres.sh's
  arm64 pass-list entry is spelled additively (a separate line), so S3104 does not move. **N1-10**: §4.4 and
  window_split.md §9 count N1's window_span.c comment edit.

**N2, P1 and the contract**
- **N2-1**: one D80 hunk for memfn.h (:1013, :2246-2247, :2251, :2260-2262), vany.c:89-91 and targets_check.c:235-237:
  "admits a level THIS KERNEL SERVES". **N2-2 = P1-7**: §7 lists match_api.md §6.3.10¶4, ¶8, ¶15 (replaced, not
  appended), limits.md §8.3¶2, ¶3 and registry.md's `span-vector` row, each with text. **N2-3**: finder_check.py's
  FORM_IDS row, FORM_INSTANCE_FLOOR's comment and `CARD_FORMDEP_COUNT` 21 -> 22 in N2. **N2-4**: served = vany's
  declared `vany_levels`; the kept refusal tests EVERY spelling of a served level, so it can fire. **N2-5**:
  options.def:126-137 and levels.def:45-49 comments in N2. **N2-6**: a `deny` column on the V level table row (x86
  NULL, arm64 `<deny>`); `vs_level_of` skips a row whose deny is set (`kit_opt_denied`). **N2-7 = N34-7**: the
  identity tool and G2-V gain a per-family BLOCK SHAPE spelled from the design (an armv8-a layer, `<arm_neon.h>`,
  §3.3's lines, the three-argument `_b`), B = the level's vw rule read from the dumper, floor keys per family.
- **P1-2**: the dumper gains a `needs` column (appended last), `read_table` one key. **P1-4**: target_text.py is
  dropped from the check half (nothing moves at a region-less target). **P1-5**: P1's witness is N2's: a
  run_targets.sh §4b armv8-a cell, C9's arm64 cells, and an N3 mech row restoring the early return, REACH at
  armv8-a. **P1-6**: §3.8 states the `<string.h>` argument and the compound-part case. **P1-8**: P1 = the line +
  the comment text given in §3.8; gate = identity + the recorded reach witness.

**N3/N4 measurement text**
- **N34-4**: §6.5 restated (UNIT absorbs one E-core launch; more read NOISE; the spin-rate refusal is the run-level
  control). **N34-5**: the trigger reads readable cells only; a real-site NOISE/HARNESS cell is UNREAD and blocks
  acceptance; the reference does not switch (N34-6 replaces "the faster of the two"). **N34-6**: the trigger ratio is
  max(V-N/H64, V-N/V-body). DRILLED: drill H (V-N 1.04 x H64, V-body 0.96) FIRES at 12 real-site cells. **N34-8**:
  G2-N's extract names `span-vector@<s>` in MEMFN_FORMS as the reach observable, floored. **N34-9**: §7 states the
  compile-surface IFF with Apple clang's behaviour. **N34-10**: the spin rate is the control, QoS informational; §9
  lists the P-core reference, measured once per box into c6n_rule.md before any timing. **N34-11**: D147 add. 6
  cited with both sentences. **N34-12**: Q-7 is answered YES (R-2); its YES branch is §11's timing row.
- **C-3**: §12's rulings-file cite corrected; `neon_v/CLAUDE.md` says `dig_on.c`'s feature set is `std1`.

## §R2 — what rev 2 changes, by review id (r209)

The r209 RULING's choices are applied exactly. 34 consolidated findings (41 ids counting the aliases PREM-1,
SLOT-2, SLOT-6, SLOT-14, SLOT-11, PREM-7, SLOT-13): 33 answered as ruled, 1 answered as ruled plus an argued
addition (MEAS-1, marked ARGUED). Changed text below carries `[r209 <id>]`.

Answer / build level
- **PREM-11** (header gated on a region): a pcrec-side site, unit **P1** (§2, §11), with its class fix: the
  header writer `pcrec_memfn_target_headers` keys on "the art has header facts" (has a level), not "a region was
  placed". Four grep sites audited, one is the stand-in; two check sites follow. Filed as a REQUEST to main
  (a responses.md notice, §12 Q-8). Shape: §3.8.
- **SLOT-1 = PREM-1** (vany refuses at armv8-a): SKIP to the scalar body, never a refusal: vany's admitted
  levels are masked by the levels it has a row for (§4.7); the family's one absent-row semantics (SLOT-10).
  vany.c, targets_check.c's armv8-a literal (it holds) and memfn.h's kernel-contract sentence are in N2.
- **SOUND-2** (no compile under `+nosimd` / `-mgeneral-regs-only`): option (a). An armv8-a SIMD-on artifact
  needs a NEON-enabled compile (D147 [r212 N34-11: addendum 6, both sentences, quoted in §7]). The two match_api.md hunks
  (§6.3.10¶15, §10.7¶4) are written out in §7; N3's compile matrix names the flag.

Speed level
- **MEAS-1** (scan-site `\d{32}` loses 12-13 % whole-search; the rule reads TIE): §6.3 and §10 state the
  rule's power honestly (it cannot see a per-cell regression under 15 %), name the scan site's `random` /
  fail0-dominated cells as THE risk, print every cell's ratio, and give the contingent first-byte pre-test a
  ratio trigger (> 1.05 at a real-site cell, reproduced on RE-TIME). **ARGUED addition:** the lane re-ran the
  scan site whole-search with the pre-test built (§13 item 9): it does NOT recover the loss (`random` 0.722 vs
  0.639 ns/B, the same 13 %) and it gives back the wins (`dlog` 2.51 vs 2.21). The block's first-byte cost is
  not the cause; the loss tracks the skip loop's shape around an inlined V call (SUSPECTED, asm read). So the
  trigger fires TWO measured arms, the pre-test and a scan-role narrowing (the block serves window stretches
  only), and the directional probe predicts the trigger fires (§6.3).
- **MEAS-2** (+0.56 ns fail0 does not reproduce): RE-RUN with both arms built the same way, both inlined and
  both noinline, two harness shapes (§13 item 7). The suspected mixed inlining is REFUTED (rev 1's bench
  inlines every arm: `bench1.s` has no `bl` to any kernel); the fail0 per-call delta is HARNESS-BOUND: +0.31
  ns (rev 1's harness shape, inlined or not), +0.035 ns (the critic's shape, inlined), +0.53 ns (rev 1's
  bench binary itself, re-run today). §6.3's risk number is now the whole-search one (MEAS-1), and every
  per-call number is labelled MEASURED, directional, with its command.
- **SOUND-1** (gcc reloads the bitmap inside the loop): hoisted. `__<s>` loads the two table vectors once and
  passes them to `_b` (§3.3). gcc-16's loop is now 10 block instructions + 3 loop control (was 12 + 3); pass regime
  K 1000 -7 to -22 % per call (44.2 -> 34.3 ns inlined), K 31 -3 to -12 %, equal at fail0 (§13 items 7-8).

Checks red from N2 (now in N0/N2's site map, §2, each with its fix shape, §8.4)
- **PREM-2 = SLOT-2** (check_targets.sh's "last row is widest"): `top` per host family; levels.def's and
  memfn.h's ORDER text "ascending width within a family"; needs-suffice defined for a V-only level [r212
  N0E-2/N0E-3: replaced by §8.4 rules 4-5].
- **PREM-3** (one-target family never refuses): a synthetic refusing cell, `-march=armv8-a+nosimd` [r212 N0E-1:
  replaced by admission's FLOOR cell, §8.4 rule 2].
- **PREM-9 = SLOT-6 = SLOT-14** (C18 and the stamp's spelling): every check reads stamps from `mf_levels()`,
  never `w(\d+)`; C18's population, C9 cells and -O0 instruction are per host family; an armv8-a FLOORS row;
  the empty-region rule reads needs; the `__w32` literals read the level table. Q-2 is answered with this in
  view (§12).
- **PREM-8** (run_g2_pres.sh coverage): per host family, other-family levels SKIPPED and counted.
- **PREM-4** (axes sweep is x86-64-v3 on every host): §5 corrected (ASSERT_ZERO on every host); `make
  test-axes` does not cover NEON, stated, with the controls that do; Q-6 retired.
- **PREM-5 = SLOT-11** (anchors, one span fact): one shared span writer `vs_span_fn` (refusal + loop +
  flush-last) and one shared set walk, landed in N1 where they are answer-identical; per-algorithm `_b`
  writers only; every re-aimed row listed (§8.3).
- **PREM-10** (form hash couples the architectures): the NEON instance has its own form id
  `span-vector-<s>` and dep `kit:form.span-vector-<s>`; x86 C6's key does not move (§6.1).

Ruling / design
- **SLOT-4** (D147 add. 8): cited in G-3 and §6.5; owner question Q-7 in §12 (asked by the kit manager the
  same day; no answer in the rulings file at handoff).
- **SLOT-5** (card in the same change), cheap form: the UNMEASURED kit-grid row, `c6n_rule.md` and the
  form-hash instance move into N2; only cards.py's Darwin timing path stays in N4 (§11).
- **SLOT-7** (deny key): the (form, level) reading, stated with its reason (§5); the name stays main's.
- **SLOT-8** (accessors over a public struct): DROPPED. `mf_level` is memfn.h's published struct; the V
  writer reads it through its row's level, one site (§4.6).
- **SLOT-9** (H4's items): the fact columns stay in vrun.c (unchanged; S815-S817 do not move);
  `kit_selector` stays in ofsskip.c; B-s2's later unit is taken for V only and filed for the rest with
  SLOT-10's trigger (§4.3).
- **SLOT-10** (the dispersed family): named, its general form stated (one (form, level) relation beside
  levels.def, one absent-row semantics: the form renders its body), its trigger stated; the k-bounds and
  B-rule columns are dropped (§4.2, §4.8).
- **SLOT-12** (lookup shape): one signature, `kit_level_c(lv, b, op)`, the (level, width) rule applied inside
  levels.c; the ops declared once, in the `.def` that also holds the rows (§4.3).
- **SLOT-3** (G-4's greps): rewritten so each can fail (§0).
- **C-2** (window_split.md §9 vs this note): reconciled on this note's floor-rule argument (§4.4);
  window_split.md §9's IFACE-4 and W14 bullets corrected on this branch.
- **C-1** (probe sources in scratch): committed in `neon_v/` with a CLAUDE.md naming each file.

Measurement plan (rest)
- **MEAS-3**: §6.3 names `random`/`miss-heavy` per real site and the N/A cells; the RECORD carries a
  failing-depth histogram per cell.
- **MEAS-4**: one named reference arm (H64), V-body its checked A/A, the off arms identity checks,
  V-N-clang's reference H64-clang (§6.2).
- **MEAS-5**: F2-N's shipped side is the bench's own command line (§6.4).
- **MEAS-6**: B 16 labelled CHOSEN; the bitmap-vs-nibble 14-20 % labelled pass-regime, directional (§3.1,
  §3.4, §9).
- **MEAS-7**: the RECORD header carries the QoS class and the warm-up spin rate; a run below 0.7x the P-core
  reference is refused (§6.5).
- **MEAS-8**: NOTED (G2-V's `__w32` unit check is re-keyed in N2 with the other stamp readers, §8.4).

Doc
- **SOUND-4 = PREM-7 = SLOT-13**: §1's two rows corrected (22 lines: vany 2, vrun 14, window_vform 6;
  `grep -in neon`).
- **SOUND-3**: G-2 and §5 say "identical modulo the abi mask".
- **PREM-6**: §4.6's measure adds the accessor grep over every kit file beside the census; tables.py's (file,
  name) keying is the kit's PLAN item (trigger: the next D204 census use), not this note's.
- **PREM-12**: options.def's `span-vector` doc string is in N2 and §7.
- **PREM-13**: N1 deletes `WF_VBLK_MAX` (B derives from the level's vw) and updates window_span.c's comment;
  `WF_VBLK_MIN` stays (§3.4, §2).

## 0. Goals (ranked; a conflict goes to the higher one)

| # | goal | who benefits | checkable form |
|---|---|---|---|
| G-1 | **Answer identity.** Every artifact answers exactly as today, at every layer and target; at `armv8-a` the NEON block returns 1 iff every byte of [p, p+K) is in the stretch's set. | every caller | G2-V run at the arm64 target (§8.1) AND the D27 blinded G2-N (§8.2): 0 differences against python `re` on guard-page subjects; the probe's exhaustive lane check (§13 item 4) is the design-time witness |
| G-2 | **Nothing else moves.** x86 artifacts (both layers, every x86 target), the portable target, and every `-fno-memfn-simd` artifact are identical to the merge base modulo the abi mask [r209 SOUND-3]; at `armv8-a` the NEON deny restores the base's bytes modulo the same mask; `mf_kernel_find_any` at armv8-a renders the body and selector as today [r209 SLOT-1]. | default-build users, x86 users, pcrec-bench's per-program hashes | the identity gate (`span_vector_identity.py` shape, its declared mask M1-M9) over the corpus + SPAN-SEED at widths 32 and 4095: 0 movers at x86-64, x86-64-v3, generic and SIMD-off; at armv8-a 0 movers under the deny, movers only at V sites without it; `targets_check.c`'s `admission("armv8-a", 0, 0, "body")` green |
| G-3 | **No repeated LOSS on the Mac where it ships, and a WIN somewhere.** NEON V beats the CURRENT best scalar layer on the target hardware. | `-fmemfn-simd` users on arm64 | card C6-N (§6, kit, unofficial) then the pcrec-bench verdict on the Mac via main (official, D144 add. 4): §6.3's ACCEPTANCE after the arms [r212 N34-2]: 0 standing LOSS against the reference arm (§6.2), no real-site TIE above TRIGGER, no real-site cell unread, >= 1 standing WIN AT A REAL SITE (D155 item 2; synthetic WINs alone never accept), every real-site ratio printed; Mac readings are verdict-grade for these cells (D147 add. 8.1, R-2; §12 Q-7 ANSWERED) [r209 SLOT-4]; until the bench verdict, CANDIDATE behind the OFF switch |
| G-4 | **One mechanism per question.** Which level a V stretch renders at is ONE declared table (§4.2) in window_vform.c with its searcher; a level's shared C spellings come from ARV-11's one table; one selector writer. | maintainers (D204, R-1's reading) | [r209 SLOT-3] (a) every `LV_` line in window_vform.c lies inside the V level table's initializer: `awk '/^static const .*v_levels\[\]/,/^};/' memfn/src/window_vform.c \| grep -c LV_` equals `grep -c LV_ memfn/src/window_vform.c` (1 after N1, 2 after N2); (b) [r212 N1-3] NO intrinsic is spelled in the file's code, fragments included: `grep -v -E '^\s*(\*\|/\*\|//)' memfn/src/window_vform.c \| grep -c -E '_mm\|__m(128\|256)i\|si(128\|256)\|_epi(8\|16)\|_(loadu\|setzero\|xor\|and\|or)_\|uint8x16\|v[a-z0-9]+q_u8\|vminvq'` = 0 after N1 and after N2 (every spelling is a `kit_level_c(..)` cell; a surviving `b == 32 ? "_mm256" : "_mm"` ternary, a `%s_xor_%s` composition or a literal `vqtbl2q_u8` reads >= 1). It reads 10 at the base (window_vform.c:100-101, :120-131), so it can fail; (c) one selector writer: `grep -c 'return %s__%s(' memfn/src/vany.c` = 0 and `grep -c 'kit_selector(' memfn/src/vany.c` >= 1 |
| G-5 | **The floor rule stays exact at arm64.** SIMD-on at `armv8-a` = SIMD-off plus guarded blocks only (D155 item 6). | the C18 contract | `make test-memfn-simdfloor` with an `armv8-a` NAMED witness, green on the dev box (armv8-a cells counted SKIPPED there, §8.4) and, on the Mac, green in its MAC COLUMN (the legs §8.4's C18 row names; the toolchain-bound legs are Linux arms, r214 RULING N0-3/ENUM-3), read only after N0's diff primitive lands (before it the Mac's diff legs read an empty diff, r212 N0E-6) |

Non-goals: SVE/SVE2 (no Apple core has SVE, isa_evaluation.md; no arm64 bench box has it); run-time dispatch
([MEMFN-RTDISPATCH]); 32- and 64-byte unrolled blocks (measured directionally in §13, filed with a trigger, §3.4);
widening V's k bounds (§4.4: a wfS change at every target, its own event); x86 V development (the dev box's
item); flipping `-fmemfn-simd` on by default (its own ruled event); NEON forms of vrun, mfind, vany or fn-pair
(vany SKIPS the arm64 level, §4.7); big-endian aarch64 as a TESTED target (the text is endian-safe by
construction, §3.6, but nothing runs it); the unified (form, level) relation (§4.8: named, filed with a trigger).

## 1. Premise and today

| fact | command | seen |
|---|---|---|
| base | `git -C $W rev-parse HEAD` | `9295a785f8c5a769acce4aae928a9381c6ec89b8` (code = fe541e182's; rev 1's base 363235e87 differs in comments only) |
| V's level is hard-coded | `grep -n LV_X86_W32 $W/memfn/src/window_vform.c` | 6 lines: 117, 118, 164, 165, 170, 173 |
| arm64 target exists, no level | `grep -in neon $W/memfn/src/targets.def` [r209 PREM-7] | :51 (comment, `NEON`), :94 `MF_TARGET(MF_TGT_ARMV8_A, "armv8-a", ..., MF_NO_NEEDS, "neon", ...)`, :95 |
| NEON compiles | `gcc-16 -O2 -march=armv8-a -S` of a `vceqq_u8`+`vmaxvq_u8` function | `cmeq` + `umaxv` emitted |
| levels named outside levels.* | `grep -c LV_X86 $W/memfn/src/{vany,vrun,window_vform}.c` [r209 SOUND-4] | 22: vany 2, vrun 14, window_vform 6 (rev 1's `grep -v levels` also dropped window_vform.c:164, `art->levels >> LV_X86_W32`) |
| V at arm64 TODAY | `$W/build/pcrec -p rx -fmemfn-simd=armv8-a -o $S/hex_fon.c --pattern '[0-9a-f]{32}'` (build: `make -j8 CC=gcc-16 build/pcrec` in `$W`) | the wrapper `rx_mf1_vs0` calls `rx_mf1_vs0__body` (the H64 text, 31 inline range tests); `RX_MEMFN_FORMS "none"`; `RX_TARGETS "arm64:armv8-a"`; the family guard `#if !(defined(__aarch64__))`; no region (no `pragma` line) |
| the header writer is region-gated [r209 PREM-11] | `sed -n 225,235p $W/src/gen/memfn_targets.c` | `if (!cx->job->region_placed) return "";` first line of `pcrec_memfn_target_headers`; `region_placed` set only by `pcrec_emit_target_open` (:288), which returns early when the target's region text is "" (armv8-a) |

So today an arm64 SIMD-on artifact already carries V's WRAPPER (option A, block_span.md §5: the wrapper is at
every layer and target) and no level block, because `wf_span_v_define` admits only `LV_X86_W32`
(window_vform.c:164). NEON V adds what an artifact can see: the level block and the selector's replaced call
at targets admitting the new level, and (P1 + N2) the `<arm_neon.h>` line ahead of where a region would be.

## 2. Site map (found by grep at the base) [r209: PREM-1/2/3/4/5/8/9/10/11/12/13, SLOT-1/2/5/6/11/14]

| site | what NEON V does there | unit |
|---|---|---|
| `src/gen/memfn_targets.c` `pcrec_memfn_target_headers` (:225-232) | the class fix: write the kit's header facts whenever the art has any, region or not (§3.8); its comment's premise "no region => no level renders" restated | **P1** (pcrec-side, request to main) |
| `tests/memfn/simd_floor_check.py` :241-260 (PLACEMENT, BODY_OPEN) and :452-454 (empty region => bad) [r212 P1-1]; `tests/memfn/simd_levels.c` (the dumper) + `target_text.read_table` [r212 P1-2] | placement and BODY_OPEN keyed on "the target declares a region" (open/close skipped where it does not; the guard always required); the empty-region rule reads the target's needs, a column the dumper gains (APPENDED last, so `libc_census.py`'s reads do not shift) and `read_table` keeps. target_text.py's header helpers need NO change: at a region-less target nothing is moved, and the level header is admitted by name [r212 P1-4] | **N2** (the check half; r212 RULING P1) |
| `tests/memfn/run_targets.sh` §4/§4b (:212-363, inside `if [ "$host" = x86_64 ]`) | +1 armv8-a consumer-TU cell (the artifact, then a TU using `vld1q_u8` after it): P1's witness [r212 P1-5], in its OWN `arm64\|aarch64` host branch with its own RAN floor, gcc-16 and Apple clang, SKIPPED-and-counted on x86 [r214 ENUM-1] | N2 |
| `tests/memfn/libc_census.py` (C11, :304, :317, :406-424) | the ON arm per host family (`=x86-64` / `=armv8-a`), the movers floor per family; the Mac's pre-existing red recorded [r214 ENUM-5] | N2 (the diff call: N0) |
| `memfn/src/levels.def` (2 rows; ORDER comment) | +1 row, the arm64 level: family `arm64`, needs `neon`, its include bit, vw 16 (DERIVED: the register), test_march `armv8-a`, forbid 0, stamp `<s>`; ORDER becomes "ascending width WITHIN a family", and its second and third sentences (:45-49, "calls the top admitted one ... a w32 helper's fall-through") read "the top admitted level THE FORM SERVES" [r212 N2-5] | N2 |
| `memfn/include/memfn.h` `MF_INC_LEVEL_*` (bits 1, 2); `mf_levels()` comment (:2050, "ascending width"); `mf_kernel_find_any`'s contract sentence | +1 bit `MF_INC_LEVEL_<S>` (1u << 3); "ascending width within a family"; [r212 N2-1] every `mf_kernel_find_any` sentence that keys on "admits a level" reads "admits a level THIS KERNEL SERVES": :1013 (mf_sink doc), :2246-2247 (bracket REQUIRED), :2251 (one helper per level), :2260-2262 (the refusal list), and the contract sentence "a target admitting no level this kernel serves (the portable one, and armv8-a) renders the body and selector alone" | N2 |
| `memfn/src/fields.def` (`NO_<level>` classes, POSITIONAL after SIZE) | the row brings its class `NO_<token>`; appended last among the levels, it renumbers every later class (gate.c's `_Static_assert` holds the order; r209 premise: no test reads a class index) | N2 |
| `memfn/src/includes_c.def` | +1 row: `"#include <arm_neon.h>\n"` | N2 |
| `memfn/src/levels_c.def` (ARV-11, new; window_split.md §9) | the ops list and the (level, op, text) rows for x86 (N1), the arm64 rows (N2); compiled into levels.c; joins Makefile KITHDRS and check_targets.sh's file list | N1, N2 |
| `memfn/src/vany.c` :208 (`levels = kit_target_levels(t)`), :221-223 (the refusal) | `levels` masked by vany's OWN declared form fact `vany_levels` (SKIP, §4.7) [r212 N1-2]; the refusal at :221-223 tests EVERY spelling of a served level, so it can fire [r212 N2-4]; the comment :89-91 states the SKIP [r212 N2-1]; ARV-6: `vany_selector` writes through `kit_selector` (S2996 re-aimed to vany's call-line writer handed to `kit_selector`); vany's `ops_of` spellings do NOT move to levels_c.def [r212 N1-2] | N1 (ARV-6), N2 (the mask) |
| `tests/memfn/targets_check.c` :317 `admission("armv8-a", 0, 0, "body")`; its comment :235-237 | unchanged literal, now a witness of the SKIP (G-2); the comment reads "the helpers of the levels the design's table admits there AND the kernel serves (generic and armv8-a none)" [r212 N2-1] | N2 (gate) |
| `memfn/src/window_vform.c` `vs_w32_block`, `wf_span_v_define` | the V LEVEL TABLE (§4.2: level, block writer, deny [r212 N2-6]) replaces the 6 `LV_X86_W32` lines; the span function, its refusal and flush-last move to the shared `vs_span_fn(o, rc, st, row, b)` [r212 N1-7], the set walk to the shared `vs_set_bitmap`; x86's block test becomes `vs_nib_b`, every intrinsic a `kit_level_c` cell [r212 N1-3]; `vs_tbl_b` is added | N1 (table, shared writers, x86 row), N2 (NEON row) |
| `memfn/src/window.h` `WF_VBLK_MAX` (:298) | DELETED (B = the level's vw where K >= vw, else `WF_VBLK_MIN`); `WF_VBLK_MIN`, `WF_VWIN_*`, `WF_VSCAN_*` unchanged [r209 PREM-13] | N1 |
| `memfn/src/window_span.c` (:47-51, the comment over the two `_Static_assert`s) | comment reads "the smallest B a stretch may use: vs_span_fn's refusal and wf_span_v_define's B rule read it" (drops "and the widest", `WF_VBLK_MAX` being deleted; keeps the B choice, which still reads `WF_VBLK_MIN`) [r212 N1-5]; Table wfS untouched (§4.4) | N1 (comment only) |
| `memfn/src/options.def` | +1 deny row `<deny>` (§5), read by the V level table's deny column [r212 N2-6]; the `span-vector` row's doc string becomes level-neutral [r209 PREM-12], and the comment over it (:126-137, "a target admitting w32 ... calls the block helper") reads "a target admitting a level the V form serves" [r212 N2-5] | N2 |
| `memfn/src/formhash.c` | +1 form id `span-vector-<s>` (one instance, k 31 at armv8-a), its own dep; `span-vector`'s three x86 instances untouched [r209 PREM-10] | N2 [r209 SLOT-5] |
| `memfn/data/cards/kit-grid.tsv`, `memfn/tests/span_forms/c6n_rule.md` | the C6-N row, visibly UNMEASURED, a new `kit-grid@N` rev; the rule file, committed before any timing, with §6.3's rev 2.1 clauses | N2 [r209 SLOT-5] |
| `tests/memfn/finder_check.py` :353-356 `FORM_IDS`, :196 `FORM_INSTANCE_FLOOR`, :200/:512 `CARD_FORMDEP_COUNT` | +1 FORM_IDS row `"span-vector-<s>": ({"-": "span-vector@<s>"}, {"-": None}, "-")`; the floor's comment's census rule applied: the floor RE-PINNED to 19, the count at the measure (its comment re-pinned it at every addition: 14, 16, 18) [r214 ENUM-7]; `CARD_FORMDEP_COUNT` 21 -> 22 (C6-N's `kit:form.span-vector-<s>` dep; compared EXACTLY) [r212 N2-3] | N2 |
| `memfn/tests/check_targets.sh` | §8.4's N0 rules [r212 N0E-1..5, N0E-10; r214 N0-1..4, N0-7]: the aarch64 vocabulary and floor (`-march=armv8-a+nosimd`, enable `+<ext>`); the no-needs compiler control; admission's FLOOR cell; "host family has no level: SKIPPED, counted", a SKIP under a floor a MISMATCH; needs-suffice at floor + enable(each need) over every G2 generator's marked text, the cell cut by the name grammar and INSTANTIATED (one extern use per kept function); `top` per host family; floors per family; stamp uniqueness; the compiler from the caller (`TARGETS_GCC`) | N0 (vocabulary, rules), N2 (the arm64 cells read the row) |
| `memfn/tests/g2/g2_vspan_gen.c` | writes `G2V KIT TEXT BEGIN/END` markers around the kit's text, as g2_simd_gen.c does (:617/:619) [r212 N0E-3] | N0 |
| `tests/memfn/simd_floor_check.py` `diff_lines` (:218-229), `tests/memfn/target_text.py` `moved_out` (:112-126) | ONE diff primitive for both boxes returning ORDERED (op, line) records, from which `diff_lines` and `moved_out` both derive [r214 N0-5]: GNU diff where `diff --version` says GNU, else `git diff --no-index --minimal -U0` (config-isolated, argv pinned, r214 N0-6); an rc other than 0/1 is a FAIL, never an empty diff [r212 N0E-6 = P1-3]; six call sites (§8.4) | **N0, its first commit** |
| `memfn/tests/run_g2_pres.sh` :80, :802-814 | level coverage per host family; other-family levels SKIPPED and counted; `cell_checks` (:542-568) keyed by STAMP (the driver prints per stamp, never ` vw$vw=`), `CELL_FLOORS` (:161) per family [r212 N0E-8]; the cell population "admitted AND served" from vrun's declared `vrun_levels`, a served-nothing level exactly 0, the driver's (family, vw) -> stamp map [r214 ENUM-2]; the arm64 pass-list entry added on its own line, so :80 (S3104's anchor) does not move [r212 N1-9] | N2 |
| `tests/memfn/simd_floor_check.py` (:164-176 regexes, :272/:291/:295/:552 `__w%s` synthesis [r212 N0E-12], :146-148/:677 NAMED's x86 tuples, :445 population, :573 width->stamp, :116 FLOORS, :177 C9_MARCH, :173 PSHUFB, :385-397 PLANTS, :411-415 V_O0_CONTROL, :657 -O0 compile), `simd_bounds.tsv`, `simd_guarded_check.py` NAMED | stamps from `mf_levels()`, every helper name READ, never built from a width; per-host-family cells (other family SKIPPED, counted); arm64 C9 cells; the -O0 rule's level instruction per family (`pshufb` / `tbl`) with an arm64 control plant (a `vqtbl` swap) [r212 N0E-7]; PLANTS that edit the region N/A-and-counted at a region-less target [r212 N0E-7]; a measured armv8-a FLOORS row (after N0's diff primitive); +1 bound row; +1 NAMED witness | N2 |
| `tests/memfn/span_vector_identity.py` (:94, :210), `memfn/tests/g2_vspan.py` (:220-225, :301, :670), `tests/memfn/span_pins.py` (:103), `memfn/tests/span_forms/cards.py` (:794) | NOT a stamp re-key [r212 N2-7 = N34-7]: each tool gains the level's BLOCK SHAPE spelled from the design: span_vector_identity.py an armv8-a layer (`LAYERS`/`LEVEL_LAYERS`), `LEVEL_INCLUDE` `<arm_neon.h>`, a NEON `LEVEL_BODY` transcribed from §3.3, a `_b` head with the two table arguments; g2_vspan.py's K/B/tail regexes (:220-225) admit the call's trailing arguments; B = the level's vw rule (`vw if K >= vw else 16`, vw from the dumper) at g2_vspan.py :290/:651 and cards.py :815/:845; floor keys per family (UNIT_FLOORS/WHOLE_FLOORS: b16 only at arm64); the stamp read from the dumper | N2 |
| `tests/memfn/d27_region/lib/d27.py` :418-420 (`forms-none-other-family`), :410-413 | contradicts tuning.md §2.43¶3a after N2 while staying green (no V site in its 14 patterns); listed beside the spec hunk; its re-aim is a D27 author's, re-derived from the amended paragraph, filed OWED by N2, never edited by the build lane [r212 N0E-9] | N2 (listed), D27 author (re-aim) |
| `memfn/tests/g2_vspan.py` TARGET, `g2/g2_vspan_drv.c`, `g2/g2_vwhole_drv.c` | TARGET per host family; the drivers' host test a family fact (aarch64: none; never `__builtin_cpu_supports`) | N3 |
| `tests/axes/memfn_arm.py` | the deny's `MEMFN_CLASS` rows: ASSERT_ZERO at both layers on every host [r209 PREM-4] | N2 |
| `tests/mech/sabotages/` + `tests/memfn/c4_allowlist.tsv` | the re-aims of §8.3 AND their C4 allowlist rows (S3535 class 6: 2 -> 1; S3534 per its re-written AFTER; + C4_ALLOW_FLOOR review) [r212 N1-1]; the NEON `_b` rows, P1's early-return row, and their C4 allowlist rows | N1 (re-aims + C4), N3 (new rows) |
| `tests/mech/run_sabotage_matrix.sh` `skip_arm` (:1415-1435) | +1 skip class `other-family`, keyed on a row field `SAB_FAMILY=<family>`: a row whose family is not the host's is SKIPPED and counted in the trailer, never MISSED [r212 N1-6] | N3 |
| `Makefile` TEST_SECTIONS (:457), `tests/ci/cloud_test_shards.tsv`, `tests/lib/test_trailer.sh` | G2-N's own section `test-memfn-g2n` joins all three (check_shards.sh holds exactly one shard row per section) [r212 N0E-11] | N3 |
| `memfn/tests/span_forms/cards.py` | the Darwin box path (no `taskset`, no `/proc/stat`) and the arm64 layer rows | N4 |

## 3. The NEON form

### 3.1 The block test: a 256-bit bitmap through a 32-entry table lookup

x86's block test is the NIBBLE test because `pshufb` indexes 16 entries per lane: two 16-entry tables
(high nibbles 0-7 and 8-15, the second reached through `xor 0x80`) and a third lookup for the bit
(block_span.md §4.1, §4.3). NEON's `tbl` with two registers (`vqtbl2q_u8`) indexes 32 entries, which is the
whole 256-bit membership bitmap addressed by `x >> 3`. So the NEON form is a different, shorter algorithm, not
x86's ops re-spelled:

```
x  = load 16 bytes at p                      vld1q_u8(p)                       ldr q
by = bitmap[x >> 3]   (32-entry lookup)      vqtbl2q_u8(T, vshrq_n_u8(x, 3))   ushr + tbl (2 regs)
bt = 1 << (x & 7)     (16-entry lookup)      vqtbl1q_u8(B, vandq_u8(x, 7))     and + tbl (1 reg)
ok = (by & bt) != 0, per lane                vtstq_u8(by, bt)                  cmtst
all lanes ok?                                vminvq_u8(ok) == 255              uminv + umov + cmp
```

`T` is the stretch's set as 32 bytes (bit `x & 7` of byte `x >> 3`), computed by the kit from `w->set[st->i]`
by the shared set walk (§4.1) that also yields x86's nibble tables; `B` is the constant
`{1,2,4,...,128,1,2,...,128}`. Correct for every set, the empty and the 255-member ones included: `x >> 3` is
always in 0..31, so `tbl`'s out-of-range zeroing never fires (contrast `pshufb`, whose zeroing the x86 form
relies on). The probe holds it exhaustively (§13 item 4: 1,064,960 (set, byte, lane) cells, 0 mismatches;
r209's soundness lens: 4,751,360 cells, 0 mismatches).

Measured against the alternative (§13 item 2): the nibble test ported to NEON (one 32-entry lookup of
`(x & 15) | ((x >> 3) & 16)` plus the bit lookup) is 14-20 % slower than the bitmap at every K in the PASS
regime (K 31: 2.16 vs 1.81 ns; K 256: 17.8 vs 15.6 ns). **MEASURED, directional, pass regime only** (the nibble
arm has no uniform column; its whole-search effect is bounded by the pass fraction) [r209 MEAS-6]. The bitmap is
the form (D155 item 4: fastest wins).

### 3.2 The reduction (the movemask substitute)

V needs only "are all lanes true", never a lane index, so NEON needs no movemask emulation: one across-lanes
minimum `vminvq_u8` (`uminv`). The `shrn`-narrowing substitute (`vshrn_n_u16(.., 4)` to a 64-bit word, compared
with all-ones) measured the same within noise per call (§13 item 2: K 31 pass 1.80 vs 1.81 ns; K 1000 61.6 vs
61.6) and whole-search (r209 measurement lens, 12 pairs at both real shapes within 1 %). CHOSEN: `vminvq_u8`, one
ACLE intrinsic; labelled MEASURED-EQUAL on M1 Max (D149), re-opened by a box where they differ.

### 3.3 The emitted text, per V stretch, inside the arm64 bracket [r209 SOUND-1]

Names follow block_span.md §4.1's rule; `<s>` is the level's stamp (§12 Q-2). B = 16 always (§3.4). The two
table vectors are loaded ONCE in `__<s>` and passed to `_b` (rev 1 loaded them in `_b`, and gcc-16 re-loaded the
32-entry pair on every trip of the loop at K >= 33):

```c
static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>_b(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>(const unsigned char *rx_mf1_s, size_t rx_mf1_c)
{
    static const unsigned char m[32] = { <the set's bitmap, index order> };
    static const unsigned char bb[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t b = vld1q_u8(bb);
    const unsigned char *p = rx_mf1_s + rx_mf1_c + LO;
    size_t i = 0;
    for (; i + 16 < K; i += 16) if (!rx_mf1_vs0__<s>_b(p + i, t, b)) return 0;
    return rx_mf1_vs0__<s>_b(p + (K - 16), t, b);
}
```

then the selector's one line `return rx_mf1_vs0__<s>(rx_mf1_s, rx_mf1_c);` by `kit_selector`, `__body`
unchanged (its `unused` attribute already covers the uncalled body, block_span.md §5), the include bit on the
ART (`art->includes |= kit_level(row->level)->includes`), written by pcrec at file scope at the target-headers
position (P1, §3.8), and the MEMFN_FORMS token `span-vector@<s>`. The function `__<s>`'s head, loop and
flush-last are written by the shared `vs_span_fn` (§4.1), the same writer x86's `__w32` uses; only `_b`'s body
and `__<s>`'s two table loads are the NEON writer's.

- **No `#if`, no `#include` in kit text** (D155, review r5 X-1): the family guard comes from pcrec's target
  text; the header is an `mf_includes` fact. The armv8-a target has `MF_NO_NEEDS`, so it has no region
  (targets.c's `MF_NO_NEEDS "", ""`): NEON is the baseline OF THE FAMILY, and the artifact needs a NEON-enabled
  compile (§7's match_api.md hunks) [r209 SOUND-2].
- **Fidelity** (§13 items 5, 8): rev 2's text, compiled `gcc-16 -O2 -march=armv8-a`, keeps both table vectors
  in registers across the loop: per block `ldr q`, `ushr`, `and`, `tbl` (2 regs), `tbl` (1 reg), `cmtst`,
  `uminv`, `umov`, `cmp`, branch, plus 3 loop-control instructions (rev 1's text: + `ldr q` + `movi` per trip).
  It compiles warning-free under Apple clang 21 (`-O2 -Wall -Wextra`) and gcc-16 `-O0 -Wall -Wextra`; under
  gcc-16 `-march=armv8-a+nosimd` it is refused (`inlining failed ... 'vminvq_u8': target specific option
  mismatch`), which is §7's documented contract.
- **Tables as function-local `static const` arrays loaded by `vld1q_u8`**, never vector literals: see §3.6.
- **Where the spellings come from** [r212 N1-3]: every intrinsic and vector type above is a cell of the arm64
  level's row in levels_c.def (`LC_TYPE` `uint8x16_t`, `LC_TYPE2` `uint8x16x2_t`, `LC_LOAD` `vld1q_u8`, `LC_SET1`
  `vdupq_n_u8`, `LC_AND` `vandq_u8`, `LC_SHR` `vshrq_n_u8`, `LC_TBL2` `vqtbl2q_u8`, `LC_TBL1` `vqtbl1q_u8`,
  `LC_TST` `vtstq_u8`, `LC_MINV` `vminvq_u8`), read by `vs_tbl_b` through `kit_level_c`; the algorithm (the
  shift count 3, the mask 7, the `bb` constants, `== 255`, the loop) is the writer's. The emitted text is the
  same either way.

### 3.4 Block width B (D149) [r209 MEAS-6, PREM-13]

| constant | value | label |
|---|---|---|
| vw (the level's register width) | 16 | DERIVED: the AArch64 Q register |
| B | 16 at every K | CHOSEN: B = vw (the largest block one register holds); 2- and 4-register blocks measured faster in the pass regime at K >= 64 and declined for the real sites (K 31, where B 32 is unreachable); same rule as x86's (B = the level's vw where K >= vw, else `WF_VBLK_MIN`), so the x86 row keeps B in {32, 16} with no byte moved, and `WF_VBLK_MAX` (a second spelling of x86's vw 32) is deleted in N1 |
| K >= 16 | safety floor | DERIVED (block_span.md §4.2): below 16 no block fits; `WF_VBLK_MIN`, read at THREE sites: `vs_span_fn`'s refusal (test and message), `wf_span_v_define`'s B rule, window_span.c's two `_Static_assert`s [r212 N1-5] |
| the loop (not unrolled) | 1 block per trip | MEASURED as a form on M1 Max (§13 item 2), directional, CANDIDATE until C6-N |

The 2- and 4-register blocks (AND of the lane masks, one reduction per 32 or 64 bytes) were measured as
alternatives (§13 item 2): they win in the pass regime at K >= 32 (K 256: 13.3 / 11.5 ns vs 15.6 for B = 16;
K 1000: 52.9 / 46.4 vs 61.6) and lose when the span fails in its first block (fail0, K 64: 1.93 / 2.97 vs 1.30
ns, rev 1's harness; harness-bound, §13 item 7). The uniform regime was not measured for them. They are an UNROLL
(D149: measured, never adopted silently), and every real V site has K = 31 (block_span.md §0.1). So B = 16 only.
FILED, not built (D77): a 32-byte NEON block, trigger "a real V site with K >= 64 enters the corpus or the bench,
or C6-N's long-K cells read a standing WIN margin under 2x".

### 3.5 Over-read and boundary argument

block_span.md §4.2's argument holds with B = 16: the hoisted bound puts [p, p+K) inside the subject; each trip
reads [p+i, p+i+16) with i+16 < K; the final block reads [p+K-16, p+K), K >= 16. No read below p or at/after
p+K on any path. `vld1q_u8` has no alignment requirement (byte elements; AArch64 normal memory allows any
address), so an unaligned span needs nothing. The `m`/`bb` table loads read the kit's own static arrays (rev 2
moves them ahead of the loop; they read no subject byte). r209's soundness lens hand-executed rev 1's text at
K 16..1000 and ran 8.9 M guard-page cases, 0 faults; rev 2's change touches no subject address.

### 3.6 Answer identity, lane order and endianness

Today's text and V compute the same pure conjunction over the same bytes (block_span.md §4.3). Lane order:
`vld1q_u8` loads byte i into lane i, and `tbl` indexes lanes, on BOTH endiannesses, so tables written in INDEX
ORDER into byte arrays and loaded with `vld1q_u8` are endian-safe. A GNU vector literal `(uint8x16_t){...}` is
NOT (its element order follows GCC's big-endian lane numbering, the inverse of `vld1q_u8`'s); the writer never
emits one. The family guard `defined(__aarch64__)` admits `aarch64_be`; the text is correct there by this
argument but untested (§12 Q-4). x86's lane-order hazard (`_mm*_set_epi8` takes the highest lane first,
block_span.md §4.1, r68 SOUND-1) has no NEON counterpart in this text.

### 3.7 Compilers

The text is ACLE intrinsics only (`<arm_neon.h>`), valid under gcc and clang. On the Mac the platform compiler
is Apple clang (the plain `gcc`); pcrec's house compiler there is `gcc-16`. Both compile it (§13 items 5, 8).

### 3.8 The header on a target with no region (P1) [r209 PREM-11]

**Defect class:** "has a region" stands in for "has a level". At the base every target admitting a level has a
region (x86), so pcrec's header writer returns "" without one (`memfn_targets.c:230`, its comment's premise
"no level renders"). armv8-a admits a level from N2 and has no region, so `<arm_neon.h>` would never be
written and every NEON V artifact would fail to compile (`unknown type name 'uint8x16_t'`, r209 V1).

**Sites, by grep** (`grep -n 'region_placed\|has_region' src/gen/*.c`: 4 code sites + the field):
- :230 `if (!cx->job->region_placed) return "";` — THE STAND-IN. Fix: drop the early return; the writer's text
  already follows its inputs: the held lines exist only where a region opened (`pcrec_emit_include_line` holds a
  line only inside one), and `inc` is the art's (and each compound part's) header facts. With no region and no
  facts the text is "" as today. The comment's premise is restated ("" when the art has no header facts and
  nothing is held).
- :257 `pcrec_memfn_target_has_region` — the region fact itself: correct.
- :274 `pcrec_emit_include_line` — holds a line only where it would land inside a region: correct (no region,
  the plain line is at file scope already).
- :286/:288 `pcrec_emit_target_open` — opens a region only where there is one: correct.
So one site changes. The mark the text replaces (`pcrec_emit_target_headers_mark`) is placed in every artifact
but a part, at file scope after the prologue's `#include` lines, so the line lands where match_api.md
§6.3.10¶15 says headers go, with or without a region.

**The request, as main lands it** [r212 RULING P1; r212 P1-8]: ONE commit, memfn_targets.c:214-231: delete
`if (!cx->job->region_placed) return "";` and replace the comment's last sentence ("\"\" without a region (no level
renders, and nothing is held).") with: "Where the target has no region (armv8-a, the portable target, SIMD-off)
nothing is held and the prologue's lines are already ahead of the mark, so the text is the kit's header facts not
already `ahead`: \"\" when the art has none." The mark's comment (:183-187, "ahead of the region open") gains "(or
where a region would open)". Nothing else: the CHECK HALF rides N2 (§8.4), where the arm64 cells it runs on exist.
Gate at landing: the identity sweep (inert, below) plus the reach witness recorded in the request (a row-reach
prototype at armv8-a writes `#include <arm_neon.h>` exactly once, after the guard, before the first function;
without P1 it writes none; r212 p1 lens, 12 artifact shapes x 3 binaries). The notice is posted (8b4cb6c82).

**Check sites** [r212 P1-1, P1-2, P1-4; in N2]: `simd_floor_check.py` :452-454 refuses an empty region for any
target with a level, AND its PLACEMENT leg (:241-251, `ton.count(t['open'])` with an empty open counts len+1) and
BODY_OPEN (:254-260) assume one. Fix: placement and BODY_OPEN keyed on "the target declares a region" (open/close
skipped where it does not; the guard always required, exactly once, before every function); the empty-region
rule reads the target's NEEDS (an empty region is legal exactly where needs are empty), a fact the checks cannot
see today, so the dumper `tests/memfn/simd_levels.c` gains a `needs` column APPENDED last and `target_text.read_table`
one key (the independent control: the needs column, never the kit's own "open is empty"). `target_text.py`'s
header helpers need NO change: at a region-less target `pcrec_emit_include_line` holds nothing, so nothing moves,
and the level header is admitted by name (`headers = {l['header'] ...}`) and counted in (c) (r212 p1 lens: with a
substitute diff, 0 issues on the header at armv8-a, 0 on the x86-64-v3 control).

**Identity proof** [r212 P1-6]: inert at the base by construction, argued per header bit. (i) Level bits: every art
with a nonzero `MF_INC_LEVEL_*` bit is at a target with a region (both levels are amd64; x86-64 needs `sse2`).
(ii) `MF_INC_STRING_H`, the one bit a region-less art CAN carry (ofsskip, pffind, precheck, runcmp, window_find):
for the SHELL's art, memfn_sites.c:1125 refuses the compile unless the prologue wrote `#include <string.h>`, and
with no region that line is plain, so it is in `ahead` and `has_line` drops it. For a compound PART the argument
does NOT hold: `inc |= sh->facts[i].includes` takes the part's `<string.h>` fact while the part's own line sits in
the part's text after the mark, so a part whose kit text calls `memchr`/`memcmp` at a region-less target would get
a SECOND `<string.h>` at the shell's mark (harmless to compile, a byte mover). Not reached at the base: 136 part
LIBC stamps at armv8-a read `none`, 74 admitted compound pairs identical (r212 p1 lens). The gate's population
therefore names `--features all` (as C18 compiles) and the compound admitted set at the region-less targets; a
part-libc mover there is reported to main as the class's next site, not absorbed. The identity gate over the
corpus at x86-64, x86-64-v3, generic, armv8-a and SIMD-off, both engines, reads 0 movers with P1 alone. Not an abi
event (no byte moves).

**P1's witness is N2's** [r212 P1-5]: an identity gate cannot fail on a no-op P1. The witnesses that can: a
run_targets.sh §4b armv8-a consumer-TU cell (the artifact, then a TU using `vld1q_u8`; §2), C9's arm64 compile
cells (§8.4), and an N3 mech row restoring the early return with REACH at armv8-a (§8.3).

## 4. Where it lives

### 4.1 Recommendation: the TABLE route, one span writer, one writer per algorithm [r209 SLOT-11]

**Recommended: N1 lands ARV-6 + ARV-11 first, as their own no-mover unit, builds the V LEVEL TABLE in
window_vform.c with its x86 row only, and splits V's level block into a shared span writer and a per-algorithm
block writer; NEON V (N2) is then one row in each of levels.def, levels_c.def, includes_c.def, options.def,
formhash.c, kit-grid.tsv and the V level table, plus its block writer `vs_tbl_b`.**

Grounds:
1. **The design of record says so.** The architecture note fires ARV-6 + ARV-11 on "R-48's architecture note
   (the next per-level form)" (B-s2) and its goal 4 lands a remodel "FIRST, as its own answer-identical unit"
   at its event; window_split.md §9 names the table's home (a `.def` beside targets_c.def, compiled into
   levels.c, its lookup the only public name; vform calls it: corrected from "vform and vrun.c call it" on
   this branch [r212 N1-2]).
2. **The admission fact is R-48's to decide** (B-s2 bounds ARV-11 at spelling and leaves "which levels does the
   V form serve", mech row S3535, to R-48). §4.2 decides it as a declared table.
3. **R-1's reading of D204** puts each table's layout in its owning file: ARV-11's rows in levels.c (reached by
   `kit_level_c`); the V level table in window_vform.c (static; read only by its searcher).

**One fact, one writer.** The span function (head, `p = S + C + LO`, the loop, the flush-last block) and the
K >= 16 refusal do not depend on the block algorithm, only on B; they are ONE fact for both levels. N1 moves them
into ONE signature [r212 N1-7], `vs_span_fn(o, rc, st, row, b)` (static, window_vform.c): it builds the stretch's
bitmap (`vs_set_bitmap(w, st, bm)`, the set walk `kit_pos_in(w->set[st->i], x)`, S3525's anchor, moved there),
names `fn`/`blk` from the row's level stamp, then calls `row->writer(o, row->level, b, blk, bm)`, which writes the
`_b` helper and returns the writer's two per-level facts: the per-call setup lines (`__<s>`'s two table loads at
arm64; "" at x86) and the `_b` call's trailing arguments (`", t, b"` at arm64; "" at x86). `vs_span_fn` then
writes, in today's order: `_b` first, then `__<s>`'s head, the setup lines, the `p =` line, `size_t i = 0;`, the
loop, the flush-last line and `}` (r212 n1 lens' emitted-line inventory: with "" setup and "" arguments this is
x86's text byte for byte). x86's nibble tables and NEON's bitmap are both computed from `bm`. At N1 the split is
answer-identical at x86 (byte identity is its control), so the anchors move once, at N1, and keep count 1 after
N2 (§8.3).

**What the table route CANNOT do.** ARV-11's table spells a level's ops (§4.3). It cannot make one block writer
emit both levels' blocks, because the two block tests are
different ALGORITHMS (§3.1), and their nearest "same-named" ops have different semantics: `pshufb` zeroes a lane
on index bit 7, `tbl` on index >= 16 or 32; `movemask(cmpeq(and, 0)) == 0` tests a FAILURE mask, `vtst` + `uminv`
a SUCCESS mask. A vocabulary entry `lookup16` spelled `pshufb` on one row and `vqtbl1q_u8` on the other would be
one name over two meanings. Running x86's nibble algorithm on NEON is measured 14-20 % slower (§3.1). So the V
level table's row names a BLOCK WRITER (two after N2: `vs_nib_b`, x86's block test lifted out of `vs_w32_block`
and re-spelled through ARV-11 with zero byte move; `vs_tbl_b`, NEON's). Each writes its ALGORITHM (which ops, in
what order, with what constants) and reads EVERY op's spelling from its level's row [r212 N1-3]: no intrinsic is
spelled in the writer, so the x86 writer no longer composes `_mm`/`_mm256` and `si128`/`si256` by B (rev 2 left
that composition with no source).

### 4.2 The V level table (window_vform.c, static) [r209 SLOT-10: k-bounds and B-rule columns dropped]

```
V LEVEL TABLE (v_levels[]), first match over the art's admitted levels, widest first:
  level        block writer   deny  [r212 N2-6]
  LV_X86_W32   vs_nib_b       NULL  (x86 V has no SIMD-layer deny today, §14 F-4: the column is its slot)
  LV_<arm64>   vs_tbl_b       "<deny>"
```

- Its searcher `vs_level_of(art, opts)` (static) returns the first row whose level is in `art->levels` and whose
  deny is NULL or not denied (`kit_opt_denied(opts, row->deny)`), or none [r212 N2-6: rev 2's deny had no read
  site; an options.def row only registers a name]. NONE is the family's absent-row semantics: the stretch keeps
  its wrapper and the selector calls `__body` (today's arm64 bytes; §4.8), so `--memfn=no-<deny>` at armv8-a
  restores the base's bytes. `wf_span_v_define` calls it once and, with a row and the sink's bracket, binds ONE
  `const mf_level *L = kit_level(row->level)` [r212 N1-8], opens `simd_open(row->level)`, sets `art->includes |=
  L->includes`, calls `vs_span_fn(o, rc, st, row, b)` with `b = k >= L->vw ? L->vw : WF_VBLK_MIN`, closes, and
  passes `(top, row->level)` to `kit_selector`; the form token is `span-vector@<L->stamp>`. With no row it passes
  `kit_selector` no level (`top` unset: the level argument is not read, ofsskip.c:628-640).
  This replaces the 6 `LV_X86_W32` lines (window_vform.c:117-173) by reads of the row; mech row S3535 re-aims in
  N1 (B-s2: it binds "the admission change").
- No row's level is named anywhere else in the file (G-4 (a)).
- A target admits at most one family's levels (levels.c `admits`), so the table never picks across families;
  "widest first" orders x86's future rows and is a no-op on arm64.
- The B rule is ONE line in `wf_span_v_define` (rev 1 restated it per row); the k range is the wrap bounds,
  with no per-row column until a narrowing is measured (D77; §4.4).
- The table is the one place "at which level a V stretch's block renders" lives. It is not a second walk over a
  decision table already walked: wfS decides WHETHER a stretch is a V stretch (every layer); this table decides
  AT WHICH LEVEL its block renders (SIMD-on only). Plain first-match array (Q-5's leaning, plan_frame.md R5's
  shape): the rows serve no contract field; the deny is a column the searcher reads (above).
- R-1 (D204 add. 1): the table's layout is read only in window_vform.c, through `vs_level_of` and the one
  function that uses its row (`wf_span_v_define`, which hands the row to `vs_span_fn`).

### 4.3 ARV-11's table: what N1 builds and what it does not [r209 SLOT-9, SLOT-12]

**Scope, ruled [r212 N1-2]:** N1 builds ARV-11's table for the V FORM ONLY. It does NOT re-read B5's other three
spelling tables: vany.c's `ops_of`, vrun.c's `ops_of` and `mfind_simd` keep their own spellings, and their mech
rows do not move. So N1 is the arch note's unit NARROWED to its one consumer, not "as filed": D204 add. 1 (3)
("never by a stand-alone refactor") moves each of those tables when its file next changes for a reason, and the
moment one of them does, it reads `kit_level_c` instead of its own spellings (the trigger, filed with §4.8's).
window_split.md §9's "vform and vrun.c call it" is corrected to "vform calls it" on this branch. H4's five choices,
made here:
- **File and shape:** `memfn/src/levels_c.def`, compiled into levels.c. ONE file declares the ops and holds the
  rows: `MF_LEVEL_OP(LC_TYPE)`, `MF_LEVEL_OP(LC_LOAD)`, ... (the op list, which also generates kit.h's op enum by
  inclusion: no second hand-kept list), then `MF_LEVEL_C(LV_X86_W16, LC_TYPE, "__m128i")` rows, one per
  (level, op), each cell the op's WHOLE spelling. Joins Makefile KITHDRS and check_targets.sh's file list.
- **Lookup, one signature:** `const char *kit_level_c(unsigned lv, unsigned b, unsigned op)`: the spelling of
  `op` for a width-`b` block inside level `lv`. levels.c applies the (level, width) rule itself [r212 N1-7]: the
  rung is `lv` itself when vw(lv) = b; else the ONE level of `lv`'s family with vw = b whose needs are a subset of
  `lv`'s (the rung `lv` implies: x86's 16-byte rung inside `w32` reads `LV_X86_W16`'s spellings, which is the text
  today: `__m128i`, `_mm_shuffle_epi8`); no such level, two of them, or a NULL cell is `kit_fail` (a refusal, never
  `(null)` text into `%s`). No caller reads a level's family or vw to find a rung. The row struct is
  static in levels.c (R-1 (1)); unlike `mf_target_c_of` (published: pcrec reads target text across the seam),
  level spellings are read only inside the kit, so no row type is exported.
- **The op list, ruled [r212 N1-3]: each level's row spells EVERY op its V block writer uses, in full.** No prefix
  or suffix fragment op, and no `b == 32 ?` composition survives in any writer. The ops, in three groups:
  (1) the VOCABULARY by the two-form rule applied exactly (the ops at least two of the kit's forms use, counting
  vany's and vrun's `ops_of`, which spell `eq` and `mmask` too): `LC_TYPE`, `LC_SET1`, `LC_LOAD`, `LC_AND`, `LC_OR`,
  `LC_CMPEQ`, `LC_MOVEMASK`; (2) x86's width-dependent algorithm ops, at the x86 rows only: `LC_SHUFFLE`
  (`_mm_shuffle_epi8` / `_mm256_shuffle_epi8`), `LC_SETV` (`_mm_set_epi8` / `_mm256_set_epi8`), `LC_XOR`, `LC_SRLI16`,
  `LC_SETZERO`; (3) NEON's own, at the arm64 row only: `LC_TYPE2`, `LC_SHR`, `LC_TBL2`, `LC_TBL1`, `LC_TST`,
  `LC_MINV` (§3.3). Group (1) is what vany and vrun read when their files next move (N1-2); groups (2)-(3) are
  one-algorithm ops that are cells only so that no writer reads a width or spells an intrinsic (G-4 (b)). x86's
  12 distinct intrinsics at W (r212 n1 lens) are 12 cells per x86 row; a cell absent where its writer asks is
  `kit_fail`.
- **Fact columns** (`npos` in vrun's `ops_of`, `vw`/`shift` in `mfind_lv`): UNCHANGED in vrun.c. They are
  per-(form, level) facts of forms NEON V does not touch; moving them is the (form, level) relation's work
  (§4.8), so it is filed with that relation's trigger, not done here (D77, R-1 (3)). Mech rows S815, S816, S817
  do not move.
- **`kit_selector`'s home:** unchanged, ofsskip.c (its callers vany.c after ARV-6 and window_vform.c reach it
  by name; R-1 (2): cross-file function names need no reason).
- **ARV-6:** `vany_selector` writes through `kit_selector`; S2996 re-aims.
- **B-s2's later unit** (level CHOICE and block-OPEN with its include report): V's instance is taken here
  (§4.2: `vs_level_of` chooses, `wf_span_v_define` opens and reports through `art->includes`). vany's (top
  admitted bit, the public out-param `uint32_t *includes`) and vrun/mfind's (fn_rows' order, ofsskip.c's open)
  are FILED with §4.8's trigger; their mech rows (S2995, S3001, S3002, S724, S3004) stay.
- **Control:** byte identity over the corpus at x86-64 and x86-64-v3, both layers, both engines (no-mover at x86,
  [r212 N1-2: the narrowed unit]), and G2 (vany's `run_g2_any.py`, vrun's G2, G2-V on the dev box).
- **Box:** the identity arm is runnable on the Mac (emission is host-independent: `-fmemfn-simd=x86-64-v3` emits
  x86 text on any host); the x86 G2 runs that EXECUTE x86 text are dev-box arms, OWED to main.

### 4.4 IFACE-4: per-level k bounds [r209 C-2: reconciled; window_split.md §9 corrected]

**V's k bounds must stay LAYER-INVARIANT, so a per-level bound can only NARROW, and a narrowing lives with the
level's row of V (the V level table), not in wfS or window.h.** Reason: Table wfS (window_span.c) decides which
stretches are WRAPPED, and the wrapper is rendered at EVERY layer (option A, block_span.md §5). If wfS read a
level's bounds, SIMD-on and SIMD-off would wrap different stretches, and SIMD-on would no longer be SIMD-off
plus guarded blocks (D155 item 6, the floor rule; C18). So:
- the WRAP bounds (`WF_VWIN_*`, `WF_VSCAN_*`, window.h) stay as they are and stay level-free;
- a level whose card measures a loss INSIDE the wrap bounds narrows ITS block's range (k, or the stretch's role:
  scan vs window, §6.3) as a column of its V level table row, added with that first measured narrowing: the
  stretch stays wrapped and the selector calls `__body` there (today's arm64 bytes);
- a level that would WIN OUTSIDE the wrap bounds cannot widen them alone: that moves the wrap at every target
  and layer, a wfS change with its own measurement on every box (a non-goal).

window_split.md §9's [r206 IFACE-4] bullet put a NEON bound change in "window_span.c's two holds plus N window.h
lines"; that home would break the floor rule, so this lane corrects the bullet on the same branch (the kit's
doc), pointing at this section. Consequence for window_split.md's Goal 2 ("NEON V touches only window_vform.c +
one window.h line"): NEON V adds ZERO window.h lines, and N1 REMOVES one enum member (`WF_VBLK_MAX`, §3.4); the
files NEON V touches outside window_vform.c are the level's own tables (§2), which Goal 2 does not count. [r212
N1-10] Goal 2's measure counts R-48's diff, which is N2's; N1 (the arch note's ARV-6 + ARV-11 unit, fired by this
note) also edits window_span.c's comment over its two `_Static_assert`s, a comment-only family edit (§2), said so
in window_split.md §9 on this branch.

The NEON row starts with NO narrowing: the x86 bounds, "UNMEASURED ON arm64, CANDIDATE until C6-N" (D149,
§9). The per-call probe gives no reason to narrow inside the window role; the scan role's whole-search loss
(§13 item 9) is exactly the case this rule covers, and C6-N decides it (§6.3).

### 4.5 D155 and D204, applied

- **D155 (a function that does work contains no `#if`):** no kit function gains an `#if` (the kit's only `#if` is
  targets_c.def's host chain); the emitted functions contain none; the guard is pcrec's, around them.
- **D204 (R-1's reading):** levels.c owns levels.def and levels_c.def and their searchers (`kit_level`,
  `kit_level_c`, `kit_target_levels`); window_vform.c owns the V level table and its searcher; neither table's
  layout is read outside its file.

### 4.6 R-1 (D204 add. 1), applied [r209 SLOT-8, PREM-6]

R-1 [r214 N4-12]: the owner's words, verbatim, "The spirit of the rule is modularity and encapsulation ... I don't
want a blind rule that causes more trouble than it's worth"; the usage the KIT chose under that delegation (D204
add. 1): D204 protects REPRESENTATIONS, not names; a table's or struct's layout is read or written only in its owning
file; applied when code is touched for a reason, never by a stand-alone refactor; measured by the table census.
- **ARV-11's table (levels.c):** its row struct is not exported; `kit_level_c(lv, b, op)` returns one string
  (§4.3). Adding an op touches levels_c.def only (the op list generates the enum).
- **The V level table (window_vform.c):** static, read only by `vs_level_of` and `wf_span_v_define`;
  window_span.c reads no part of it.
- **`mf_level` (levels.def's rows):** NOT wrapped. `mf_level` is memfn.h's PUBLISHED struct, returned by the
  public `mf_levels()` and `kit_level()`; its fields are a header contract (D1), so a change to them already
  touches every reader by contract, and accessors would encapsulate nothing the header does not export. Rev 1's
  three accessors (`kit_level_stamp/includes/vw`) are DROPPED (D77; R-1 (3): no new accessor over a public
  struct to save later work). After N1 window_vform.c reads `kit_level(row->level)->stamp/includes/vw` in ONE
  function (`wf_span_v_define`) through the row's level, instead of three hard-coded `kit_level(LV_X86_W32)->`
  lines.
- **Measure:** the `tables.py` census at N1 and N2 (0 new table names in another file's function bodies) AND,
  because the census blanks `->member` and keys tables by bare name (r209 PREM-6; its one CROSS today, `ops_of`,
  is a name collision), the accessor grep over every kit file:
  `grep -c 'kit_level([^)]*)->' memfn/src/*.c` — today 10 (ofsskip 3, vany 4, window_vform 3); after N1 at most
  10 [r212 N1-8: §4.2's four reads (`vw` for the B rule is new, `includes`, `stamp` twice) go through ONE bound
  `const mf_level *L = kit_level(row->level)` in `wf_span_v_define`, so window_vform reads 0 by this grep and
  holds one `kit_level(` call; written as four direct reads it would read 11]; no file that has none today
  gains one. Keying tables.py by (file,
  name) is the kit's PLAN item (trigger: the next D204 census use), not this note's.

### 4.7 vany at the arm64 level: SKIP [r209 SLOT-1 = PREM-1]

vany.c:221-223 refuses the whole kernel when the target admits a level with no `ops_of` row; after N2 armv8-a
admits the arm64 level and has no NEON vany form (a non-goal), so `mf_kernel_find_any` at armv8-a would flip from
"body + selector" to -1. Ruled: SKIP. N2 masks the target's levels by the levels vany SERVES, at :208: `levels = kit_target_levels(t) & vany_levels`.
[r212 N1-2] `vany_levels` is vany's OWN declared form fact, a `static const unsigned` beside its `ops_of`
(`(1u << LV_X86_W16) | (1u << LV_X86_W32)`, the two levels vany has a form for), never derived from whether a
spelling exists: vany's `ops_of` stays in vany.c (N1-2), and once levels_c.def holds an arm64 `LC_TYPE` cell for V,
any "served = has a spelling" test would turn true for vany at arm64 and break the SKIP. The loops at
:221/:234/:239 then never see an unserved level, so their lines (and S3003/S3004's anchors) do not move. [r212
N2-4] The refusal at :221-223 tests EVERY spelling of a served level (type, set1, load, and/or, eq, mmask), not the
type alone: a level declared served with a missing spelling is an internal inconsistency it refuses (it can
fire), and no NULL spelling reaches `%s`. [r212 N2-1] Every contract sentence that keys on "admits a level" reads
"admits a level THIS KERNEL SERVES", one D80 hunk in N2: memfn.h:1013 (mf_sink's doc), :2246-2247 (the bracket
"REQUIRED where `t` admits a level the kernel serves"), :2251 ("one helper per level `t` admits that the kernel
serves"), :2260-2262 (the refusal list), and the contract sentence "a target admitting no level this kernel
serves (the portable one, and armv8-a) renders the body and selector alone"; vany.c:89-91 states the SKIP ("a
level levels.def gains without a vany form is not served: the kernel renders its body and selector there");
targets_check.c:235-237's comment names armv8-a among the targets with no vany helper. Witness:
`targets_check.c:317`'s armv8-a literal, unchanged, green (r212 n2 lens: 74 PASS / 0 FAIL on the prototype).

### 4.8 The family "which levels does form F serve, by what writer" [r209 SLOT-10]

**Named.** After N2 the question has four spellings: (1) vany: its declared `vany_levels` (§4.7; rev 2 read
presence of `ops_of[lv]`, vany.c:96-101) [r212 N1-2];
(2) vrun: one `mf_formdecl` per level plus `rungs` (vrun.c:440-449), gated by `CM_NO_LEVEL`; (3) mfind: the same
decl shape plus `mfind_simd[MF_NLEVEL]` (vrun.c:548-550, :706-711); (4) the V level table (§4.2). Plus the
level-ORDER fact (vany_selector's top bit, ofsskip's rungs, check_targets.sh's `top`). At the base the
absent-row semantics differ (vany refuses, vrun/mfind do not offer the row, V hard-codes); after N2 they are ONE:
**a level a form has no row for is not served, and the form renders its scalar body there** (vany by §4.7's mask,
vrun/mfind by row absence, V by `vs_level_of` returning none). The contract says so at match_api.md §6.3.10¶4
("the levels the target admits that the form serves", §7) [r212 N2-2].

**General form.** One declared (form, level) -> writer relation, owned beside levels.def (levels_c.def's
neighbour, so "a new level FAMILY becomes one facts row plus one spelling row", B-s2's unlock), with that one
absent-row semantics; it also takes the per-(form, level) fact columns (`npos`, `vw`, `shift`, §4.3) and B-s2's
level choice and block-open. Unlocks: adding a level cannot change another form's answer at the new family's
targets (SLOT-1 by construction); a NEON vrun/mfind/vany is one row each; `--list-axes`/REACH could list "form F at
level L" from one table.

**Not built now (D77).** NEON V alone does not need it: the SKIP semantics is already one rule after N2, and
moving vrun/mfind's tables is a refactor for later work (R-1 (3)). **Trigger:** the first form OTHER than V that
gains a second family's level (a NEON vany, vrun or mfind row), or a fifth member of the family. Separately, and
smaller [r212 N1-2]: whenever vany.c or vrun.c next changes for a reason, its spellings move to levels_c.def's
vocabulary cells (D204 add. 1 (3)); that is no relation build.

## 5. The deny row [r209 SLOT-7, SOUND-3, PREM-4]

```
MF_OPT("<deny>", MF_OPT_DENY, MF_B_ANY, MF_L_SIMD,
       "a long window span of one byte set is tested 16 bytes per step with the target's 16-byte vector "
       "table lookups (arm64); denied, the span's function tests it byte by byte as at -fno-memfn-simd; "
       "-fmemfn-simd=armv8-a only")
```

- **Read site** [r212 N2-6]: the V level table's `deny` column (§4.2); `vs_level_of` skips the arm64 row when the
  option is denied, so the stretch falls to NONE. Without that column the row would register a name and deny
  nothing (V-body == V-N, G1's population empty).
- **Layer SIMD** (inert at `-fno-memfn-simd`): it removes the level block only; the wrapper stays. Its OFF arm is
  therefore today's arm64 SIMD-on bytes modulo the abi mask (§1's artifact), which is G1's alpha control (D144
  item 4: the change's own deny). `span-vector` (layer scalar) keeps its meaning: it un-wraps the stretch at every
  layer and target, so it denies NEON V too.
- **The key is (form, level), and why** (D155 item 7 reads "one deny per (form, width)"). x86's real V site
  (K 31) already renders a 16-byte block inside the w32 level with no SIMD-layer deny (r209 V14), so a deny keyed
  by BLOCK width would be the arch-blind (V, 16) deny and would move x86 bytes under an ARM verdict. That contradicts
  R-48 ("independent from a simd perspective") and D144 item 4 (the deny is THE CHANGE's own control: this
  change is a level's block, measured by its own card C6-N). So "width" in item 7 is read as the LEVEL's width
  (the precedent rows `vrun-w16`/`vrun-w32` deny levels' rows; at x86 level and width were one-to-one when item 7
  was ruled). The name stays arch-blind and main's to assign (`<deny>`; D147 add. 9). x86 V's own missing
  SIMD-layer deny is a finding for the dev box's x86 V development (§14 F-4).
- The row's `MEMFN_CLASS` rows in `tests/axes/memfn_arm.py`, same commit: `(<deny>, "default")` ASSERT_ZERO
  (inert at SIMD-off) and `(<deny>, "simd")` ASSERT_ZERO **on every host**: the sweep's SIMD layer is
  `memfn_top_target` = x86-64-v3 on every host (run_axes.sh :1337; arm64 has one target, never picked), and
  x86-64-v3 does not admit the arm64 level. `make test-axes` therefore does NOT cover NEON V; NEON's answer
  identity is G2-V's and G2-N's (§8.1-§8.2), its population G1 alpha's (§8.3). Rev 1's "DIFFER at an arm64
  host" and Q-6 are withdrawn. An armv8-a sweep cell is FILED, trigger: a second NEON form, or test-axes gaining a
  per-family layer for any reason. Plus `registry.md` §6¶8a's row and §6¶8b's floor +1.

## 6. The measurement plan

### 6.1 Cards and cells [r209 SLOT-5, PREM-10]

**Card C6-N `span_vector_neon`** (kit, unofficial). Its row in `memfn/data/cards/kit-grid.tsv` (append-only, a new
`kit-grid@N` rev) lands IN N2, visibly UNMEASURED, with the form-hash instance and `c6n_rule.md`; only cards.py's
Darwin timing path waits for N4 (and the P-core spin reference line, which joins the rule's fenced block in N4's
commit, before any timing [r214 N4-10]). The form id is `span-vector-<s>` (its own instance, k 31 at armv8-a, its own dep
`kit:form.span-vector-<s>`), so x86 C6's key `kit:form.span-vector` does not move and an ARM text change stales
only C6-N. Same population as C6 (block_span.md §8), for comparability and because every rung is the 16-byte
one on NEON:
- the 3 real sites (`[0-9a-f]{32}`, `\b[0-9a-f]{32}\b` (with `--features all`), `\d{32}`), width 32;
- window k 16 and 31 at width 32; k 32 and 1000 at width 4095;
- scan k 24 at width 32; k 64 at width 4095;
- k 17 at width 32 (the smallest two-block span, the overlap's worst case: 15 of 16 lanes re-tested);
- every F2-N DIFFERS pattern (§6.4), width 4095.

### 6.2 Arms and layers (both layers, D147) [r209 MEAS-4]

| arm | layer | text | role |
|---|---|---|---|
| V-N | on (`-fmemfn-simd=armv8-a`, gcc-16 -O2) | default | the subject |
| H64 | on | `--memfn=no-span-vector` (inline H64) | **THE reference arm** (the rule's comparison is V-N vs H64) |
| H64.b | on | `--memfn=no-span-vector`, own salted layout pool | H64's A/A (C6's clause) |
| V-body | on | `--memfn=<deny>` (wrapper + `__body`: today's arm64 SIMD-on) | G1 alpha: the change's own deny; a CHECKED A/A of H64 (it differs from H64 only by the wrapper; a non-TIE V-body vs H64 is reported and re-timed). [r212 N34-5, N34-6] The reference does NOT switch: the VERDICT reads V-N vs H64 always, and the real-site TRIGGER reads max(V-N/H64, V-N/V-body), a pre-declared maximum, so a V-body faster than H64 by less than FLOOR_MIN cannot hide a V-N regression against today's artifact. V-body needs no A/A of its own: it enters only the trigger's max, never a verdict. [r214 N4-4] A real-site cell whose V-body arm is short of LAUNCHES is UNREAD (never "no trigger ratio"); V-body is re-timed with the other three arms and joins C6_DISJOINT |
| V-off, H64-off | off (`-fno-memfn-simd`) | default / `no-span-vector` | IDENTITY CHECKS: at armv8-a SIMD-off and V-body / H64 differ only in text that is absent (G-5), so they time the same two texts (r209 measured them identical); reported, not gated |
| V-N-clang, H64-clang | on, Apple clang -O2 | default / `no-span-vector` | compiler axis, REPORTED, not gated (C6c's precedent; §12 Q-3); V-N-clang's reference is H64-clang |

"The CURRENT best scalar layer" (D147) is H64 at the on layer, with V-body as its checked A/A; the off layer's
texts are the on layer's scalar texts by construction at armv8-a, which the identity checks confirm.

### 6.3 Regimes and the rule [r209 MEAS-1 (ARGUED addition), MEAS-2, MEAS-3]

The cards' six regimes plus near-miss-in at the window sites (C6's cuts, by name: not-warm and short-subject VOID
BY METHOD; near-miss at window k <= 32 N/A by construction; `\b..\b`'s miss byte a space). **The risk cells are
the scan site's `random` and fail0-dominated cells** (`random`, and `miss-heavy` where the set's bytes occur;
plain near-miss at the scan site ends in a late failure, where NEON wins): r209 measured `\d{32}` whole-search
`random` at +13 % and plain text at +12 % (V-body 0.640 vs NEON 0.722 ns/B), and this lane re-measured it with rev
2's text (§13 item 9: `random` 0.639 vs 0.721, `eng` 0.732 vs 0.824; `dlog` 2.54 vs 2.21 and `nmi_short` 4.07 vs
3.75 are WINS). Rev 1's per-call "+0.56 ns fail0" is withdrawn as the risk number: per-call fail0 deltas are
harness-bound (+0.035 to +0.53 ns, §13 item 7).

**The rule's power, stated.** `c6n_rule.md` adapts C6's rule (`9a2875a6bf089837`) clause by clause BY NAME:
UNIT, RE-TIME (extended below), N/A count, A/A (H64.b, 0.05 VOID rate; V-body as H64's checked A/A, §6.2), WINDOW,
first-match VERDICT, RECORD header, the power statement; plus a DARWIN clause and a REFUSED outcome (§6.5), the
TRIGGER, NARROW-OR-BLOCK and ACCEPTANCE clauses below. Its FLOOR_MIN is C6's 0.15: **the verdict cannot see a
per-cell regression under 15 %**, so it reads the scan-site 13 % as a TIE and "NO LOSS" alone does not mean "no
site is slower". Therefore the RECORD prints every cell's ratio V-N / H64 and V-N / V-body (medians of the UNIT),
always, and a failing-depth histogram per cell (the span call's failing byte offset, from the instrumented build
that already counts calls; a NEW instrumented build, N4 [r214 N4-11]), so "near-miss" is read by depth, not by
name. The clauses c6n_rule.md ADDS, each drilled on constructed outcomes over C6's own
`c6_pass`/`c6_cell`/`c6_decide`/`c6_owes`/`_standing` (§13 item 10, `$E/c6n_drill.py`, 45 drills, 0 failed; a
mutant pass: 12 mutants killed, 0 survive, 2 equivalent [r214 N4-5]):

- **TRIGGER** (1.05, CHOSEN, §9). A cell's TRIGGER RATIO is max(V-N / H64, V-N / V-body) [r212 N34-6]: V-body is
  today's arm64 SIMD-on artifact, so a V-N slower than it fires even when V-body is faster than H64 by less than
  FLOOR_MIN (drill H: V-N 1.04 x H64, V-body 0.96 x H64, FIRES at all 12 real-site cells). Strictly above: 1.050
  reproduced does not fire, 1.051 does (rows killing mutant m3, TRIGGER 1.059).
- **READ** [r214 N4-4]: a real-site cell whose V-body arm is short of LAUNCHES valid launches is UNREAD (fail
  closed, as C6's RULE-1 makes a short arm NOISE for both comparisons), never "readable with no trigger ratio".
  Drilled: dig32 V-N 1.10 x H64 with V-body short on the first pass and on the re-read reads NOT ACCEPTED (4
  real-site cells UNREAD); V-body read on the re-read, FIRES; rev 2.1's reading (mutant m4) ACCEPTED it.
- **RE-TIME, extended** [r212 N34-1]: C6's RE-TIME (every reading WIN/LOSS, every A/A non-TIE) PLUS every
  READABLE real-site cell whose first-pass trigger ratio exceeds TRIGGER, on the same fresh-pool terms, re-timing
  ALL FOUR arms (V-N, H64, H64.b, V-body; V-body joins C6_DISJOINT) [r214 N4-4]. Without this, C6's `c6_owes`
  schedules no re-time for any cell in (1.05, 1.15], which reads TIE (drill: a 1.06 real-site cell: C6 `NO
  RE-TIME`, c6n `OWES`).
- **FIRES:** a real-site cell whose first-pass AND re-time trigger ratios both exceed TRIGGER; a trigger re-time
  NOT-RUN or NOISE, or with V-body short, fires (fail closed, as C6's standing LOSS). Drilled: 1.06 reproduced
  FIRES; re-time 1.00 does not; re-time NOT-RUN FIRES; re-time NOISE with median 1.00 FIRES (m1); re-time with
  V-body short FIRES (m7); a 1.06 SYNTHETIC cell is not re-timed (the trigger is real-site only).
- **POPULATION** [r212 N34-5; r214 N4-7]: the trigger reads READABLE cells only. A real-site cell reading
  INCONCLUSIVE-NOISE, -HARNESS or NOT-RUN, or UNREAD by READ, never fires on its first pass; it is RE-READ ONCE in
  the same run on a fresh pool (C6's RE-TIME terms, all four arms); the re-read's reading stands under C6's
  `_standing` with no second pass (a single-pass WIN reads TIE, a LOSS stands and joins NARROW-OR-BLOCK), and a
  re-read whose trigger ratio exceeds TRIGGER FIRES (one pass, fail closed); a cell still unread after its re-read
  makes the run NOT ACCEPTED (never BLOCK). Drilled: a bimodal `[1, 1, 2.5, 2.5, 2.5]` cell (NOISE, ratio 2.50) does
  not fire; re-read still bimodal, NOT ACCEPTED (1 UNREAD); re-read 0.80, ACCEPTED (its single-pass WIN reads TIE:
  11 real-site WINs, m11); the only real-site WIN a re-read's single pass, NOT ACCEPTED (m12); a re-read at 1.10
  FIRES; a HARNESS real-site cell (A/A 1.30, re-read alike) UNREAD.
- **NARROW-OR-BLOCK, first match on a standing LOSS** [r212 N34-3; ruled; r214 N4-3, N4-8]: the verdict is read
  WITHOUT its TRUNCATED prefix (a `TRUNCATED: LOSS` is a standing LOSS). The narrowing is the NARROWEST that covers
  every standing LOSS cell AND still serves at least one real site, tried in order: (a) a k RANGE, the widest range
  around a real site's k that holds no LOSS cell's k (§4.4: the row's k-range column; in C6's population every real
  site is at k 31); (b) one ROLE (scan or window); neither -> BLOCK (D155 item 2). NARROW the NEON row there and
  RE-MEASURE; NARROWED if the re-measure reads no LOSS and no fire where it was narrowed, else BLOCK; the re-measure
  is the FINAL record (one narrowing per run). So a LOSS confined to synthetic k never narrows away a role and its
  real-site WINs. Drilled: drill G (scan `random`/`miss-heavy` 1.17 reproduced, window sites 0.80) NARROW (role
  scan), then NARROWED -> ACCEPTED (8 real-site WINs); G' (the narrowed row still loses) BLOCK; G'' (a LOSS in both
  roles at k 31) BLOCK, and the same with one synthetic cell NOT-RUN (`TRUNCATED: LOSS`) BLOCK (m10); a LOSS only
  at k 1000 -> NARROW (k 0..999) -> NARROWED -> ACCEPTED (12 real-site WIN), where the role-first order (m6, rev
  2.1's) narrowed the window role away; k 32 + k 1000 -> k 0..31; scan k 24 + window k 1000 -> k 25..999; a LOSS at
  the scan real site AND at window k 1000 -> BLOCK (no single range or role covers both; §12 Q-10).
- **ARM ADOPTION, on a fire with NO standing LOSS, BEFORE the bench request** [r214 N4-9]: arm 1 (the scan-role
  narrowing, below) is ADOPTED under NARROW-OR-BLOCK's terms: admissible iff every fired cell is a scan-role cell
  and the narrowed row still serves a real site; RE-MEASURED; its re-measure is the FINAL record (NARROWED iff it
  fires nowhere and reads no LOSS where narrowed). Arm 1 inadmissible -> NOT ACCEPTED (the level waits behind OFF);
  arm 2 is then a BUILD lane (a new form, D77), never "measured" before it is built. Drilled on N4-1's measured
  numbers (drill A, below) and on drill B' (fires at the window sites only: arm 1 inadmissible, NOT ACCEPTED).
- **ACCEPTANCE (G-3), the post-arms criterion, written before data** [r212 N34-2; ruled; r214 N4-8]: per (card,
  layer) on the Mac, on the FINAL record (after any adopted arm or narrowing): the verdict reads an UNTRUNCATED NO
  LOSS; no real-site cell is UNREAD; the trigger FIRES at no real-site cell (no real site reads a LOSS, or a TIE
  above TRIGGER); AND at least one real-site cell reads a standing WIN. **WINs on synthetic cells alone never
  accept** (the SIMD layer must beat the CURRENT scalar layer where code actually runs, D147). Otherwise NOT
  ACCEPTED: the level waits behind OFF. Drilled: drill B (1.06 at every real-site cell, one synthetic WIN at k
  1000; C6's own verdict NO LOSS, W/T/L 4/28/0) reads NOT ACCEPTED (fires at 12 real-site cells in both roles:
  arm 1 inadmissible); one synthetic cell NOT-RUN under real-site WINs reads NOT ACCEPTED (`TRUNCATED: NO LOSS`,
  m2); an A/A failing at every synthetic cell NOT READ (VOID).
- **The design's own prediction under this rule** [r214 N4-1, N4-2; Q-9 ANSWERED] (drill A, now on the r214 n4
  lens's MEASURED, directional whole-search ratios in C6's OWN regimes, V12 re-measured the window cells; §13 item
  12): before the arms the trigger FIRES at 2 real-site cells (dig32 `random` 1.126, `miss-heavy` 1.095: TIEs, no
  LOSS); arm 1 is adopted (both fired cells are scan-role) and its re-measure reads ACCEPTED (4 real-site WINs:
  hex32 hit-dense 0.208 and near-miss-in 0.313, hexb32 hit-dense 0.324 and near-miss-in 0.839). **The THIN cell is
  hexb32 near-miss-in** (0.81-0.84 over three rounds against the WIN bound 1/1.15 = 0.8696). C6-N decides; the
  prediction is "expected YES, directional".

**Contingent arms (NOT built, D77; fired by the trigger):**
1. **Scan-role narrowing:** the NEON row serves window-role stretches only; a scan-role stretch's selector calls
   `__body` (today's bytes there). A program-only byte move (D207), a column of the V level table row (§4.4).
   Directionally it recovers `random`/plain text at the scan site exactly (it IS V-body there) and, in C6's own
   cells [r214 N4-2], gives back the scan site's hit-dense 2.7x and near-miss 3.3x WINs (V-N/H64 0.373, 0.303) to
   clear a 10-13 % TIE above TRIGGER: the trade main sees when F-5 (pcrec's skip loop) is weighed against arm 1.
2. **The scalar first-byte pre-test** (`if (!in(p[0])) return 0;` ahead of the first block), a new form with its
   own deny and card. **ARGUED, measured directional (§13 item 9): it does NOT recover the scan-site loss**
   (`random` 0.722 vs 0.639, the same 13 %) and it gives back the wins (`dlog` 2.51-2.53, `nmi_short` 4.28 vs
   V-body 4.07). An arm whose `__<s>` is out of line recovers part (`random` 0.687, +7.5 %) and loses the wins
   too. So the loss is not the block's first-byte path but the composition: with the block inlined, gcc-16's
   skip loop around the V call carries two induction variables and one more instruction per skipped byte (asm of
   `dig_on.c` vs `dig_neonpre.c`, §13 item 9; SUSPECTED as the cause). The pre-test stays on the list because the
   rule ruled it as THE contingent arm; [r214 N4-9] it is BUILT (a build lane, its own deny and card) only if arm 1
   is inadmissible, and the note's prediction (drill A) is that arm 1 answers the trigger (or a composition change
   the kit does not own, the skip loop's text, pcrec's: F-5).

### 6.4 F2-N, machine-code fidelity [r209 MEAS-5]

block_span.md §6's F2 applied to arm64: `objdump -d` (or `otool -tv`) of `rx_search` of the SHIPPED artifact
against the C6-N timed build, addresses normalized, on each C6-N cell. The shipped side is defined by the bench's
OWN command line (the CLI with `-fmemfn-simd=armv8-a` and pcrec-bench's flags for the testee, never cards.py's
`artifact()`), so F2-N's population is "cards.py's build vs the bench's command line" and it can catch flag drift
between the two paths; a text defect is G2-V's and G2-N's to catch, not F2-N's. A DIFFERS enters the population
and blocks the landing until the code round rules it.

### 6.5 The regime on the Mac (the target hardware) [r209 SLOT-4, MEAS-7]

- Box: Apple M1 Max (8 Firestorm P-cores, 2 Icestorm E-cores; `sysctl -n machdep.cpu.brand_string
  hw.perflevel0.physicalcpu hw.perflevel1.physicalcpu`), macOS, gcc-16 (Homebrew GCC 16.2.0), Apple clang 21.
- macOS has no `taskset`, and cards.py's quiet sample reads `/proc/stat`. The DARWIN clause: no pin; a warm-up
  spin of at least 300 ms before each timed launch (pcrec-bench O-69's frequency-ramp finding); LAUNCHES 5, the
  median. [r212 N34-4] The P/E-core lottery under C6's UNIT: ONE E-core launch in an arm is absorbed (the median
  of 5 and the middle-three spread ignore it); two or three read INCONCLUSIVE-NOISE (not re-timed: NOISE owes no
  re-time), shrinking READABLE; only an arm whose every launch drew E-cores reads as an A/A non-TIE. So the A/A arm
  is not the E-core control; the run-level control is the spin-rate refusal below. The quiet sample is `sysctl -n vm.loadavg` plus a per-launch `getrusage`
  involuntary-switch count, thresholds CHOSEN and labelled in the rule.
- **A whole run on E-cores** (every launch inheriting background QoS, where A/A ties and every arm is 2-3x slower,
  r209 MEAS-7) is caught by the warm-up SPIN RATE [r212 N34-10; r214 N4-6]: the RECORD carries each timed launch
  attempt's spin rate (iterations per ms). An attempt whose spin rate is below 0.7x the box's P-core reference is a
  VOID ATTEMPT under the existing CPU-QUIET clause (re-launched up to 2 more times, rule_710's "a void launch
  re-timed up to 2 more times"; an arm left short of LAUNCHES reads NOISE as C6's RULE-1 says). The RUN is REFUSED,
  a REFUSED outcome ahead of the first-match VERDICT (C6's list has none), when more than SPIN_VOID_MAX = 0.05
  (CHOSEN, §9) of its attempts void on spin, or when every attempt does. So one E-core draw is re-launched, never a
  refusal, and a run half on E-cores is refused, never read. Drilled (§13 item 10): a first attempt at 0.35 then
  1.04 -> valid on the second; all three at 0.35 -> VOID; 4/100 void -> read; 6/100 -> REFUSED; all -> REFUSED.
  Not seen: a migration DURING the timed launch after the spin (the per-launch `getrusage` involuntary-switch count
  covers it only partly; SUSPECTED minor, r214 N4-6). The QoS class (`pthread_get_qos_class_np`) is recorded too
  but is INFORMATIONAL: under `taskpolicy -b` it reads 0x21 unchanged while the spin rate drops to 0.33x (r212 n34
  lens). The P-core reference itself [r214 N4-10] is MEASURED once per box BY N4's OWN WARM-UP SPIN (the very
  function that precedes each timed launch; the loop's shape moves the rate 2x: 1.02-1.07 vs 2.04-2.06 M it/ms for
  two loops, r212/r214 n34 lens), on a quiet box, 5 launches, median, its command and output quoted, and written
  into `c6n_rule.md`'s fenced block IN N4's COMMIT, BEFORE any timing, so the rule's sha covers it (§9). The core class each launch drew (from the spin rate) is
  part of the record [R-2: D147 add. 8.1, "core-class record"].
- Throughput (ns/B, find-all, 1 MiB subjects) as C6; per-call latency is what the probe measured, and the probe
  is directional (D144 add. 1). C6-N is never the alpha tier either (add. 1: "never the loaded Mac").
- **The official verdict is a pcrec-bench run on the Mac via main** (D144 add. 4), testee at
  `-fmemfn-simd=armv8-a` against `--memfn=no-span-vector` (the reference) and `--memfn=<deny>`. The Mac is the only
  arm64 box that runs V, so "every box" (D155 item 2) is this one (U-13: no Graviton-class box). D147 add. 8 ("not
  ACCEPTED until Frank admits Mac measurements as verdict-grade for those cells, or an aarch64 Linux box exists")
  is SATISFIED for these cells: **Q-7 ANSWERED** (R-2, owner: "SLOT-4: agree with lean"; D147 add. 8.1): Mac
  pcrec-bench readings are verdict-grade for NEON V's OWN cells only, with the core-class record, E-core runs
  refused. So a bench verdict that meets §6.3's ACCEPTANCE ACCEPTS. Whether pcrec-bench has a SIMD-on arm64
  testee is main's to check (§12 Q-1).

## 7. The abi package (D146/D147, D207) [r209 SOUND-2, PREM-12]

**N2 is an abi event (a real bump, `<abi N+1>`).** Under D207 the number steps for INTERFACE and SCAFFOLDING
bytes, not for program text. N2 moves both kinds, but only in arm64 SIMD-on artifacts:
- interface: the stamp `MEMFN_FORMS` gains a value (`span-vector@<s>`), a new member of a stamp's value set;
  `SIMD_GUARDED_BYTES` changes value;
- scaffolding: a new file-scope `#include <arm_neon.h>` line at the target-headers position (P1);
- program text: the two block functions and the selector's call line.
The ritual is D94's: every reader of the number found by an unfiltered `git grep -n -w <N>` (block_span.md §9.2's
reader list as the starting point, never as the list), then the suites that count (registry, codegen,
rxtsource). P1 alone moves no byte and is no abi event.

Spec hunks (D80), all in N2. The abi ritual moves NUMBERS only; every SENTENCE below is false at armv8-a after
N2 and is rewritten by name [r212 N2-2 = P1-7]:
- `registry.md` §6¶8a/¶8b (the new deny row, the floor +1); the `span-vector` row (§6¶8a, the caller-facing twin of
  options.def's doc string): "at a target admitting the 32-byte level (`-fmemfn-simd=x86-64-v3`) the function calls
  its level helper instead, which tests the stretch 32 (or, under 32 positions, 16) bytes per step (...
  `span-vector@w32`)" becomes "at a target admitting a level the vector span serves (`-fmemfn-simd=x86-64-v3`,
  `-fmemfn-simd=armv8-a`) the function calls that level's helper instead, which tests the stretch a block of the
  level's width (under it, 16 bytes) per step (`tuning.md` §2.43¶3a; `MEMFN_FORMS` `span-vector@<level>`)"; the
  options.def string the same, level-neutral (PREM-12).
- `tuning.md` §2.43¶3a: "A target whose region text is empty (`armv8-a`) has the guard alone" becomes "A target
  whose region text is empty (`armv8-a`) has no region: the guard, and where a form renders a level there, its
  header at file scope"; the vector-span sentence adds the arm64 level ("at `armv8-a` its 16-byte level helper
  `..._vs0__<s>`, `span-vector@<s>`"); ¶3b the NEON-enabled compile (the ¶15 text below).
- `match_api.md` §6.3.10¶4 (MEMFN_FORMS): "exactly the levels the compile's CPU target admits" becomes "the levels
  the compile's CPU target admits THAT THE FORM SERVES (a form with no row for an admitted level renders its
  body there: `vrun` at `armv8-a` reads `none`)"; "the target's region (§6.3.10¶15) supplies the ISA whatever the
  consumer's `-march`" and "runs them whatever the consumer's `-march`" gain "where the target has a region; a
  region-less target's levels (`armv8-a`) need its baseline enabled in the consumer's compile (§10.7¶4)".
- `match_api.md` §6.3.10¶8 (SIMD_GUARDED_BYTES): "(a target with no region carries the guard alone ...)" becomes
  "(a target with no region carries the guard, plus, where a form renders a level, its header line and the level's
  text ...)".
- **`match_api.md` §6.3.10¶15** (SOUND-2, option (a)) [r212 P1-7: REPLACED, not appended mid-sentence]: the
  sentence "A target has a region exactly where its region text is not empty: a target whose features every
  compiler for its family assumes enables nothing and has the guard alone (`armv8-a`), while `x86-64`, amd64's
  baseline target, keeps a region (`target("sse2")`), which §10.7¶4 relies on." becomes "... a target whose
  features every compiler for its family assumes enables nothing and has NO region (`armv8-a`), while `x86-64`
  ... keeps a region (`target("sse2")`), which §10.7¶4 relies on. [r212 N34-9: the IFF] An `armv8-a` artifact
  whose `MEMFN_FORMS` names an arm64 level holds vector code for that baseline, with `<arm_neon.h>` included at
  file scope where a region would open, and does NOT compile under `-march=armv8-a+nosimd` or
  `-mgeneral-regs-only` (gcc and clang); every other `armv8-a` artifact compiles under them. (The header is
  written exactly where a level's form renders, so the iff holds under clang too, whose `-mgeneral-regs-only`
  refuses `<arm_neon.h>` itself.)" The "ahead of the region's open" sentence gains "(or, at a target with no
  region, at the place it would open)".
- **`match_api.md` §10.7¶4** (SOUND-2, option (a)): replace "so its baseline region compiles, and runs vector code,
  under `-mno-sse2` or `-mgeneral-regs-only`" with "so an amd64 target's region compiles, and runs vector code,
  under `-mno-sse2` or `-mgeneral-regs-only`; a target with no region (`armv8-a`, whose baseline every compiler
  for its family assumes) needs that baseline enabled in the consumer's compile, and an artifact of it naming an
  arm64 level does not compile under `-march=armv8-a+nosimd` or `-mgeneral-regs-only` (§6.3.10¶15)". The
  paragraph's remedy sentence (a consumer that may not touch vector registers compiles at the default
  `-fno-memfn-simd`) is unchanged and now covers arm64 too. (Ruled reading [r212 N34-11]: D147 addendum 6, "the
  artifact as compiled is optimized via hardware to a specific CPU architecture and MAY OR MAY NOT EXECUTE
  ELSEWHERE" and "No portability promise is made for it"; rev 2's clipped "may not execute elsewhere" was r209's
  RULING's fragment.)
- `limits.md` §8.3¶2: "The target-dependent text is always compiled (the region supplies its features whatever the
  consumer's `-march` ...)" gains "where the target has a region; at a region-less target (`armv8-a`) it compiles
  under the family's baseline (`match_api.md` §6.3.10¶15)". §8.3¶3: the per-form bound row for
  `span-vector-<s>`; the arm64 target-text figure "165 at the arm64 one, which has no region" becomes "165 at the
  arm64 one, which has no region, 187 where a level's header is written (the 22-byte `#include <arm_neon.h>`
  line)", and "the header lines placed ahead of the region" gains "(or where it would open)". The 700-byte bound
  holds.
- `match_api.md` §1 and §6 through the abi ritual.
- memfn.h (the kit's contract): `mf_levels()`'s "ascending width within a family"; the five `mf_kernel_find_any`
  sentences of §4.7 [r212 N2-1]; levels.def's ORDER and options.def's `span-vector` comment [r212 N2-5].
- **A contract check that contradicts the new paragraph** [r212 N0E-9]: `tests/memfn/d27_region/lib/d27.py`
  :418-420 asserts `forms == 'none'` at every non-amd64 target, citing tuning.md §2.43¶3a. It stays GREEN after N2
  (its 14 patterns reach no V site), so no gate sees it. N2 lists it beside the ¶3a hunk and files its re-aim
  OWED to a D27 author, who re-derives it from the amended paragraph (D27: never the build lane's edit); its
  :410-413 bound (700 + 5,200 per FORMS token, vrun's) is re-derived in the same re-aim.

`_MEMFN_LIBC`: unchanged (no libc call). `MF_SITE_ABI`: unchanged (no site field). `MF_CLASS_V`: unchanged by
the include bit (it rides the art, block_span.md §9.3); N2's lane checks that the `NO_<level>` class renumbering
reaches no pinned or traced class number (`git grep` the tests for class indices; r209 premise: 0 hits) and
records it.

**N0, N1, N3, N4 move no emitted byte** (N1's control is byte identity), so they carry no abi event.

## 8. G2 and the checks (independent controls)

### 8.1 G2-V at the arm64 target

`memfn/tests/g2_vspan.py` (unit and whole) already has the right control (python `re`, never the kit's set) and
the right space (generated sets of 1-8 ranges in both polarities, >= 0x80 sets, empty, 255-member and
one-removed sets; k at every rung edge and random interior k; guard pages at both ends; drive-witness lines).
N3 makes TARGET a per-host-family fact (arm64: `armv8-a`; x86: `x86-64-v3`) and makes the drivers' host test a
family fact (aarch64: none needed, NEON is the baseline; never `__builtin_cpu_supports`, which is wrong on Darwin,
isa_selection.md §0 item 3); its floors re-measure on the Mac (K35: literals less ~10 %) under NEW KEYS: the
floors are keyed by (row, B), and at arm64 B is 16 at every K, so the b32 keys do not exist there. Its unit check
reads the kit's own numbers off the `__<s>` text (`p = S + C + LO`, K, B) with `<s>` from the level table, its
regexes admitting the `_b` call's trailing arguments (`_b(p + i, t, b)`), and B checked against the LEVEL'S vw
rule (`vw if K >= vw else 16`, vw from the dumper), never x86's `32 if K >= 32 else 16` (N2, §8.4) [r212 N2-7 =
N34-7]. r209 MEAS-8: today it reads `__w32` literally and fails loudly at arm64, acceptable until then.

### 8.2 G2-N: a D27 blinded author (recommended; r209 endorsed)

A second, independent G2 written FROM THE GOAL by an author denied `memfn/src/`, `tests/` and this note's §3-§4
(the D27 cell, `scripts/mk_d27_cell.sh`), given only a cut extract `neon_v_d27_extract.md` (§0, the contract
sentence "at an arm64 target with `-fmemfn-simd`, every pattern answers as python `re`; the span function reads
no byte outside the span", the CLI flags, the guard-page method's interface, and r209's recommendation: the
COMPILE surface, i.e. the artifact compiled with the caller's flags, `-march=armv8-a+nosimd` and
`-mgeneral-regs-only` included, with §7's contract sentences). Its GENERATED predicate space is its own; its
oracle: python `re` and the scalar byte loop. [r212 N34-8] Its REACH observable is named in the extract: an
artifact holds a NEON block iff its `<PREFIX>_MEMFN_FORMS` names `span-vector@<s>` (§7); G2-N counts the artifacts
it compiled that carry the token and FLOORS that count (a generated space that never builds a V block fails,
never passes vacuously). The token is a caller-observable stamp, not a hint about the space, so the blinding
holds. The extract also carries §7's compile-surface IFF (N34-9), so G2-N can say which artifacts MUST refuse
under `+nosimd` / `-mgeneral-regs-only`. It lands at N3 beside G2-V, as its own make section `test-memfn-g2n`
joining Makefile TEST_SECTIONS, `tests/ci/cloud_test_shards.tsv` (exactly one row) and the trailer [r212
N0E-11]; a disagreement between G2-N and G2-V is a failure.

### 8.3 The rest [r209 PREM-5 = SLOT-11]

- the identity gate (G-2), with its declared mask, at x86-64, x86-64-v3, generic, SIMD-off and armv8-a + `<deny>`
  (P1 alone: 0 movers everywhere);
- C18 / `simd_floor_check.py` and `simd_guarded_check.py` (read only after N0's diff primitive, N0E-6): a NAMED
  armv8-a witness (`[0-9a-f]{17}`), the
  `simd_bounds.tsv` row `span-vector-<s>` (guarded_max CHOSEN at build, labelled UNMEASURED DEFAULT); §8.4's
  amendments;
- G1 alpha (integration.md §17.2): the population by pcrec's diff of default vs `--memfn=<deny>` at
  `-fmemfn-simd=armv8-a` over the corpus and the bench patterns (never the kit's `moved`), SPAN-SEED as the
  floor witness; at SIMD-off the deny is inert, so G1's SIMD-off population is EMPTY BY CONSTRUCTION (stated, and
  checked: 0 movers);
- **mech anchors, by unit** (`python3 scripts/m6read_check_sab_anchors.py` after each):
  - N1 re-aims: S3535 (the admission block's stamp read -> the V level table's row read); S2996 (vany's call-line
    writer -> vany's call-line writer handed to `kit_selector`); S3515 and S3534 (`vs_head(...)` moves into `vs_span_fn`, still one occurrence;
    S3534's AFTER re-opens the bracket, which now opens in `wf_span_v_define`: its plant is re-written there); S3526
    (the flush-last `kit_out`, into `vs_span_fn`, one occurrence); S3525 (`kit_pos_in(w->set[st->i], x)`, into
    `vs_set_bitmap`, one occurrence). After N2 these rows plant the shared lines and so reach BOTH levels; their
    REACH witness stays x86-64-v3 (simdfloor), which still proves the plant is caught. [r212 N1-4] S3536 anchors
    `vs_sel_call`'s selector call-line writer (window_vform.c:64), which N1 does not touch: it does not move, and
    after N2 it plants the SHARED selector line of both levels, like the rows above. No mech row anchors x86's
    block test (window_vform.c:119-132, 0 rows): G2-V's sweeps are its control, stated, not implied.
  - [r212 N1-1] N1's commit carries the C4 allowlist rows of the re-aimed files (`tests/memfn/c4_allowlist.tsv`
    counts EXACTLY): S3535 class 6, 2 -> 1 (its BEFORE no longer names `LV_X86_W32`); S3534 class 6 per its
    re-written AFTER (2 -> 1 if it re-opens with the row's level); C4_ALLOW_FLOOR reviewed in the same commit;
    N1's gates name `bash tests/memfn/run_arch_blind.sh` (`checks failed: 0`).
  - N2: none moves in memfn/src (the vany mask is at :208, outside S3003/S3004's lines; §4.7). [r212 N1-9] On the
    check side, run_g2_pres.sh's arm64 pass-list entry is added on its OWN line, so :80 (`TARGETS="x86-64-v3 x86-64
    generic"`, S3104's anchor and its C4 row) does not move; were :80 edited, S3104 and its C4 row re-aim in N2.
  - N3 adds NEON rows for `vs_tbl_b`'s load-bearing lines only, each an ANSWER bug with its detecting suite named:
    the `>> 3` shift (`>> 4`), the table index order (halves swapped), the `== 255` test (`== 0`), and the hoisted
    table loads planted as `vld1q_u8(m + 16)` -> `vld1q_u8(m + 8)` [r212 N1-6: un-hoisting is answer-identical, so
    no listed net could see it; the offset plant is an answer bug]; detector: G2-V at armv8-a (`run_g2_win.sh
    --v`, the Mac) and G2-N; never the `vandq` constant (`& 7` -> `& 15` is an EQUIVALENT mutant: `bb`'s halves are
    equal, r212 n34 lens). Plus P1's row: restore the stand-in early return [as built (r229 F6): `region_placed` was dropped at N3, so S4504 plants the early return against `pcrec_memfn_target_has_region` instead, `if (!pcrec_memfn_target_has_region(cx)) return "";`; see the row's header], REACH at armv8-a,
    detector C9's arm64 compile cell [r212 P1-5] (or run_targets.sh's arm64 cell, r214 ENUM-1). Plus rule 4's
    needs-`""` row (levels.def's arm64 needs `"neon"` -> `""`, detector `memfntargets`: needs-suffice on the
    instantiated cell, §8.4 rule 4), moved here from N2 [r214 ENUM-4]. Each row carries `SAB_FAMILY=arm64`, and run_sabotage_matrix.sh's
    `skip_arm` gains the class `other-family`: on a host of another family the row is SKIPPED and counted in the
    trailer, never MISSED [r212 N1-6] (`REACH_ONLY=1` is host-independent and cannot see this, so N3's gate also
    runs the matrix's skip accounting on the dev box). Their `tests/memfn/c4_allowlist.tsv` rows (they name the
    level token or `armv8-a`) with a C4_ALLOW_FLOOR review in the same commit;
- `make test-memfn-targets` (the table check) green on the Mac (`CC=gcc-16`, the compiler passed to the check,
  §8.4 rule 8) and the dev box (§8.4).

### 8.4 The checks N2 would turn red, and each fix shape [r209 PREM-2/3/4/8/9, SLOT-2/6/14]

One defect class: a check that iterates the level list, or the targets admitting a level, written when every
level was x86. The general fix: **read levels and stamps from `mf_levels()` (the `simd_levels` dumper the checks
already run), run a cell only for the HOST's family, and count the other family's cells SKIPPED** (the shape
check_targets.sh already uses for targets).

**The arm64 table-check rules, stated for N0 and drilled with the compiler before writing** (§13 item 11,
`$E/n0_drill.sh`, 23 drills, 0 failed; rows (4)-(5) on the GENERATOR-RENDERED text through rule 5's own extraction
[r214 N0-1, N0-2]) [r212 N0E-1..5, N0E-10; RULING N0E-1]. Two per-family columns OF THE CHECK (never the table's),
beside x86's: the FLOOR (x86 `-march=x86-64 -mno-sse`; aarch64 `-march=armv8-a+nosimd`) and ENABLE ONE TOKEN (x86
`-m<token>`; aarch64 `+<ext>` from the vocabulary: `neon` -> `simd`, macro `__ARM_NEON`), appended to whichever
`-march=` word is the base: `-march=armv8-a+simd` at a target (admission), `-march=armv8-a+nosimd+simd` at the
floor [r214 N0-7 (d)].
1. **Compiler control, a target with no needs** (N0E-1 (a)): the control compares floor + enable(each NEED) with
   `-march=<target>`; for a target whose needs are EMPTY (armv8-a: `MF_NO_NEEDS`, features `neon`) it compares
   floor + enable(each FEATURE) instead. A real comparison, not the baseline against itself: gcc-16's
   `-march=armv8-a+nosimd` lacks 2 macros of `-march=armv8-a` (`__ARM_NEON` among them), and
   `-march=armv8-a+nosimd+simd` defines exactly `-march=armv8-a`'s 433 (drilled: EQUAL; the plant "features
   empty" MISMATCH). So `ran` >= 1 on the Mac at N0. (x86's comparisons are unchanged: every x86 target has needs.)
2. **Admission's FLOOR cell** (N0E-1 (b), replacing rev 2's "synthetic refusing cell from the level's test text"):
   every host family's floor joins admission as a target with NO features: the table refuses any level with needs
   there, and the compiler agrees iff floor + enable(needs) defines more than the floor (drilled: level needs
   `neon` at `-march=armv8-a+nosimd`: lacks, REFUSED). It needs no level text, so it does not wait on N0E-3. On x86
   it adds refused cells only (the floor admits neither level), consistent with today's.
3. **A host family with no level, or no floor: SKIPPED, counted; a SKIP under a floor is a MISMATCH** (N0E-1,
   N0E-5; r214 N0-4): admission and needs-suffice print one line and count it (`needs suffice SKIPPED: host family
   MF_FAM_AARCH64 has no level`), and the ok line carries the count. Rule 6's per-family floors are the check's
   OWN column and apply UNCONDITIONALLY to the host family: a SKIP on a family whose floor is > 0 is a MISMATCH, so
   the skip and the floors no longer read one predicate (r214's plant "host family has a level -> 0" read green
   under rev 2.1's wording), and the SKIP line needs no witness of its own. Today's
   `if [ -n "${floor[$host]+x}" ]` gains its else branch. So at N0 the Mac reads: host chain, compiler control
   (1 target), features (1 target), admission SKIPPED (no arm64 level; aarch64 floor 0 at N0), needs-suffice
   SKIPPED: **green at N0**. From N2 (aarch64 floor 1): admission 1 admitted (armv8-a) + 1 refused (the floor),
   needs-suffice 1 level.
4. **Needs suffice compiles at floor + enable(each NEED)** (N0E-2), so the needs column is in the command line
   for every family (x86 already is), over rule 5's cell, which INSTANTIATES what it keeps [r214 N0-1].
   **Drilled on the GENERATOR-RENDERED text** (§13 item 11, rows (4); needs-suffice alone, no admission leg, so a
   RED is this rule's): the q16 cell (g2_vspan_gen's real armv8-a text with N2's §3.3 helpers spliced from this
   note) needs `neon` -> `-march=armv8-a+nosimd+simd` GREEN under gcc-16 and Apple clang; **the plant needs `""` ->
   `-march=armv8-a+nosimd` RED under both** (gcc-16: `inlining failed in call to 'always_inline' 'vminvq_u8'`);
   rev 2.1's cell (no instantiation, `-fkeep-inline-functions -fkeep-static-functions`) under the same plant
   GREEN, i.e. blind, as r214 N0-1 found; the same three readings on the generator's REAL x86-64-v3 text (w32 cell,
   Apple clang `-target x86_64-apple-macos11`) and on BOTH generators' real x86 text together (w16 and w32 GREEN,
   the w32 plant RED). The first drill, on `$E/hoist_s.c`, is kept (rows (1)-(3)): it is evidence for the probe,
   not for the check's population (r214 lesson 1). The plant's mech row lands in N3, not N2 [r214 ENUM-4]: it needs
   `SAB_FAMILY=arm64` and the `other-family` skip class (on an x86 host no detector reads the arm64 needs, so the
   row would read MISSED between N2 and N3), and its C4 allowlist row (its BEFORE/AFTER name `"neon"`, class 1)
   with a C4_ALLOW_FLOOR review.
5. **No level -> generator selector; the cell** (N0E-3; r214 N0-1, N0-2, N0-7): the cell renders EVERY G2
   generator's text at the host family's top target (`top` = the widest level OF THE HOST FAMILY's test_march):
   `g2_simd_gen.c` (vrun/mfind) and `g2_vspan_gen.c` (V, on the one-stretch spec line `1 31 none <SETHEX>` the check
   writes: `ID NPOS RATE SETHEX`, no k field; NPOS 31 renders K 30, LO 1 [r214 N0-7 (c)]), each extraction keyed on
   the generator's own `G2V KIT TEXT BEGIN/END` markers (g2_vspan_gen gains them at N0, as g2_simd_gen writes at
   :617/:619); the region-shaped cut at the first `#if defined(__clang__)` and the `head -n -1` are deleted. The
   cell's HEADERS are the `#include` lines above each generator's BEGIN marker, never "everything above BEGIN" (on
   x86 that holds the region's `#pragma GCC target`, which would compile every cell under avx2 and blind S726)
   [r214 N0-7 (b)]. The kept text is the `^static` function blocks between the markers, read by this NAME GRAMMAR
   [r214 N0-2]: strip every `__attribute__((...))`; the name is the identifier before the parameter list; a
   STAMPED helper's name ends `__<stamp>` or `__<stamp>_b`. A level's cell keeps a stamped helper iff its stamp is
   its own or a lesser width's of its family, keeps `__body` and unstamped helpers (g2_simd_gen's loaders), and
   [SUPERSEDED for the drop rule, R-12 r64u3fix2 2026-12-30: an unstamped block is kept iff every function of the
   text it calls is kept, a fixpoint; the name list below missed U3's `<H>wv`; check_targets.sh's header is current]
   DROPS selectors and wrappers by the generators' name rules: g2_simd_gen's `g2v_[fc]<N>`, and the kit's V selector
   `<pfx>_mf<N>_vs<i>` (block_span.md §4.1's naming; its callee is a stamped helper, so in a lesser cell it would
   call a dropped function: the plant "selector kept" reds the x86 w16 cell, `call to undeclared function
   'g2vu1_mf1_vs0__w32'`). Then ONE EXTERN USE PER KEPT FUNCTION, `__typeof__(&f) g2n_use_f = &f;`, so the compiler
   INSTANTIATES what the cell keeps (gcc-16 and clang never instantiate an unused `always_inline` chain, which is
   every V helper: without it rule 4 cannot fail on V text, r214 N0-1); `-fkeep-inline-functions
   -fkeep-static-functions` leave the compile line (the extern use does their work; Apple clang refuses the second,
   r214 N0-3). Drilled: the grammar reads `__body __q16_b __q16` off the V text; the plant "today's capture" (the
   first `[A-Za-z0-9_]+(` on the line) reads `__attribute__` four times and the q16 cell MISMATCH (`rendered no helper
   of stamp q16`). A level that NO generator renders a helper of its own stamp for stays a MISMATCH. Needs-suffice
   iterates the HOST family's levels only; another family's level is SKIPPED and counted in rule 3's SKIPPED count
   [r214 N0-7 (a)]. No table says which form serves which level (§4.8 is not built), and none is needed: the check
   reads what the kit RENDERS, by markers, and compiles it under the needs.
6. **Floors per host family** (N0E-4; r214 N0-4): `NEEDS_FLOOR` x86 2 (w16, w32), aarch64 0 at N0 and 1 from N2;
   `FLOOR_VOCAB` x86 20, aarch64 1 (`neon`). The check's own column, applied unconditionally to the host family
   (rule 3).
7. **Stamps** (N0E-10, Q-2): every level's stamp is a token (`[a-z0-9]+`) and distinct from every other level's,
   beside the one-include-bit-per-level rule; every check that now reads stamps from the table relies on it.
8. **Tool resolution, one rule for check_targets.sh and C18** [r214 N0-3 = ENUM-3; RULING]: a box tool is never
   resolved by bare name. (a) The COMPILER per cell comes from the CALLER: `make test-memfn-targets` (and
   `make strict`'s and `make`'s calls of the check) pass `TARGETS_GCC="$(CC)"`, run_targets.sh passes it through,
   and the Mac's house build is `CC=gcc-16`; C18's cells take CC, its arm64 C9 cells name gcc-16 AND Apple clang
   explicitly. (b) SYMBOLS are read through ONE helper that strips the object format's global prefix (Mach-O `_`)
   before any name compare. (c) DISASSEMBLY is a whole-object `objdump -d --no-show-raw-insn` cut per symbol by
   the check (no `--disassemble=`, which LLVM's objdump refuses). (d) Any tool rc other than 0 (1 for a diff) is a
   FAIL, never an empty listing (N0E-6's rule, generalised). On the Mac these legs' TOOLCHAIN-BOUND arms are LINUX
   arms by the RULING: the Mac column of each check lists only the legs green at the base there (§8.4's C18 row;
   §13 item 13).

**Every other enumerating check, and its fix shape:**

| check | red how (r209, r212) | fix shape | unit |
|---|---|---|---|
| `check_targets.sh` (all legs) | §13 item 6: three MISMATCH lines on the Mac; after N2 `top` = armv8-a on an x86 host | rules 1-8 above; levels.def's ORDER and memfn.h:2050 say "ascending width within a family" [r214 ENUM-7]; Makefile's `targets.check` stamp (:161) gains levels.def, includes_c.def, the library and both G2 generators as deps, so a plain `make` never keeps a stale verdict [r214 N0-7 (e)] | N0 (rules), N2 (the arm64 cells read the row) |
| C18's and target_text's `diff` (simd_floor_check.py :218-229, target_text.py :112-126) | [r212 N0E-6 = P1-3] Apple `/usr/bin/diff` rejects GNU `--*-line-format` with rc 2; both helpers ignore rc and read an EMPTY diff: every Mac C18 diff leg passes vacuously, a real x86 mover reads "not a mover", plants go unrejected, an armv8-a FLOORS row would pin 0 | ONE diff primitive in target_text.py returning ORDERED (op, line) records (` ` unchanged, `-` deleted, `+` inserted) [r214 N0-5]: GNU diff (where `diff --version` says GNU) through its three line formats, else `git diff --no-index --minimal -U0` with the old text re-assembled around the hunks by their `@@ -s,n` positions (a parser that says it assumes newline-terminated populations); `diff_lines` (the (-, +) lists) and `moved_out` (the ordered old text) BOTH derive from the records. Its six call sites: simd_floor_check.py :264, :297, :503, :528; libc_census.py :317 (C11); emit_sweep.py :2006 (`same_but_target`). The git argv pins `--no-color --no-ext-diff --no-textconv --diff-algorithm=myers` under `GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null` (a user's `color.diff=always` read the control "not a mover", r214 N0-6). python `difflib` is not a drop-in (60 false issues on the x86 control, r212 p1 lens); rc not in {0, 1} is a FAIL. Its control, a STANDING row run on every check run: the x86-64-v3 `(?i)cat` mover reads "mover" on the Mac. PLAN inside N0 (dev box, one-off): the git branch forced vs the GNU branch over C18's population, the records diffed, so the Mac's armv8-a FLOORS row and the dev box's x86 rows are comparable [r214 N0-6] | **N0's FIRST, separable commit** (before any Mac C18 reading or FLOORS row) |
| `run_g2_pres.sh` K38-3 coverage (:80, :802-814) and cells (:542-568, :161) | the arm64 level has no runnable target in `x86-64-v3 x86-64 generic`; [r212 N0E-8] `cell_checks` keys cells by WIDTH (` vw$vw=`), so q16 (vw 16) reads w16's counts: 6 CELLFAIL lines per lever state at x86-64-v3 and x86-64, red ON THE DEV BOX | coverage per host family (another family's level SKIPPED, counted); the driver prints cells per STAMP and `cell_checks` reads ` <stamp>=`; `CELL_FLOORS` per family; on the Mac the pass list gains `armv8-a` on its own line (S3104's :80 unmoved, N1-9); `host_has` answers by family. [r214 ENUM-2] The cell POPULATION is "levels the pass target ADMITS **and vrun SERVES**", read from a fact vrun DECLARES (`vrun_levels`, vany's `vany_levels` shape, N2-4), never from a name: a served-nothing level reads EXACTLY 0 at every pass (the Mac's armv8-a pass is the exactly-0 witness: vrun must render no arm64 arm), and coverage asks a target only for served levels. The driver (g2_pres_run.c :240-252, :609-625) books arm entries through a (family, vw) -> stamp map handed to it, never by load size alone (a compiler-vectorised 16-byte load at armv8-a would book to q16) | N2 |
| `simd_floor_check.py` (C18) | auto-enrols armv8-a (:445) on every host; stamp regexes `__w(\d+)` (:164-176) blind to an opaque stamp; [r212 N0E-12] helper names SYNTHESISED from a width (:272, :291 `vw not in vws`; :295 `return %s__w%s(`; :552 C9's `%s__w%s` nm lookup); width->stamp map (:573); NAMED's span witnesses' target tuple `('x86-64-v3',)` (:146-148) and SPAN_NAMED_FLOOR's x86 loop (:677); empty-region `bad()` (:452-454); [r212 N0E-7 = P1-1] PLACEMENT (:241-251: an empty open counts len+1, "occurs 18041 times") and BODY_OPEN (:254-260); 3 of 5 PLANTS (:385-397) do not apply or are not rejected at an empty region; V_O0_CONTROL (:411) is an x86 intrinsic swap, V_CONTROL_TARGETS `('x86-64-v3',)` (:415); no FLOORS row (:116); C9 x86 cells (:177); -O0 rule by `pshufb` (:173, :657) | stamp regexes BUILT from the admitted stamps (`__(?P<stamp>w16\|w32\|<s>)(_b)?\(`); every helper name READ from the stamp, never built from a width; cells per host family (other family SKIPPED, counted, floors per host), NAMED and its floor per family; placement and BODY_OPEN keyed on "the target declares a region", the guard always; PLANTS that edit open/close N/A-and-counted at a region-less target; the -O0 rule's level instruction per family (x86 `pshufb`, arm64 `tbl`) WITH an arm64 control plant (`vqtbl2q_u8(` -> a scalar stand-in that removes `tbl`; V_CONTROL_TARGETS per family); empty-region rule by needs (the dumper's appended `needs` column, P1-2); an armv8-a FLOORS row measured at N2 AFTER N0's diff primitive; C9 cells for arm64 (`[]`, `-march=armv8-a`, `-march=armv8.2-a`, `-mcpu=apple-m1`; gcc-16 and Apple clang). [r214 ENUM-3 = N0-3; RULING] TOOL RESOLUTION by §8.4 rule 8: the compilers from the caller (CC; the arm64 cells name gcc-16 AND Apple clang, so "both" is two cells, never the one bare `gcc`), at :475, :536, :542, :657; ONE symbol helper stripping the object format's prefix (Mach-O `_`) at :343-344, :546-547 and C9's :552 lookup; a whole-object `objdump -d` cut per symbol at :353 (no `--disassemble=`); tool rc != 0 a FAIL. The -O0 leg's arm64 control plant (a defined family at -O0, and the `vqtbl2q_u8(` swap) must red for the RIGHT reason (no `tbl` / a defined helper), not "no defined function calls" a `_`-prefixed name. **The Mac column** (r98's rule, the RULING): the BASE run on the Mac (§13 item 13: `make CC=gcc-16 test-memfn-simdfloor` at 32fe52d3f, rc 2, 2397 checks passed, 22529 failed) is green, as leg verdicts, ONLY on the dumper floors (`targets with a level: 2`, `mf_levels(): 2 levels`), the T-table pins (22 cells) and SPAN-SEED's four k-source/shipped agreement and V-site floor pairs; every leg built on the diff ((c), PLACEMENT, EXCLUSIVITY, (b), movers and their floors, the named witnesses, the plants) reads red through Apple diff's empty output, and C9's compile and -O0 nm/objdump legs are not reached (no mover). So the Mac column at today's base is those 11 lines; the diff legs JOIN it only if N0's tip, re-run on the Mac (N0's gate records it), reads them green; the toolchain-bound legs (C9's compiles by bare `gcc`, `nm`, `objdump --disassemble=`) are LINUX arms, gated on the dev box only, whatever the Mac reads | N2 |
| `span_vector_identity.py` (:94-107, :210, :250), `g2_vspan.py` (:220-225, :290, :301, :651, :670), `span_pins.py` (:103), `cards.py` (:794, :815, :845) | [r212 N2-7 = N34-7] not only `__w32` literals: LEVEL_HEAD admits a one-argument `_b`; LEVEL_BODY is x86's lines; LEVEL_INCLUDE is `<immintrin.h>`; LAYERS has no arm layer (G-2's armv8-a arm has no tool); g2_vspan's regexes match `_b(p + i)` only; the B rule `32 if K >= 32 else 16` and the (row, B) floor keys are x86's | a per-family BLOCK SHAPE spelled FROM THE DESIGN (the tool's own rule, never read off the kit): an armv8-a layer with `<arm_neon.h>` and a NEON LEVEL_BODY transcribed from §3.3, a `_b` head with the two table arguments; the call regexes admit trailing arguments; B = the level's vw rule from the dumper; floor keys per family; the stamp from the dumper. Siblings, static and harmless: routing_shape.py :246-256 fixtures | N2 |
| `finder_check.py` (:353-356, :196, :200/:512) | [r212 N2-3] a new entry-table instance not in `FORM_IDS`; `CARD_FORMDEP_COUNT = 21` compared exactly | §2's three literals | N2 |
| `d27_region/lib/d27.py` (:418-420, :410-413) | [r212 N0E-9] stays GREEN while contradicting its cited tuning.md §2.43¶3a | listed with the spec hunk; re-aim OWED to a D27 author (§7) | N2 (listed) |
| `memfn_arm.py` / run_axes.sh | rev 1 claimed DIFFER at arm64 | ASSERT_ZERO at both layers on every host (§5) | N2 |
| `targets_check.c` :317 | would go red under a refusal | holds under SKIP (§4.7); its comment (:235-237) re-worded (N2-1) | N2 |
| `run_sabotage_matrix.sh` `skip_arm` | [r212 N1-6] the NEON rows would read MISSED on the dev box; [r214 ENUM-4] so would rule 4's needs-`""` row | the `other-family` skip class (§8.3); the needs-`""` row lands with it in N3, with its C4 row | N3 |
| `run_targets.sh` §4/§4b (:212-363) | [r212 P1-5] x86 cells only: no cell can see P1 fail; [r214 ENUM-1] the whole section sits in `if [ "$host" = x86_64 ]` (:212), so a cell added "to §4b" runs only where `<arm_neon.h>` cannot compile and is skipped on the Mac | the armv8-a consumer-TU cell (the artifact, then a TU using `vld1q_u8` after it) in its OWN `arm64\|aarch64` host branch, compiled with gcc-16 AND Apple clang, its own RAN floor literal (never CONSUMER_CELLS=4's), SKIPPED-and-counted on an x86 host; control: with P1 reverted (the early return restored) the cell reds (N3's mech row's detector) | N2 |
| C11 `libc_census.py` movers half (:304-321, :406-424; `make test-memfn-stamps`) [r214 ENUM-5] | its ON layer is BARE `-fmemfn-simd`, the HOST family's default list: on the Mac it is RED TODAY (`0 SIMD-on movers < floor 1`, PRE-EXISTING, r214 V10), and N2 would silently turn it green with arm64 V movers: one floor, two populations | its ON arm names its target PER HOST FAMILY (`-fmemfn-simd=x86-64` / `=armv8-a`, as emit_sweep's U3 arm); `MOVERS_FLOOR` per family; the Mac's red recorded as pre-existing and cleared by N2's row; the diff call (:317) is the primitive's (N0). `<arm_neon.h>` at a region-less target is set aside by nothing (target_text.aside needs an open): harmless only because the line rides a mover, stated in target_text.py's header | N2 |

## 9. Constants register [r209 MEAS-6]

| constant | label | source |
|---|---|---|
| vw 16 | DERIVED: the Q register | §3.4 |
| B 16 | CHOSEN: B = vw; wider unrolled blocks measured faster at K >= 64 pass and declined for the K 31 sites | §3.4 |
| K >= 16 (`WF_VBLK_MIN`) | DERIVED safety floor | block_span.md §4.2 |
| the reduction `vminvq_u8` | MEASURED-EQUAL to `shrn` on M1 Max (per call and whole-search); CHOSEN as one intrinsic | §3.2, §13 item 2 |
| the bitmap form over the nibble form | MEASURED, directional, pass regime only (14-20 %) | §3.1, §13 item 2 |
| the table loads hoisted into `__<s>` | MEASURED, directional (pass: K 1000 -7 to -22 %, K 31 -3 to -12 % over four harness shapes; equal at fail0) | §3.3, §13 items 7-8 |
| the loop shape, 1 block per trip | MEASURED as a form, directional; CANDIDATE until C6-N | §3.4 |
| the NEON row's range = the wrap bounds, both roles | UNMEASURED ON arm64, CANDIDATE until C6-N (the scan role's whole-search loss is the named risk) | §4.4, §6.3 |
| the real-site trigger ratio 1.05 (TRIGGER) | CHOSEN (r209 MEAS-1's example). Its stated ground, "above the A/A spread the probes show, < 1 %", is an in-process, one-layout spread; the card's A/A compares two layout POOLS, whose cross-pool spread on the Mac is unmeasured [r212 n34 lens]: c6n's RECORD prints H64.b / H64 per cell, so the first run measures it | §6.3 |
| the trigger ratio's form max(V-N/H64, V-N/V-body) | CHOSEN before data [r212 N34-6] | §6.3 |
| `guarded_max` for `span-vector-<s>` | CHOSEN at N2, UNMEASURED DEFAULT, a cap by construction | §8.3 |
| C6-N's Darwin warm-up (300 ms), quiet thresholds, the 0.7x spin-rate floor | CHOSEN in `c6n_rule.md` before data (0.7x: P-core 1.02-1.07 M it/ms dependent chain vs background 0.33-0.37 M, r212 n34 lens, a > 2x margin) | §6.5 |
| SPIN_VOID_MAX 0.05 (the run's refusal: more than this fraction of attempts void on spin, or all) [r214 N4-6] | CHOSEN before data; the RECORD prints the fraction, so the first run measures it | §6.5 |
| the box's P-core spin reference (it/ms) [r212 N34-10; r214 N4-10] | MEASURED once per box by N4's OWN warm-up spin function (5 launches on a quiet box, median; command and output quoted) and written into `c6n_rule.md`'s fenced block in N4's commit, BEFORE any timing (it moves the rule's sha, so never after) | §6.5 |
| the check's aarch64 floor `-march=armv8-a+nosimd` and the `neon` -> `+simd` token | CHOSEN (a column of check_targets.sh, never the table's), drilled: the floor lacks 2 of `-march=armv8-a`'s macros; floor + `+simd` defines exactly its 433 (gcc-16 16.2) | §8.4, §13 item 11 |
| `NEEDS_FLOOR` / `FLOOR_VOCAB` at aarch64: 1 / 1 | literal floors (K35), per family | §8.4 |

## 10. The three standing questions

1. **The measurement regime (RELEVANT).** Probes: M1 Max, gcc-16 -O2 -march=armv8-a, one process, no pin
   (macOS), box load average 3.2-3.9 (`uptime` in each output file). Two kinds, both directional (D144 add. 1):
   (a) PER-CALL latency of independent calls at successive positions (rev 1's bench, rev 2's `f0.c`): decides
   FORM choices that hold in every regime (bitmap vs nibble in the pass regime, the reduction, the hoist), but its
   fail-fast numbers are HARNESS-BOUND (§13 item 7: the fail0 delta spans +0.035 to +0.53 ns over four harness
   shapes), so no acceptance or risk number comes from it; (b) WHOLE-SEARCH throughput (r209's driver, find-first
   over 1 MiB) at a real site: decides the RISK. What could flip a decision: (i) the scan-site composition: at
   `\d{32}` the `random`/plain-text cells lose 12-13 % and the `dlog`/`nmi_short` cells win 8-13 %, so the
   card's regime mix decides the sign, and the rule's 15 % floor cannot see the loss (§6.3: the trigger and the
   printed ratios exist for this); (ii) another arm64 core (none in the bench fleet); (iii) Apple clang instead of
   gcc-16 (reported, §6.2); (iv) the official verdict is pcrec-bench on the Mac (D144 add. 4), verdict-grade for
   these cells by Q-7's answer (D147 add. 8.1); (v) [r212; r214 N4-1, Q-9 ANSWERED] the window sites' whole-search
   ratio, which decides whether ACCEPTANCE's real-site WIN exists: measured directionally in C6's own regimes
   (§13 item 12: 0.21-0.32 at hit-dense and near-miss-in; hexb32 near-miss-in 0.81-0.84, the THIN cell, within
   ~0.05 of the WIN bound), so a box or compiler that moves that one cell by 5 % flips one of the four WINs, not
   the outcome (three remain); C6-N decides.
2. **The independent control (RELEVANT).** §8: answers against python `re` (G2-V at arm64) and against a
   blinded author's own predicate space, scalar loop and compile surface (G2-N, D27); the population from pcrec's
   diff against the change's own deny, never the kit's `moved`; the identity gate against the merge base, modulo
   its declared abi mask; F2-N against the bench's own command line (not cards.py's); the probe's correctness
   check against pcrec's extracted scalar body at every position and the exhaustive lane check against direct
   membership (§13 items 3-4, 7), neither sharing the kit's table code. Populations are counted: the checks' other
   family cells are SKIPPED AND COUNTED (§8.4), never silently absent. [r214] A check's plant is drilled on the text the
   check itself compiles, through the check's own extraction (§13 item 11 rows (4)-(5): the generator-rendered
   cell), never only on a probe file; the c6n drill's rows each name the mutant they kill, and its mutant pass
   (§13 item 10) is the witness that every modelled branch can fail.
3. **What moves when the data is regenerated (RELEVANT).** No data file prices NEON V (a rule row, as x86 V).
   A C6-N re-measure that narrows the NEON row (k range or scan role) moves emitted bytes at arm64 SIMD-on only
   (program text: the selector calls `__body` instead of the block there), program-only under D207 (no abi step;
   re-pin what it moves). `kit-grid` is append-only; the NEON form id `span-vector-<s>`'s hash stales C6-N, and
   only C6-N, on any change to §3.3's text; x86 C6's `kit:form.span-vector` does not move. Re-running a probe moves
   nothing.

## 11. The build units, in order [r209 PREM-11, SLOT-5, and the §8.4 checks]

| unit | what | moves bytes? | gates |
|---|---|---|---|
| **N0** | FIRST, its own commit: the one diff primitive for C18, target_text and C11/emit_sweep (ordered (op, line) records, config-isolated git branch, the mover control a standing row; six call sites; §8.4) [r212 N0E-6; r214 N0-5, N0-6]. Then the arm64 table check, §8.4 rules 1-8: the aarch64 floor and vocabulary, the no-needs compiler control, admission's FLOOR cell, "no level: SKIPPED, counted" with the floors unconditional (a SKIP under a floor a MISMATCH), needs-suffice at floor + enable(each need) over every G2 generator's marked text cut by the name grammar and INSTANTIATED (g2_vspan_gen gains its markers), `top` and floors per host family, stamp uniqueness, the compiler from the caller (`TARGETS_GCC="$(CC)"`), the `targets.check` stamp's deps [r212 N0E-1..6, N0E-10; r214 N0-1..4, N0-7]. PLAN inside N0: the dev box's GNU-vs-git one-off (N0-6) | no | `make CC=gcc-16 test-memfn-targets` green on the Mac (the compiler named in the command [r214 N0-3]; reachable at N0: rule 3, r212 RULING N0E-1) and `make test-memfn-targets` on the dev box; the diff primitive's control (an x86-64-v3 mover reads "mover" on the Mac); §13 item 11's rows (4)-(5) re-run against the built check: the needs-`""` plant red on the generator-rendered text with admission isolated, the selector-kept and today's-capture plants red |
| **N1** | ARV-6 + ARV-11 for the V form ONLY (§4.3: levels_c.def with every op the V writers use, `kit_level_c(lv, b, op)` failing by `kit_fail`) [r212 N1-2, N1-3, N1-7], the V level table with its x86 row and deny column (§4.2), the shared `vs_span_fn(o, rc, st, row, b)` and `vs_set_bitmap` (§4.1), `vs_nib_b` (no intrinsic spelled), `WF_VBLK_MAX` deleted and window_span.c's comment (§3.4); the N1 mech re-aims AND their C4 allowlist rows (§8.3) [r212 N1-1] | no (x86 identity) | identity gate at x86-64 / x86-64-v3 / generic / SIMD-off, both engines: 0 movers; `tables.py` census + the accessor grep (§4.6, ceiling 10); `m6read_check_sab_anchors.py`; `bash tests/memfn/run_arch_blind.sh` (checks failed: 0) [r212 N1-1]; G-4 (a), (b); G2 (vany, vrun, G2-V) on the dev box OWED to main; `make test` async |
| **P1** | pcrec-side, main's NOW [r212 RULING P1]: memfn_targets.c's one line plus its comment (text in §3.8); the check half is N2's | no | identity gate at every target, both engines, `--features all` and the compound admitted set: 0 movers; the reach witness recorded in the request (§3.8). Its failing witnesses are N2's and N3's (§3.8) [r212 P1-5, P1-8] |
| **N2** | The NEON row: levels.def (+ORDER text, :45-49), fields.def's class (by the row), memfn.h (bit, the five contract sentences, §4.7), includes_c.def, levels_c.def's arm64 cells, options.def `<deny>` (same commit, D144 item 4), the `span-vector` doc string and comment, vany's SKIP mask from `vany_levels` and its every-spelling refusal (§4.7), vrun's declared `vrun_levels` (read by run_g2_pres, r214 ENUM-2), `vs_tbl_b` + its V level table row with the deny, formhash.c's `span-vector-<s>`, finder_check.py's three literals (the floor re-pinned to 19), the kit-grid C6-N row (UNMEASURED) and `c6n_rule.md` (§6.3's clauses; the P-core reference joins it in N4), `simd_bounds.tsv`, P1's check half (§3.8) and the dumper's `needs` column, the §8.4 check amendments (C11's per-family ON arm included), run_targets.sh's armv8-a cell in its own host branch, the spec hunks (§7) with d27.py's re-aim filed OWED, **the abi package `<abi N+1>`**, `MEMFN_CLASS` rows, registry floor +1. (The needs-`""` mech row moves to N3 [r214 ENUM-4].) | yes (arm64 SIMD-on only) | identity gate: 0 movers at x86 / generic / SIMD-off and at armv8-a + `<deny>`, with the registry-dump stream's declarations spelled `--dumps-declared-rows --list-axes:span-vector --dumps-declared-new --list-axes:<deny>` [r214 ENUM-6]; movers only at V sites at armv8-a; G-4 (b), (c); C18 on the dev box green, and on the Mac its MAC COLUMN green (the legs named in §8.4's C18 row; the toolchain-bound legs are Linux arms, r214 RULING); `targets_check.c` green; `make test-memfn-finder`; run_g2_pres.sh on the dev box (cells by stamp, admitted AND served) and on the Mac (armv8-a reads exactly 0); C11 green on both boxes; the suites that count; `make test` on the dev box and `make CC=gcc-16 test` on the Mac |
| **N3** | G2-V at arm64 (§8.1), G2-N from the D27 cell (§8.2) as section `test-memfn-g2n` (TEST_SECTIONS, shard row, trailer) with its reach floor, the NEON sabotage rows (answer bugs, detectors named), P1's row with REACH at armv8-a (detector: run_targets.sh's arm64 cell or C9's arm64 cell), rule 4's needs-`""` row (detector `memfntargets`, `SAB_FAMILY=arm64`) [r214 ENUM-4], and their C4 rows with a C4_ALLOW_FLOOR review, the `other-family` skip class, G1's manifest and dry run | no | `run_g2_win.sh` section V green on the Mac with re-measured floors under per-family keys; G2-N green with its MEMFN_FORMS reach count >= its floor; `REACH_ONLY=1`; the needs-`""` row CAUGHT on the Mac by needs-suffice (not by admission); the mech matrix on the dev box reads the NEON rows SKIPPED (other-family), counted, never MISSED; `bash tests/memfn/run_arch_blind.sh` (checks failed: 0) |
| **N4** | cards.py's Darwin box path and layer rows (`on-a64`, `off-a64`, `on-a64-clang`) [r214 N4-11]: (a) the V-body ARM (`--memfn=<deny>`) in `arm_flags` (:377-399), C6_DISJOINT's pool pairs (:1045) and the launch order (:1184-1210), and the V-off/H64-off and V-N-clang/H64-clang arms of §6.2; (b) the RECORD's added fields (per cell V-N/H64, V-N/V-body, H64.b/H64; per launch attempt the spin rate, QoS, core class) and their reader (`c6_read`, `c6_header_check`, :1466-1490, :1756); (c) the failing-depth histogram's NEW instrumented build (a counter at `__body`'s / the block's failure point; `c6_reach` counts selector calls only); §6.3's c6n clauses (TRIGGER, READ, RE-TIME of four arms, FIRES, POPULATION with the re-read, NARROW-OR-BLOCK k range first, ARM ADOPTION, ACCEPTANCE) and §6.5's VOID attempt and REFUSED outcome; the warm-up spin and the P-core reference it measures, written into `c6n_rule.md`'s fenced block in this commit [r214 N4-10]; `memfn/tests/CLAUDE.md` and `memfn/data/cards/CLAUDE.md` updated; `cards.py plan`/`dry` green, NO timing | no | `cards.py dry` checks (a)-(c) each; `cards.py c6selftest` drills, at least §13 item 10's 45, ONE ROW PER MUTANT, each naming it [r214 N4-5]: a 1.06 real-site TIE re-timed and FIRES; re-time NOISE fires (m1); 1.050 not fired / 1.051 fired (m3); V-body short UNREAD (m4) and on the re-time FIRES (m7); the narrowing order k range first (m6); TRUNCATED: LOSS -> BLOCK (m10) and TRUNCATED: NO LOSS -> NOT ACCEPTED (m2); a NOT-RUN and a HARNESS real-site cell UNREAD; the re-read (m11) and its single-pass WIN as TIE (m12); fire with no LOSS -> arm 1 adopted -> ACCEPTED on N4-1's numbers (m13); drill B NOT ACCEPTED; drill G NARROW then NARROWED -> ACCEPTED; G' and G'' BLOCK; drill H fires; a NOISE real-site cell unread (m9); the spin VOID attempt and REFUSED (m14) |
| **timing** | C6-N on the Mac in a window main clears (lock `worktrees/.mac-suite.lock`), the real-site trigger's arms if it fires, NARROW-OR-BLOCK if a LOSS stands, then pcrec-bench's run via main | — | §6.3's ACCEPTANCE; Mac readings verdict-grade for these cells (Q-7 ANSWERED, D147 add. 8.1); CANDIDATE until the bench verdict |

N1 may start on its own trigger (it is filed and fired by this note); P1 is main's and may land any time before
N2 (it is inert alone; ruled to go to main NOW, r212); N0's diff primitive is its first commit and may land
alone [r212 N0E-6]; N2 waits for N0, N1 and P1; N3 and N4 may share a lane after N2. N0..N4 deliver as
separate units, so the card's data (row, rule, hash) is in N2 itself, the unit that moves the bytes (R-48:
"The measurement card ships in the same change").

## 12. Open questions (each with a recommendation)

- **Q-1 (main / bench): does pcrec-bench have, or will it add, an arm64 SIMD-on testee on the Mac?**
  Recommendation: yes, a testee at `-fmemfn-simd=armv8-a` plus the two deny arms, requested through the inbox
  when N2 lands.
- **Q-2 (main): the level's stamp and the deny's name.** Recommendation: a stamp distinct from every other level's
  (MEMFN_FORMS tokens are read across boxes by the bench; `span-vector@w16` would read as x86's w16 level),
  opaque and arch-blind, e.g. `q16`; the table check asserts stamp uniqueness (N0's rule 7, §8.4) [r212 N0E-10]. With §8.4's amendments no check
  parses a width out of a stamp, so the stamp's spelling carries no fact [r209 SLOT-6]. The deny named by main,
  arch-blind.
- **Q-3 (owner): does a repeated LOSS under Apple clang block NEON V?** Recommendation: no, report it (C6c's
  precedent); gcc-16 is the house compiler on the Mac.
- **Q-4 (kit manager): aarch64_be.** Recommendation: keep it admitted (endian-safe by §3.6's construction) and
  say "untested" in `tuning.md`.
- **Q-5 (re-check): the V level table as a plain first-match array or a `kit_walk` table?** Recommendation:
  plain array; revisit with ARV-8's REACH work or §4.8's relation.
- **Q-7 ANSWERED [r209 SLOT-4; r212 RULING Q-7]: Mac bench readings ARE verdict-grade for NEON V's own cells.**
  The owner, verbatim: "SLOT-4: agree with lean" (the lean: verdict-grade for the NEON V's own cells only;
  core-class record; E-core runs refused), filed by main as D147 add. 8.1 (this lane's rulings file
  `docs/dev/lanes/neonvd3_rulings.md`, R-2; [r212 C-3]: rev 2 cited a `neonvd2_rulings.md` the branch did not
  carry). Applied in G-3, §6.5 (the core-class record, the REFUSED outcome) and §11's timing row; rev 2's "owed
  under NO" branch is dropped.
- **Q-8 (main) [r209 PREM-11; r212 RULING P1]: the P1 request**, one line in src/gen/memfn_targets.c plus its
  comment, zero movers, text in §3.8; main's NOW (notice 8b4cb6c82). The check half rides N2.
- **Q-9 ANSWERED [r212 N34-2; r214 N4-1, RULING Q-9]: a window-site whole-search WIN is expected: YES,
  directional; C6-N decides.** In C6's own regimes (§13 item 12, r214 n4 lens, V12 re-measured) the window real
  sites read V-N/H64 0.208 / 0.313 (hex32 hit-dense / near-miss-in) and 0.324 / 0.81-0.84 (hexb32): under the
  rule as written (with N4-9's arm adoption and N4-3's k-range order, both written before data) drill A reads
  FIRES at 2 -> arm 1 -> ACCEPTED (4 real-site WIN). The acceptance rule is unweakened. **hexb32 near-miss-in is
  the THIN cell.** NOT ACCEPTED stays an honest outcome (CANDIDATE behind OFF).
- **Q-10 (kit manager, new) [r214 N4-3]: a combined narrowing?** A standing LOSS at the scan real site AND at a
  synthetic window k (drill row N4-3 (f)) matches neither a k range alone (a LOSS sits at the real k) nor one role
  alone (two roles), so it BLOCKS, though "scan role away AND k <= 999" would cover both and keep the window real
  sites. r214 proposed the two-step order only; this lane did not add the combination (an unreviewed widening of
  a ruled clause). Recommendation: leave it BLOCK (two independent losses are a real signal; D155 item 2), revisit
  only if a C6-N record reaches it.
- Withdrawn: rev 1's Q-6 (the axes class per host family; r209 PREM-4: the sweep is x86-64-v3 everywhere).

## 13. TODAY NUMBERS and probe evidence (each with its command)

Probes are evidence for the design, not the card run (D144 add. 1). Sources are committed in `$E` (r209 C-1;
`$E/CLAUDE.md` names each file); build them into `$S`, never into `$E`. Every number here: **MEASURED,
directional (Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a` unless stated)**.

1. **The scalar text under test is pcrec's own.** `make -j8 CC=gcc-16 build/pcrec` in the rev 1 tree
   (363235e87); for n in 17 25 32 33 65 257 1001: `build/pcrec -p rx -fmemfn-simd=armv8-a
   --window-search-width=4095 -o $S/hex$n.c --pattern '[0-9a-f]{n}'`, and `[0-9A-Za-z_]{32}`, `{257}` as `word`;
   `python3 -I $E/extract.py OUT PRE ART K ...` lifts each artifact's `rx_mf1_vs0__body` (K = n - 1; K <= 64 all
   inline, K 256 and 1000 a 64-head plus a loop) into `$E/bodies_hex.h` / `bodies_word.h`. Tables: `python3 -I
   $E/gentab.py $E/tables.h`.
2. **Per-call timing, rev 1's harness** (lane neonvd): `gcc-16 -O2 -march=armv8-a -I$E -o $S/bench $E/bench.c`;
   `$S/bench pass|uniform|fail0` (output `$E/run1.tsv`; pass re-run `$E/run2_pass.tsv`). ns per call, median of
   7 x 20 ms; regimes: `pass` every byte in the set, `uniform` a non-member every K bytes, `fail0` every byte a
   non-member. **HARNESS-BOUND in the fail0 column (item 7); the bm16 long-K cells time the hoisted shape, which
   is rev 2's text (rev 1's text was 7-22 % slower there, item 7).**

   | set, K | scalar (pass) | bm16 (pass) | nib16 (pass) | bm32 (pass) | bm64 (pass) | scalar (uniform) | bm16 (uniform) | scalar (fail0) | bm16 (fail0) | bm32 (fail0) | bm64 (fail0) |
   |---|---|---|---|---|---|---|---|---|---|---|---|
   | hex 16 | 7.18 | 0.98 | 1.18 | 1.01 | 1.01 | 3.92 | 0.98 | 0.73 | 0.97 | 1.02 | 1.01 |
   | hex 24 | 10.50 | 1.87 | 2.14 | 1.81 | 1.84 | 6.30 | 1.45 | 0.74 | 1.30 | 1.30 | 1.29 |
   | hex 31 | 12.92 | 1.81 | 2.16 | 1.82 | 1.83 | 7.61 | 1.55 | 0.74 | 1.30 | 1.29 | 1.30 |
   | hex 32 | 13.28 | 1.89 | 2.14 | 1.61 | 1.63 | 7.95 | 1.59 | 0.74 | 1.30 | 1.61 | 1.63 |
   | hex 64 | 26.25 | 3.95 | 4.44 | 3.34 | 2.97 | 16.64 | 2.69 | 0.74 | 1.30 | 1.93 | 2.97 |
   | hex 256 | 147.37 | 15.62 | 17.77 | 13.34 | 11.52 | 71.19 | 9.24 | 0.74 | 1.63 | 1.93 | 3.15 |
   | hex 1000 | 639.28 | 61.62 | 68.92 | 52.90 | 46.40 | 320.02 | 33.48 | 0.74 | 1.30 | 2.06 | 3.21 |
   | word 31 | 75.64 | 1.84 | 2.16 | 1.84 | 1.84 | 31.66 | 1.52 | 0.65 | 1.29 | 1.30 | 1.30 |
   | word 256 | 315.25 | 15.66 | 17.72 | 13.06 | 11.90 | 209.16 | 9.16 | 0.66 | 1.30 | 1.96 | 3.31 |

   `bm16`/`bm32`/`bm64`: the bitmap form, 1/2/4 registers per block, `vminvq_u8`; `nib16`: the nibble form ported.
   `shrn` columns are in `run1.tsv`, equal to `minv` within noise.
3. **Correctness of the probe kernels against the scalar body:** `$S/bench pass check`, `uniform check`, `fail0
   check`, `random check`: "all variants agree with the scalar body at every position" (4096 positions x 9 (set,
   K) x 6 variants, each regime).
4. **Exhaustive lane check:** `gcc-16 -O2 -march=armv8-a -I$E -o $S/exh $E/exh.c && $S/exh`: `cells 1064960
   mismatches 0` (260 sets x 256 bytes x 16 lanes; bitmap with `minv` and `shrn`, nibble with `minv`).
5. **Rev 1's emitted-shape fidelity** (lane neonvd): `gcc-16 -O2 -march=armv8-a -S $E/emitted.c` (rev 1's §3.3,
   hex, K 31) vs `$E/one.c`'s `v31`: the same mnemonic stream except two `mov`; Apple clang 21 `-O2 -Wall
   -Wextra`, gcc-16 `-O0 -Wall -Wextra`: no diagnostic. (At K >= 33 rev 1's text re-loads the 32-entry table each
   trip under gcc-16: r209 SOUND-1; item 8.)
6. **The target table check is RED on this Mac today:** `(cd $W && TARGETS_GCC=gcc-16 bash
   memfn/tests/check_targets.sh)` prints `MISMATCH the host family MF_FAM_AARCH64 compared no target against
   gcc-16 -march`, `MISMATCH the features control compared no target`, `MISMATCH level admission compared 0
   admitted and 0 refused (both must be >= 1)`. Pre-existing; N0's item (r209: held).
7. **MEAS-2 re-run: per call, every arm built the same way** (lane neonvd2, load 3.51 -> 3.85):
   `for v in "1 1 i1" "0 1 n1" "1 2 i2" "0 2 n2"; do set -- $v; gcc-16 -O2 -march=armv8-a -DARM_INL=$1 -DHARN=$2
   -I$E -o $S/f0_$3 $E/f0.c; done; $S/f0_<b> pass|uniform|fail0|random` (bash; output `$E/f0_run.txt`).
   `ARM_INL=1` wraps every arm `always_inline`, `0` every arm `noinline`; `HARN=1` is rev 1's opaque-position
   shape (`asm volatile("" : "+r"(c))`), `HARN=2` the r209 critic's (`asm volatile("" :: "r"(c) : "memory")`).
   Each arm is checked against the scalar body at all 4096 positions first (0 mismatches). hex, ns/call, median:

   | build | regime, K | scalar | rev 1 §3.3 | rev 2 §3.3 | delta (rev 2 - scalar) |
   |---|---|---|---|---|---|
   | i1 (inlined, rev 1 harness) | fail0, 31 | 0.630 | 0.935 | 0.935 | +0.305 |
   | n1 (noinline, rev 1 harness) | fail0, 31 | 1.250 | 1.554 | 1.556 | +0.306 |
   | i2 (inlined, critic harness) | fail0, 31 | 0.630 | 0.665 | 0.665 | +0.035 |
   | n2 (noinline, critic harness) | fail0, 31 | 1.249 | 1.555 | 1.555 | +0.306 |
   | i1 | random, 31 | 1.147 | 0.935 | 0.935 | -0.212 |
   | i1 | pass, 31 | 12.346 | 1.245 | 1.097 | |
   | i1 | pass, 1000 | 568.4 | 44.21 | 34.28 | |
   | n1 | pass, 1000 | 568.8 | 37.29 | 34.55 | |
   | i1 | uniform, 1000 | 291.0 | 25.44 | 21.17 | |

   And rev 1's bench itself, rebuilt and re-run: `gcc-16 -O2 -march=armv8-a -I$E -o $S/bench1 $E/bench.c &&
   $S/bench1 fail0`: hex 31 scalar 0.711, bm16-minv 1.245 (rev 1 recorded 0.74 / 1.30); inlining:
   `gcc-16 -O2 -march=armv8-a -I$E -S -o $S/bench1.s $E/bench.c; grep -E '^\s+bl\s' $S/bench1.s | sort | uniq -c`
   lists only `clock_gettime`, `exit`, `fill`, `malloc`, `memset`, `now`, `printf`, `qsort`, `rand`, `srand`,
   `strcmp`: every kernel arm is inlined. **Reading:** mixed inlining (r209's SUSPECTED cause) is refuted; with
   every arm built the same way the fail0 delta is +0.31 ns in three of four shapes and +0.035 in the fourth, and
   rev 1's own binary shows +0.53: the per-call fail-fast number is harness-bound and decides nothing (§10 (a)).
   The hoist never loses: pass K 1000 -22 % inlined (44.2 -> 34.3) and -7 % noinline (37.3 -> 34.6), K 31 -3 to
   -12 %, equal at fail0 and random K 31, in all four shapes.
8. **SOUND-1's shape check:** `gcc-16 -O2 -march=armv8-a -I$E -S -o $S/hoist_s.s $E/hoist_s.c`; the loop of `e1`
   (rev 1 text, K 1000) carries `ldr q30, [x4, #lC5@PAGEOFF]` and `movi v31.4s, 0` per trip (15 instructions per
   trip with loop control), `e2` (rev 2 text) keeps `q30`/`q31`/`q29` live across the loop (13 per trip: the 10
   block instructions + `add`, `cmp`, `beq`). Compiles: `gcc -O2 -Wall -Wextra -c -I$E $E/hoist_s.c` (Apple clang
   21.0.0) and `gcc-16 -O0 -march=armv8-a -Wall -Wextra -c -I$E $E/hoist_s.c`: 0 diagnostics;
   `gcc-16 -O2 -march=armv8-a+nosimd -c -I$E $E/hoist_s.c`: `error: inlining failed in call to 'always_inline'
   'vminvq_u8': target specific option mismatch` (§7's contract).
9. **MEAS-1 re-run: whole search at the `\d{32}` scan site** (lane neonvd2, load 3.17-3.85): `cp $E/dig_neon.c
   $S/ && python3 -I $E/splice.py $S`; for a in on neon neon2 neonpre neonni: `gcc-16 -O2 -march=armv8-a
   -Dmain=genmain -c -o $S/g_$a.o $S/dig_$a.c && gcc-16 -O2 -march=armv8-a -o $S/d_$a $E/drv.c $S/g_$a.o`
   (`dig_on.c`/`dig_on.h` from `$E`); `$S/d_$a rand|eng|dlog|nmi_short`, two rounds (outputs `$E/ws_run.txt`,
   `$E/ws_run2.txt`). ns/B, median of 7 x >= 30 ms, round 1 / round 2:

   | arm | rand | eng | dlog | nmi_short |
   |---|---|---|---|---|
   | on (V-body, today) | 0.6394 / 0.6394 | 0.7323 / 0.7319 | 2.535 / 2.534 | 4.072 / 4.074 |
   | neon (rev 1 §3.3) | 0.7516 / 0.7220 | 0.8237 / 0.8218 | 2.211 / 2.213 | 3.760 / 3.750 |
   | neon2 (rev 2 §3.3) | 0.7207 / 0.7206 | 0.8242 / 0.8241 | 2.214 / 2.209 | 3.758 / 3.753 |
   | neonpre (+ first-byte pre-test) | 0.7219 / 0.7217 | 0.8278 / 0.8279 | 2.506 / 2.525 | 4.277 / 4.277 |
   | neonni (`__q` noinline; `ws_run2.txt`) | 0.6885 / 0.6867 | 0.8004 / 0.8010 | 2.512 / 2.518 | 4.064 / 4.028 |

   Ratios to `on`: neon2 rand 1.127, eng 1.126, dlog 0.871, nmi_short 0.922; neonpre 1.129 / 1.131 / 0.99 / 1.05;
   neonni 1.075 / 1.094 / 0.99 / 0.99. r209's numbers reproduce (V10: +13 %). The pre-test arm never enters the
   block on a first-byte miss and still loses 13 %: the block's first-byte path is not the cause. Asm
   (`gcc-16 -O2 -march=armv8-a -Dmain=genmain -S` of `dig_on.c` and `dig_neonpre.c`, function `rx__search`): `on`'s
   skip loop is `ldrb; sub; and; cmp; bls; add; cmp; bcc` on one induction variable; with the NEON block inlined
   the skip loop keeps two (`x2`, `x4`) and runs `add; add; cmp; bls; ldrb; sub; and; cmp; bhi` per skipped byte.
   SUSPECTED as the cause (the scan loop is pcrec's text; its shape is gcc's response to the inlined block).

10. **The c6n rule's added clauses, drilled on constructed outcomes** [r212 N34-1/2/3/5/6; r214 N4-3..N4-9]
   (lane neonvd3, extended by lane neonvd4; no clock, no box): `python3 -I -B $E/c6n_drill.py $W` (output
   `$E/c6n_drill_run.txt`, exit 0). It imports C6's own `c6_arm`/`c6_pass`/`c6_cell`/`c6_decide`/`c6_owes`/
   `_standing` from `memfn/tests/span_forms/cards.py` (read only; rule sha `9a2875a6bf089837`, FLOOR_MIN 0.15,
   LAUNCHES 5, QC_RETIMES 2) and models only §6.3/§6.5's ADDED clauses on top; C6's population (cards.py's
   C6_SITE: 3 real sites, 5 bound cells, the 4 timed regimes plus near-miss-in at window k <= 254, the named N/A
   cut); 0.5 % deterministic launch noise; a re-time or re-read is constructed ONLY where the modelled rule
   schedules one. Then a MUTANT PASS [r214 N4-5]: each of 14 one-branch mutants of the modelled rule (re-time NOISE
   not firing, TRUNCATED/VOID dropped, TRIGGER 1.059, V-body short ignored, no served-check, role before k range,
   re-time ratio unread not firing, NOT-RUN read TIE, readability dropped, TRUNCATED: LOSS as NOT READ, no re-read,
   a re-read WIN as WIN, no arm adoption, no spin floor) re-runs every drill and must turn one FAIL, or is
   declared EQUIVALENT with its reason. Last line: `c6n_drill: 45 drills, 0 failed; mutants 12 killed, 0 survive,
   2 equivalent; drill A (measured) after arm 1: NARROWED (role scan) -> ACCEPTED (4 real-site WIN); N4-3 (b):
   NARROWED (k 0..999) -> ACCEPTED (12 real-site WIN); drill G: NARROWED (role scan) -> ACCEPTED (8 real-site
   WIN)`. EQUIVALENT: m5 (in C6's population every role holds a real site and the k range is built around a real
   site's k, so no candidate can serve none), m8 (a NOT-RUN cell always prefixes TRUNCATED, which ACCEPTANCE
   refuses). The rev 2.1 rows are kept; drill A's assumed 0.95 is replaced by item 12's numbers, and drill B's
   "after arm 1" row reads arm 1 INADMISSIBLE (the fires are in both roles; B' fires at window sites only) under
   N4-9's adoption clause, the same NOT ACCEPTED word. The drill is DESIGN evidence: N4's `c6selftest` drills the
   same outcomes against the built rule.
11. **The N0 rules with the compiler** [r212 N0E-1, N0E-2; r214 N0-1, N0-2] (lane neonvd3, extended by lane
    neonvd4, Mac, gcc-16 16.2.0 and Apple clang 21): `make CC=gcc-16 build/libpcrec.a` in `$W`, then `TMPDIR=$S/tmp
    bash $E/n0_drill.sh $S/n0` (output `$E/n0_drill_run.txt`, exit 0). Rows (1)-(3), on `$E/hoist_s.c` (a PROBE
    with extern callers): `-march=armv8-a+nosimd+simd` vs `-march=armv8-a` `-dM`: EQUAL (433 macros); features
    empty: MISMATCH (2 macros); the floor defines no `__ARM_NEON`; admission at the floor for needs `neon`: REFUSED;
    needs `neon` GREEN, the plant needs `""` RED, rev 2's `-march=armv8-a` alone blind. Rows (4)-(5), on the
    GENERATOR-RENDERED text (the drill builds `memfn/tests/g2/g2_vspan_gen.c` and `g2_simd_gen.c` against the
    tree's library, renders the spec line `1 31 none 000000000000ff037e0000007e00...` at x86-64-v3 and armv8-a,
    adds the markers N0 adds, and at armv8-a splices N2's two helpers from THIS note's §3.3 fenced block, the
    selector re-pointed at `__q16` and `<arm_neon.h>` after the guard; then rule 5's extraction as §8.4 words it,
    and the needs-suffice compile alone): q16 cell needs `neon` GREEN under gcc-16 and Apple clang, the plant
    needs `""` RED under both; rev 2.1's cell (no instantiation, `-fkeep-*`) under the plant GREEN (blind); x86 w32
    cell on the REAL text (Apple clang `-target x86_64-apple-macos11`, floor `-march=x86-64 -mno-sse`) needs
    `avx2` GREEN, plant RED, rev 2.1's cell GREEN (blind); the grammar's names `g2vu1_mf1_vs0__body
    g2vu1_mf1_vs0__q16_b g2vu1_mf1_vs0__q16`; today's capture reads `__attribute__` x4 and the q16 cell MISMATCH;
    the x86 w16 cell keeps `__body` only and is GREEN at `-msse2`, the plant "selector kept" RED (`call to
    undeclared function 'g2vu1_mf1_vs0__w32'`); both generators' real x86 text in one cell: w16 (68 + 1
    functions) and w32 (92 + 3) GREEN, the w32 plant RED. Last line: `n0_drill: 23 drills, 0 failed; the needs-''
    plant reads: RED (inlining failed in call to 'always_inline' 'vminvq_u8'); on the generator-rendered q16 text:
    RED (inlining failed in call to 'always_inline' 'vminvq_u8'); today's capture: MISMATCH (rendered no helper of
    stamp q16)`.
12. **The window real sites, whole search, in C6's own regimes** [r214 N4-1, N4-2; V12] (the r214 n4 critic's
    instruments, kept as the critic wrote them in `$E/n4ws/`: `drvall.c` (find-all, median of 7 x >= 30 ms, ns/B),
    `subj.py` (C6's `cards.subject(pat, regime, 1 MiB, seed 0)`, imported read only), `splice_n4.py` (rev 2.1
    §3.3's text at K 31 into a V-body artifact; V12 confirmed it byte-identical to the fenced block);
    `run1.txt`/`run2.txt` the outputs, `uptime` load 2.39-2.97). Arms: `$W/build/pcrec -p rx -fmemfn-simd=armv8-a
    --emit-main [--memfn=no-span-vector] [--features all] --pattern '[0-9a-f]{32}' | '\b[0-9a-f]{32}\b' | '\d{32}'`
    (H64 = `no-span-vector`; V-body = `on`; NEON = `on` spliced), `gcc-16 -O2 -march=armv8-a`. Match counts equal in
    all three arms. V-N / H64 (round 2; round 1 within 3 %): hex32 hit-dense **0.208**, near-miss-in **0.313**,
    miss-heavy 0.908, random 0.990; hexb32 hit-dense **0.324**, near-miss-in **0.839** (round 1 0.814; V12 0.817),
    miss-heavy 0.947, random 0.987; dig32 hit-dense **0.373**, near-miss **0.303**, miss-heavy 1.095 (V-N/V-body
    1.098), random 1.126 (1.119). V-body = H64 within 1.6 % at every real-site cell. MEASURED, directional (D144
    add. 1); fed to item 10's drill A.

13. **C18 at the base on the Mac** [r214 RULING N0-3/ENUM-3] (lane neonvd4, under the Mac suite lock):
    `(cd $W && TMPDIR=$S/tmp make CC=gcc-16 test-memfn-simdfloor)` at 32fe52d3f: rc 2, `checks passed: 2397` /
    `checks failed: 22529` over `12320 population cells (6156 corpus patterns x 2 engines, 8 named) x 2 targets`
    (x86-64, x86-64-v3: the targets with a level). FAIL lines: 22,328 `(c) inserted 0 bytes, SIMD_GUARDED_BYTES ...`
    (Apple diff's empty output, r212 N0E-6), 181 `(c) SIMD FUNC ... replaced no floor call`, 2 `size figure`, and
    18 population lines (`floor dropped (K35): movers 0 < 74` at x86-64 and `< 105` at x86-64-v3, the named
    witnesses "NOT a mover", `no clean mover to plant the controls on`, `the span witnesses hold 0 span SIMD
    FUNCs`). PASS lines that are leg verdicts: `targets with a level: 2 (floor 2)`, `mf_levels(): 2 levels (floor
    2)`, `T-table pins: 22 distinct cells (floor 22)`, and SPAN-SEED byte/utf8 at w32 and w4095 (four "agree on
    every site", four "V sites >= floor"). C9's compile cells and the -O0 legs are not reached (no mover). This run
    is the base of §8.4's Mac column. (The same run printed check_targets.sh's pre-existing red, §13 item 6, as
    make's warning.)

The probe's two block tests are in `$E/kern.h`; the bench calls each V variant through `B = largest of {64, 32,
16} <= K allowed by the variant`, the loop `for (i = 0; i + B < K; i += B) if (!blk(p + i)) return 0; return
blk(p + K - B);`, at positions c = 0..4095 with an empty `asm volatile` on `c` per call, summing results.

## 14. Findings for other owners

- **F-1 (kit / main):** `check_targets.sh` is red on an arm64 host (§13 item 6); `make` only warns, `make strict`
  fails. N0 fixes it; until then a Mac `make strict` is red on this check regardless of NEON V.
- **F-2 (kit):** G2-V's drivers call `__builtin_cpu_supports("ssse3")` unguarded, so `g2_vspan_drv.c` and
  `g2_vwhole_drv.c` do not compile on aarch64; on the Mac G2-V cannot run today. N3's item.
- **F-3 (kit):** cards.py is Linux-only (`taskset`, `/proc/stat`); no kit card can be timed on the Mac until N4.
- **F-4 (kit, x86 V on the dev box) [r209 SLOT-7]:** x86 V has no SIMD-layer deny of its own (only `span-vector`,
  scalar layer, which also un-wraps); its 16-byte block at the real K 31 sites has no control that keeps the
  wrapper. Trigger: the dev box's x86 V development (R-48's filed item).
- **F-5 (main) [r209 MEAS-1, ARGUED]:** at a scan-site V stretch, inlining the vector block changes gcc-16's skip
  loop (two induction variables, one more instruction per skipped byte; §13 item 9), which costs 7-13 % in
  scan-dominated regimes. The skip loop is pcrec's text; if C6-N's trigger fires, the composition (the selector
  call's placement or the scan loop's shape) is a candidate fix on pcrec's side beside §6.3's two kit arms.
- **F-6 (kit, PLAN) [r209 PREM-6]:** `tables.py` keys tables by bare name and blanks `->member`; key by (file,
  name) at the next D204 census use.
- **F-7 (main) [r212 P1-6]:** at a region-less target, `pcrec_memfn_target_headers` ORs each compound PART's
  `<string.h>` fact while the part's own `#include <string.h>` line sits after the mark, outside `ahead`; once P1
  lands, a part whose kit text calls `memchr`/`memcmp` at armv8-a/generic/SIMD-off would get a second `<string.h>`
  at the shell's mark (a byte mover, harmless to compile). Not reached today (136 part LIBC stamps `none`). Fix
  shape for main if it is reached: the writer's `ahead` test covers each part's own spliced header lines (§3.8).
