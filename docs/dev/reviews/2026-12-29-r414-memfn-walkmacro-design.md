# Review r414 — memfn-walkmacro-design: walk_vector.md rev 4 (the walk as a macro by default) — RULED (kit manager, 2026-12-29): every proposed disposition ACCEPTED

- **Subject:** `docs/design/memfn/walk_vector.md` REVISION 4, branch lane/memfn-r64rev4, tip 554f8e0a63c9829f64de0ac16c5aae43b0172dfe; the doc was last touched by 0c31380d47d307a392d571c00505a8a651cd11f4 (both re-derived with `git rev-parse` / `git log -1`). Mode: DESIGN.
- **Build commit:** origin/main 3a139fb2d (the branch's cut point). Review tree `worktrees/crit-memfn-walkmacro-design` at 3a139fb2d, `make -j4 CC=gcc-16` rc 0. The local `main` ref (feb75f7a4) is stale; it is an ancestor of origin/main.
- **Rulings in force at the freeze:** D240 and addendum 1 (decisions.md at 3a139fb2d); "R-64: `walk-function-default` ANSWERED" (memfn/docs/requests.md at 3a139fb2d); lane rulings R-1 and R-2 (`docs/dev/lanes/r64rev4_rulings.md`); main's two message rulings (plain-name arguments; parentheses), quoted in COMMON.
- **Evidence re-run before briefing (§3):** `macro_proto.py`, `paren_control.py` and `von_proto.py` were re-run on the review tree. All three outputs are byte-identical to the committed ones (`proto.tsv`, `paren_control.txt`, `von_summary.txt`). Their last lines: "TOTAL 21: tokens differ 21, machine code equal 21" and "TOTAL failures 0". `proto_summary.txt` has no generating command; it was written by hand from `proto.tsv` and agrees with it.
- **Round dir:** `/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-design/`. Critic texts and briefs are in `review/` (filed as `docs/dev/reviews/2026-12-29-r414-memfn-walkmacro-design/`).

## Lenses as run

| lens | model | question | why chosen | result |
|---|---|---|---|---|
| soundness | opus | Applied as written to real artifacts: does the OFF macro keep today's tokens everywhere, and does the ON redefinition stand for the function? (a) name/home/no-`#undef`; (b) hygiene, and the bracket mechanics hand-executed | new emitted mechanism; a claim of answer identity by proof | 1 finding (SOUND-1); 61 rotated-prefix rows and ~40 hand probes held |
| ruling + contract | opus | Does rev 4 do what D240 add. 1, R-64 ANSWERED, R-1, R-2 and main's message rulings say? Is the proposed C18 amendment a sound, narrow contract change? Plus goals, sibling and general form | rulings relied on; a PROPOSED caller-contract change (R-2, D80) | 7 findings; 9 quotes, 0 drift |
| checks | opus | Can each new or changed check and sabotage row fail, and does its witness reach? Owns all plants | 7 rows new or re-aimed, a new lint, a new done-when census | 9 findings (1 suspected) |
| readers | sonnet | Which readers of the artifact text does the macro move, and is §0.7 complete? List re-derived before reading §0.7 | the macro moves text in every walk artifact | 5 findings |
| simulate | sonnet | Over the done-when's own Mac population (u2time's 606 rows), does the macro move machine code anywhere, and does FUNC move where §0.4 says? | the prototype covered 21 of 606 | 0 findings: 605 of 605 equal, 2,420 cells; FUNC's mover set equals U2's in all 4 cells |

Standing questions: **sibling of a family** and **general form + unlocks** went to the ruling lens (RULING-6). Complexity and parallelism lenses were not staffed: rev 4 adds no loop over a size the user controls, and no long runner beyond the census, which §0.4 already sizes. I verified inline (no verifier agent): every CONFIRMED finding that changes text is either a quote/code-reading claim or a one-call repro. The calls are recorded under each finding.

## Findings and proposed dispositions

Severity counts: answer 0; design 8; maintenance/check 4; doc 5.

