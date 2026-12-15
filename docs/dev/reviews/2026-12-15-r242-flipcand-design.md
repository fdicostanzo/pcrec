# Review r242: flipcand design (DESIGN mode), 2026-12-15

DRAFT by the r242 coordinator. Every disposition is PROPOSED; the manager rules them.

## Subject

- Design: docs/design/dfa_engine/flipcand_design.md rev 1 (PROPOSED), commit 9a46a5f24 (branch lane/flipdes1, head
  de29f3e87 adds only the lane report). [FLIP-LOSSES] (b), the landmark-context FILTER (LC), and pcrec's side of (E),
  the class-run skip from seed states (R-54's first consumer), plus RM-5 and the M2.1 stay-skip delegation.
- Accepted architecture note: flipcand_arch.md rev 3 (r235, r237). Client: the kit's spans_arch.md rev 3, d4bf8bb0a
  (ACCEPTED by the kit). Seam rulings: D211.
- Build tree: main 5db3bfe8b. The design's T (921f1eac6) is code-identical to it (empty `git diff --stat` over src lib
  cli memfn tests scripts). Rulings frozen at d29d4d37f (inside 5db3bfe8b).
- FREEZE DRIFT at hand-back: main moved to bc1e010bd (r240 and r241 review filings only). No change under src, cli,
  lib, memfn/src or tests, and none in decisions.md or plan.md. The kit's note is unchanged at d4bf8bb0a. No drift.
- FREEZE NOTE: the round dir named in the launch (`crit-flipcand/`) held r237's arch-round files, so this round ran
  in `crit-flipcand-design/` (main was told at the start). The `flip-recovery-shape` quote's only record is the
  journal, which this round could not read. The ruling lens relied on r235/r237's check of it (RULING-13).

## Overall verdict

The design is NOT READY as a whole. The pcrec units RM-5, RM-1 and pcrec's half of the E wiring are READY WITH LISTED
TEXT FIXES. The (b)1 and (b)2 units are NOT READY. There is one answer-level gap and one design gap, both in LC's
definition (F1, F2). The seam and record items (F3-F7) should be settled in rev 2. A sized re-check should follow:
soundness and readiness on (b), plus the ruling lens for F3/F5.

## Lenses as run

