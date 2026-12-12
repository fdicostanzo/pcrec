# Review r209 memfn-neonvd (design): NEON V design note, rev 1

DRAFT by the coordinator, 2026-12-10. Dispositions are PROPOSED; the kit manager rules them.

## Subject

- `docs/design/memfn/neon_v.md` rev 1 (PROPOSED), commit fd2c9a6f9 on lane/neonvd (tip b5fe60f43; the tip adds only
  the lane report, which was denied).
- Build tree: 363235e87, the tip of lane/memfn-winsplit at freeze (= the subject's stated base). The review tree was
  built once (`nice make -j2 CC=gcc-16`, 20 s under the Mac suite lock), then critics used its `build/pcrec`.
- Rulings frozen: decisions.md 5eec0ed43 (the same on the build tree and origin/main 3b92ba14d); plan.md 19ec317d6.
  Unchanged at hand-back.
- **FREEZE NOTE (record).** The launcher placed D204 addendum 1 "on origin/main at 99120056b". After `git fetch` no
  such object exists, and no decisions.md on any ref carries a D204 addendum. The only record reachable at freeze was
  c77ae84b5 (lane/memfn-r51) in memfn/docs/responses.md and journal.md, both denied. COMMON quoted the launcher's
  verbatim owner words. A readable record landed mid-round (next item).
- **FREEZE DRIFT (build branch).** lane/memfn-winsplit moved 363235e87 -> fe541e182 during the round (winfix:
  fafd0f56d, ca4541d41, fe541e182). Cited code sites did not move: window_span.c and window.h changed comments only,
  and window_vform.c, vany.c, levels.def, simd_floor_check.py, check_targets.sh and memfn_targets.c are untouched.
  Hand mapping of the two doc changes:
  1. window_split.md §R2.3 now records R-1 (the owner's words plus the kit's PROPOSED reading, points (1)-(4)).
     Point (1) says "A table's **or struct's** layout". So the subject's §4.6 paraphrase matches the recorded reading,
     and SLOT-8's "widens the adopted usage" sub-claim is withdrawn. SLOT-8's main claim stands (below). The reading
     is still a proposal in window_split.md, not a decisions.md row.
  2. window_split.md §9 gains an [r206 IFACE-4] bullet. It says that if the NEON card measures other bounds, "the
     change is per-level bounds: window_span.c's two holds plus N window.h lines. That is the bound case and its home;
     the NEON V design brief carries it". The subject's §4.4 argues the OPPOSITE home: the wrap bounds stay
     layer-invariant (the floor rule, D155 item 6), and a narrowing lives in the V level table. The two documents now
     disagree. This is filed below as **C-2**.

## Lenses as run

| lens | model | question | why chosen |
|---|---|---|---|
| soundness | opus | Does §3's NEON text answer exactly as `__body` for every (set, K, position) and read nothing outside [p, p+K)? Are the byte-identity claims (§1, §5, G-2) true? | the design claims answer identity by construction and ships emitted-text pseudo-code (hand-execute it with the kept guards; compile at default, -march=native and clang) |
| slot (+ ruling check, goals, the standing questions, owner quotes) | opus | Does every fact have one home the rulings permit? | new tables (the V level table, ARV-11's spelling table) and a deny; many rulings relied on |
| premise (+ site-map completeness, anchor map) | opus | Are the "today" facts true at the build tree, and is §2's site map complete? | every "today" number carries a command; the site map is the build units' scope |
| measurement | sonnet | Can §6's plan decide G-3 correctly on this Mac? | a card, an acceptance rule and probe-decided constants |
| verifier | sonnet | re-ran 15 grouped items | §6.2 |

## Verdict (proposed): NOT READY

The NEON algorithm itself is sound. soundness ran 4.75 M exhaustive (set, byte, lane) cells, 8.9 M guard-page span
cases at K 16..1000, and 15 spliced real artifacts against python `re` under five compiler settings: 0 mismatches.
The endianness argument also holds. The design's placement is not sound:
- As written, N2 produces artifacts that do not compile (PREM-11).
- N2 flips a public kit entry to a refusal at armv8-a (SLOT-1/PREM-1).
- N2 breaks a compile contract the spec states (SOUND-2).
- About six checks go red on the dev box or the Mac from N2, and none of them is in the site map (PREM-2/3/4/8/9,
  SLOT-6/14).
- Two ruling gaps: acceptance is unreachable without the owner's D147 add. 8 admission (SLOT-4), and the
  card-in-the-same-change rule is not met (SLOT-5).
- The design and its client design now disagree on where per-level bounds live (C-2).

Every fix is text, at small effort, but several fixes change N0/N2's scope. A rev 2 should get a short re-check with
one readiness critic per build unit.

## Findings (consolidated; lenses that found each)

### Answer / build level

| id | lenses | verified | finding | proposed |
|---|---|---|---|---|
| **PREM-11** | premise | HOLDS (V1) | pcrec writes the kit's MF_INC header lines only when a target REGION was placed (`src/gen/memfn_targets.c:230` `if (!cx->job->region_placed) return "";`, set only at :288 behind `has_region`). armv8-a's region is empty (`MF_NO_NEEDS`), so `#include <arm_neon.h>` is never written, and every NEON V artifact fails to compile (`unknown type name 'uint8x16_t'`). §3.3's "`<arm_neon.h>` written by pcrec at file scope" relies on a mechanism that does not run on this path. Siblings: `simd_floor_check.py:452-454` (bad() on an empty region for a target with a level), and `tests/memfn/target_text.py`'s region-relative header helpers. Class: "has a region" stands in for "has a level"; grep `region_placed\|has_region` in src/ finds 4 sites. | FIX-NOW: add the pcrec-side site (a src/gen change under D146, with its own identity proof) and the two check sites to §2/§11 N2 |
| **SLOT-1 = PREM-1** | slot, premise | HOLDS, re-run (V2) | `vany.c:221-223` refuses the whole kernel when the target admits a level with no `ops_of` row. After N2, `mf_kernel_find_any` at armv8-a returns -1 (a premise probe with §2's N2 rows: `FAIL: admission armv8-a: the kernel renders (find-any: no form at level n16)`; the control has 0 FAIL). `tests/memfn/targets_check.c`'s armv8-a literal goes red, and memfn.h's kernel contract (D80) changes. The §0 non-goal "no NEON vany" does not cover this. | FIX-NOW: decide vany's absent-row semantics (skip -> body; recommended) and list vany.c, targets_check.c and memfn.h in N2 |
| **SOUND-2** | soundness | HOLDS (V8) | Today the base armv8-a artifact compiles under `-march=armv8-a+nosimd` and `-mgeneral-regs-only`. After N2 it does not (gcc: always_inline target mismatch / vector types; clang: arm_neon.h `#error`). This makes match_api.md §6.3.10¶15 and §10.7¶4 false at armv8-a. §7's spec-hunk list omits both. A whole-file `+simd` region rescues `+nosimd` but never `-mgeneral-regs-only`. | FIX-NOW: choose (a) spec text "armv8-a SIMD-on needs a NEON-enabled compile" or (b) a whole-file region, and add the hunks to §7 |

### Speed level

| id | lenses | verified | finding | proposed |
|---|---|---|---|---|
| **MEAS-1** | measurement | HOLDS, re-timed (V10: +13 %, spread < 0.5 %) | At the real scan site `\d{32}`, whole-search find-first on uniform random bytes is 0.639 ns/B (V-body) vs 0.722 (NEON), +13 %; plain text is +12 %. Here the scalar chain's first-byte exit is well predicted, while the NEON block pays its full path. The C6 rule's FLOOR_MIN 0.15 reads this cell as a TIE, so G-3 would pass with a real site 13 % slower. The window site hex32 ties or wins in the same regimes. | FIX-NOW: §6.3/§10 state the rule's power honestly; name `random`/fail0-dominated cells at the scan site as the risk; give the contingent first-byte pre-test a ratio trigger (for example > 1.05 at a real site) |
| **MEAS-2** | measurement | HOLDS (V10) | §13's fail0 "+0.56 ns/call" (1.30 vs 0.74) does not reproduce. Both arms inlined give +0.06; both noinline give equal times (1.25/1.25). The subject's 1.30 equals the noinline floor, so the probe is SUSPECTED of inlining one arm and not the other (its source is in the denied scratch). §3.1, §3.2, §3.4 and §4.4 rest on this harness. | FIX-NOW: re-run the probes in whole-search form or label them DIRECTIONAL in §9; correct the risk number. See C-1 |
| SOUND-1 | soundness | HOLDS (V9) | gcc-16 reloads the bitmap table inside the block loop (12 insns per block, not 10) for K >= 33; clang hoists it. About 8 % at K 1000. The long-K probe numbers time the hoisted shape, not §3.3's text. | DOC (state K 31 fidelity only), or hoist the two table vectors in `__<s>` (cheap); manager's choice |

### Checks red from N2 (site map incomplete)

| id | lenses | verified | finding | proposed |
|---|---|---|---|---|
| **PREM-2 = SLOT-2** | premise, slot | HOLDS by reading (V3) | `check_targets.sh:418` takes the LAST levels.def row as "the widest level, whose target admits every level". With the arm64 row appended, that row is armv8-a, so the x86 host's needs-suffice cell finds no w16/w32 helper and goes red (`make strict` on the dev box). levels.def's ORDER comment and memfn.h's `mf_levels()` "(ascending width)" (public header) become false. A V-only level also has no helper in g2_simd_gen's output. | FIX-NOW: per-host-family `top`; "ascending width within a family"; define needs-suffice for a V-only level |
| **PREM-3** | premise | HOLDS (V3) | `check_targets.sh:362-366` requires admitted >= 1 AND refused >= 1. arm64 has one target and one level, so refused stays 0 forever, and N0's own gate "green on the Mac" is unreachable. | FIX-NOW: N0 names the rule for a one-target family (for example a `+nosimd` negative control) |
| **PREM-9 = SLOT-6 = SLOT-14** | premise, slot | HOLDS, regex probe re-run (V4) | C18 `simd_floor_check.py` enrols armv8-a automatically once it admits a level (:445). It then hits: stamp-shape regexes `__w(\d+)` (:164/165/176), which are blind to Q-2's `q16` stamp; a vw->stamp map across families (:573); `C9_MARCH` with x86 cells only; the PSHUFB -O0 rule; a FLOORS row missing for armv8-a; and the empty-region bad() (PREM-11). The identity gate (`span_vector_identity.py` `__w32` literals), g2_vspan.py, span_pins.py and cards.py hold `__w32` literals as well (3 parse sites + 8 literal sites). Red on every host from N2. The level's width has a second home in the stamp's spelling. | FIX-NOW: N2 lists these; checks read stamps from `mf_levels()`; per-family C9 and -O0 rule; Q-2 is answered with this in view |
| **PREM-8** | premise | HOLDS (V5) | `run_g2_pres.sh` K38-3 coverage requires every kit level to be run by a target in `x86-64-v3 x86-64 generic`. The arm64 level has none (`FAIL: level n16 has no runnable target`). | FIX-NOW: coverage per host family (other-family levels SKIPPED and counted) |
| **PREM-4** | premise | HOLDS (V6) | The axes sweep does NOT compile at the host default. `run_axes.sh` `memfn_top_target` picks x86-64-v3 on every host (arm64 has one target). So §5's "(deny, simd): DIFFER at an arm64 host" is false, the deny is ASSERT_ZERO everywhere, and Q-6 is not a host-family question. `make test-axes` never reaches NEON V. | FIX-NOW: correct §5/Q-6; add an armv8-a SIMD cell as an N2/N3 item, or state that test-axes does not cover NEON |
| **PREM-5 = SLOT-11** | premise, slot | HOLDS for the anchors (V15) | Beyond S3535/S2996: S3515, S3534 (`vs_head(...)`) and S3526 (the flush-last `kit_out`) anchor window_vform.c lines that a NEON writer would duplicate (SAB_COUNT 1, so STALE) or that would sit in a shared writer and then plant at both levels. S3534's AFTER re-opens the bracket that §4.2 moves out. C4 allowlist rows (`c4_allowlist.tsv`, floor) are owed for new rows naming the level or armv8-a. The span loop, flush-last and K >= 16 refusal are ONE fact for both algorithms (slot). | FIX-NOW: state the writer shape (recommended: a shared `vs_span_fn` with per-algorithm `_b` writers, landed in N1, where it is answer-identical) and list every re-aimed row |
| PREM-10 | premise | HOLDS, mechanism (V7) | `mf_form_hash("span-vector")` folds every instance of the id. A 4th (NEON) instance changes x86 C6's form key with no x86 byte moved, and couples the two architectures that R-48 calls independent. | FIX-NOW: a separate form id for the NEON instance (`span-vector-<s>`), with its own dep |
| SLOT-3 | slot | (quote) | G-4's checkable form does not check G-4. The spelling grep exempts the writers where spellings live. `v[a-z]*q_u8` catches 3 of §3.3's 10 spellings. `grep -c kit_selector vany.c >= 1` passes while vany still writes its own call line. | FIX-NOW (text: rewrite the three greps) |
| PREM-6 | premise | (quote) | The `tables.py` census, the measure R-1 names, blanks `->member` and keys tables by bare name. It cannot see `kit_level(..)->` layout reads (10 today, census 0), and it reports a false `ops_of` cross (two different static tables share the name). | DOC in subject (add the accessor grep across memfn/src beside the census); PLAN: key tables.py by (file, name) |

### Ruling / design

| id | lenses | verified | finding | proposed |
|---|---|---|---|---|
| **SLOT-4** | slot | HOLDS (V11) | D147 add. 8: "SIMD-on forms tuned for aarch64 are not ACCEPTED until Frank admits Mac measurements as verdict-grade for those cells, or an aarch64 Linux box exists." D144 add. 4 (which the subject cites) says the add. 8 rule "still governs". The note neither cites it nor asks, so G-3 cannot be met by any measurement the plan schedules. | FIX-NOW: cite it; add §12 Q-7 to the owner (does R-48 admit Mac bench readings as verdict-grade for NEON V's cells?) |
| SLOT-5 | slot | PARTLY (V12: the quotes hold; "same change" is unit or build go, not fixed by the text) | R-48 CONSTRAINTS: "The measurement card ships in the same change." The owner's standing card rule says the same. §11 puts the card row, rule file and form-hash instance in N4, two units after N2's byte move. | FIX-NOW (cheap): move the UNMEASURED kit-grid row, `c6n_rule.md` and the form-hash instance into N2, leaving only cards.py's Darwin timing path in N4. Or say that N0..N4 land as one build go |
| SLOT-7 | slot | facts HOLD; conclusion SUSPECTED (V14) | D155 item 7 keys denies by (form, WIDTH). x86's real-site V block is already (V, 16 bytes) with no SIMD-layer deny, so the new deny is really keyed (form, LEVEL). | FIX-NOW (text): state the (form, level) reading and why, or make the row the arch-blind (V, 16) deny; main names it anyway (Q-2) |
| SLOT-8 | slot | main claim HOLDS (V13); paraphrase sub-claim withdrawn (FREEZE DRIFT 1) | N1's three accessors `kit_level_stamp/includes/vw` wrap `mf_level`, a PUBLISHED memfn.h struct returned by `mf_levels()`. After N1, 7 literal `kit_level(..)->` reads plus 2 pointer holders remain in other files. So the accessors encapsulate nothing the header does not export, and they are close to the "refactor to save theoretical work" the owner declines. | manager rules the reading: proposed drop the accessors (D77; R-1 (3) "existing sites fixed when touched" does not force new accessors over a public struct) |
| SLOT-9 | slot | (quote) | §4.3 says it makes H4's choices "here". It then defers the fact columns (`npos`, `vw`, `shift`; mech S815-S817) to the N1 build lane and omits `kit_selector`'s home. B-s2's "later unit" (level choice + block-open + include report) is neither taken nor filed. | FIX-NOW (text) |
| SLOT-10 | slot | (census) | Standing questions: the V level table is the FOURTH dispersed member of "which levels does form F serve, by what writer" (vany `ops_of`, vrun decls, mfind decls), with three different absent-row semantics. SLOT-1 is that family's live bug. The note does not name the family, its general form or the trigger. The k-bounds column is "no narrowing" in both rows, which is built ahead of need (D77). | FIX-NOW (text): name the family, the general form (one (form, level) relation beside levels.def, one absent-row semantics) and the trigger; drop the k-bounds column until a narrowing is measured |
| SLOT-12 | slot | (quote) | ARV-11's lookup has two signatures (`kit_level_c(lv)` in §4.3 and §4.5, `kit_level_c(lv, op)` in §4.6). The op enum is a second hand-kept declaration of the `.def`'s columns. The "(level, width) rule" (width-B block inside level L) has no home that can apply it without reading layout. | FIX-NOW (text) |
| **C-2** (coordinator, FREEZE DRIFT) | - | read | window_split.md §9's new [r206 IFACE-4] bullet (fe541e182) puts per-level bounds in window_span.c's holds + window.h lines. The subject's §4.4 puts them in the V level table and keeps the wrap bounds layer-invariant. | FIX-NOW: reconcile (the subject's floor-rule argument looks the stronger one; then the client bullet needs a correction, which is the kit's doc) |
| **C-1** (coordinator) | - | - | The subject's evidence (§13 probes: bench.c, exh.c, extract.py, gentab.py, emitted.c) lives only in the design lane's scratch, which is denied and uncommitted. The round could not re-run it, and one of its numbers does not reproduce (MEAS-2). | FIX-NOW: commit the probe sources beside the note (a `neon_v/` dir, as `window_split/` is), so the re-check re-runs them |

### Measurement plan (rest)

| id | finding | proposed |
|---|---|---|
| MEAS-3 | §6.3's "risk cell NEAR-MISS" names cells that are N/A or absent at the real sites (window k <= 32 N/A, near-miss-in window-only, short-subject VOID). The fail0-dominated cells are `random`/`miss-heavy`. | FIX-NOW (text) + a failing-depth histogram in the RECORD |
| MEAS-4 | §6.2's arms: H64 changes text + wrapper (two axes); V-body has no A/A; the off-layer arms are identical to the on-layer scalar arms by construction (measured identical); V-N-clang has no stated reference. "Best scalar per cell" is a post-hoc minimum of two noisy medians. | FIX-NOW: one named reference arm (H64) with V-body as a checked A/A; label the off arms as identity checks |
| MEAS-5 | F2-N compares cards.py's build with "the shipped artifact" from the same pcrec and the same function, so it shares a source with what it controls. | FIX-NOW: define the shipped side by the bench's own command line |
| MEAS-6 | D149 labels: B = 16 should be CHOSEN (a measured faster alternative was declined), not DERIVED; §3.1's 14-20 % is pass-regime only (MEASURED, directional). | DOC |
| MEAS-7 (SUSPECTED) | The DARWIN clause catches a launch-level P/E lottery, but not a run whose launches all inherit background QoS (all arms on E-cores, 2-3x slower, A/A ties). | DOC: record QoS / warm-up spin rate in the RECORD header; refuse below a P-core reference |
| MEAS-8 | G2-V's unit check is hard-wired to `__w32` text and fails loudly at arm64 until N3 re-keys it. | NOTED (N3 covers it; see PREM-9) |

### Doc

| id | lenses | finding | proposed |
|---|---|---|---|
| SOUND-4 = PREM-7 = SLOT-13 | all three | §1: `grep -v levels` also drops window_vform.c:164 (true count 22: vany 2, vrun 14, window_vform 6; the quoted split is wrong). `grep -n neon targets.def` prints :94 only; :51 is upper-case `NEON`. | DOC |
| SOUND-3 | soundness | G-2 / §5 "byte-identical" / "restores the base's bytes exactly" hold only modulo the abi mask (N2 bumps abi). §8.3 has the mask right. | DOC |
| PREM-12 | premise | options.def's `span-vector` doc string (printed by `--list-axes`) says "where the SIMD layer admits a 32-byte level", which is untrue at arm64 from N2. | DOC (add to §2/§7) |
| PREM-13 | premise | window_span.c:47-51's comment names `vs_w32_block` (renamed at N1). `WF_VBLK_MAX = 32` becomes a second spelling of the x86 level's vw once B reads vw: delete it (a window.h line removed) or keep a D149 duplicate. | DOC: say which |

## PROBED-AND-HELD (summary; full lists in review/)

- §3 algorithm. Exhaustive: 580 sets x 256 bytes x 16 lanes = 4,751,360 cells, 0 mismatches. Guard-page spans at
  K 16..1000: 8,900,183 cases, 0 mismatches, 0 faults. 15 spliced real artifacts x 400 subjects vs python `re`:
  0 mismatches, also at clang -O2/-O0 and gcc-16 -O0/-O3/-march=native. The harness control (planted `== 0`,
  `K - 8`, `>> 4`) is caught. Minimum witness K 16.
- §3.5 over-read: hand-execution at K 16, 17, 24, 31, 32, 33, 47, 48, 64 and 1000 reads exactly [p, p+K).
- §3.6 endianness: aarch64_be compile output is `ld1` in array order, and clang warns on vector literals. Held by
  compiler output, not execution.
- §3.2 MEASURED-EQUAL (minv vs shrn): 12 whole-search pairs within 1 %.
- Whole-search wins at hex32 window site (eng -23 %, nmi -69 %) and `\d{32}` dlog -13 %.
- §1 "V at arm64 today"; the wrapper at all 6 layers and targets; levels.c admits one family per target; the NO_
  class renumbering reaches no pinned number; ARV-11 does not exist at base. All held.
- Rulings that agree: D207 abi classification (N2 a real bump; narrowing program-only), D94 ritual, D155 item 6 /
  no `#if`, D147 both layers, D144 item 4 (the deny in the same commit), N1 = ARV-6 + ARV-11 as B-s2 fires it.
- Owner quotes: R-48 verbatim. The D204 addendum could not be checked at freeze (see FREEZE NOTE); its later record
  (window_split.md §R2.3 at fe541e182) matches COMMON's quote.

## Recommendations

- A D27 spec-first author (G2-N, §8.2) is already in the design: endorse it. Also give the author the PREM-11 /
  SOUND-2 compile surface (compile the artifact with the caller's flags), because neither G2-V nor G2-N compiles
  under `+nosimd`.
- Re-check of rev 2: one readiness critic per build unit (N0, N1, N2, N3+N4), plus measurement if §6 changes.

## Lessons for the guide (proposed)

1. **"A new row in a table every check iterates."** When a design adds a row to a table that checks enumerate
   (a level, a target, a family), COMMON should assign ONE lens to grep every check that iterates the table
   (`mf_levels()`, levels.def, `kit_target_levels`, `--list-cpu-targets`) and run each check's own enumeration over
   the new row. In this round, 7 of the 30 findings were such checks going red (PREM-2/3/4/8/9, SLOT-6/14), and the
   design listed none of them.
2. **Mechanism-on-this-path for "pcrec writes X".** Any sentence of the form "X is written by the other side of a
   seam" gets traced to the writer's guard. PREM-11 (a header gated on a region the target does not have) was the
   round's top finding, and it was one `if` away.
3. **Probe evidence in scratch is not evidence.** A design whose §13 numbers live only in a lane scratch cannot be
   re-run by the round. Require committed probe sources (C-1/MEAS-2: one number did not reproduce).

## RULING (kit manager, 2026-12-10)

**Verdict accepted: NOT READY.** Rev 2 comes from a fresh design lane (neonvd2), then a short re-check with one readiness critic per build unit (N0, N1, N2, N3+N4), plus measurement if §6 changes. Every FIX-NOW is ruled as proposed. The manager's choices on the open items:
- **PREM-11:** the region-less include path is a pcrec-side site (src/gen/memfn_targets.c). Rev 2 names it in N2's site map, with its class fix: "has a level" instead of "has a region", over the 4 grep sites plus the two check sites. Because the change edits src/gen beyond the abi package, it is filed as a REQUEST to main (a responses.md notice). The rev-2 design states its shape.
- **SLOT-1 = PREM-1:** vany's absent-row semantics is SKIP to the scalar body, never a refusal. The general form under SLOT-10 holds ONE absent-row semantics for the whole family.
- **SOUND-2:** option (a). D147 says the SIMD-on layer "may not execute elsewhere", so an armv8-a SIMD-on artifact needs a NEON-enabled compile. Rev 2 adds the two spec hunks (match_api.md §6.3.10, §10.7) to §7.
- **SLOT-4:** a question for the OWNER, asked directly by the kit manager the same day. See the journal, and Q-7 in rev 2 with the answer when given.
- **SLOT-5:** take the cheap form. The UNMEASURED kit-grid row, c6n_rule.md and the form-hash instance move into N2; only cards.py's Darwin timing path stays in N4.
- **SLOT-7:** state the (form, level) reading and why. The deny name is main's to assign.
- **SLOT-8:** DROP the three accessors. D77, plus D204 add. 1 (3): no new accessor over a public struct just to save later work.
- **SLOT-10:** name the family, its general form (one (form, level) relation beside levels.def, one absent-row semantics) and its trigger. Drop the k-bounds column until a narrowing is measured (D77).
- **SOUND-1:** hoist the two table vectors in `__<s>` (cheap, measured).
- **C-2:** reconcile using the subject's §4.4 (the floor-rule argument). Rev 2 corrects window_split.md §9's IFACE-4 bullet in the same lane. That is kit doc; the lane's branch carries both files.
- **C-1:** commit the §13 probe sources under docs/design/memfn/neon_v/.
- **DOC:** SOUND-3, SOUND-4, PREM-6 (subject text), PREM-12, PREM-13, MEAS-6, MEAS-7, MEAS-8 (NOTED). PREM-6's tables.py (file, name) keying is a PLAN item (kit), trigger: the next D204 census use.
- **Recommendations accepted:** the D27 G2-N author at build, given the PREM-11/SOUND-2 compile surface.
- **Process change 1** (one lens runs every check that enumerates a table the design adds a row to) is proposed to main for pcrec-critic.