**No answer-level or speed-level finding.** The macro default held everywhere it was probed:
- tokens and machine code equal to today on 605 of 605 rows × 4 cells (simulate);
- 61 rotated-prefix rows (soundness);
- the 21 prototype rows (re-run).

Every finding is about a CHECK, a CONTRACT text or a U3 mechanism sentence.

### W1 — Bracket B names a `kit_selector` call that nests a bracket (SOUND-1)
- **Lens:** soundness.
- **Status:** CONFIRMED. I read `kit_selector` (`memfn/src/ofsskip.c`): with `top` non-NULL it calls `o->simd_open` and `simd_close` itself. Inside bracket B that trips `pcrec_sb_simd_open`'s "a bracket opened inside another" (`src/core/sb.c`). The critic's harness `soundness/br/br.c` aborts with rc 134 in mode 1. Mode 2 (today's V/FUNC call shape plus a separate redefinition bracket) silently prints a SIMD-off total of 366 against OFF's 176. Only mode 0 meets the design's own claims: `body` = the top level and `top` = NULL, giving 176 = 176.
- **Where:** §0.5 (b) bracket B; §3.4.1; §3.4.4 selector bullet; §9.3. Severity: design (a U3 blocker, or silent size drift). Effort: S.
- **PROPOSED: FIX-NOW.** State the call shape (`kit_selector(<H>wv, <top level>, NULL, …)`, or a no-bracket mode added at H6). Say what `level` and `kit_note_form` read then. Correct "Brackets never nest" so it holds for the named call.

### W2 — §0.4's census can PASS with nothing compared (CHECKS-1, CHECKS-8)
- **Lens:** checks.
- **Status:** CONFIRMED. I read `u2time_census.py` (lane/memfn-r64u2): `cell()` returns `-` (not built) for every row whose `text_moved != 'y'`. With an unread deny (S5665's plant) or a census that builds both arms from one file, every row reads `text_moved n`. The verdict "NEW equals OLD in every row" then holds VACUOUSLY. FUNC is "made from NEW by text" and still moves, so VOID does not fire.
- The token proof has the same hole: its reference is the deny of the same binary.
- The critic also showed that a NEW := OLD slot mix-up prints a clean, non-VOID PASS on the prototype's 21 rows.
- **Where:** §0.4; §6 U2' "the two PROOFS"; S5665's nets. Severity: design (a done-when that can pass vacuously). Effort: S.
- **PROPOSED: FIX-NOW.** Add a counted floor on `text_moved == y`, VOID below it (U2's own count: Mac 605 of 606, x86 617). Compare FUNC on exactly NEW's rows, fed THROUGH NEW's build slot, or assert per row that NEW's source holds `_WV(` and OLD's does not. Name in the verdict line the binary's sha that the wrap identity check passed. Add the census floor as a net of S5665.

### W3 — The VOID rule is a COUNT, where the prediction is a SET (CHECKS-2)
- **Lens:** checks. The simulate lens supplied the evidence.
- **Status:** CONFIRMED by text. §0.4 says "at least the rows U2's census saw move" and then gives only counts. A FUNC arm that moves 99 OTHER rows, or every row, passes. Both `dis()` helpers cut only the leading address, so branch-target operands such as `<_rx__search+0x34>` survive normalisation and could inflate movers.
- On the Mac the simulate lens measured FUNC's mover set EQUAL to U2's `code_moved` set: gcc-16 -O2/-O3 99, clang -O2/-O3 12, with 0 rows on either side only. So the set test is both feasible and passing.
- **Where:** §0.4 Verdict. Severity: design. Effort: S.
- **PROPOSED: FIX-NOW.** Per cell, FUNC's mover set equals U2's, joined by id. State a rule for rows whose OLD text moved between U2's base and the U2' tip (list them and exclude them by id). Note that the x86 U2 cells are gcc-15.2.0 / clang-21.1.8.

### W4 — The amended exclusivity lint WIDENS `#include` (RULING-1)
- **Lens:** ruling.
- **Status:** CONFIRMED. Today's C18 docstring at 3a139fb2d admits only "`#include <H>` for an ADMITTED" level's header. §0.5 item 1 (`^#include <[A-Za-z0-9_./]+>$`, "as today") and `excl()` drop that condition. In the critic's probe, an inserted `#include <stdio.h>` gives no red.
- **Where:** §0.5, contract amendment item 1. Severity: design (contract). Effort: XS.
- **PROPOSED: FIX-NOW.** Add the clause "for an admitted level's header, as today", and make `excl()` agree.

### W5 — How a preprocessor line is FOUND is unstated; `excl()` uses `startswith('#')` (RULING-2, CHECKS-4)
- **Lenses:** ruling and checks, independently.
- **Status:** CONFIRMED. I quoted `excl()` (von_proto.py). Today's C18 detector is `^\s*#` (simd_floor_check.py, the EXCLUSIVITY loop).
- An S5674 indented by four spaces passes `excl()` clean on 3 of 3 sites. It compiles, its code moves, its answers are 0 of 2,557,206 changed: exactly S5674's lint-only class, and missed. An indented `#if 0`/`#endif` also passes.
- So T3's "red 3 of 3" is evidence for a weaker rule than the text. The paragraph that U3 must write "from this paragraph" names the admitted shapes but no detector.
- **Where:** §0.5; §0.9 T3; §6 S5674. Severity: design (check). Effort: XS.
- **PROPOSED: FIX-NOW.** State that the detector is today's (`^\s*#`, over every inserted line). Add an indented variant to S5674 (or to the lint's in-script controls). Fix `excl()` and re-run T3.

### W6 — The "grep-able pattern" is malformed, and narrowness is per name, not per site (RULING-3, CHECKS-5)
- **Lenses:** ruling and checks.
- **Status:** CONFIRMED.
- **The pattern.** §0.5 item 2 uses `\1` both for the name and for P1. Its `\3` is P2 by group count, and `\1'`/`\2'`/`\3'` are undefined notation. The code is self-consistent, but text and code differ, and R-2 asked for a grep-able pattern.
- **Narrowness.** The rule admits the pair for ANY walk name that OFF defines, anywhere in the insertion: a second site's name, or the pair written twice. This is harmless while each artifact has one site per prefix (§0.1), but it is not R-2's "THIS site's own".
- **Witness reach.** S5673's witness (`RX_MF9_WV`) tests only "the name is defined in OFF". The mutation matrix (`checks/excl_mut.out`) shows that 7 of `excl()`'s 8 clauses have no row reaching them. One of them is the `$` anchor: the near-miss N3extra (`...; rx_mf1_c++`) is lint-silent if answers are not run.
- **Where:** §0.5; §6 S5673/S5674. Severity: doc (pattern) and design (narrowness, witnesses). Effort: S.
- **PROPOSED: FIX-NOW** for the pattern: rewrite it with named groups, and restate S5673 as "a name OFF does not define". **DOC** for the rest: state that the rule is safe per name (each name maps to its own stem and cursor) or tie it to the site, and say which clauses are over-strict (non-consecutive pair, renamed parameters: same machine code). **PLAN (U3):** a plant on the `$` anchor and one on the stem, with ids from main.

### W7 — The leg (b)/(c) exceptions are stated as results, not as a rule a check can apply narrowly (RULING-5, CHECKS-7)
- **Lenses:** ruling (CONFIRMED by reading the code) and checks (SUSPECTED consequence).
- Today leg (c) reds every selector that replaces no floor call. That message is S5658's first net.
- If U3 exempts the walk selector BY NAME, then S5658 (a level admitted at OFF) loses that net and rests on `simd_guarded_check.py` PLAIN alone.
- Leg (b) must compare the deleted preprocessed line with the OFF body substituted by the call. Otherwise another edit can hide on that long line.
- **Where:** §0.5 legs (b), (c); §6 S5658; §9.4's U3 row. Severity: design (contract). Effort: S.
- **PROPOSED: FIX-NOW.** (c) exempts only a selector `<stem>wv` that is WHOLLY inserted by the line diff AND named by an admitted pair. (b) admits exactly the substitution. Re-read S5658's row for rev 4. One plant each at U3 (ids from main).

### W8 — The U3 spec hunk list misses tuning §2.43¶4 and names the wrong match_api paragraph (RULING-4)
- **Lens:** ruling.
- **Status:** CONFIRMED. I grepped tuning.md at 3a139fb2d: §2.43¶4 states C18 to callers as "... one replaced call per SIMD function, ... and no other directive". Both halves become false at a walk site under (P).
- match_api §6.3.10¶14 is the `<PREFIX>_TARGETS` definition. The accounting sentence is ¶8 (and the target text ¶15).
- **Where:** §0.5; §9.3; §9.4. Severity: doc (contract scope; D80). Effort: S.
- **PROPOSED: FIX-NOW** (text). List tuning §2.43¶4, and match_api ¶8 (and/or ¶15) in place of ¶14. Qualify limits §8.3¶1's "per SIMD function".

### W9 — A stamp reader the design lacks goes RED at U2' (READERS-1)
- **Lens:** readers.
- **Status:** CONFIRMED. I read `tests/codegen/run_facts_checks.sh` §5 [facts-decisions]: it greps `^#define (RX_|PCREC_FEATURE_)…`, strips `(…)` from the name, exempts only the hand list MACHINERY, and `cmp`s the rest against `--emit-facts` decisions. The macro line becomes a stamp row with no decisions row.
- Its witness `/user|/users` holds a walk site: `build/pcrec -p rx … | grep -c rx_mf1_c++` → 1. So `make test` goes red at U2' on 2 of its 8 witnesses.
- §0.1's "every reader … requires a space or a value after the name" is false for this reader. The design's own quoted grep does not print it.
- **Where:** §0.1; §0.7. Severity: maintenance (a gate goes red). Effort: S.
- **PROPOSED: FIX-NOW.** Add a §0.7 row: exempt the walk macro by PATTERN (`_MF[0-9]+_WV`, or every function-like define), never by a hand list, since handles are unbounded. Correct §0.1's sentence.

### W10 — Further unlisted readers; §0.1's claim is not universal (READERS-2, READERS-5a)
- **Lens:** readers.
- **Status:** CONFIRMED.
- `tests/partlayout/run_partlayout.py` §6 NEUTRAL takes every `#define RX_` line. Measured benign: on 46 walk sites, the walk text is equal under all four layout controls.
- `tests/captures/split_check.py` takes any name. Benign: it reads no window search.
- Neither is in §0.7.
- **PROPOSED: DOC.** List both with "how it moves: none". Restate §0.1 as "readers that enumerate by name PATTERN are unmoved; readers that enumerate by PREFIX are listed".

### W11 — The `byte-table` deny sentences become false (READERS-3)
- **Lens:** readers.
- **Status:** CONFIRMED by grep at 3a139fb2d. registry.md §6¶8a's `byte-table` row and tuning.md §2.65¶4 say "the artifact's bytes are those of the build before the row". At U2' every walk site carries the macro, `--memfn=no-byte-table` included.
- §9.2 amends only `span-vector`'s two sentences of the same class: 4 places by the grep, 2 covered.
- **PROPOSED: FIX-NOW** (D80: a spec hunk in the same change). Add both sentences to the U2' hunk list ("the walk macro aside").

### W12 — `tests/ci/cloud_mech_shards.tsv` is missing from §0.7/§9.4 (READERS-4)
- **Lens:** readers.
- **Status:** CONFIRMED. `make cloud-check`'s population check requires a shard line for every sabotage file. U2' withdraws S5666's file and adds two rows.
- **PROPOSED: DOC.** Name it; the build would find it.

### W13 — The argument rule's clauses are unwitnessed and masked by the literal shape; §3.4.6 contradicts rule A1 (CHECKS-3, CHECKS-9)
- **Lens:** checks.
- **Status:** CONFIRMED (plants on 21 sites; `checks/argrule.py`, `checks/shape.py`).
- **Mutations.** Deleting any one clause leaves both S5671 and S5672 red. A2 is implied by A1 plus C syntax.
- **Masking.** §6/§0.7 item 2 spell the declared shape with the literal use `(<H>s, <H>n, <H>c)`. That shape alone reds S5671, S5672, A3, A4, and even harmless consistent renames. So "S5672 … only the argument rule can see it" is false inside `wrap_shape_check.py`.
- **Contradiction.** §3.4.6's "E-stmt can name it with its own names under §0.2's rule" contradicts A1, which forbids any other names.
- Main's rule 1 IS checked, by the literal shape.
- **Where:** §0.2; §3.4.6; §6 S5671/S5672; §0.7 item 2. Severity: design/maintenance. Effort: S.
- **PROPOSED: FIX-NOW** (text). Choose one:
  - (i) the literal shape IS the check of main's rule, and A2-A4 are stated as its consequences; or
  - (ii) the rule is a separate leg judged ALONE, and S5672 must red with the rule's own message (V_O0_CONTROL's precedent).
  Either way, correct §3.4.6: E-stmt needs its own define, or A1 is restated per caller.

### W14 — S5666's nets are misstated (CHECKS-6)
- **Lens:** checks.
- **Status:** CONFIRMED. The plant reds the amended lint 3 of 3 AND moves answers (212,053 / 1,559,280 / 866,432 of 2,557,206). With simdfloor in its suites, the lint detects it, and the answers/G2 net it claims is never shown to reach.
- **PROPOSED: DOC.** Name the lint as its first net, or keep SAB_SUITES to the answer suites. State which.

### W15 — The macro's sibling family is not named (RULING-6)
- **Lens:** ruling.
- **Status:** CONFIRMED by grep. `src/gen/emit_vm.c` emits function-like `<UP>_TRAIL/_SET/_PUSH/…`, `#undef`s where it redefines, and gives `<UP>_TIER_NOTE()` two definitions.
- Rev 4 matches that practice but argues from stamps and D143 only. The family is the general form's home for E-stmt and the other search steps (§3.4.6, §3.7 row 61).
- **PROPOSED: DOC.** One paragraph in §0.1: name the family, why the walk departs from its house shape (token identity, §0.3), and that its §0.2 rule is the one future callers inherit.

### W16 — U2''s deny caller line names mechanism (RULING-7)
- **Lens:** ruling.
- **Status:** CONFIRMED by text. "Written as a named macro at file scope" is mechanism (D174). At U2' the caller-visible effects are the text bytes and the size cap edge (tuning §2.43¶3c's rung 4b), which carries the public row on its own (D195 / D212 add. 3). Rev 4 instead justifies it by U3 (D77).
- **PROPOSED: DOC.** Word the caller line by its effect (size, the cap edge). Give the cap edge as the U2' reason for a public deny.