| lens | model | one question | why chosen | wall time |
|---|---|---|---|---|
| sound | opus | Is LC, computed by H1's rule as written, true for every match libpcre2 returns, and does filtering PRE hits by it keep every answer at every consumer (fact drills + SPLICE into the real emitted rx.c)? | claim of answer identity by proof; the spike's one-byte rule was wrong | 11 min |
| ready | opus | Per pcrec build unit: do the cites hold at 5db3bfe8b, is the unit complete (readers by symbol and role), separable, and abi-consistent? It also owns the round's plants (sabotage reach) | last check before a build go | 9 min |
| estate | opus | Are the (E) section's premises true of today's code and the 555 machines (the seed fact; the claim that RM-1 reproduces today's selection; C-T1/C-T5)? | a new mechanism resting on stated premises; simulate the selection | 7 min |
| ruling | opus | Does the design agree with the accepted arch note, the kit's client note, and every ruling it relies on? Plus the goals, sibling-of-a-family and general-form+unlocks questions | rulings relied on (D211, D186, D168 add. 4, owner 12-15) and the design-vs-arch check | 10 min |
| meas | sonnet | Can the census, the per-regime plan and the frozen verdict rule produce a trustworthy verdict as written? | a measured quantity with a frozen rule (no timing was allowed tonight) | 2 min |

There were 5 critics, all launched in one message. All 5 findings files reached CRITIC COMPLETE and lanecheck DONE.
All 5 final replies were lost, which is expected. No critic reported reading a denied file. Compiles: about 150 of
the 1,500 budget. No timing was run.

## Which lens caught what

- Answer level: sound (F1, F2). ready found F1's member-byte half on its own, from the code (READY-7).
- Two lenses found the same unit-identity defect, from two sides: ready (READY-1) and ruling (RULING-1/-5) (F3).
- Seam and record: ruling (F5, F6, F7, F9-record).
- Premises: estate (F4, and the RM-1 identity HOLDS, with a coverage gap: F12).
- Measurement: meas (F8, F13, F14), with ruling on the x1.010 floor.
- Check adequacy: ready (F10, F11, F15, F16, F17).

## Findings, consolidated, with PROPOSED dispositions

### F1: LC is defined for ONE pattern position, but the PRE hit can stand for several positions, and which entry is the landmark is only known after the kit's reply (answer). SOUND-1, READY-7. PROPOSED: FIX-NOW (rev 2, before the (b)1 go)

- SOUND-1, CONFIRMED in the real artifact and verified by the coordinator. `(?<=ab)d|xd` has REQ_BYTE 100 and handoff
  K 1, with req_pieces `1:[100]|2:[120][100]`. `(?<=foo)bar|baz` (a population member) has RUN `626172/fffff7`. H1
  says "Let P be the landmark's pattern position". That reading, applied to one branch, deletes matches:
  - libpcre2 matches "xd" at 0-2 and "baz" at 0-3.
  - The spliced one-branch LC gave 97,453, 24,453 and 5,632 diffs on the three witnesses. The unspliced controls
    gave 0.
  - The UNION reading (per-offset union over every position the hit can stand for, keep a position only if every
    one constrains it) gave 0 claim violations and 0 splice diffs.
  - H2's true-world bullet is the step that breaks.
- READY-7, CONFIRMED by a code read; the coordinator read emit_dfa.c 10190-10206. `req_landmark_k` says "the fact
  is derived before the kit replies, so it cannot know the decline". Where the kit declines the run, the landmark is
  the HEAD MEMBER, which the reply picks. A member is a BYTE, so it can sit at several pattern positions; K is
  `req_set_maxoff[b]`, the max over them. `req_pres_spans` runs before the ask.
- Fix shape:
  - State LC on EVERY presence entry, each relative to its own entry: the run at position 0; a member byte as the
    union over that byte's pattern positions. Use the alternation/union rule with keep-only-if-all.
  - KR-1 (3) then reduces to "check the context of the entry you pick".
  - C-b1 counts per entry.
  - T-WIN adds `(?<=ab)d|xd`, `(?<=ab)d|(?<=cd)d` and `(?<=foo)bar|baz`, plus a sabotage row `lc-one-branch`.
  - Name the mechanism LC relies on: `rr_alt`'s common-tail guard is sound but cannot see branch 2's consumed `x`.

### F2: the gap-union row covers only a gap LEFT of P. A variable-width piece between P and a lookbehind cursor on its RIGHT leaves the item's offset undefined (answer under the natural reading). SOUND-2. PROPOSED: FIX-NOW (rev 2, the (b)2 unit)

- CONFIRMED in the real artifact. `dx?(?<=ad|zdx)` has REQ_BYTE `d` and K 0. libpcre2 matches "zdx" at 1-3
  (coordinator-verified).
  - Taking the cursor at the minimum width gives (-1 {a}). That has 1,648 claim violations and 19,954 splice diffs.
  - The true LC is (-1 {a,z}), with 0 diffs.
- Fix: say the gap row applies on BOTH sides of P (the union over widths, keep-only-if-all), or that such an item is
  not read. Add the witness to T-WIN.

### F3: "RM-1" names two different units (arch: the seed-image iterator, pcrec, byte-identical; kit: the M2.1 delegation), and the design fuses them (design). READY-1, RULING-1, RULING-5. PROPOSED: FIX-NOW (text)

- Both of D211's uses of "RM-1" mean the KIT's RM-1:
  - DIS-5's "rides RM-1".
  - Row 52's "else fires at RM-1".
- As written, pcrec's "byte-identical" unit 2 carries an `MF_SITE_ABI` seam event. The seed-image accessor would
  also land ahead of its first reader, which is the seed value at unit 6 (D77).
- RULING-5: "the SEED fact" and the walker kind's `forward-seed` value are one fact stated twice (G4, D187). Under
  D211 DIS-5 (i)'s per-reader booking, read per value as spans_arch.md does, the seed value is booked to unit 6.
- Fix:
  - Qualify every RM-1 ("arch RM-1, seed image" vs "kit RM-1, M2.1 delegation").
  - Put the walker-kind field and `MF_SITE_ABI` only on the kit line.
  - Move the accessor to unit 6.
  - Make the seed a value of the walker kind, and drop KR-2 item (2) as a separate fact.
  - State the event class of adding that value.

### F4: the SEED FACT's reading "reached only by a seed, so it holds look-behind context only" is false (design; speed risk). ESTATE-1. PROPOSED: FIX-NOW (text + C-E1)

- CONFIRMED. The coordinator re-ran estate/py/a_seed.py and it reproduces.
  - Of 1,424 forward non-s0 seed states, 1,403 are NEXT targets of other states and 1,396 are reachable from s0.
  - All 21 seed states that stay on 32 or more bytes are NEXT targets.
  - The C28 witnesses are entered from s0, for example `(?<=[^a])x` state 1 on 127 bytes.
- So membership does not separate C28 from [OPT-3-RUNEND]'s self-loops, which are the D13 hazard. Answer risk: none
  (the exclusions still hold). Risk: the D186 row's condition is a fact that does not mean what the row needs.
- Fix:
  - Drop the gloss, or define the fact the reading needs ("no NEXT predecessor", which covers about 21 of 1,424
    forward seed states and almost none of C28).
  - C-E1 counts runs per ENTRY kind (seed entry vs NEXT entry).

### F5: LC IS the lookbehind item's second reader (D168 add. 4), so RM-7 fires. The design overturns the ACCEPTED arch note's call by relabelling it (design / record). RULING-3. PROPOSED: FIX-NOW (take the arch note's reading: RM-7 rides first, separable, no-mover), unless the manager rules the re-reading

- D168 add. 4's words name the readers: "the kit's presence run span" and "D172's window site". The design itself
  says "This is that reader" to use add. 4's superset licence, then says "not the item" to skip the desc.c move.
- The arch note's S15 and its seams row say "under branch B ... gen reads the ITEM, the second reader (RM-7)".
- The design also takes the stored-fact half (a new PF_FACT row) that add. 4 withholds "until a second reader
  exists".
- H1 must also say whether the gap union is the ITEM's superset form or a run-walk relaxation outside the item.

### F6: on a RUN landmark the design states TWO spans (the context at -w plus the run at 0), where `context-producer-home` and the accepted arch note state ONE ("foobar" at -3) (design / seam). RULING-6. PROPOSED: FIX-NOW (an argued paragraph, or the one-span form)

- There may be good reasons for two spans: the RUN's `omin` rule is a separate fact, and COVER's -1 side span is a
  precedent (RULING-8). The design argues neither, against the owner's record or against D191 item 3 ("one run
  value").
- KR-1 should also ask which shape the kit's run recognizer and `kit_pres_picks` take.

### F7: union (hull) positions cross the seam with no exactness mark (design / seam; a latent answer risk for any later non-filter reader). RULING-7 and its addendum. PROPOSED: FIX-NOW (KR-1 states which positions are exact and which are hull)

- The records that require the mark:
  - D168: "marked NOT exact: usable ... by a search filter, never by a proof".
  - D161 add. 16: exactness per prefix.
  - The arch H7/seams text: "a union marked not exact".
  - D198 (a): the owner's exact vs hull spans.
- VERIFY NO makes the mark answer-safe today. The first proof reader ([MATCH-KNOWN]) would misread a union.

### F8: the frozen VERDICT RULE is not total, and its x1.010 instructions floor has no record (design / owner-facing). MEAS-1, MEAS-2, RULING-4 (last bullet). PROPOSED: FIX-NOW before any data (D206 add. 4: freeze before data)

- The rule has no verdict for these outcomes:
  - "No loss and no recovered cell": no "recovered" threshold is stated.
  - Two clusters in one cell (bimodal): no statistic is named. D206 add. 4's row is median plus a TWIN-IQR conjunct,
    which the design drops.
  - A cell that wins on cycles but loses on instructions: the two-metric "or" reading contradicts "never mixed".
  - A cell whose A/A spread is above x1.044.
  - A SIMD-layer loss.
- x1.010 appears in no D-row. On deterministic instructions it reads as "adds no instructions anywhere", which is
  stricter than `flip-recovery-bar` ("no regime slower beyond noise"). That threshold is the owner's to rule, or it
  needs a derivation.
- Fix: a 4-way outcome table (LOSE / PASS / NEUTRAL / UNDECIDED), the statistic, the metric for each cell kind, an
  A/A rerun rule, and x1.010 cited or put to the owner.

### F9: the goals rank G2 (recover) above G3 (no regime slower), which inverts architecture.md's GATE. G4's measure points at a "deleted list" the design lacks (doc / design). RULING-4. PROPOSED: FIX-NOW (text)

- Fix the ranking as G1 = G3 (the gate) > G2 > G4.
- Add a "What is deleted" section. D211 DIS-3 now KEEPS `pick_skip_states`, so only the 192 rule leaves pcrec.

### F10: arch RM-1's per-joiner plants are promised but not named, and the joiners carry no anchor (maintenance; a gate blind by construction). READY-2, RULING-12 (a). PROPOSED: FIX-NOW (text: three named rows plus the iterator's ORDER, which is atom-major with `s1g` interleaved)

- Precondition (8) never fires on a valid compile. Its plant must be REACH-only or a dropped-row plant against
  another witness; say which.

### F11: RM-1 moves two EXISTING rows of tests/core/start_readers.tsv that the design does not list (make test red at the first build). READY-3. PROPOSED: FIX-NOW (text)

- The two rows: `unanch_start ... +pcrec_dfa_seed_rows` and `dfa_form_derive EMIT s0,s1g`.
- Also add one row per new reader function, and say whether the accessor joins SEED_FACTS.
- The arch note's "touched at its skip-selection call only" for `dfa_form_derive` is wrong under RM-1.

### F12: the RM-1/M2.1 identity claim HOLDS (870 of 870 machines, plus a synthetic cap/tie witness), but the flip population cannot witness order, tie-break or cap, and the DIS-3 trigger is already met by a toy (check coverage). ESTATE-3, MEAS-5 (C-E1 part). PROPOSED: FIX-NOW (text)

- The delegation's gate adds a cap/tie witness such as `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`, which today emits
  stay1..stay4 with 6 eligible states, with a K35 count that one exists.
- The DIS-3 trigger names its population.
- The trigger cannot be counted at census time, since the kit's verdict does not exist yet. Count "states with stay
  >= the break-even" instead.
- SUSPECTED, not verified: if the kit's row conditions on the layer or opts (memfn.h 1608-1636), picks move under the
  SIMD/opts arms, which the stated gate does not list. Confirm against R-54's row text.

### F13: the census STOP rules cannot fire as written, and C-b1's control has no table for the VM and hybrid consumers it counts (census). MEAS-5, MEAS-4. PROPOSED: FIX-NOW (text)

- C-b1's rule passes by construction. Its "instruction floor" is undefined. It has no stop for "(b) moves only the
  wrong way".
- C-E1's "no run longer than break-even" cannot be falsified. Use a mass-weighted fraction with a number.
- C-E2's "close" has no number.
- Name the control per consumer: the machine reading for the DFA; a libpcre2 differential for the VM and hybrid.

### F14: several comparison arms move more than one axis (measurement). MEAS-3. PROPOSED: FIX-NOW (one arm-by-axis table)

- G2 vs the deny artifact swaps the whole engine. Recovery % puts the whole gap in its denominator.
- "new" for (b) moves the fact and the kit's render together, with no arm that withholds only the kit check.
- "new" for E is four moves in one arm.
- "b+E" has no reference arms (none, b only, E only).

### F15: the MFPRES append has no reader. "c10 re-pinned" is vacuous, and the parser is CHECK 7 (by position, $3-$7), not check 5. MFWSTMT has no in-tree parser (maintenance; K35). READY-4. PROPOSED: FIX-NOW (text)

- The coordinator verified run_deleg_sites.sh:207 and that MFWSTMT has no reader in scripts, tests or tools.
- Fix: (b)1 EXTENDS check 7 with `ctx_w ctx_cut` columns and two fixtures from the design: `(?<=abc)z` (w 3) and a
  w > 8 lookbehind (cut 2).

### F16: the new PF_FACT row has a second spec reader the design does not name (maintenance; make test red). READY-8. PROPOSED: FIX-NOW (text)

- run_facts_checks.sh check 4 checks each deny flag against tuning.md's "Facts emptied" lines.
- Fix: name the row's tier, kind, DENY mask and inputs, and list the tuning.md lines that move.
- Also note facts_listing.md §4.1¶2: `used` reads `no`.

### F17: sabotage rows that cannot turn the suite red as named (check adequacy). READY-5 (c), READY-6, READY-10, READY-11. PROPOSED: FIX-NOW (text)

- `stay-primitive-neighbour`: the witness `.*=.*` has no answer row. Add a .rxt row such as "x\na=b" -> 2 5 (the
  reverse-table splice reds it). Name test-codegen's presence fixture as the second detector.
- `seed-kind-all`: it can never red an answer (any eligible state's skip is sound by D11). Its detector must be a
  structural codegen fixture.
- `lc-gap-one-width` needs two subjects, "abd" and "abcd", one per direction.
- Name the subject of each LC row.
- `lc-union-into-set` has no site until (b)2 says where the union is held (ties to F5).
- `lc-core-off`: say which side it plants, pcrec's statement or the kit's render. A render with no bounds test is
  visible to asan.
- Add a plant for the silent 8-position cut, which needs F15's w > 8 fixture.

### F18: RM-5 leaves its HOME and its JOINER LIST open. The dfa.c home turns C17 red (maintenance). READY-5 (a, b). PROPOSED: FIX-NOW (text)

- The honest joiners are two: `pick_skip_states`' count and `cand_from_escapes`.
- site_manifest.tsv's STAY row requires the companions to be defined under src/gen or src/enc.
- Trim the list of binding checks to match.

### F19: R-b0 is an unannounced remodel whose premise is half false, and it should be the shared "context span before an origin" helper (maintenance / general form). READY-9, RULING-12 (b), RULING-8. PROPOSED: DOC (rev 2)

- Its premise is half false: the shared per-entry loop already exists (1583-1591).
- If kept, it is a re-anchor of S1101/S1102/S3048/S3412. Otherwise drop it and attach LC in the shared loop, per F1.
- If kept, scope it as the one helper COVER's `cover_window` side loop could also call: name the second caller, and
  do not build COVER's change now (D77).

### Smaller items. PROPOSED: DOC (rev 2 text) unless noted

- SOUND-3: four open choices in H1/H2/H7.
  - Whether LC continues past a dropped position.
  - W should be the SET of achievable widths, for example `(?:xy){0,4}`.
  - The item's keep-only-if-every-alternative rule for unequal lookbehind alternatives and mixed-width UTF-8. The
    literal max-h reading is wrong: 279 / 77,765 diffs.
  - K < 0 is merged with RULING-10: state "LC not stated when K < 0", or extend H2.
  - RULING-10 also asks H7 to cite D161 add. 16 "at K = 0; `context-producer-home` in general".
- SOUND-4: state the gap union's bound (8 widths x 8 positions) and apply the cut before the union.
- ESTATE-2: correct C-T5.
  - The 5 machines at 192+ are 2 picked, 2 declined by the scan edge, and 1 that is s0 misread (seedcensus.py
    hardcodes s0 = 0).
  - Of the 3 stay tables, 1 is a non-seed pick.
  - Any reuse as C-E1's instrument reads s0 from the artifact.
- ESTATE-4: the stated bound is D11 rule 1 only on the forward skip. Reverse and landmark carry a floor in `more` plus
  a caller-side view guard. State it per direction, or say the bound is the `more` hook.
- READY-12: the abi sentence gains D207's scaffolding clause ("a stamp, interface or SCAFFOLDING byte").
- RULING-2: the `flip-flag-budget` quote is truncated. Mark the elision. Say [FLAG-DEMOTE] is scheduled next session,
  not "if ever".
- RULING-9: add a register/roadmap disposition block: rows 10, 21, 24, 30, 40, 47, 52; H-SITES, A-KIND, A-PLAN.
  State whether the two `MF_SITE_ABI` steps are one event, and their order against [FLAG-DEMOTE].
- MEAS-6: "about one hour" is closer to a lane-day. State the parallel unit, which is the pattern (instructions:u in
  parallel, cycles serial).
- MEAS-7: C-E1 duplicates [CLASS-RUN-SKIP]'s own run-length census. Name one home. Add one sentence on whether LC is
  R-53's fact side.

### Manager record actions (not the design's text). PROPOSED: PLAN (the manager, with the build go)

- RULING-11: R-54 (3), plan row [CLASS-RUN-SKIP] `next:` and flipcand_arch "What is deleted" still say
  `pick_skip_states` retires. KR-2 should amend R-54 (3) by name, and the plan line should be aligned.
- RULING-11 (b): the "declared mover list" branch of the delegation has no timing check. Rewrite it as "byte-identical;
  a mover is a STOP".
- RULING-13: the owner's 2026-12-15 rulings `flip-verify-home` and `flip-recovery-bar` amend D161 add. 16 and D186 but
  exist only as plan-row lines. File the addenda, or one D-row, before the go.

## PROBED-AND-HELD (summary; full lists are in review/*.md)

- sound held the following against libpcre2 at every start, exhaustive to length 5-7 (minimum witness length 2-3 for
  every violation found):
  - 21 drill shapes on the text's reading: the cursor right of the landmark, optional lookbehind groups, nested
    lookbehinds, `^ \b $` inside the lookbehind, `\K`, `(?i)`, two adjacent gaps, and others.
  - The T-WIN family: 84 claims, 0 violations.
  - 12 splices into real artifacts with 0 diffs: DFA handoff at K 0/1/2/4 and RUN landmarks, `--engine=vm` attempt
    re-entry, and UTF-8.
  - Every control gave 0 diffs.
  - The design's named LC sabotage witnesses go red.
  - H2 was hand-executed on `abdabcd` and holds.
- estate held:
  - C-T1 (127/127/52/128; the 192 rule declines all four).
  - "Unbounded always for a DFA self-loop".
  - The three soundness exclusions are today's complete list.
  - RM-1 identity on 870 of 870 machines.
  - `mf_ask` purity.
  - 6 cites.
- ready held:
  - Every emit_dfa.c, memfn.h and compose.c cite.
  - The 5 `mf_ask` callers.
  - The limits_check allowlist mechanism.
  - The `--harness=` lever (harness_levers.def).
  - The abi reading of the two seam events (no emitted byte).
- ruling held:
  - D211 items DIS-1..DIS-6 and row 52 as wording.
  - D186, D206 add. 4, D147/D210, D195, D207/D94, D149, D187, D146/D157, D191 add. 1-3, D161 add. 4, D172 and D198.
  - Every H-item has a disposition.
  - KR-1/KR-2 vs spans_arch: no contradiction.
  - 6 owner quotes checked: 0 wording errors, 1 truncation.
- meas held: C-T4 reproduces exactly. The coordinator re-ran C-T5, which reproduces the design's line (its
  interpretation is ESTATE-2).

## Coordinator verification (inline; no verifier agent)

Every answer-level finding rests on a one-call oracle repro, and the rest are quote/code-read claims. So the checks
were done inline:
- `--emit-facts` for the SOUND-1/2 witnesses: REQ_BYTE, K and pieces as stated.
- p2all on "xd", "zdx" and "baz": matches as stated.
- emit_dfa.c 1596-1616 and 10190-10206 (READY-7): as quoted.
- estate/py/a_seed.py re-run (ESTATE-1): 1,403 / 1,396 / 21 reproduce.
- run_deleg_sites.sh:207 (READY-4): as quoted. MFWSTMT has no in-tree reader.
- decisions.md: D168 add. 4's "second reader" text (RULING-3) is present. "1.010" appears in no D-row (MEAS-2).
- flipcand_arch's RM-7/S15 and spans_arch's RM-1 (RULING-1/-3): as quoted.

Nothing was REFUTED. Not verified: ESTATE-3's SUSPECTED note (it needs the kit's R-54 row text).

