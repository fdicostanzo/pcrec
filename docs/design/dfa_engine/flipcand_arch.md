# [FLIP-LOSSES] candidate pre-verify and the seed-state skip: architecture note
STATUS: DRAFT rev 2 (lane fliparch2, 2026-12-15; a FRESH architect applying review r235, docs/dev/reviews/2026-12-15-r235-flipcand.md, as ruled in its "Manager rulings (2026-12-15)"). Rev 1 (lane fliparch, 1f5c74b23) was NOT ACCEPTED. Every rev-2 change is marked `[r235 C-n]`; the next critic round is the manager's.
FORM: full   (trigger: at least 14 existing decision sites touched (site map S1-S3, S6-S8, S10, S13, S15-S18, S20-S22);
mechanisms added: (b) one pattern fact stated across the kit seam (D168's item at negative offsets, S10/S19);
(E) one machine fact (the fresh-start fact over the seed image, S6), CONDITIONAL on the design adopting E [r235 C-6])
TREE: T = 1f5c74b23 (lane/fliparch2 HEAD, cut from lane/fliparch). `git diff --stat 45aa532be 1f5c74b23 -- src memfn lib cli`
and `git diff --stat 1f5c74b23 main -- src memfn lib cli` (main 99287bba9) are both EMPTY: rev 1's T and this T are the
same code; every site below is re-derived at 1f5c74b23 [r235 rev-2 freeze].
REQUIREMENTS: plan row [FLIP-LOSSES] @T; docs/dev/lanes/fliploss1_report.md, flipspike_report.md, jitloss_report.md
@T; review r235 + its Manager rulings @main 99287bba9; owner "flip-losses: agree", "flip-recovery-shape: proceed
but do a precheck ... where you test the ideas out. Some of those sound similar to ideas that didn't work out before
and I want to validate before major work." and "jitloss-into-flip" ("make sure it's filed as an optimization issue and
leave it.") (dev_journal @T, 2026-12-15) [r235 C-10, RULING-11: quoted whole]; decisions.md @T (list below).
REGISTER READ: docs/dev/guide/architecture.md ride-along register @T; docs/design/stream/roadmap.md @T.

Every command runs from any checkout with `T=1f5c74b23`. `GG` = `git grep -n -E PATTERN $T -- PATHS`;
`GS` = `git show $T:PATH`. "Built at T" = `make build/pcrec` in this worktree at T (gcc 15.2), the binary every
"today" number below comes from.

Scope. The two mechanisms the spike VALIDATED, stated generally: (b) a NECESSARY CONDITION on the bytes left of a
landmark, stated as a PATTERN FACT (D168's per-offset sets at signed offsets) on the site that finds the landmark, so
that a candidate whose left context cannot hold is never re-entered; (E) the NEXT block's skip firing from every
FRESH-START (seed-image) state, not only `s0`. (b) is defined by the pattern, never by pcrec's restart (its K, its
seed, its priming): that is a method, and D157 sends facts only [r235 C-1, RULING-5]. Out of scope by the brief:
(c) memchr2/3 and the byte pick ([OPT-A]'s), (a) and (d) (REFUTED). The jitloss cells are [OPT-A]'s by the owner's
"jitloss-into-flip" ruling; `lkb-pos` is in (b)'s population only because it compiles to the handoff row (C13),
which is a population fact, not a widening of [FLIP-LOSSES] [r235 C-10, RULING-8].

## Goals served

- Goal 1 (one home per question). Three questions: "which states is a fresh start" (S5/S20: at least 7 row x atom
  loops and a raw-column set in opt/, asking 5 different sets, C3/C19 [r235 C-3]); "in which states does the NEXT
  block fire" (S1, S8, S16, S17: at least 5 readers of the constant `s0` [r235 C-4]); "which bytes must lie left of a
  landmark" (S19: ONE ruled producer, D168 add. 4, the lookaround item in req.c; known.c's machine reading is NOT a
  producer of these sets, D168 add. 4, and is the CONTROL by [CTX-SIDES-PRODUCER]'s shape [r235 C-1]). The note
  homes (b) in the existing producer and adds no second one.
- Goal 2 (data with its code). E's fact is a MACHINE fact (`PcrecDfaFacts`, dfa.c), read through dfa.c accessors,
  never re-derived by the emitter from its emitted tables (the spike did, as a spike).
- Goal 3 (seams). (b) crosses the pcrec -> kit MODULE seam as facts (D146, D157), on a site whose vocabulary does NOT
  carry it today on a member span (S10, C8b): a kit SEAM event or the L3 run route, both branches carried [r235 C-2].
  One existing gen -> driver -> opt back-flow (S8) is widened only under E, and has no register row: the note
  PROPOSES a noted-deviation row for it [r235 C-7, REGISTER-5].
- Goal 4 (remodels ride along). Register rows 1, 10, 21, 22, 30, 40, 47, 48, 52, 6c, the roadmap areas A-SEAM,
  H-SITES, H-ABI, A-PLAN, H-COUNTS, A-HYB, A-SKIP, A-POSDOM, and six checkers.md open rows are disposed below.
- Traded: one, PROPOSED as a noted deviation (the S8 edge widened under E, the register section). The GATE (no answer
  moves; the speed half in the owner's words, below) binds both mechanisms; the spike measured both shrinking some
  default wins, so the bar is an owner question (`flip-recovery-bar`, restated [r235 C-9]).

## Requirements read

- [FLIP-LOSSES] (`scripts/entry FLIP-LOSSES -l 2` @T): loss (1) "single-byte skip lost" (bench class 3) and loss
  (2) "early reject lost" (bench `reach-dense`); the census (fliploss1, "Verdict") STOPPED loss (2).
- fliploss1: 555 DFA-hosted patterns, 62 movers, K1 (rare subject, 25), K3 (dense subject, 37).
- flipspike: (b) VALIDATED with a soundness condition (a one-byte rule taken relative to the RESTART is WRONG when the
  handoff seeds k > 0 bytes before the landmark: `(?<=ab)c?d`, 1,613 vs 1,950 matches); (E) VALIDATED for K1's
  walk-stuck class (rare x7.6-x14.4 to x0.8-x0.9 of the deny); dense cost open; "must not become a run-time adaptive
  switch". K1 split: walk-stuck 8, byte pick 4, two-byte begin set 3, real per-candidate re-entry about 4.
- jitloss (context; ruled [OPT-A]'s, "jitloss-into-flip"): `(?<=item )done` (`lkb-pos`) compiles to the handoff row
  with K 0 (C13). It is one of D206 add. 5's five unpredicted flip losses "named under the public deny's spec
  section"; if (b) recovers it, that spec section moves (D80 spec hunk), a FLIP-LOSSES consequence [r235 C-10,
  RULING-8].
- Built or superseded at T: nothing. `git log --oneline --grep=FLIP-LOSSES $T` shows the filing, the census, the
  spike and rev 1 only; no `src/` commit names the tag.
- RULINGS THIS NOTE CROSSES (decisions.md @T, grepped by the vocabulary AND by the tag families the general form
  joins, `[CTX-`, `[KIT-`, `[MATCH-`, and by each existing producer's file name, req.c, known.c [r235 C-1, lesson 1]):
  - D168 + add. 4: ONE producer of per-offset sets at signed offsets, the lookaround ITEM assembled by the run walk
    (`src/facts/req.c`); readers named include "the kit's presence run span", D172's window site, [LOOK-LOCATE],
    [CTX-SIDES-PRODUCER]; "the cover's own edge context ... is the anchored machine's walk (`src/gen/known.c`),
    which answers a different question ... and is not a second producer of these sets"; the width-1 negative
    lookbehind's complement and `\b` moved to [CTX-FACTS-NEG]. RELIED ON: (b)'s home (S19) [r235 C-1]. D168's
    "Revisit when" ("a consumer needs a context fact that is not a per-offset set") is NOT met: (b) stated relative
    to the landmark is a per-offset set (a union marked not exact where the item's alternatives differ); the spike's
    k > 0 finding is a defect of the restart-relative statement, not a need for a joint condition (H1).
  - D191 add. 3 (BACK's run does not displace the landmark a forward re-entry keeps; `rb_top_back_displaces`): CROSSED.
    It is why C13's lookbehind bytes are in no fact; its un-do triggers [L3-CONS-REENTRY] / [L3-BYTE-LANDMARK-WIN]
    name (b)'s population; branch A of the seam IS [L3-CONS-REENTRY] (Seams) [r235 C-2].
  - D161 add. 3 (verify is a span option, not a new interface), add. 4 (site parameters TRUE and REQUIRED; pcrec
    chooses which sub-problem it sends), add. 7 (the finder streams candidates, context checks included), add. 9
    (given the origin, pcrec sends ALL bounded spans and never pre-selects among them), add. 10 (verify and proofs
    only on EXACT spans), add. 14 (single-byte sites are the kit's): RELIED ON, S10 and the truncation rule
    [r235 C-2, C-10]. memfn.h's MLINE `(?m)^` context stop at -1 ("The first site to send one is M4's `(?m)^`
    skip", C9) is an EXISTING left-context statement on a different site: a reader of the same shape, not a
    producer of the item (S19's family).
  - D172 (one window site; per-span verify-exactly flag, signed start, set per position, core) and D187 + add. 1
    (positions as sets; a lossy cube is a reader's method, never a second shape): RELIED ON, S10's statement shape.
    (Review r235's RULING-5 cites "D187 add. 1" for the verify flag; at T that flag is D172's.)
  - D190 (search, stream, check are separate composed pieces): RELIED ON; (b) is a CHECK fact the kit may compose with
    its search; whether a rejected candidate restarts or continues the stream is the kit's [r235 C-10].
  - D151 + add. 1 (every start mechanism is one candidate row: landmark, scanner, mapping, VERIFIER): RELIED ON;
    E's entry selector is a column of that row contract (RM-3) [r235 C-10].
  - D146/D147 (search sites are the kit's; scalar layer live; "Every acceptance reading for a change that touches
    searching reports BOTH layers"): RELIED ON, S10 and H6 [r235 C-9].
  - D157 (facts, not methods): RELIED ON; drives the restatement of (b) and of H7 [r235 C-1, C-2].
  - D186 (TRIAL) + add. 2 (D186 over D144 item 3 for choice rows; "if no analysis is provided, use the default"; the
    flat-rate guard dropped "on condition that every choice row's D186 evidence includes a random-like regime"):
    RELIED ON, H6 and `flip-recovery-bar` [r235 C-9].
  - D206 add. 4 (the frozen same-program noise floor x1.044, verdict rule before the data) and D208 add. 4 (owner
    `tag-loss-bar`, "A": D186 + D206 add. 4 over the 2026-11-17 gate's "a few percentage on rare forms was ok" for a
    feature's timing check): RELIED ON as the precedent for `flip-recovery-bar` [r235 C-9].
  - D206 (the lookaround flip, public deny `-fno-long-lookaround-dfa`; the owner's "Also, there are plenty of option
    bits now."): CROSSED: at T [FLAG-DEMOTE] is not built and the free-bit count is 5 (H9, `flip-flag-budget`)
    [r235 C-9]. D206 add. 5 (`u3-flip-five-cells`): CROSSED via `lkb-pos` (above).
  - D195 (a public deny only for a mechanism that can be SLOWER on real input; a wrong-answer-risk work removal gets a
    test-only lever) and D144 item 4 ("Every optimization carries its own deny flag (`-fno-X`)"): RELIED ON, H9.
    (Rev 1 cited D82 here: D82 is the emitted artifact's gcc compile time and has no bearing [r235 C-9].)
  - D169 + addendum ("use the walk when the subject is not known"; "a per-stretch adaptive producer does not pay"):
    RELIED ON. It is the record behind the spike's "no run-time adaptive switch": E's narrowing row is a
    COMPILE-TIME condition on stated facts, and its no-analysis default is argued against D169's walk default
    (row 22, H6) [r235 C-10].
  - D148 + add. 3 (a skip on a SEEDED machine deleted matches, `(?<=\w) *a` lost `(1,3)` on "x a"; found only by the
    COMPILE-ONLY fuzz arm, now in test-startset): CROSSED at S13 (the DFA-hat rows; rev 1 wrote S14) and RELIED ON
    for H3's must-stay-red list [r235 C-10].
  - D11 (bounded skip ordered before EOL; rule 2's "every position a skip passes has the same state" is an `s0`
    self-loop premise): CROSSED; at a seed-image state the premise is re-made, H4 [r235 C-10].
  - D63 (the ENG_ATTEMPT candidate-start prefilter chartered as a TOOL; one shared candidate-set derivation,
    `cand_from_escapes`): rev 1 misdescribed it. NO CONSEQUENCE for (b) and E; a CONSEQUENCE for unlock U-b (a
    re-seeding memchr/byte-class row at a non-`s0` state asks `cand_from_escapes(cs, d, st)` for that state)
    [r235 C-10].
  - D77, D119, D153, D191 add. 1-2, D207, D210, D26: RELIED ON as rev 1 read them (r235 PROBED-AND-HELD).
- PLAN ROWS IN THE FAMILY (`grep -n '^- \[TAG\]' plan.md` @T) [r235 C-1, C-7]: [CTX-SIDES-PRODUCER] (SCHEDULED by
  the owner, "proved-ending-scope": the cover's `ctx_before`/`ctx_after` read from D168's producer; the machine
  reading becomes its control); [CTX-FACTS-NEG] (not started; keeps the width-1 negative complement and `\b`;
  trigger "a client that needs the facts"); [KIT-VERIFY] (not started; direction (1) "verify span k" on a site;
  trigger includes "a build waits for a measured consumer re-read cost on real cells"); [MATCH-KNOWN] (PARKED by the
  owner 2026-11-11; trigger "the third consumer that would otherwise take a private path ... [VM-LEN-HOIST]'s build
  or [KIT-VERIFY]'s, whichever first; a design note then, after discussion"); [LOOK-LOCATE]; [L3-CONS-REENTRY];
  [L3-BYTE-LANDMARK-WIN]; [START-DENSE]; [K88-HANDOFF-DENSE]; [MEMFN-SKIPSWITCH] (BOONIES); [FLAG-DEMOTE];
  [IFACE-PUSH]. Each is disposed in the register section or the general form.
- Theory read: docs/design/checkers/checkers_model/restart_theory.md REVISION 2 (Lemma S0, §3.2 EN, §3.4): the
  soundness model of every NEXT-row restart, proved for restarts FROM `s0`.
- VOCABULARY and its identifiers (each grepped at T): NEXT block entry `pf_open`/`pf_close`; NEXT rows
  `cand_rows[]` `.slot = CAND_SLOT_NEXT`, `.u.pf.reseeds`, `.u.pf.scan`, `.entry_first`; FIRST-slot handoff rows
  `handoff-attempts*` [r235 C-12]; start cell `dfa_s0_cell`, `seed_cell_expr`, `seed_cell_at`,
  `pf_moved_reseed_of`; start-index column `pcrec_dfa_seed_of`, `pcrec_dfa_seed_rows`, `seedcol`, `s1u[]`, `s1g[]`,
  `seed_cells_live`; seed forms `dfa_seeds[]`, `emit_seed_table`; machine facts `PcrecDfaFacts`, `s0_fresh`,
  `pcrec_dfa_s0_fresh(_over_budget)`, `pcrec_dfa_primed`, `pcrec_dfa_reseed_writes`; declines `decline_rows[]`,
  `dfact_rows[]`, `PCREC_DSITE_RESEED`, `PCREC_DSITE_HAT_RESEED`, `PCREC_DSITE_COVER_ENTRY`; block-fires
  `pf_reseed_can_fire`, `dfa_s0_reentered`, `pcrec_dfa_scan_state_written`, `seed_cell_not_edge_head`; skip and
  head readers `pick_skip_states`, `prefilter_owns_start`, `dfa_start_is_scan_head`, `emit_scan_loop`, scanedge.c
  `in_degrees`/`seedtgt`/`collect` [r235 C-3, C-4]; K `req_handoff_k`, `req_landmark_k`, `req_k_reentry_sound`,
  `req_k_clause` [r235 C-8]; landmark move `emit_req_handoff_rest`, `emit_req_landmark_move`, `emit_req_move_open`,
  `pf_emit_handoff`, `emit_req_reentry_use`, `pcrec_emit_req_attempt_reentry`; the kit site `DELEG_SITE(PRE, ...)`,
  `req_pres_spans`, `mf_pre`, `mf_wspan.start`, `omin`, `MF_MAX_BACK`, `MF_ENTRY_RESEED`, `wr.reseed`, `MFWSTMT`,
  `MFPRES` [r235 C-2]; the left-context producer `rb_look_item` (req.c), `pcrec_run_omin` (facts.h),
  `rb_top_back_displaces` (req.c); the machine reading `cc_entry`/`MkEnd.ctx_before`/`absent_before` (known.c)
  [r235 C-1]; the landmark walk `lm_next_declines[]` (lmwalk.c) [r235 C-7].
  Zero-hit terms: "seed image", "fresh start set", "pre-verify" (no identifier; NEW shapes, S6/S10).
- REQ-OPEN: `flip-recovery-bar` (the bar E and (b) must meet) and `flip-flag-budget` (whether a public deny is
  available) are open owner questions; H6 and H9 depend on them, the site map does not.

## Site map

| # | site (file, function or table) | command (at T) | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | emit_dfa.c `pf_open` (THE ENTRY CONDITION "shared by all four emitted forms") | C1 | every NEXT block opens `if (state == <s0 cell> && last == -1)`; `s0` is a per-machine constant (`dfa_s0_cell`); its comment: `last == -1` "is NOT load-bearing" because "`st == s0` already implies `last == -1`" [r235 C-4] | E only: WIDEN (the entry covers `{s0}`) + ROW (the set is the row's declared selector, never an `if` inside `pf_open`) | A shape states the inputs it covers; Act through the row |
| S2 | emit_dfa.c `cand_rows[]`, the NEXT slot | C2 | 14 NEXT rows; 7 `.reseeds = true` | E only: ROW (E is a property of the re-seeding rows) | Decisions are declared tables |
| S3 | emit_dfa.c `pf_close` (FIND-MINW early return; [START-LANDING] landing store) | C1 | premise "this block runs only at the forward machine's START state" | E only: WIDEN (premise re-made at a fresh-start state, H4) | A shape states the inputs it covers |
| S4 | start-cell spellings `dfa_s0_cell`, `seed_cell_expr`, `seed_cell_at`, `pf_moved_reseed_of` | C15 | the start cell is spelled here; `pf_moved_reseed_of` (the hat's one-byte reseed) hand-spells it (checkers.md `hat-reseed-premise`) | E only: ACCESSOR ("is state q a fresh start" is asked of dfa.c) | Data with its code; accessors |
| S5 | the seed-image enumerations: `pcrec_dfa_seed_of` row x atom loops and direct `seed_cell`/`seedcol` readers | C3 | at least 7 row x atom loops asking 5 different sets (below) [r235 C-3] | E only: SHARED as an ENUMERATION with caller-stated filters (RM-1) | One question, one primitive, from the second caller |
| S6 | dfa.c `pcrec_dfa_s0_fresh` (+ `_over_budget`); writers dfamemo.c `pcrec_build_min_dfa` (lines 563/565); reset dfa.c `build_dfa_body` (3700); trace dfamemo.c `s0_fresh=` [r235 C-12] | C4 | proves, on a PRIMED forward machine, every reachable configuration in `s0` has `s0` as its fresh start; a budget exit answers FALSE | E only: WIDEN (the fact covers `s0`; E needs it per seed-image state) | A shape states the inputs it covers |
| S7 | dfa.c `decline_rows[]` + `dfact_rows[]` | C5 | 10 decline rows; RESEED declines on `DFACT_S0_STALE` with answer witnesses (run_product_emit.sh) | E only: ROW (E's hazard is a fact bit + a decline row with witnesses) | Decisions are declared tables; A row checks its own contract |
| S8 | `pf_reseed_can_fire` / `dfa_s0_reentered` / `pcrec_dfa_scan_state_written` (read by compile.c 5 times for scanedge.c's precondition (8)) and `seed_cell_not_edge_head` | C6 | "can the NEXT block write the state mid-scan" = "can any edge re-enter `s0`" (`dfa_s0_reentered` tests `tr[c] == s0` plus eol/end/twin/scan_next targets: an edge INTO `s0`, not a pure stay [r235 C-7]), primed machines only | E only: WIDEN (target `{s0}` -> the row's entry set); the gen -> driver -> opt edge has no register row: PROPOSED noted deviation [r235 C-7] | A shape states the inputs it covers; Layering |
| S9 | the landmark move: `emit_req_handoff_rest`, `pf_emit_handoff`, `emit_req_landmark_move` (shared with `pcrec_emit_req_attempt_reentry`), `emit_req_move_open` | C7 | the kept landmark hit moved back by K and re-seeded | (b): AS-IS under seam branch B (the ASSIGNed candidate stays the landmark); CHAIN->TABLE (register row 21 + row 30 ride first, RM-4) under branch A (the L3 run: the ASSIGNed candidate becomes the run's position 0 and K becomes `whole_maxoff`) or under a pcrec-emitted check or the peek [r235 C-2, C-7] | Act through the row; Notice siblings |
| S10 | the kit's landmark site `DELEG_SITE(PRE, MF_OP_ALL_PRESENT, ASSIGN, ...)`, written by `req_pres_spans`, used at entry (`pcrec_emit_req_byte_check`) and re-entry (`emit_req_reentry_use`) | C8, C8b | states members as one term at offset 0 and the run at `start` 0 with a signed `omin` on the RUN span only; "On a member span a negative value is refused" (memfn.h) | (b): WIDEN, kit SEAM event (branch B: a negative-start term on an ASSIGN site, keeping the landmark candidate) OR the existing run route un-narrowed (branch A, [L3-CONS-REENTRY]) [r235 C-2] | Across the kit boundary, send facts |
| S11 | the K-sign family: `req_handoff_k`, `req_landmark_k`, `req_k_reentry_sound` ("declined at K<0 on an unprimed machine"), `req_k_clause` | C16 | K's sign decides re-entry soundness and the move text (25 of 202 handoff patterns at K != 0, C11) | (b) and E: WIDEN under branch A or E (K's meaning at a re-entry is re-argued); AS-IS under branch B with E rejected | A shape states the inputs it covers |
| S12 | the VM attempt loop's re-entry and the VM hybrid's inlined prefilter | C7 | consumers of the same PRE site and move | AS-IS for this note; their bytes move only if S10 changes their statement, which H8's census measures first (U-a) [r235 C-11] | Build under measurement |
| S13 | the DFA hat rows (first-memchr-bounded, first-class-bounded), `dfa_reseed_exact`, `PCREC_DSITE_HAT_RESEED` | C14 | re-seeding rows whose one-byte reseed premise declines on primed machines (D148 add. 3's site) | E only: ROW (whether their entry set widens is H3's) | Act through the row |
| S14 | the stamps `RX_DFA_PREFILTER` and friends | C12 | one value per NEXT row token | AS-IS unless the design adds a value (an interface change, H10) | - |
| S15 | the left-context PRODUCER: req.c `rb_look_item` (the ITEM, D168 add. 4) and its reader `pcrec_run_omin` (facts.h:144); BACK's `displaces` column `rb_top_back_displaces` (D191 add. 3) | C9 | ONE producer of positive one-sided lookaround sets at signed offsets; on a re-entering compile BACK does not displace a kept landmark, so C13 states `646f6e65@0` | (b): ROW (the item already states positive lookbehinds; (b) is a READER placing it at the landmark's coordinates). Negative width-1 lookbehinds (K1's members) are [CTX-FACTS-NEG]'s: CONDITIONAL NEW member of that row if the design takes them [r235 C-1] | One question, one primitive; D168 add. 4 |
| S16 | emit_dfa.c `dfa_form_derive`: `pick_skip_states(d, dir->prefilter_owns_start ? d->s0 : -1, ...)` (DfaDir field `prefilter_owns_start`) | C20 | the stay-skip picker excludes the ONE state the prefilter owns, a single-int copy of the entry set | E only: WIDEN (exclude the row's entry set; else a stay skip is picked at a state the NEXT block also owns) [r235 C-4] | A shape states the inputs it covers |
| S17 | emit_dfa.c `dfa_start_is_scan_head` read by `emit_scan_loop` (`s0head`) | C21 | "The candidate-start prefilter fires at `s0` and NOWHERE ELSE ... so when `s0` is a head the prefilter belongs on the EDGE path" | E only: WIDEN (a seed-image head would run its block on the wrong path) [r235 C-4] | A shape states the inputs it covers |
| S18 | known.c `cc_entry` -> `MkEnd.ctx_before`/`absent_before`, stated by `cover_window` at -1; declines on primed machines (`PCREC_DSITE_COVER_ENTRY`) | C18 | a MACHINE reading of the byte before a cover span (one row, seeded machines) | (b): AS-IS; by D168 add. 4 NOT a producer of the item's sets; by [CTX-SIDES-PRODUCER] the machine reading is the CONTROL of the item. (b)'s machine-derived pv[] (the spike's) is that control's primed generalisation, never a second producer [r235 C-1] | One question, one primitive |
| S19 | scanedge.c `in_degrees` (`seedtgt[]` = seed targets from raw `s1u`/`s1g`/`seedcol`, minus `s0`), read at :566 (primed exemption) and :596 (precondition (8)); `collect` (START0) | C19 | opt's own seed-image set, invisible to C3's grep | E only: SHARED (a caller of RM-1's enumeration, or argued private) + H5 [r235 C-3] | One question, one primitive |
| S20 | the RE-SEED reply bit: `MF_ENTRY_RESEED` (memfn_sites.c manifest column), `dfa_form_derive`'s hard error (`wr.reseed` with a non-reseeding row), `cand_rows` selfcheck `table-reseed-decline`, `next_keys[]` | C24 | the kit's "matcher re-seeded at each candidate" bit agrees with the row's `.reseeds` | E only: ROW + seam reader (E changes where the block re-seeds; the bit's meaning is crossed) [r235 C-2] | A row checks its own contract |
| S21 | lmwalk.c `lm_next_declines[]` matched by `strcmp(lw->cf_tok, ...)` | C22 | a by-name copy of the NEXT rows with `.u.pf.scan` in {OFS, LANDMARK} (K84's shape; `cand_rows_check.py`'s [cand-no-name-strcmp] cannot see it) | CHAIN->TABLE (pre-existing; live only if a NEXT row is added or re-classed): PROPOSED register row [r235 C-7, AGG-4] | Act through the row |
| S22 | FIRST-slot rows `handoff-attempts`, `-entry`, `-unbounded` (`.tok = "handoff"`) | C23 | the entry handoff (b) also covers; the 14-row / 7-reseeding counts are NEXT-only | (b): AS-IS (same S10 site, same statement) [r235 C-12] | - |
| S23 | the trace records `MFWSTMT` / `MFPRES` (memfn_sites.c, stderr under the trace build) | C25 | MFWSTMT carries start/len/verify/core/sets, not `omin`; MFPRES omits `omin`; nothing reads either back | (b): WIDEN (the new statement and `omin` appear in the records; principle 9's round trip, Seams) [r235 C-2, RULING-4] | Manifesto principle 9 |

The seven row x atom enumerations of S5 ask FIVE sets (C3, read at T) [r235 C-3]:
1. dfa.c `dist_accept_walk` (3583): row x atom filtered by `seed_cells_live`, plus `s1g` (S4400 plants exactly the
   UNFILTERED image here).
2. dfa.c `pcrec_dfa_s0_fresh` (4395/4402): priming rows reachable from row 0 x 256 bytes, as CONFIGURATIONS
   (state, row, class), not states.
3. emit_dfa.c `dfa_seeded_entry_can_be_dead` (4675): rows x the classes an accept can see, asking for DEAD cells.
4. emit_dfa.c `unanch_start` (5106), `reseed_cell_accepts` (8743): every row x atom (rev 1's definition).
5. emit_dfa.c `dfa_form_derive`'s precondition (8) loop (14636): every row x atom plus `s1g`, reporting (u, row).
Plus `emit_seed_table` (7069, an emission loop over cells, not a set), dfa.c `pcrec_dfa_interior_dead` (4292) and
`pcrec_dfa_seedcol_has_dead` (4548) through `seed_cell` directly, `pcrec_dfa_primed` (4562, raw `seedcol`),
emit_dfa.c `dfa_reseed_exact` (9042, `s0` + `s1u[u]` over 256 bytes: a one-byte image) and S19's `seedtgt[]`.
"At least 7" is a FLOOR from the `pcrec_dfa_seed_of(` grep plus reading; `s1u[` has 41 emit_dfa.c hits (C3b).

Commands (hit counts at T; T's src identical to rev 1's 45aa532be, so rev 1's C1-C17 re-run unchanged where
re-listed):

- C1 `GG 'pf_open\(|pf_close\(' src/gen/emit_dfa.c`: 10 lines (2 definitions, 4 open + 4 close calls);
  `GS src/gen/emit_dfa.c | sed -n '7557,7573p'` (the entry comment and body).
- C2 `GS src/gen/emit_dfa.c | sed -n '11642,12120p' | grep -c '\.slot = CAND_SLOT_NEXT'`: 14; `'\.reseeds = true'`: 7.
- C3 `GG 'pcrec_dfa_seed_of\(' src` less internal.h: 9 lines (definition dfa.c:4320 + 8 calls: emit_dfa.c 4675,
  5106, 7069, 8743, 14636; dfa.c 3583, 4395, 4402). C3b `GS src/gen/emit_dfa.c | grep -c 's1u\['`: 41.
- C4 `GG 's0_fresh|facts = \(PcrecDfaFacts' src/opt/dfamemo.c src/ir/dfa.c`: writers dfamemo.c:563/565
  (`pcrec_build_min_dfa`), reader dfa.c:4458 `dfact_s0_stale`, reset dfa.c:3700, trace dfamemo.c:262-263.
  Built at T: `PCREC_DFA_BUILD_TRACE=1 build/pcrec --features all --emit-facts --pattern
  '(?<=[^a]{7})aYZQW|(?<=[^b]{7})bYZQW|(?<=[^c]{7})cYZQW'` traces `s0_fresh=budget` (one machine) and stamps
  `RX_DFA_PREFILTER "none"`; its one-arm sibling `(?<=[^a]{7})aYZQW` traces `s0_fresh=1` x2, `"handoff"`.
- C5 `GG '^\s+\[PCREC_DSITE_[A-Z_]+\]\s*=' src/ir/dfa.c | wc -l`: 10.
- C6 `GG 'pf_reseed_can_fire\(|dfa_s0_reentered\(|pcrec_dfa_scan_state_written\(' src`: compile.c 5 calls
  (421, 446, 467, 3501, 3503 pass it to `pcrec_scanedge_dfa`); `GS src/gen/emit_dfa.c | sed -n '10464,10494p'`.
- C7 `GG 'emit_req_landmark_move\(|emit_req_reentry_use\(|emit_req_handoff_rest\(|pcrec_emit_req_byte_check\(' src`:
  2 / 1 / 1 / 3 callers as rev 1.
- C8 `GG 'req_pres_spans\(' src`: definition + 1 caller; `GG '^DELEG_SITE\(' src/gen/memfn_sites.def`: 12.
  C8b `GS memfn/include/memfn.h | sed -n '786,800p'`: `omin` "On the RUN span (MF_SITE_ABI 27) it may be NEGATIVE
  ... the kit states no bound (int32_t) ... On a member span a negative value is refused"; `GG 'MF_SITE_ABI '
  memfn/include/memfn.h`: 30 at T.
- C9 `GG 'rb_look_item|rb_top_back_displaces' src/facts/req.c` (1433, 1801, 1824); `GG 'pcrec_run_omin' src`
  (facts.h:144 definition; emit_dfa.c 1166/1535/1589); `GG 'MF_MAX_BACK|first site to send one' memfn/include/memfn.h`
  (`#define MF_MAX_BACK 8` at 308; the MLINE sentence at 305).
- C10 `GG 'MF_H_ON_CAND' src`: 0.
- C11 POPULATION at T (rev 1's, committed docs/dev/lanes/fliparch_evidence/pop_at_T.tsv, 555 compiles): handoff 202
  (primed 188, unprimed 14), memchr[-bounded] 55, byte-class[-bounded] 42, offset-set[-bounded] 8, run-pinned[-bounded]
  6, none 242; handoff K 0: 177, K > 0: 9, K < 0: 16. E's population (re-seeding rows on primed machines) 191;
  non-reseeding rows on primed machines 68. r235's site-map critic re-derived every count (PROBED-AND-HELD).
  C11b (this lane, built at T, under `scripts/boxlock run`): the same 555 keys, entry tests
  `if (forward_state == N && last_accept_position == (size_t)-1)`: N = 0 in 296, a NONZERO constant in 17, none
  in 242 (313 with an entry test) [r235 C-12].
- C12 built at T: `build/pcrec -p rx --features all -e utf8 -o - --pattern '(?<!.)x'`: `RX_DFA_PREFILTER "handoff"`,
  entry `if (forward_state == 0 && last_accept_position == (size_t)-1)`.
- C13 built at T: `build/pcrec --features all --emit-facts --pattern '(?<=item )done'`: `RX_REQ_RUN "646f6e65@0"`,
  `RX_REQ_HANDOFF "0"`, `RX_DFA_PREFILTER "handoff"`.
- C14 `GG '"(handoff-reentry|first-memchr-bounded|first-class-bounded)"' src/gen/emit_dfa.c`;
  `GG 'dfa_reseed_exact\(' src/gen/emit_dfa.c`: definition (9042) + 1 reader.
- C15 `GG 'dfa_s0_cell\(|seed_cell_expr\(|seed_cell_at\(|pf_moved_reseed_of\(' src/gen/emit_dfa.c`;
  `GS tests/core/start_readers.tsv`: 51 data rows; START0 rows `dfa_s0_cell`, `dfa_start_is_scan_head`, scanedge.c
  `collect`; `dfa_form_derive` (EMIT), `dfa_s0_reentered` (FACT), `pcrec_dfa_s0_fresh` (FACT).
- C16 `GG 'req_k_reentry_sound\(|req_landmark_k\(|req_k_clause\(|req_handoff_k\(' src | wc -l`: 20 (definitions
  emit_dfa.c 8863, 10184, 10196, 10351; all readers in emit_dfa.c) [r235 C-8].
- C17 the declared-table census (appendix).
- C18 `GG 'cc_entry|ctx_before|absent_before|PCREC_DSITE_COVER_ENTRY' src/gen/known.c`: `cc_entry` 288 (declines
  at 295; reads `kn_live` over seeded rows 304-321), the `cover_conj[]` row "C6 entry-const machine" (500),
  `cover_window`'s `{ -1, e->ctx_before, e->absent_before }` (641) [r235 C-1].
- C19 `GG 'in_degrees|seedtgt' src/opt/scanedge.c`: definition 384, fills 422/424/431, reads 566
  (`prefilter_reseeds && seedtgt[s] && !pcrec_dfa_primed(d)`) and 596; `collect` at 444 [r235 C-3].
- C20 `GG 'prefilter_owns_start' src`: field 6245, comment 10725, read 14568 (inside `dfa_form_derive`, 14481) [r235 C-4].
- C21 `GG 'dfa_start_is_scan_head|NOWHERE ELSE' src/gen/emit_dfa.c`: comment 14883, definition 14896, readers 14916,
  14987 (`emit_scan_loop`) [r235 C-4].
- C22 `GG 'lm_next_declines' src/gen/lmwalk.c`: 215, 223-225 (strcmp) [r235 C-7].
- C23 `GG '"handoff-(attempts|entry|unbounded)' src/gen/emit_dfa.c`: rows 11845-11863 (CAND_SLOT_FIRST) [r235 C-12].
- C24 `GG 'table-reseed-decline|wr\.reseed|MF_ENTRY_RESEED' src`: emit_dfa.c 7789, 8240, 8257, 12924, 14552;
  memfn_sites.c 843, 848 [r235 C-2].
- C25 `GG 'MFWSTMT|MFPRES' src/gen/memfn_sites.c`: format comments 808/833, writers 823/855 [r235 C-2].
- C26 CHECKS THAT BIND, by ANCHOR LOCATION (not by token) [r235 C-3, C-4, C-8]: scratch script
  `anch.py` ($PCREC_TMPDIR/scratch/fliparch2/, not committed) reads each `tests/mech/sabotages/S*.sh` at T, takes
  the first line of its `SAB_BEFORE`, and names the enclosing function in `SAB_FILE` at T. Over all 1,707 rows:
  `cc_entry` S1130, S1133, S1140, S4301; `req_pres_spans` S1101, S1102, S3048, S3412; `in_degrees` S3906, S4132,
  S4488; `pick_skip_states` S01, S78; `dfa_form_derive` S4130, S4252; `pf_window_of` S1418; `pf_close` S3072,
  S784; `emit_scan_loop` S227 (15047); `pcrec_dfa_scan_state_written` S4487 (10498); `dist_accept_walk` S4400;
  `dfa_seeded_entry_can_be_dead` S4080; `pcrec_dfa_interior_dead` S3950; `pcrec_dfa_seedcol_has_dead` S3892;
  `seed_cell_at` S4483; `seed_primed_applies` S4030; `pf_emit_ofs_reseed` S4484, S4485; `pf_emit_ofs_land` S4443,
  S4444; `emit_req_landmark_move` S813, S814, S1701, S463 (each first line also matches `emit_req_handoff_rest`;
  SAB_COUNT decides); `pcrec_emit_req_attempt_reentry` S1702; `pf_handoff_applies` S3405; `emit_req_move_open`
  S809; `dfa_reseed_exact` S480; `pcrec_scanedge_dfa` S3905 (891); `pcrec_build_min_dfa` S4480 (546, the CALL);
  `cand_rows[]` S284. NO sabotage anchors in `pf_open` (one generic multi-hit row, S264, aside),
  `dfa_s0_reentered`, `pf_reseed_can_fire`, `dfa_start_is_scan_head`, `pcrec_dfa_s0_fresh(_over_budget)`,
  `req_k_reentry_sound`, `req_handoff_k`. Other checks: tests/lookaround/run_product_emit.sh + decline_witnesses.py,
  tests/core/product_check.c (`s0_fresh`), tests/core/start_readers.tsv + `start_readers_check.py`,
  tests/memfn/site_manifest.tsv, tests/codegen/cand_rows_check.py, run_dfa_stamps.sh, scripts/emit_sweep.py.

## Register rows looked up

Search: the register (@T) grepped for every file and function in the site map and for `FLIP`, `seed`, `reseed`,
`landmark`, `handoff`, `prefilter`, `window`, `decline`, `s0`, `KIT-VERIFY`, `MATCH-KNOWN`, `CTX-`; WHERE re-verified
at T for each match; roadmap areas read by their **Ride-along triggers** lines [r235 C-7].

| register row | why it matches | disposition |
|---|---|---|
| 1 start-table rows carry their recover/finish action | `cand_rows[]` is S2's home; its event names [LOOK-LOCATE] | NOT CARRIED: neither mechanism adds a recover or finish act; (b) changes what is stated, E where a block opens. WHERE drift: `cand_rows[]` is at emit_dfa.c:11642 at T, the row says :10517 [r235 C-7] |
| 10 signed start offsets (`struct CandRow`; kit spans >= `-MF_MAX_BACK`) | S10/S15 state positions at negative offsets | NOT CARRIED: (b)'s offsets are the KIT's (`mf_wspan.start`), not `CandRow`'s. TRUNCATION, stated with its premises [r235 C-2, RULING-3]: each stated position is its own conjunct, so stating fewer positions weakens the filter and rejects no match, for exact sets and per-offset unions alike; the CORE rule must hold per position (a positive lookbehind's positions are IN the core, an off-subject read FAILS; a negative one's are OUT, it PASSES: `(?<!.)x` at the subject start). `MF_MAX_BACK` bounds window terms only; the run's `omin` has no stated bound (C8b), so which bound applies is the seam branch's. A cut is never silent: D161 add. 9 has pcrec send every bounded span, and the constant's own trigger is "a pcrec statement past it, refused naming `start`", so the design either sends the whole item (refused past 8 -> the trigger fires) or records each cut (a count in the trace, S23). At T the handoff K is at most 4 (C11). WHERE drift: `struct CandRow` is at emit_dfa.c:6142, the row says :5831 [r235 C-7] |
| 21 one home for "where the search resumes after a failure" | S9, S12 | CONDITIONAL, RIDES FIRST (RM-4) on any of: seam branch A (the run route moves the ASSIGNed candidate and K: a second re-entry form); a pcrec-emitted check between hit and move; the peek (the spike's EP: "a fix for ... K88", the row's own trigger, and [START-DENSE]). Per dense_hit_arch.md ("A-SEAM's step and then P1 land first"), A-SEAM's step precedes it [r235 C-7, REGISTER-8]. NOT CARRIED under branch B with no peek |
| 22 one declared rule for the asking CADENCE | E decides the same act ("does the NEXT block ask the PRE site in state q") | Restated [r235 C-7, REGISTER-9]: E's BASE set is the restart's SOUNDNESS domain (H3), not an admission, so it is not a cadence row: NOT CARRIED. ANY narrowing of E (the peek, a margin, a rate, a density) is an admission and is row 22's next member: RIDES FIRST, as a compile-time condition on stated facts (D169 add.; D186 add. 2's default when no analysis is given); never a run-time switch ([MEMFN-SKIPSWITCH], BOONIES) |
| 30 NOTED: the landmark-move emitters re-test K through one predicate | S9's functions | NOT CARRIED under branch B (S9's text unchanged); corrected first with row 21 under branch A or a pcrec-side check. Its correcting event (A-POSDOM) has not landed |
| 40 presence.c `kit_pres_picks` (landmark) replaced by the table it second-guesses | H7 asks the kit to widen exactly the presence statement those picks read | NOT CARRIED: a kit row; its retiring trigger is the kit census's. H7's request names it so the kit can say whether the widened statement reaches the picks [r235 C-7] |
| 47 one deny mechanism at the seam | a kit-side deny for (b), and H7's branch B is an MF_SITE_ABI layout event (C8b: MF_SITE_ABI 30), one of the row's events | CONDITIONAL: fires if branch B is chosen (the layout event) or a second `MF_D_*` bit is asked (H9); serialised with [FLAG-DEMOTE] as the row says [r235 C-7] |
| 48 the renderer interface leaves the public structs (joins row 10 via D-s5) | the presence-class fields on `pspans` branch B widens | NOT CARRIED: its triggers are the R1 filing's; branch B adds a term kind, not a renderer field; the kit says otherwise in its H7 answer [r235 C-7] |
| 52 one "is this edge a pure stay" question | its WHERE lists `dfa_s0_reentered` and `dfa_reseed_exact` | NOT CARRIED (rev 1's "JOINS" is not a disposition [r235 C-7]). PROPOSED WHERE CORRECTION (the manager edits at landing): `dfa_s0_reentered` tests an edge INTO `s0` (`tr[c] == s0`, C6), not `tr[s][c] == s`, so it is not a member. `dfa_reseed_exact` (a member) is touched only if H3 widens the hat rows, then the row's "any other change to those readers" fires for it |
| 6c NOTED: emitter facts read back by the driver | S8's `pcrec_dfa_scan_state_written` | NOT CARRIED as written: its WHERE (size caps, `fit_rungs[]`, `req_handoff_vm`, archbackflow_facts.md's nine facts; `grep -c scan_state` there = 0) does not name the S8 edge. PROPOSED noted-deviation row below [r235 C-7, REGISTER-5] |

Roadmap areas, each by its Ride-along triggers line (`GS docs/design/stream/roadmap.md`) [r235 C-7, REGISTER-1]:
- A-SEAM (WHERE `cand_rows[]`, `CandRow`; RM-3 adds a column): "[CAND-SPAN] (the fixed-span card field);
  [GIVEUP-DIFF]; [START-DENSE]; [REQ-PAST-LAST]; [KIT-VERIFY]; [MATCH-KNOWN]; [LIST-TABLES]; every [LANDWALK] child
  that adds a hand or a take cell." Fires on [START-DENSE] (the peek) and on [KIT-VERIFY] if (b) is its build
  (`flip-verify-home`). Under either, A-SEAM's step RIDES FIRST, before RM-4 (dense_hit_arch.md). RM-3 alone (a
  column on an existing row type) is not on the line: NOT CARRIED for RM-3.
- H-SITES (WHERE memfn_sites.def; S10 widens PRE): "[LANDWALK] (`LMHIT`); [CAND-SPAN] (if its span is a new site
  term); [KIT-VERIFY]; [MEMFN-ENTRYSINK]; [MEMFN-PAIRSTOP]; new [OPT-SIMD] sites." Branch B adds a site TERM: a
  cross-part event with the kit; RIDES with H7's seam event if [KIT-VERIFY] is its trigger, else NOT CARRIED.
- H-ABI: "Every byte-moving change; [STAMP-REVIEW]; [IFACE-PUSH]." FIRES: both mechanisms move bytes (at least 202
  + 191 patterns, C11). Disposed by D207: program-only bytes re-pin (B) at the same abi; an abi step only if a stamp
  value or interface byte moves (H10). JOINS the feature's own landing event.
- A-PLAN: "[COVER-PRICE-WITNESS]; [PILOT-SIMD]; [PRICE-BAKEOFF]; any R-n that changes how a site is chosen." A
  left-context fact can change the kit's pick on PRE (verify-after-hit or search-on-window). FIRES only if the kit's
  H7 answer says the pick changes; then the kit's planning face takes it (D157: the choice is the kit's).
- H-COUNTS: "...; the next change that re-pins any of them." FIRES at the feature's landing (pins move with bytes);
  the mover census (H8) is that re-pin's input. JOINS the landing.
- A-HYB (WHERE the VM hybrid prefilter window): triggers "[OPT-HYB-RESEED-XCALL]; [ENG-THIN]; [K88-HANDOFF-DENSE];
  [CTX-PREFILTER]; [LANDWALK-VM]; [RUNG-HYB-GROW]". Fires only if U-a moves hybrid bytes (H8) or the peek is
  adopted on the hybrid; NOT CARRIED otherwise.
- A-SKIP (WHERE scanedge.c, STAY): its trigger [MEMFN-SKIPSWITCH] does not fire (E is never a run-time switch);
  S16/S19 touch its WHERE under E only: NOT CARRIED, re-looked-up if E is adopted.
- A-POSDOM: row 30's corrector; not on any trigger line this feature meets: NOT CARRIED.

checkers.md open rows (`GS docs/design/checkers/checkers.md`, "3d-B / 3d-D: open questions") [r235 C-5, C-7]:
- 8 `s0-fresh-charge` (TRIGGER "a bench cell or a C-1 mover that reads `s0_fresh=budget`"): NOT CARRIED. Its fix
  moves the fact's value on budget machines (C4: the 3-arm pattern is `budget` and `"none"`), so it cannot ride a
  byte-identical unit (rev 1's ride-along WITHDRAWN [r235 C-5]). It stays a row with its trigger; H3 re-reads the
  budget if E's image-wide walk visits more targets.
- 9 `hat-reseed-premise` (TRIGGER "the next touch of `dfa_reseed_exact` or the hat's reseed"): CONDITIONAL on H3
  widening the hat rows (S13); then RIDES FIRST.
- 10 `reseed-kind` (TRIGGER "the next NEXT row that reseeds"): CONDITIONAL on E: RM-3's entry selector is a row
  field on the same property, so the two are ONE column decision (RM-3 says how); also fires on U-b.
- 3 `seeded-k-neg` (restart theory §6: K < 0 sound on SEEDED machines with no fact): CONDITIONAL on H3 reaching
  seeded machines; NOT CARRIED otherwise.
- 6 `en-or-fresh-row` (trigger "a machine where EN and `s0-fresh` differ"): NOT CARRIED; H3 states whether the
  image-wide `s0-fresh` and EN can differ.
- 11 `seeded-edge-fire`: CONDITIONAL (only if E reaches unprimed seeded machines, H3); `pf_reseed_can_fire` and
  scanedge.c:566 short-circuit on `!pcrec_dfa_primed(d)` today (C6, C19).

Rows the note PROPOSES (register columns):
- P-1 (noted deviation) [r235 C-7, REGISTER-5]: WHAT the driver reads a gen answer
  (`pcrec_dfa_scan_state_written`, "can the NEXT block write the state mid-scan") to set an opt pass's precondition
  (8); AGAINST Layering (data one way, ir -> facts -> opt -> gen); WHERE emit_dfa.c `pcrec_dfa_scan_state_written`
  / `pf_reseed_can_fire` / `dfa_s0_reentered`, compile.c 421/446/467/3501/3503; WHY SMALL one boolean per machine,
  re-derived and agreed at form time (`seed_cell_not_edge_head`); CORRECTING EVENT the block-fires population
  becomes a dfa.c machine fact (RM-3 under E makes its inputs machine facts) or [VMREC]'s plan, whichever first;
  DELETES the gen -> opt read.
- P-2 [r235 C-7, AGG-4]: REMODEL `lm_next_declines[]` reads the NEXT rows' `.u.pf.scan` column instead of a name
  list; SHAPE "Act through the row" (K84's rule, CandPf's comment "IT IS A FIELD ON THE FORM AND NOT A LIST OF
  NAMES"); WHERE lmwalk.c 215-225; EVENT the first NEXT row added or re-classed (E's narrowing row if it is a new
  row; U-b); SIZE S, no-mover with byte identity; DELETES the name list and its strcmp.
- P-3 (one statement point for left context) is NOT proposed: rev 1's S11 SHARED row is resolved by the record. D168
  add. 4 already names ONE producer (the item) and its readers, and [CTX-SIDES-PRODUCER] (scheduled) and
  [CTX-FACTS-NEG] (filed) are the rows that bring the cover's machine reading and the negative complement to it. (b)
  joins as a reader (S15) [r235 C-1, FIRSTUNIT-8, REGISTER-4].
- P-4 (CONDITIONAL on E being NOT adopted): RM-1 as a register row (the seed-image enumeration; trigger the next
  caller asking a seed-image set: E, U-b, or a third filter) [r235 C-6].

"Revisit when" triggers of D-rows naming a site (grep decisions.md for `pf_open`, `s0_fresh`, `decline_rows`,
`emit_req_landmark_move`, `req_pres_spans`, `rb_look_item`, `known.c`, `req.c`): D168's (not met, above); D191 add.
3's un-do triggers ([L3-CONS-REENTRY] met by seam branch A); D169's ([MEMFN-SKIPSWITCH], not met); D195's ("a
demoted mechanism is measured slower", not touched).

## Remodels that land first

All four units are CONDITIONAL [r235 C-6]: RM-1..RM-3 serve E ONLY ((b) needs none of them), and E's adoption waits
on H3 (soundness), H6 (the dense loss) and `flip-recovery-bar`. Each lands, if at all, with the event "the design
step adopts E as a built row"; under a (b)-only outcome RM-1 becomes register row P-4 and RM-2/RM-3 are dropped
(they have no reader without E). RM-4 is conditional on the seam branch (S9). Small refactors ride the build go
(D191 add. 2: listed in the pre-go briefing). THE GATE per unit (the owner's speed half, architecture.md tier 1:
"no existing regex should get slower"; byte-identical emitted code is the proof): instrument scripts/emit_sweep.py
([BSWEEP]; its argv streams under `--features all`, the facts stream, the `--list-*` dumps), with the deny arm
`-fno-long-lookaround-dfa` (primed machines are reached only with lookbehind under `--features all`), plus the
non-byte checks named per unit [r235 C-6, FIRSTUNIT-7].

- RM-1 (S5, S19). THE SEED-IMAGE ENUMERATION, owned by dfa.c beside `pcrec_dfa_seed_of`: an iterator over (row,
  atom, cell) with CALLER-STATED filters (live per `seed_cells_live`; reachable rows; a class mask; dead cells; the
  `\G` family; `s0` in or out), and a membership accessor for "q is a fresh start of this machine" [r235 C-3]. It
  does NOT decide which image E reads (H3).
  JOIN AT BYTE IDENTITY: `unanch_start`, `reseed_cell_accepts`, `dfa_form_derive`'s precondition (8) loop (each
  "every row x atom", the last with `s1g`). DO NOT JOIN in this unit (each asks a different set; joining moves
  bytes): `dist_accept_walk` (live-filtered; S4400 plants the unfiltered image there), `pcrec_dfa_s0_fresh`
  (configurations), `dfa_seeded_entry_can_be_dead` (class-masked dead cells), `pcrec_dfa_interior_dead`,
  `pcrec_dfa_seedcol_has_dead`, `dfa_reseed_exact`, `emit_seed_table`. scanedge.c `in_degrees`'s `seedtgt[]` joins
  only if its root-counting stays on one pass (its comment says why it is filled there); else argued private in the
  design [r235 C-3, AGG-2].
  Size S. Checks that bind (C26): the joiners carry no anchor of their own (S4484/S4485 sit at the CALL in
  `pf_emit_ofs_reseed`, not in the loop); the non-joiners' anchors S4400, S4080, S3950, S3892 must stay put (a
  wrong join turns one green); S4488, S3906, S4132 (`in_degrees`) if it joins; S4483 (`seed_cell_at`), S4030
  (`seed_primed_applies`) for S4; start_readers.tsv + `start_readers_check.py` (a moved start read, BOILERPLATE);
  emit_sweep.py. Separable: yes (no answer or byte moves). Deletes: the three joiners' hand loops.
- RM-2 (S6). THE FRESH-START WALK TAKES A TARGET SET, called with `{s0}`: the walk's one per-target test (dfa.c:4402,
  `st == d->s0 && ... seed_of(...) != d->s0`) becomes membership in the set; budget, starts and stored value unchanged
  (r235 PROBED-AND-HELD: byte-identical at `{s0}`). `s0-fresh-charge` does NOT ride (checkers row 8, above) [r235 C-5].
  Size S. Checks: S4480 (at the CALL, dfamemo.c:546), product_check.c (the value, which no emitted byte shows), the
  trace's `s0_fresh=` field over emit_sweep's streams, the RESEED decline witnesses (run_product_emit.sh). NO plant
  sits inside `pcrec_dfa_s0_fresh` or `_over_budget` (C26): the design names one for the per-target test (e.g. the
  test answering membership in a one-larger set) [r235 C-5, FIRSTUNIT-6]. Separable: yes. Deletes: the `s0`-only
  spelling of the walk's target.
  THE PER-STATE FACT E READS is a SHAPE CHANGE no remodel owns: it is E's own record change (a unit of the feature,
  not a remodel), handed to the design WITH its three generic writers [r235 C-5]: the reset in `build_dfa_body`
  (dfa.c:3700; a zeroed record claims nothing: "false = no proof"); dfamemo.c `dfa_copy`'s `*dst = *src` (188; a
  per-state array would be shared, as `edge_read` is); and `pcrec_scanedge_dfa`'s state remap (scanedge.c:891-895,
  renumbers `facts.edge_read` and DROPS states; S3905 anchors there), which runs AFTER `s0_fresh` is computed
  (dfamemo.c:563): a state-indexed fact is stale or misindexed after it unless remapped there too.
- RM-3 (S1, S3, S8, S16, S17). THE NEXT BLOCK'S ENTRY SET IS A ROW COLUMN, resolved against the machine: a row
  cannot hold a state set (the seed image differs per machine), so the column is a declared SELECTOR (e.g. "start
  only" / "every fresh start") resolved by a dfa.c accessor (RM-1's) [r235 C-4, REGISTER-12 iii]. It is the SAME
  property checkers.md `reseed-kind` asks for (none / column / one-byte): ONE column, not two; the design states
  whether the selector derives from the reseed kind or the kind from the selector (that row's trigger fires with
  E) [r235 C-7]. All 14 NEXT rows select "start only" at RM-3 (byte-identical).
  Its READERS, every one routed through the row (C1, C6, C20, C21; tests/core/start_readers.tsv is the census
  this list was checked against) [r235 C-4]:
  1. `pf_open`'s test (S1). Its premise "`st == s0` already implies `last == -1`" (D3's priority pruning) is an `s0`
     fact: at a non-`s0` entry the `last == -1` half may become load-bearing; H4 re-argues it.
  2. `pf_close`'s minw early return and landing store (S3).
  3. the block-fires population: `pf_reseed_can_fire` -> `dfa_s0_reentered`'s target, read through
     `pcrec_dfa_scan_state_written` by the driver (S8).
  4. `dfa_form_derive`'s stay-skip exclude `prefilter_owns_start ? d->s0 : -1` (S16): becomes "exclude the row's
     entry set", or the design states the order of ownership.
  5. `dfa_start_is_scan_head` / `emit_scan_loop`'s `s0head` (S17): the block's EDGE-path placement asks "is any
     entry state a head".
  H5's (not RM-3's): scanedge.c `collect` (START0) and the `seedtgt` reads at 566/596 (S19).
  The 17 machines whose `s0` is a NONZERO cell (C11b) are in RM-3's sweep population by construction (the
  selector resolves through `dfa_s0_cell`); a design grep for `forward_state == 0` would miss them [r235 C-12].
  Size S-M. Checks that bind, by anchor (C26): S3072, S784 (`pf_close`); S227 (`emit_scan_loop`; "s0 vs the seed
  family" is its lesson); S4487 (`pcrec_dfa_scan_state_written`); S01, S78 (`pick_skip_states`'s body; the exclude
  argument is at its call in `dfa_form_derive`, where S4130/S4252 anchor on other lines); S284 (`cand_rows[]`'s
  `.reseeds`); `cand_rows_check.py` (`table-reseed-decline`); run_dfa_stamps.sh; start_readers.tsv. NO anchor in
  `pf_open`, `dfa_s0_reentered`, `pf_reseed_can_fire`, `dfa_start_is_scan_head`, the four bodies that lose the
  constant `s0`: the design names their plants (e.g. `dfa_s0_reentered` answering a constant against
  `(?<=(?s).{64})x`; `pf_open`'s membership against the RESEED witnesses; `dfa_start_is_scan_head` against S227's
  witness `foo\B`). S813/S814/S4443/S4444 (rev 1's list) are SEMANTIC witnesses at S9's and `pf_emit_ofs_land`'s
  lines, not RM-3's [r235 C-4, FIRSTUNIT-5]. Separable: yes (every row "start only"; today's bytes).
  Deletes: the constant `s0` in `pf_open`, `dfa_s0_reentered`, the exclude argument and `dfa_start_is_scan_head`'s
  premise sentence.
- RM-4 (S9, S11; register rows 21 + 30; A-SEAM's step first). CONDITIONAL on seam branch A, a pcrec-emitted check
  between hit and move, or the peek [r235 C-7]. The resume question's one slot before a second form; row 30
  corrected with it. Size M. Checks (C26): S813, S814, S1701, S463 (`emit_req_landmark_move`), S1702
  (`pcrec_emit_req_attempt_reentry`), S809 (`emit_req_move_open`), S3405 (`pf_handoff_applies`, K < 0) [r235 C-8].
  Separable: yes (no-mover, row 21's own gate).

Speed gate for the FEATURE: it moves bytes on at least 202 (b) + 191 (E) patterns (C11) and carries the timing check
under the bar `flip-recovery-bar` sets (H6).

## The general form and its siblings

THE GENERAL FORM. A restart of the hosted DFA at a candidate is two separable facts, each a necessary condition the
compiler proves and states, never a lookaround special case:
1. WHERE A RESTART MAY FIRE (E): the scan may leave its state for the next candidate whenever that state is a FRESH
   START (in the seed image, and proved fresh for every configuration that reaches it), not only when it is `s0`.
   Today's rule is the `{s0}` member. The proof generalises restart theory's Lemma S0 and EN / `s0-fresh` (H3).
2. WHICH CANDIDATES CAN BEGIN A MATCH ((b)), stated as a PATTERN fact [r235 C-1, RULING-5]: "every match whose
   landmark (pattern position P) lies at c has s[c+d] in S_d", for d at signed offsets from the landmark, each record
   D168's {set, includes-absent, exact}. Independent of K, of priming and of how pcrec re-enters. It is D168's ITEM
   (req.c `rb_look_item`) placed at the landmark's coordinates; the machine reading (known.c's `cc_entry` for one
   row; the spike's pv[] for primed rows) is its CONTROL ([CTX-SIDES-PRODUCER]'s shape), never a second producer.
   That pcrec's own re-entry stays sound given the fact (restart theory §1.4: the landing at or before the first
   start of both the true and the assumed-past match) is pcrec's OBLIGATION on its re-entry (H2), not a property of
   the fact. The window's extent and the derivation are the design's (H1) [r235 C-11].

The decision family it joins, at T: the NEXT rows' restart (S2) and the FIRST-slot handoff rows (S22); the
start-index column and its seed forms; the decline table (S7); the kit's landmark statement (S10) and the left-context
item that feeds it (S15); the control readings (S18); the in-loop skips (`DELEG_SITE(STAY)`, `pick_skip_states`):
the STAY skip answers "skip bytes that keep state q", E answers "leave q for the next landmark" ([OPT-3-RUNEND] is
the stay-skip's generalisation, not E's).

Planned rows that extend the same shape (plan.md by tag and vocabulary):
- [CTX-SIDES-PRODUCER] (SCHEDULED): the cover's machine reading read from D168's producer, the machine reading its
  control. (b) uses the same arrangement on the PRE site; if it is built first, the control harness is shared.
- [CTX-FACTS-NEG] (trigger "a client that needs the facts"): K1's negative width-1 lookbehinds (`(?<!.)x`,
  `(?<![^a])x`, `(?<!(?i)[a-z])x`) are its scope. If the design takes them into (b), (b) IS that client and the row's
  trigger fires; else (b) covers positive lookbehinds (K3) only, and K1 is E's alone [r235 C-1].
- [KIT-VERIFY] (direction (1), "verify span k"): (b) stated as filter facts (verify NO; D161 add. 10 forbids verify on
  a non-exact union) is NOT a verify request; stated as an EXACT span with a verify request it would be its first
  build, and [MATCH-KNOWN]'s trigger ("[KIT-VERIFY]'s [build], whichever first; a design note then, after
  discussion") would fire. Owner question `flip-verify-home` [r235 C-1].
- [LOOK-LOCATE]: the same item used to SEARCH (a LOCATE window span at its signed offset). Fits: one producer, one
  statement path; the kit chooses verify-after-hit or search-on-window (D157).
- [L3-CONS-REENTRY] / [L3-BYTE-LANDMARK-WIN]: seam branch A is [L3-CONS-REENTRY]'s build (a sound re-entry on the run's
  consumed extent) [r235 C-2].
- [K88-HANDOFF-DENSE] / [START-DENSE]: the peek (EP) is K88's candidate fix; fits as a row-21 form (RM-4).
- [OPT-A]: the byte pick and memchr2/3; untouched. [OPT-3-RUNEND]: sibling, not extended.

Unlocks, each with its trigger [r235 C-11]:
- U-a: the VM attempt loop and the VM hybrid read the same S10 statement, so their bytes may move with (b). TRIGGER:
  H8's census naming a VM mover; until then the design keeps their statements byte-identical or counts them (no
  outcome is assumed).
- U-b: the 68 non-reseeding rows on primed machines (C11) could take E by re-seeding at seed-image states (asking
  `cand_from_escapes(cs, d, st)` at a non-`s0` state, D63's derivation). TRIGGER: a mover among them in H8's census.
- U-c: [LOOK-LOCATE] as a kit choice over the same item. TRIGGER: its own (a bench cell whose rarest bytes sit in a
  lookbehind).

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| pcrec -> kit, the PRE site (MODULE seam, D146). Contract: memfn.h `mf_site` / `mf_wspan` / the presence (`pspans`) fields; binding tests tests/memfn/site_manifest.tsv, tests/memfn/run_wreply.sh [r235 C-2, REGISTER-11] | `req_pres_spans` (one writer) | the kit's presence renderers; both uses (entry, re-entry); `kit_pres_picks` (register row 40) | today: members at offset 0, the run at start 0 with `omin` (negative on the RUN only). (b) ADDS one of two shapes [r235 C-2]: BRANCH A, the run uncut into the lookbehind (D168 add. 4: "`foobar` at −3 for `(?<=foo)bar`"; today narrowed by D191 add. 3): no new vocabulary, but the ASSIGNed candidate becomes the run's position 0 and K becomes `whole_maxoff` (S9 CHAIN->TABLE, rows 21/30, [L3-CONS-REENTRY]); BRANCH B, a term at a NEGATIVE start on the ASSIGN site, keeping the landmark as the candidate: REFUSED today on a member span (C8b), so a kit SEAM event (MF_SITE_ABI; row 47's event). Either way each position carries {set, includes-absent, exact} and the core rule, and every bounded position is sent (D161 add. 9; register row 10) | the ASSIGNed position (branch B: the least hit at or after `lo` whose stated positions hold; branch A: the run's position 0, `max(0, lo + omin) <= c`); a miss = NOMATCH (sound: every match satisfies every stated position) | none new: gen calls the kit as today | THE ADDED FACT: yes (signed offset, 256-bit set, absent, core, exact are pure data). THE SITE'S FRAME: no (C hooks `s`, `lo`, `on_miss`, host pointers `mf_wspan.set`, callbacks `mf_sink`, `mf_arena`): not this feature's to fix. TODAY'S TEXT FORM: the write-only trace records MFWSTMT/MFPRES omit `omin`; the design adds the new statement and `omin` to them (S23) [r235 C-2, RULING-4] |
| kit -> pcrec, the RE-SEED reply bit (`MF_ENTRY_RESEED`, `wr.reseed`) [r235 C-2, SITEMAP-3] | the kit (per site reply) | `dfa_form_derive` (hard error on a reseed bit with a non-reseeding row), `next_keys[]`, the manifest's `reseeds` column, `cand_rows` selfcheck `table-reseed-decline` | - | "the matcher re-seeds at each candidate" | none new | yes (manifest column) |
| facts -> gen, the left-context item (LAYER, one way) | req.c `rb_look_item` (ONE producer, D168 add. 4); [CTX-FACTS-NEG]'s producer for negative members if taken | `req_pres_spans` (placing the item at the landmark's coordinates; a reader narrows locally and never writes back) | per-offset sets at signed offsets | none | gen reads facts (down) | `--emit-facts` row for the placed item (the spike's pv[] is not an artifact) |
| ir -> gen, the machine facts (LAYER, one way; E only) | dfa.c (`PcrecDfaFacts`, written in `pcrec_build_min_dfa`) | emit_dfa.c through accessors (RM-1, RM-2, RM-3's selector) | the seed image; the fresh-start fact over it | none | gen calls ir accessors (down) | the trace line (`s0_fresh=`'s generalisation) |
| gen -> driver -> opt, the block-fires population (existing back-flow; PROPOSED noted deviation P-1) | emit_dfa.c `pcrec_dfa_scan_state_written` | compile.c (5 calls) -> scanedge.c precondition (8) | "the reseed can write the state mid-scan" | - | none new; under E its inputs become machine facts, which is P-1's correcting event | n/a; the form-time agreement check `seed_cell_not_edge_head` |

Alternative the design may weigh, not the leaning: the kit's `MF_H_ON_CAND` (FIND, a per-candidate pcrec body, 0
uses in src, C10) would let pcrec run its own check per hit: it sends a METHOD across (pcrec's text inside the kit's
loop), against D157.

## What is deleted

- RM-1 (if E): the three joiners' hand row x atom loops. RM-2 (if E): the `s0`-only target spelling. RM-3 (if E): the
  constant `s0` in `pf_open`, `dfa_s0_reentered`, the stay-skip exclude and the scan-head premise; the "runs only at
  the START state" sentence in `pf_close` becomes the row's. RM-4 (if it fires): row 21's three resume spellings,
  row 30's deviation.
- P-2 (at its event): `lm_next_declines[]` and its strcmp.
- The feature: nothing in pcrec; it PREVENTS a second left-context producer ((b) is a reader of D168's item) and a
  second statement path ([LOOK-LOCATE] reads the same item).

## What the design step must decide

- H1 (S10, S15): (b)'s definition as a pattern fact: the window's extent for K > 0 (9 at T) and K < 0 (16), how the
  item is placed at the landmark's coordinates (the spike's restart-relative rule was WRONG at k = 1:
  `(?<=ab)c?d`), the per-offset precision (exact sets vs unions), and whether negative width-1 lookbehinds are
  taken (then [CTX-FACTS-NEG] fires). The machine reading as the CONTROL: its form and where it runs [r235 C-1, C-11].
- H2 (S9, theory): pcrec's re-entry obligation given the fact: restart theory §1.4's guarantee (landing at or before
  the first start of both the true and the assumed-past match), for both seam branches [r235 C-1].
- H3 (S6, S1, theory): E's soundness: Lemma S0 generalised to every seed-image state; EN / `s0-fresh` over the image
  and WHICH image (every cell, live cells, reachable configurations) [r235 C-3]; the budget under a wider walk
  (checkers row 8's trigger); whether E reaches seeded (unprimed) machines (`seeded-edge-fire`, `seeded-k-neg`) and
  the DFA hat rows (S13, `hat-reseed-premise`). Witnesses that must stay red under any sabotage: the RESEED decline
  witnesses (C5), K182's `(?<!b)XYZ(?:bXYZ)*c`, `(?<=foobar)\d*x` (K < 0), `(?<=ab)c?d` (k = 1), D148 add. 3's
  `(?<=\w) *a` with the COMPILE-ONLY fuzz arm in test-startset (the answer differential is blind to it) [r235 C-10].
- H4 (S1, S3): `pf_close`'s minw early return and landing store at a fresh-start state; `pf_open`'s `last == -1`
  (load-bearing once `st == s0` no longer implies it); D11's EOL ordering premise ("every position a skip passes has
  the same state") at a seed-image state [r235 C-4, C-10].
- H5 (S8, S19): precondition (8) under E: `collect` (START0), the `seedtgt` reads at scanedge.c 566/596 and the
  primed exemption; whether the block-fires population can be an ir fact (P-1's correcting event) [r235 C-3, C-7].
- H6 (all): the D186 kind of each mechanism and its per-regime evidence (rare, dense, the spike's lit subject,
  512-byte chunks, AND a random-like regime, D186 add. 2's condition), BOTH layers (D147), the verdict rule frozen
  before the data (D206 add. 4's x1.044 floor), under the bar the owner sets (`flip-recovery-bar`). The rule that
  narrows E is row 22's member: a compile-time condition on stated facts, its no-analysis default argued against
  D169 add.'s walk default; never a run-time switch [r235 C-9, C-10]. Note for D210: the rare-subject recovery runs
  through glibc memchr, SIMD inside (jitloss); the evidence says so.
- H7 (S10): the kit request (main files it; requests.md is single-writer), as a FACT question [r235 C-2,
  REGISTER-11]: "pcrec can state, for the PRE site's landmark, per-offset byte sets at offsets -h..-1 relative to
  the landmark's position 0, each with includes-absent and exact, every match satisfying each. Does the site's
  vocabulary carry them on an ASSIGN site with the landmark kept as the ASSIGNed candidate (branch B), or only as
  the run's negative `omin` extent (branch A)? Does either change which span `kit_pres_picks` takes?" A kit ROW
  event if the vocabulary carries it, a kit SEAM event (MF_SITE_ABI) otherwise (D146; an abi event only when
  interface bytes move, D207).
- H8 (population): the census of (b) and E at T: 202 handoff patterns (25 at K != 0) plus the 3 FIRST-slot handoff
  rows' compiles (S22), 191 E patterns, the VM consumers (U-a), the 68 non-reseeding rows (U-b), `lkb-pos` (C13; D206
  add. 5's spec section if it moves) [r235 C-10, C-11, C-12].
- H9 (flags): a public deny per mechanism (D195: only if it can be slower on real input; D144 item 4) or a test-only
  lever; the BIT is an owner wait (`flip-flag-budget`), not a design detail [r235 C-9]; a kit-side deny (row 47).
- H10 (S14): any new stamp value is an interface change (D207: an abi step with D76's re-pin); program-only changes
  re-pin (B) at the same abi.
- H11 [r235 AGG-5 iv, ruled PLAN]: `pf_window_of`'s `parked` set (`MF_ENTRY_PARKED`, emit_dfa.c 7748/7782), stated for
  the start state, under a non-`s0` entry: does the PF/OFS window statement's premise survive RM-3's selector?
  (SUSPECTED; S1418 anchors there.)

## Open questions for the owner

Each ruled-record grep first (decisions.md, the answered lists of accepted dfa_engine notes): `tag-loss-bar` (D208
add. 4) is the precedent of question 1; questions 2 and 3 have no ruling.

- `flip-recovery-bar` (RESTATED; the manager withdrew rev 1's text) [r235 C-9]. TODAY: the gate in the owner's
  words (2026-11-17, "speed-gate", architecture.md tier 1): "It's closer to "no existing regex should get slower"
  with the caveat that in practice a few percentage on rare forms was ok and a turn off option was allowed. Plus, it
  was fully acceptable if default off". So three allowances: a few percent on rare forms; a slowdown the user can turn
  off; anything off by default. D186 (TRIAL) is stricter, per regime: a unit change may not be slower in any regime
  beyond noise; a choice change narrows its row where a regime loses; a loss that cannot be narrowed comes to the
  owner as an EXCEPTION. PRECEDENT: for the tagged DFA's timing check the owner chose "A" (`tag-loss-bar`, D208 add.
  4): D186 + D206 add. 4's frozen noise floor over the 11-17 gate's "a few percentage on rare forms was ok".
  EXAMPLE (measured by the spike, cycles as a ratio to the deny, not re-run here): the seed-state skip takes
  `(?<!.)x` on a rare subject from x9.71 to x0.81 (recovered), and on a DENSE subject from x0.27 to x0.69 (the
  representatives table, 5 repeats), about 2.6 times today's time, still faster than the deny; with the peek x0.54
  (2.0 times). The spike's population sweep reads the same cell milder (x0.13 to x0.29; peek x0.24). Under the 11-17
  gate's second allowance that dense loss passes if the user can turn E off, which needs a deny (question 2); under
  D186 it does not pass unless narrowed or excepted. LEANING: the same as `tag-loss-bar`, "A": D186 + D206 add. 4
  govern (b) and E; the design narrows E's row (the peek first) and brings any residual dense loss as a named
  EXCEPTION. Records: architecture.md tier 1; D186 + add. 2; D206 add. 4; D208 add. 4; flipspike_report.md
  "Representatives" and "Verdict per idea".
- `flip-flag-budget` (an owner WAIT, separate from the bar) [r235 C-9, RULING-7]. TODAY: lib/pcrec.h uses 58 distinct
  `PCREC_BIT(n)` (C27 below); [FLAG-DEMOTE] (D195's 20 demotions, about 21 bits) is NOT built ("owner 2026-12-08:
  stays on plan, NOT now"), so 5 bits are free and [IFACE-PUSH]'s hard trigger is "<= 4 free bits": ONE more public
  deny fires it. D206's "Also, there are plenty of option bits now." (2026-12-08) does not hold at T. D195: a public
  deny only for a mechanism that can be SLOWER on real input; the spike says both (b) and E can be, in some regime.
  EXAMPLE (hand-worked): E adopted with a residual dense loss under answer B of question 1 needs `-fno-<E>`: bit 59,
  4 free, [IFACE-PUSH] fires. LEANING: under answer A the design narrows until no regime is slower, so D195 gives a
  test-only lever and no bit is spent; if an EXCEPTION remains, [FLAG-DEMOTE] lands first. Records: D195, D206,
  D144 item 4, plan [FLAG-DEMOTE] / [IFACE-PUSH].
- `flip-verify-home` (a CONFIRM) [r235 C-1]. TODAY: (b)'s facts are D168's item (one producer) stated on the PRE site
  as filter facts (verify NO). [KIT-VERIFY] direction (1) is a verify REQUEST on an EXACT span; [MATCH-KNOWN] (which
  the owner PARKED 2026-11-11, "wanted eventually; bigger than intended now") triggers on [KIT-VERIFY]'s build.
  EXAMPLE (hand-worked): `(?<=abc)z` states {c} at -1, {b} at -2, {a} at -3 relative to `z`, exact; a filter
  rejects a `z` not preceded by `abc` and the DFA still runs from the survivors. LEANING: (b) is filter facts, NOT
  [KIT-VERIFY]'s build, so [MATCH-KNOWN] stays parked; confirm. Records: D168 add. 4, D161 add. 3/10, plan
  [KIT-VERIFY], [MATCH-KNOWN].
- C27 `GS lib/pcrec.h | grep -o 'PCREC_BIT([0-9]*)' | sort -u | wc -l`: 58; `scripts/entry FLAG-DEMOTE -l 1`.

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT to the design (H6: rare, dense, lit, 512-byte chunks, random-like; both layers),
   not to this note; the note measured only compile stamps (C4, C11b, C12, C13).
2. Independent control: RELEVANT. For (b) the item's control is the MACHINE reading ([CTX-SIDES-PRODUCER]'s shape;
   known.c for one row, a primed generalisation for the population), a different source from the AST item. For
   speed, the deny `-fno-long-lookaround-dfa` is not a control for (b)/E (it removes the hosted DFA); each
   mechanism's own lever is (H9). Population: C11/C11b, counted by a script over the census, not by name.
3. What moves when data is regenerated: the population census moves with the corpus; nothing in this note is a pin.

## Appendix: declared-table census of the touched files (at T)

Command C17 (rev 1's regex, extended to known.c, lmwalk.c, facts.def and the `DfaDir` row-prefix family
`static const DfaDir dfa_dir_*` [r235 C-7, AGG-3]): for each of src/gen/emit_dfa.c, src/ir/dfa.c,
src/opt/scanedge.c, src/opt/dfamemo.c, src/gen/memfn_sites.c, src/gen/lmwalk.c, src/gen/known.c, src/facts/req.c:
`GS FILE | grep -n -E '^\s*(static\s+(const\s+)?|const\s+)[A-Za-z_][A-Za-z0-9_ \*]*\b[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\[[^]]*\])*\s*=|^\s*\}\s*[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\]\s*='`
plus function-pointer arrays and `GS src/gen/emit_dfa.c | grep -n 'static const DfaDir dfa_dir_'`. Classed against
the general form (HOME = the feature adds a row, column or member; READER = it reads what the feature changes;
SIBLING = same decision family, untouched; - = unrelated):

| table | file | class |
|---|---|---|
| `cand_rows[]` | emit_dfa.c | HOME (RM-3's selector column, E only; S2) |
| `DfaDir` family `dfa_dir_*` (field `prefilter_owns_start`) | emit_dfa.c | READER (S16; RM-3 reader 4) |
| `next_keys[NK_N]` | emit_dfa.c | READER (keys on `wr.reseed`, S20) |
| `dfa_seeds[]` | emit_dfa.c | READER (the cells RM-1 enumerates) |
| `dfa_accs[]` | emit_dfa.c | READER (the landing accept replay a seed-state restart also needs) |
| `dfa_edges[]` | emit_dfa.c | READER (scan-edge forms; H5) |
| `site_kinds[]` | emit_dfa.c | READER (S10's kind per entry) |
| `cand_nodes[]`, `cand_absent[]`, `pick_kind_name[]`, `find_table_tag[]`, `acc_value_kinds[]`, `dfa_reprs[]`, `dfa_views[]`, `revend_forms[]`, locals `ins[]`, `machines[]`, `always_built[3]`, `vmh[]`, `hand[3]`, `emit[3]` | emit_dfa.c | - |
| `decline_rows[PCREC_DSITE_N]`, `dfact_rows[]` | dfa.c | HOME (E's fact bit + decline row; S7) |
| `prime_walk_rows[]`, `prime_machine[2]` | dfa.c | SIBLING (the priming walk whose rows the image spans) |
| `ctx_rows[]`, `decline_kinds[DK_N]`, `chk_resolve[2][3]`, `acc_admit[3]`, `build_kinds[]`, locals | dfa.c | - |
| `pcrec_deleg_sites[DELEG_NSITES]` | memfn_sites.c | HOME for (b)'s statement through the PRE row (no new site row) |
| `akind_state_map[]`, `akind_*_name[]`, `routed_kind_name[]`, `stmt_entry_name[]` | memfn_sites.c | - (the entry-name table prints MF_ENTRY_RESEED: READER of S20 by print only) |
| `lm_next_declines[]` | lmwalk.c | CHAIN->TABLE: a by-name copy of `.u.pf.scan` (S21, P-2) |
| `lm_next_read[]`, `lmwalk_conj[]` | lmwalk.c | SIBLING (the landmark walk) |
| `cover_conj[]` (row C6 `cc_entry`) | known.c | SIBLING (the machine reading, S18: the CONTROL shape) |
| `MkEnd` (record, known.h) | known.c | SIBLING ([MATCH-KNOWN]'s first member, known.h) |
| `rb_top` arm rows (`rb_top_back_displaces`, req.c 1824) | req.c | READER (D191 add. 3's column; seam branch A) |
| facts.def `PF_FACT` (20 rows) | facts | - (no left-context fact row; the item is not stored as a fact until a second reader exists, D168 add. 4) |
| scanedge.c, dfamemo.c | - | declare no tables (`seedtgt[]` is a computed per-state set: S19) |

DELEG_SITE rows (12, C8): PRE = HOME of (b)'s facts; COVER = SIBLING (states the machine reading at -1); MLINE =
SIBLING (states a `{\n}` context at -1, memfn.h:305); LMHIT = SIBLING; STAY = SIBLING (the other "leave or stay"
answer); OFS, PF, VMRUN, EDGE, VMSPAN, VMSTRIDE, N7 = -. MF_H_* values (7, memfn.h): ASSIGN and ON_MISS = PRE's
handoffs (HOME, unchanged); ON_CAND = the alternative seam (0 uses in src, C10); ADVANCE = STAY's; RETURN, BOOL,
ON_DIFF = -. `mf_entry` values: PARKED (READER, H11), RESEED (READER, S20).