### W17 — "+89 bytes a site" holds only for one-digit handles (READERS-5b)
- **Lens:** readers.
- **Status:** CONFIRMED by closed form, re-measured on 5 artifacts: 89 for handles 1-9 at a two-byte prefix, 97 for handles 10-99, +1 if the sink adds a blank line.
- **PROPOSED: DOC.**

### Notes (no finding)
- **N1 (checks).** At U3 an ON artifact holds TWO `#define <UP>_MF<h>_WV` lines. §0.7 item 6's `wv_body` and item 7's awk must take the FIRST. DOC, a sentence.
- **N2 (soundness).** §0.1 item 3 / §0.7 item 10's `#undef` at an inline-C segment block has an expected population of **0** at 3a139fb2d. No VM or inline-C artifact holds a walk site (12 probes; inline C forces the VM). The unit's sweep should report 0, not "counted".

## PROBED-AND-HELD (consolidated; per-lens detail in `review/`)
- **Macro default, machine code (simulate):** u2time's 606 rows; 605 have a walk site, and the 1 decline is n0528, which has none (its population row says `walks 0`).
  - tokens off vs mac: gcc-16 605/605, clang 605/605;
  - machine code: gcc-16 -O2/-O3 and clang -O2/-O3 605/605 each, i.e. **2,420 cells, 0 movers**;
  - FUNC movers 99/99/12/12, set-equal to U2's `mac_census.tsv`.
  - x86 cells not run (no x86 toolchain on this Mac).