## Recommendation: a D27 spec-first test author

The design has a contract (a new `--emit-facts` row and an answer-identity promise over a generated family).
RECOMMEND one D27 author for T-WIN: written from the promise, denied src/ and tests/.
- This round's answer findings came from shapes outside the design's own T-WIN alphabet: alternation carrying the
  landmark, and a gap right of P.
- That is the D27 pattern.

## Lessons for the guide (PROPOSED)

1. Two lenses (ready, ruling) independently found the same id naming two units in two sibling notes (RM-1 in main's
   arch note vs the kit's). Proposed COMMON item: "When the subject cites ids from more than one note (main's arch
   note and the kit's), list every id spelled in both, and give ONE lens the question of which note each use means."
2. The soundness lens's most productive drill was a per-position fact keyed on a BYTE that stands for several pattern
   positions (alternation, a member byte). Proposed addition to the soundness row: "for a per-position fact stated at
   a found byte or run, drill a pattern where that byte is required by two positions (alternation, repetition), and
   a variable-width piece on EACH side of the position."
3. The launch named a round dir already used by the subject's arch round (r237). Proposed section 2 text: "a design
   round's topic dir differs from its arch round's (`crit-<topic>-design`), or the launcher checks it is empty."

## Manager's rulings (2026-12-15, session 159)

Verdict ACCEPTED: NOT READY. Rev 2 (fresh opus lane flipdes2), then a re-check focused on (b)1/(b)2 soundness and the ruled text items.
- F1, F2: FIX-NOW (answer). LC stated on every presence entry by the union rule; the gap rule covers a variable-width piece on EACH side of P. Each fix gets the spliced-real-artifact drill that found it as its witness.
- F3, F4: FIX-NOW: separate the arch note's RM-1 (seed iterator) from the kit's M2.1 delegation by name everywhere; the seed fact becomes a walker-kind value booked to unit 6; the false gloss goes, C-E1 counts NEXT-target seed states.
- F5: FIX-NOW: the ACCEPTED arch note's reading stands: LC is the item's second reader, RM-7 rides first (separable, no mover). A design does not re-read an accepted note by relabelling; a disagreement goes to an arch re-check.
- F6: FIX-NOW: the ONE-span form the owner's record states ("foobar" at -3, `context-producer-home`). If rev 2 finds a real reason for two spans, it states it as an owner question, not as the design.
- F7: FIX-NOW: KR-1 marks every union (hull) position NOT exact (D168; D212).
- F8: FIX-NOW: the verdict rule is made total BEFORE any data; the x1.010 instruction floor cites its record or is derived in the text, else it is dropped for D206 add. 4's frozen floor.
- F9-F18: FIX-NOW (text) as proposed. F19 and the smaller items: DOC in rev 2.
- Manager record actions: RULING-13 DONE (D212). RULING-11: KR-2 amends R-54 (3) by name (pick_skip_states keeps eligibility + order + cap under D211; it does not retire), the [CLASS-RUN-SKIP] next: line and flipcand_arch "What is deleted" are aligned at the landing of rev 2; RULING-11 (b): the delegation is "byte-identical; a mover is a STOP".
- D27 spec-first author for T-WIN: YES, at the (b) build.
- Lessons 1-3: ACCEPTED (critics.md; lesson 3 into the critic skill §2).