- **Rotated prefixes (soundness):** `rx`, `Ab9_`, `_q`, `z1`, `LongPrefix_With_Caps9`, a third of rows at armv8-a: tokens equal 61/61 at gcc-16 and clang.
  - name uniqueness held (one walk piece per artifact over ~100 artifacts; no collision class beyond pre-existing case-folded prefixes);
  - the `\x01q` → `\x01Q` placeholder path and `code_undef_live`'s function-like handling held by reading;
  - hygiene held over 82 pieces (only `<H>s/n/c/k/st` read);
  - brackets hand-executed through libpcrec at the design's intended shape: SIMD-off total = OFF exactly.
- **Rulings (ruling):** 9 owner/main quotes word for word, 0 drift. Every clause of D240 add. 1 and R-64 ANSWERED is answered; R-1 is met; R-2's other clauses are met; both message rulings are met; D207 "program text, no abi" agrees with main's explicit ANSWERED line; there is no `#if` (D155 Q-R9-10); the goal ranking is applied.
- **Plants (checks):**
  - S5671 is SILENT-MOVE 21/21, with answers moving;
  - S5672 keeps machine code and answers the same, 21/21;
  - S5673 and S5674 are red 3/3 at column 0;
  - S5665's re-aimed REACH discriminates (`_WV(` appears in 0 of 24 of today's artifacts and twice in each mac.c);
  - S5667's re-aimed REACH holds;
  - U2's x86 and Mac counts as cited are recounted equal.
- **Readers (readers):** the re-derived list (≈30 readers in 9 classes) matches §0.7 except W9-W12.
  - sabotage-row census "2 + 3 + 2 new" held;
  - the "no pcrec macro named `_MF<digits>`" grep held;
  - +89 re-measured on 5 of 5.

## By-id completeness

| critic id | draft item | disposition |
|---|---|---|
| SOUND-1 | W1 | FIX-NOW |
| RULING-1 | W4 | FIX-NOW |
| RULING-2 | W5 | FIX-NOW |
| RULING-3 | W6 | FIX-NOW (pattern, S5673 text) / DOC / PLAN (U3 plants) |
| RULING-4 | W8 | FIX-NOW |
| RULING-5 | W7 | FIX-NOW |
| RULING-6 | W15 | DOC |
| RULING-7 | W16 | DOC |
| CHECKS-1 | W2 | FIX-NOW |
| CHECKS-2 | W3 | FIX-NOW |
| CHECKS-3 | W13 | FIX-NOW |
| CHECKS-4 | W5 | FIX-NOW |
| CHECKS-5 | W6 | as W6 |
| CHECKS-6 | W14 | DOC |
| CHECKS-7 (suspected) | W7 | FIX-NOW (with W7) |
| CHECKS-8 | W2 | FIX-NOW |
| CHECKS-9 | W13 | FIX-NOW |
| READERS-1 | W9 | FIX-NOW |
| READERS-2 | W10 | DOC |
| READERS-3 | W11 | FIX-NOW |
| READERS-4 | W12 | DOC |
| READERS-5 | W10 (a), W17 (b), held (c) | DOC |
| simulate | (none; held) | — |
| soundness notes | N1 (checks caveat), N2 | DOC |

Count by disposition, over the 17 consolidated items W1-W17:

| disposition | count | items |
|---|---|---|
| FIX-NOW | 11 | W1-W9, W11, W13 (W6 also carries DOC and PLAN parts) |
| DOC | 6 | W10, W12, W14-W17 (plus notes N1, N2) |
| PLAN | 1 part | W6's U3 plants |
| REJECTED | 0 | — |

Every FIX-NOW is a text change to rev 4 (and to the prototype's `excl()` for W4/W5). None moves bytes or needs new evidence beyond re-running T3.

**Readiness, the coordinator's reading:**
- **U2' (the macro default): READY WITH LISTED TEXT FIXES** — W2, W3, W9, W11, W13, plus the DOC items.
- **U3's contract amendment: NOT YET READY** — W1, W4-W8 first.

## FREEZE DRIFT
- None. At hand-back, `git fetch origin`: origin/main is still 3a139fb2d, and decisions.md, plan.md and requests.md are unchanged since the freeze. The subject branch tip is still 554f8e0a6. The lane's rulings file is unchanged (md5 equal to the round's copy). Code `src cli lib memfn/src tests` between the build commit and origin/main: no diff.

## FREEZE NOTES
- **FN1:** R-1 and R-2's record is `docs/dev/lanes/r64rev4_rulings.md` in worktrees/r64rev4. It is GITIGNORED by house rule (`.gitignore`: `docs/dev/lanes/*_rulings.md`), so no commit holds it. The round reviewed a frozen copy (md5 be4369cf…). Their durable home is the kit's ledger, which was denied to the round.
- **FN2:** main's two message rulings (plain-name arguments; parentheses) have no readable record. They were quoted to critics from the launcher's brief.
- **FN3:** the launcher placed the cause verdict on lane/memfn-r64u2. It is on `origin/lane/u2cause-x86` (bad2c5878), and was read from there.
- **FN4:** the local `main` ref (feb75f7a4) is 2,588 commits behind origin/main. The round used origin/main.
- **FN5:** no x86 toolchain on this Mac. Every x86 cell of §0.4 (gcc 15.2, clang 21.1) is unexercised by this round, as the design itself says.

## Lessons for the guide (proposed)
- When a design names a SHARED WRITER called inside a new bracket (or any wrapper with its own side effects), the soundness brief should include hand-executing that writer's body inside the new context. SOUND-1 was found only because the brief asked for literal hand-execution of the bracket sequence through pcrec's own StrBuf.
- When a design writes a lint "as code" in its evidence and tells the build to write it "from this paragraph, not from that file", the checks lens should diff the evidence code's line DETECTOR (how it finds the lines it judges) against the existing check's detector, and not only its admitted patterns. Two lenses found W5 independently.
- A done-when census whose tool gates rows on a text-moved column needs a counted floor on that column. Otherwise an unread deny makes it vacuous (W2). This is K35's population rule applied to a census.

## Rulings (kit manager, 2026-12-29)

**Every proposed disposition is ACCEPTED as written:** W1-W9, W11 and W13 are FIX-NOW; W10, W12 and W14-W17 are DOC; W6's two U3 plants are PLAN. Nothing is rejected.
- **Verdict: REVISE (rev 4.1), then U2' builds.** There is no answer-level or speed-level finding; the macro default held on 605 of 605 rows × 4 Mac cells.
- **W4-W8 touch the C18 amendment.** Main accepted it (option P, 12-29) on the condition that any r414 finding against it comes back to main, so the kit sends main W4-W8 with the fix shapes before rev 4.1 lands. They change the amendment's WORDING and its checks, not its scope: the pair stays the only admitted shape, and W4 narrows `#include` back to today's.
- **Main's rulings after the freeze, folded into the fix lane:**
  - the C18 amendment ACCEPTED, as (P), landing with U3 with its spec hunks; plus one plant where the pair stands inside a function body, which leg (d) must catch;
  - sabotage ids S5890 and S5891 (argument shape) and S5892 and S5893 (C18 lint), replacing the placeholders S5671-S5674;
  - x86 gcc 15.2 and clang 21 join the census at the code step, on the same rows.
  These arrived during the round and were kept from the coordinator. They are FREEZE DRIFT, mapped here: they settle nothing a finding raised. The extra plant joins W5-W7's plant list. W6's and W7's U3 plants still need ids from main.
- **FREEZE NOTE answered:** main's two message rulings (plain-name arguments; parentheses) are recorded in memfn/docs/journal.md (12-29 ~10:30). Rev 4.1 cites them there.
