# [FLIP-LOSSES] candidate pre-verify and the seed-state skip: architecture note
STATUS: DRAFT (lane fliparch, 2026-12-15; not reviewed: the pcrec-critic ARCHITECTURE round is the manager's)
FORM: full   (trigger: at least 9 existing decision sites touched (site map S1, S2, S3, S5, S6, S7, S8, S10, S11);
mechanisms added: one machine fact (the fresh-start fact over the seed image, S6), one pattern fact stated across
the kit seam (the landmark's left context, S10/S11))
TREE: T = 45aa532be (lane/fliparch cut from main)   REQUIREMENTS: plan row [FLIP-LOSSES] @T;
docs/dev/lanes/fliploss1_report.md @cddbeb5b2; docs/dev/lanes/flipspike_report.md @28844d344;
docs/dev/lanes/jitloss_report.md @d4e824f22 (context only); owner "flip-losses: agree" and
"flip-recovery-shape: proceed but do a precheck ... validate before major work" (2026-12-15, dev_journal @T);
D146, D147, D186, D187, D191 add. 1-2, D206, D207, D210 (docs/dev/decisions.md @T)
REGISTER READ: docs/dev/guide/architecture.md ride-along register @T

Every command runs from any checkout with `T=45aa532be`. `GG` = `git grep -n -E PATTERN $T -- PATHS`;
`GS` = `git show $T:PATH`. "Built at T" = `make build/pcrec` in the worktree at T (build/pcrec, gcc 15.2).

Scope. The two mechanisms the spike VALIDATED, stated generally: (b) a candidate PRE-VERIFY, a necessary condition
on the bytes LEFT of a landmark hit, checked before the hosted DFA is re-entered there; (E) the NEXT block's skip
firing from EVERY fresh-start (seed-image) state, not only `s0`. Out of scope by the brief: (c) memchr2/3 and the
byte-pick finding (both [OPT-A]'s), (a) and (d) (REFUTED). The jitloss S-dfa cells are context (the general form's
population, below).

## Goals served

- Goal 1 (one home per question). Three questions this feature asks already have answers scattered as hand loops or
  constants: "which states is a fresh start" (S5: at least 4 hand loops over the start-index column), "in which
  states does the NEXT block fire" (S1/S8: the constant `s0` in `pf_open` and an `s0`-only reachability test), and
  "which bytes must lie left of a landmark" (S11: two producers today, a third planned). The note puts each in ONE
  home before the feature adds a member.
- Goal 2 (data with its code). The fresh-start fact is a MACHINE fact (src/ir/dfa.c `PcrecDfaFacts`, beside
  `s0_fresh`), read through dfa.c accessors; the emitter never derives it from its own emitted tables (the spike
  did, as a spike) - tier 3 "A decision is read from its record, never from the emitted text".
- Goal 3 (seams). (b)'s condition is a FACT stated to the kit on the site that already finds the landmark (D146:
  search sites are the kit's; facts not methods), not a pcrec-emitted check inside kit-rendered search text. One
  existing back-flow edge (driver reads a gen answer for an opt pass, S8) is widened, not added.
- Goal 4 (remodels ride along). Rows 10, 21, 22, 30 and 52 are touched (register section).
- Traded: none proposed. The gate (no answer moves; no existing regex slower) is the binding constraint: the spike
  measured both mechanisms shrinking some default wins (B: 11 of 85 dense, E: 8 of 87 dense, none flipping against
  the deny); D186's bar governs (owner question `flip-recovery-bar`, a CONFIRM).

## Requirements read

- [FLIP-LOSSES] (`scripts/entry FLIP-LOSSES -l 2` @T): loss (1) "single-byte skip lost" (bench class 3) and loss
  (2) "early reject lost" (bench `reach-dense`). The census (fliploss1, "Verdict") STOPPED loss (2): no row.
- fliploss1 report: 555 DFA-hosted patterns, 62 movers, K1 (rare subject, 25) and K3 (dense subject, 37).
- flipspike report: (b) VALIDATED with the soundness condition (one-byte rule WRONG when the handoff seeds k > 0
  bytes before the landmark: `(?<=ab)c?d`, 1,613 vs 1,950 matches); (E) VALIDATED for K1's walk-stuck class (rare
  x7.6-x14.4 to x0.8-x0.9 of the deny), dense cost to settle in design, "must not become a run-time adaptive
  switch". The spike's K1 split corrects the census's (walk-stuck 8, byte pick 4, two-byte begin set 3, real
  per-candidate re-entry about 4).
- jitloss report (context): its S-dfa class is glibc per-call cost; the spike found no idea helps its four cells.
  At T one of them is nevertheless in (b)'s population: `(?<=item )done` (lkb-pos) compiles to the handoff row with
  K 0 on a primed machine (C13); the spike edited the handoff shape only on the census artifacts and measured the
  jitloss cells under (d) alone, so (b) is UNMEASURED there.
- Built or superseded at T: nothing. `git log --oneline --grep=FLIP-LOSSES $T` shows the filing, the census and the
  spike merges only (8 commits); no `src/` commit names the tag.
- Rulings this note crosses (grep of decisions.md for the vocabulary below, each disposed):
  D11 (bounded skip, ordering: RELIED ON, the bounded NEXT forms keep it); D63 (`cand_from_escapes`, the shared
  derivation: NO CONSEQUENCE, E does not change escape sets); D77 (build under measurement: RELIED ON, the spike is
  the measurement); D82 (a deny is a control: RELIED ON, hand-off H9); D119 (cause-grouped opt loop, algorithmic:
  RELIED ON); D144 (regression handling: RELIED ON by D186 add. 2); D146/D147 (search sites are the kit's; scalar
  layer: RELIED ON, S10); D148 (START-SET, the DFA hat's reseed: CROSSED, S14); D153 (remodel first: RELIED ON);
  D172 (one window site: RELIED ON, S10's statement shape); D186 (unit vs choice bars: RELIED ON, question
  `flip-recovery-bar`); D187 (positions as sets: RELIED ON, S10); D191 add. 1-2 (census first; small refactors
  ride the go, listed: RELIED ON); D206 (the lookaround flip's public deny `-fno-long-lookaround-dfa`, "plenty of
  option bits": RELIED ON, H9); D207 (abi marks the interface: RELIED ON, H10); D210 (scalar first: RELIED ON);
  D26 (answers exact: RELIED ON). No D-row rules on a seed-state skip or a left-context verify (grep `pre-?verify`,
  `seed.image`, `s0-fresh`, `left.context` in decisions.md: 0 hits).
- Theory read: docs/design/checkers/checkers_model/restart_theory.md REVISION 2 (Summary, §1.2 Lemma S0, §2, §3.2
  EN, §3.4): the soundness model of every NEXT-row restart today, proved for restarts FROM `s0`.
- VOCABULARY and its identifiers (each grepped at T; hits in the site map and appendix):
  NEXT block entry `pf_open`/`pf_close`; NEXT rows `cand_rows[]` `.slot = CAND_SLOT_NEXT`, `.u.pf.reseeds`,
  `.entry_first`; start cell `dfa_s0_cell`, `seed_cell_expr`, `seed_cell_at`; start-index column
  `pcrec_dfa_seed_of`, `pcrec_dfa_seed_rows`, `Dfa.seedcol`, `s1u[]`, `s1g[]`; seed forms `dfa_seeds[]`;
  machine facts `PcrecDfaFacts`, `s0_fresh`, `pcrec_dfa_s0_fresh`, `pcrec_dfa_primed`, `pcrec_dfa_reseed_writes`;
  declines `decline_rows[]`, `dfact_rows[]`, `PCREC_DSITE_RESEED`, `PCREC_DSITE_HAT_RESEED`;
  block-fires population `pf_reseed_can_fire`, `dfa_s0_reentered`, `pcrec_dfa_scan_state_written`,
  `seed_cell_not_edge_head`; landmark `landmark_position`, `handoff_position`, `emit_req_handoff_rest`,
  `emit_req_landmark_move`, `emit_req_move_open`, `pf_emit_handoff`, `emit_req_reentry_use`,
  `pcrec_emit_req_attempt_reentry`, `req_handoff_k`; the kit's landmark site `DELEG_SITE(PRE, ...)`,
  `req_pres_spans`, `cx->job->mf_pre`, `mf_wspan.start` (signed), `MF_MAX_BACK`, `MF_H_ON_CAND`; left-context
  producers `pcrec_run_omin` (req.c, span_arms L3 D-6), `cover_window`'s `ctx_before` (known.c), [LOOK-LOCATE].
  Zero-hit terms: "seed image", "fresh start set", "pre-verify" (no identifier; NEW shapes, S6/S11).
- REQ-OPEN: none. The requirements are stable (two VALIDATED mechanisms, one soundness condition).

## Site map

| # | site (file, function or table) | command (at T) | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | emit_dfa.c `pf_open` (THE ENTRY CONDITION "shared by all four emitted forms") | C1 | every NEXT block opens `if (state == s0 && last == -1)`; `s0` is a constant (`dfa_s0_cell`) for every row | WIDEN (the entry's state set covers `{s0}`; E needs the seed image) + ROW (secondary: the set is the row's declared field, never an `if (reseeds)` inside `pf_open`) | A shape states the inputs it covers; Act through the row |
| S2 | emit_dfa.c `cand_rows[]`, the NEXT slot | C2 | 14 NEXT rows; 7 carry `.reseeds = true` (run-pinned[-bounded], offset-set[-bounded], handoff-reentry, first-memchr-bounded, first-class-bounded) | ROW (E is a property of the re-seeding rows; the non-reseeding memchr/byte-class rows keep `s0`, their skipped bytes stay in the state only at `s0`'s self-loop) | Decisions are declared tables |
| S3 | emit_dfa.c `pf_close` (FIND-MINW premise; `[START-LANDING]` landing write) | C1 | its `minw` early return and `landing_position` store state "this block runs only at the forward machine's START state" | WIDEN (the premise's input set is `{s0}`; at a fresh start state the argument must be re-made, not assumed) | A shape states the inputs it covers |
| S4 | emit_dfa.c start-cell spellings `dfa_s0_cell`, `seed_cell_expr`, `seed_cell_at` | C15 | the one spelling of a start cell; `pf_open` reads `dfa_s0_cell` | ACCESSOR (E adds a new reader of "is this state a start": a Dfa question, asked of dfa.c, not re-derived in emit_dfa.c) | Data with its code; accessors |
| S5 | the seed-image enumerations: `pcrec_dfa_seed_of` loops over (row, atom) | C3 | 9 calls; at least 4 hand double loops over every row x atom (`dfa_seed_has_dead`-style test emit_dfa.c ~4671, start_acc ~5101, `reseed_cell_accepts` ~8740, precondition (8) ~14632) plus dfa.c's own | SHARED ("the set of states a fresh start can be in": no primitive; E is the next caller) | One question, one primitive, from the second caller |
| S6 | dfa.c `pcrec_dfa_s0_fresh` + `PcrecDfaFacts.s0_fresh`; writer dfamemo.c `build_dfa_body`; trace dfamemo.c `s0_fresh=` | C4 | proves, on a PRIMED forward machine, that every reachable configuration in `s0` has `s0` as its fresh start (restart theory's EN, §3.2/§3.4) | WIDEN (the fact covers `s0`; E's restart from state `q` needs the same proof for every seed-image `q`) | A shape states the inputs it covers |
| S7 | dfa.c `decline_rows[]` + `dfact_rows[]` | C5 | 10 decline sites; RESEED declines on `DFACT_S0_STALE` (primed and not `s0-fresh`), with three answer witnesses read by tests/lookaround/run_product_emit.sh | ROW (E's hazard is a fact bit and a decline row with its witness column, never a hand test at the emitter) | Decisions are declared tables; A row checks its own contract |
| S8 | emit_dfa.c `pf_reseed_can_fire` / `dfa_s0_reentered` / `pcrec_dfa_scan_state_written` (read 5 times by compile.c for the scan-edge pass, precondition (8)) and `seed_cell_not_edge_head` | C6 | "can the NEXT block write the state mid-scan" is answered by "can any step re-enter `s0`" (primed machines only, r208 CONTRACT-2); the length-fold primed machines (`(?<=(?s).{64})x`) never re-enter `s0`, so their block never fires | WIDEN (the reachability target is `{s0}`; under E it is the row's entry set) | A shape states the inputs it covers; Layering (an existing gen-to-opt edge, widened) |
| S9 | emit_dfa.c the landmark move: `emit_req_handoff_rest` (entry), `pf_emit_handoff` + `emit_req_landmark_move` (re-entry, shared by the forward scan and the VM attempt loop `pcrec_emit_req_attempt_reentry`), `emit_req_move_open` | C7 | the kept landmark hit, moved back by K and re-seeded where it moved | AS-IS if the design states (b) as facts at S10 (the kit's ASSIGNed hit is already the verified one; the move text does not change); CHAIN->TABLE (register row 21 rides first) if the design emits a pcrec-side check between hit and move (a second re-entry form) | Act through the row; Notice siblings |
| S10 | the kit's landmark site: `DELEG_SITE(PRE, MF_OP_ALL_PRESENT, ASSIGN, ...)`, written by `req_pres_spans`, used twice (entry `pcrec_emit_req_byte_check`, re-entry `emit_req_reentry_use`) | C8 | states the landmark set members and the whole run (a window part with a signed `omin`); one site, two uses | WIDEN (the statement covers the landmark and its run; (b) adds the left-context positions at negative offsets) | Across the kit boundary, send facts |
| S11 | the producers of "bytes that must lie LEFT of a landmark": req.c's run beginning inside a lookbehind (`pcrec_run_omin`, span_arms L3 D-6); known.c `cover_window`'s `ctx_before` at -1; [LOOK-LOCATE] (planned) | C9 | two AST-derived producers, each feeding its own site; no machine-derived producer | SHARED (one statement point at S10 fed by the producers; the machine-derived one is (b)'s new producer, no second statement path) | One question, one primitive; Build the general form |
| S12 | the VM attempt loop's re-entry (`pcrec_emit_req_attempt_reentry`) and the VM hybrid's inlined prefilter | C7 | consumers of the same PRE site and the same move | AS-IS (a stronger ASSIGNed hit reaches them through S10 with no text of their own; the hybrid's machine is never primed, so E does not reach it) | - |
| S13 | the DFA hat rows (first-memchr-bounded, first-class-bounded), `dfa_reseed_exact`, `PCREC_DSITE_HAT_RESEED` | C14 | re-seeding rows whose one-byte reseed premise declines on primed machines | ROW (they read `.reseeds`; the design states whether their entry set widens: their premise `dfa_reseed_exact` is not the primed restart's) | Act through the row |
| S14 | the stamps `RX_DFA_PREFILTER` and friends | C12 | one value per NEXT row token | AS-IS unless the design adds a value (then an interface change: H10) | - |

Commands (hit counts at T):

- C1 `GG 'pf_open\(|pf_close\(' src/gen/emit_dfa.c`: 10 lines (2 definitions; 4 open + 4 close calls:
  `pf_emit_skip`, `pf_emit_ofs`, `pf_emit_ofs_bounded`, `pf_emit_handoff`).
- C2 `GS src/gen/emit_dfa.c | sed -n '11642,12120p' | grep -c '\.slot = CAND_SLOT_NEXT'`: 14;
  `... | grep -c '\.reseeds = true'`: 7.
- C3 `GG 'pcrec_dfa_seed_of\(' src` less internal.h: 9 (emit_dfa.c 5, dfa.c 4). The "at least 4 hand loops" is a
  FLOOR from reading those 9 sites.
- C4 `GG 's0_fresh' src`: writers dfamemo.c (2 lines, after the last minimization), reader dfa.c
  `dfact_s0_stale`, trace dfamemo.c; the reset `d->facts = (PcrecDfaFacts){ .edge_read = NULL }` dfa.c
  (`GG 'facts = \(PcrecDfaFacts' src`: 1).
- C5 `GG '^\s+\[PCREC_DSITE_[A-Z_]+\]\s*=' src/ir/dfa.c | wc -l`: 10.
- C6 `GG 'pf_reseed_can_fire\(|dfa_s0_reentered\(|pcrec_dfa_scan_state_written\(' src`: compile.c 5 calls;
  emit_dfa.c definitions plus 2 readers of `pf_reseed_can_fire` (its own wrapper and the precondition (8)
  re-derivation).
- C7 `GG 'emit_req_landmark_move\(|emit_req_reentry_use\(|emit_req_handoff_rest\(|pcrec_emit_req_byte_check\(' src`:
  `emit_req_landmark_move` 2 callers (`pf_emit_handoff`, `pcrec_emit_req_attempt_reentry`);
  `emit_req_reentry_use` 1; `emit_req_handoff_rest` 1; `pcrec_emit_req_byte_check` 3 (emit_dfa.c 2, emit_vm.c 1).
- C8 `GG 'req_pres_spans\(' src`: definition + 1 caller; `GG '^DELEG_SITE\(' src/gen/memfn_sites.def`: 12 rows;
  `GG 'mf_pre\b' src`: 5 (one writer `req_site_define`, two users).
- C9 `GG 'MF_MAX_BACK' memfn/include/memfn.h`: `#define MF_MAX_BACK 8`; `GG 'pcrec_run_omin' src` (req.c owner);
  `GG 'ctx_before' src/gen/known.c`; `scripts/entry LOOK-LOCATE -l 1` (not started; trigger "span_arms unit L3
  has landed, and a bench cell whose rarest bytes sit in a lookbehind").
- C10 `GG 'MF_H_ON_CAND' src`: 0 (kit vocabulary only: memfn/src/compose.c's FIND/ON_CAND row).
- C11 POPULATION at T (built at T): `python3 -I docs/dev/lanes/fliparch_evidence/pop_at_T.py build/pcrec
  $PCREC_TMPDIR/scratch/fliploss1/c1/census.tsv OUT` over the census's 555 keys; result committed as
  docs/dev/lanes/fliparch_evidence/pop_at_T.tsv. All 555 `RX_ENGINE "dfa"`. 313 carry a NEXT block entry test.
  NEXT rows: handoff 202 (primed 188, unseeded 14), memchr[-bounded] 55, byte-class[-bounded] 42, offset-set[-bounded]
  8, run-pinned[-bounded] 6, none 242. Handoff K: 0 on 177, K > 0 on 9 (1: 6, 2/3/4: 1 each), K < 0 on 16.
  So (b)'s handoff population is 202 (25 with K != 0) and E's is the re-seeding rows on primed machines,
  188 + 3 = 191 (on an unprimed machine the seed image of interest is `s0` or the one-byte family, below).
  Non-reseeding rows on primed machines (memchr/byte-class): 68, outside E as the rows stand.
- C12 the emitted shape (built at T): `build/pcrec -p rx --features all -e utf8 --pattern '(?<!.)x'`:
  `RX_DFA_PREFILTER "handoff"`, a 117-cell `rx_forward_primed_seed_state` (9 priming rows x 13 classes), and the
  in-loop entry `if (forward_state == 0 && last_accept_position == (size_t)-1)`: the walk-stuck state is never 0.
- C13 `build/pcrec --features all --emit-facts --pattern '(?<=item )done'`: `RX_REQ_RUN "646f6e65@0"`,
  `RX_REQ_HANDOFF "0"`, `RX_DFA_PREFILTER "handoff"`. The lookbehind's bytes are in no fact.
- C14 `GG '"(handoff-reentry|first-memchr-bounded|first-class-bounded)"' src/gen/emit_dfa.c`; `GG 'dfa_reseed_exact\(' src/gen/emit_dfa.c`: definition + 1 reader.
- C15 `GG 'dfa_s0_cell\(|seed_cell_expr\(|seed_cell_at\(' src/gen/emit_dfa.c`; `GS tests/core/start_readers.tsv`
  rows `dfa_s0_cell` (START0), `dfa_s0_reentered` (FACT), `seed_cell_not_edge_head` (FACT), `dfa_reseed_exact`
  (SEED): 51 data rows in all.
- C16 CHECKS THAT BIND the moved code: `git grep -l -E 'pf_open|pf_close|emit_req_landmark_move|emit_req_handoff_rest|pf_emit_handoff|pf_emit_ofs_reseed|seed_cell_at|reseed_cell_accepts|pf_reseed_can_fire|req_pres_spans|decline_rows|dfact_s0_stale|s0_fresh' $T -- tests/mech tests/lookaround tests/codegen tests/memfn scripts`:
  sabotages S463, S784, S813, S814, S1102, S1701, S1702, S3048, S3072 (pf_close minw), S3073, S317, S3261,
  S4030, S4443, S4444, S4480 (s0_fresh), S4484, S4485, S4489, S526; tests/lookaround/run_product_emit.sh and
  decline_witnesses.py (the decline witness column); tests/codegen run_dfa_stamps.sh, run_offset_skip.sh,
  run_prechecks.sh; tests/memfn/site_manifest.tsv; scripts/m6read_check_sab_anchors.py; plus
  tests/core/start_readers.tsv with `python3 tests/core/start_readers_check.py` (BOILERPLATE: a changed start
  reader). tests/core/product_check.c reads `s0_fresh`.

## Register rows looked up

Search: the register (@T) grepped for every file and function above and for `FLIP`, `seed`, `reseed`,
`landmark`, `handoff`, `prefilter`, `window`, `decline`, `s0`. WHERE re-verified at T for each match.

| register row | why it matches | disposition |
|---|---|---|
| 10 signed start offsets (`struct CandRow`; kit spans start >= `-MF_MAX_BACK` = -8) | S10/S11 state positions at negative offsets | NOT CARRIED: a left-context condition truncated to the 8 nearest positions is still a necessary condition (fewer positions, weaker test), so (b) needs no widening; the row's own trigger ([LOOK-LOCATE] plus a bench cell) is unchanged. WHERE drift: `MF_MAX_BACK` is at memfn.h:308 at T (C9), as recorded |
| 21 one home for "where the search resumes after a failure" (`emit_req_landmark_move`, `CandUse.reenter`, RETRY rows) | S9, S12 | CONDITIONAL: its trigger is "a SECOND re-entry form selectable on any of the three". (b) stated as kit facts (S10, the leaning) adds no form: NOT CARRIED. (b) as a pcrec-emitted check between hit and move IS a second form: RIDES FIRST. A peek before the re-ask (the spike's EP) is a fix in K88's family, also row 21's trigger: RIDES FIRST if the design adopts it |
| 22 one declared rule for the asking CADENCE (`pf_handoff_applies`/`req_landmark_admits`, `pcrec_landmark_margin`, `adaptive-dense`) | E's "fire from which states, peek or not" is a rule about when the scan asks the site | CONDITIONAL: E's base rule (every fresh-start state) is a machine FACT with no run-time input, not a cadence over hits: NOT CARRIED. If the design narrows E for the dense cost with an input the cadence rows share (a margin, a rate, a density), the rule is that table's next member and row 22 RIDES FIRST. Never a run-time adaptive switch (spike verdict; [MEMFN-SKIPSWITCH] BOONIES) |
| 30 NOTED: the landmark-move emitters re-test K's state through one predicate | S9's functions are its WHERE | NOT CARRIED under the S10 leaning (S9's text does not change); its correcting event (A-POSDOM) has not landed. Under a pcrec-emitted check it is corrected first together with row 21 |
| 52 one "is this edge a pure stay" question (`dfa_s0_reentered` is a member) | S8 rewrites `dfa_s0_reentered`'s target | JOINS: the event "any other change to those readers" fires for `dfa_s0_reentered` only. E does not ask the pure-stay test (`tr[s][c] == s`); its change is the reachability target. RM-3 below generalises the target and leaves the stay members as they are; row 52 stays open for them |
| 6c NOTED: emitter facts read back by the driver | S8's `pcrec_dfa_scan_state_written` is a gen answer the driver reads for an opt pass | NOT CARRIED: the edge exists at T and is checked by an agreement test (`seed_cell_not_edge_head`, "two derivations taken at two times"); E widens what it carries and adds no new edge. Its event is [VMREC]/the stream work |
| 12 stream roadmap areas | A-POSDOM (row 30's corrector), A-HYB (ride-along trigger [K88-HANDOFF-DENSE]) | NOT CARRIED: no area's next step is on S1-S11; A-HYB rides only if the peek is adopted on the hybrid (not in scope) |
| 47 one deny mechanism at the seam (or a second `MF_D_*` bit) | a kit-side deny for (b), if the design asks one | CONDITIONAL on H9 |

Rows the note PROPOSES: none outside the remodels below (each lands first, so no row; tier rule: a unit that lands
first gets no proposed row). Noted deviations on touched sites: rows 6c and 30, both disposed above. The note
recommends going against no goal.

"Revisit when" triggers of D-rows naming a site (grep decisions.md for `pf_open`, `s0_fresh`, `decline_rows`,
`emit_req_landmark_move`, `req_pres_spans`): none hit. checkers.md's open rows `seeded-edge-fire` (the
`pf_reseed_can_fire` exemption read on primed machines only) and `s0-fresh-charge` (charge the walk's visited
configurations): both are met by S8/S6. `seeded-edge-fire` CONDITIONAL (only if E reaches unprimed seeded
machines, H3); `s0-fresh-charge` RIDES with RM-2 (the generalised walk visits more targets, so its budget compare
is re-read there).

## Remodels that land first

Each is answer-identical and byte-identical on the whole corpus (gate: no-mover with byte identity), lands
without the feature, and is small (D191 add. 2: listed in the build-go briefing, no go of its own).

- RM-1 (S5, S4). ONE PRIMITIVE "the seed image": the set of states a fresh start can be in (every start-index
  column cell over every priming row and context atom; the `\G` family where the caller asks it), owned by dfa.c
  beside `pcrec_dfa_seed_of`, with a membership accessor. The hand double loops become its callers. Size S.
  Checks that bind: S4484, S4485 (`reseed_cell_accepts`), the precondition (8) re-derivation
  (`seed_cell_not_edge_head`), start_readers.tsv + `start_readers_check.py`, product_check.c. Separable: yes, no
  reader changes its answer. Deletes: the hand (row x atom) loops (a floor of 4).
- RM-2 (S6). THE FRESH-START FACT TAKES ITS TARGET STATE SET: `pcrec_dfa_s0_fresh`'s walk asks "is every reachable
  configuration in a target state that target's fresh start" for a set, called with `{s0}`; the stored fact and
  its trace field keep today's values. Size S. Generic writers it must guard: the reset in `build_dfa_body`
  (a zeroed record claims nothing: keep "false = no proof"), dfamemo.c `dfa_copy`'s `*dst = *src` (a per-state
  array in the record would be shared, not copied, as `edge_read` is: today safe only because a checker-bearing
  machine never enters the memo; the design states which). Checks: S4480, product_check.c, the trace's
  `s0_fresh=` field, the RESEED decline witnesses. Separable: yes. Deletes: the `s0`-only spelling of the walk.
- RM-3 (S1, S2, S3, S8). THE NEXT BLOCK'S ENTRY SET IS A ROW FIELD: each NEXT row declares the state set its block
  opens in (all 14 rows: `{s0}` at RM-3), read by its three readers through the row: `pf_open`'s test,
  `pf_close`'s premise (minw, landing) and the block-fires population (`pf_reseed_can_fire` /
  `dfa_s0_reentered`, whose target becomes the row's set). Size S. Checks: S3072 (minw), S784 (landing), S813,
  S814, S4443, S4444, run_dfa_stamps.sh, start_readers.tsv. Separable: yes (every row's set is `{s0}`, the bytes
  are today's). Deletes: the constant `s0` in `pf_open` and in `dfa_s0_reentered`'s test.
- Conditional RM-4 (row 21 + row 30) ONLY if the design emits a pcrec-side check between the landmark hit and the
  move: the resume question's one slot (row 21's shape) before the second form; row 30 corrected with it. Size M.

Speed gate: RM-1-RM-3 are byte-identical, which is the proof. The feature itself moves bytes on at least 191 + 202
patterns (C11) and carries the timing check (H6).

## The general form and its siblings

THE GENERAL FORM. A restart of the hosted DFA at a candidate is two separable facts, each a necessary condition the
compiler can prove and state, never a lookaround special case:
1. WHERE A RESTART MAY FIRE (E): the scan may leave its state for the next candidate whenever that state is a FRESH
   START (in the seed image, and proved fresh for every configuration that reaches it), not only when it is `s0`.
   Today's rule is the `{s0}` member. The proof is restart theory's, generalised from Lemma S0 (`s0` = the
   empty-past search) to "state q = the search with q's assumed past", with EN / `s0-fresh` widened to every target.
2. WHICH CANDIDATES ARE WORTH IT (b): a candidate landmark whose LEFT CONTEXT (the bytes in the window that the
   restart's seed and the K move read) cannot begin a match is not a candidate. Stated as positions-as-sets (D187)
   at signed offsets from the landmark on the site that already finds it; derived from the machine's priming,
   seed and step tables (any primed hosted DFA: positive and negative lookbehinds, classes, `\b`), not from the
   AST. The k+1 window is the form's own bound: the window covers every byte from the landmark back to the byte
   before the restart's seed position (K bytes plus the seed's context).

The decision family it joins, at T: the NEXT rows' restart (S2), the start-index column and its seed forms
(`dfa_seeds[]`), the decline table (S7), the kit's landmark statement (S10) with its left-context producers (S11:
req.c's run beginning inside a lookbehind, cover's `ctx_before`), and the in-loop skips (`DELEG_SITE(STAY)`,
`pick_skip_states`): the STAY skip answers "skip bytes that keep state q", E answers "leave q for the next
landmark" ([OPT-3-RUNEND]'s run-end skip, priced as a net loss on short runs, is that stay-skip's generalisation,
not E's: the spike's prior-attempts table).

Planned rows that extend the same shape (grep plan.md by tag and vocabulary):
- [LOOK-LOCATE]: "a positive lookaround's fixed part as a LOCATE window span at its signed offset". The same facts
  as (b), used to SEARCH instead of to VERIFY. Fits: under D146/D157 pcrec states left-context facts once and the
  kit chooses verify-after-hit or search-on-window; [LOOK-LOCATE] then needs no second statement path (S11).
- [K88-HANDOFF-DENSE] / [START-DENSE]: the first-position peek (the spike's P) is K88's candidate fix. Fits as a
  row-21 form if adopted (Register rows).
- [OPT-A]: the byte pick and memchr2/3 (spike's (c) and the 4 byte-pick movers): the PRE site's pick, untouched by
  this note; a left-context fact makes the kit's pick better informed but changes no pick by itself.
- [OPT-3-RUNEND]: sibling, not extended.

Unlocks, each with its trigger:
- U-a: the VM attempt loop and the VM hybrid get (b) for free once S10 carries the facts (S12); trigger: none
  needed, it is the same site (unmeasured: the design's census names their cells).
- U-b: the non-reseeding rows on primed machines (68 at T, C11) could take E by becoming re-seeding rows at
  seed-image states; trigger: a mover among them in the design's census.
- U-c: [LOOK-LOCATE] built as a kit choice over the same statement; trigger: its own (a bench cell whose rarest
  bytes sit in a lookbehind).

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| pcrec -> kit, the PRE site (MODULE seam, D146) | `req_pres_spans` (one writer) | the kit's presence renderers; both uses (entry, re-entry) of the one site | today: landmark set, whole run, `omin`; ADDED: left-context positions at offsets in [-`MF_MAX_BACK`, 0), as sets, each a necessary condition of every match whose landmark is the hit | the ASSIGNed position (unchanged meaning: the least hit at or after `lo` whose stated positions hold); a miss = NOMATCH (sound: every match satisfies every stated position) | none new: gen calls the kit as today | yes: the statement is the site's existing struct (D172 window spans), already dumpable; a fact with no verb ("verify" is the kit's) |
| ir -> gen, the machine facts (LAYER, one way) | dfa.c (`PcrecDfaFacts` written in `build_dfa_body`) | emit_dfa.c through accessors (RM-1, RM-2) | the seed image, the fresh-start fact over it | none | gen calls ir accessors (down) | the trace line carries the fact (`s0_fresh=`'s generalisation) |
| facts -> gen, the left-context fact (LAYER) | ONE producer home (design decides: facts layer reading the machine, or dfa.c; never emit_dfa.c reading its emitted tables) | `req_pres_spans` | per-position byte sets at signed offsets | none | facts reads ir (down); gen reads facts (down) | `--emit-facts` row (the spike's `pv[]` is not an artifact) |
| gen -> driver -> opt, the block-fires population (existing back-flow, register row 6c's family) | emit_dfa.c `pcrec_dfa_scan_state_written` | compile.c (5 calls) for scanedge.c's precondition (8) | "the reseed can write the state mid-scan" | - | none new | n/a; the agreement check `seed_cell_not_edge_head` re-derives it at form time |

Alternative seam the design may weigh, not the leaning: the kit's `MF_H_ON_CAND` (FIND, per-candidate pcrec body)
would let pcrec run its own check per hit. It sends a METHOD across (pcrec's verify text inside the kit's loop);
the leaning is the fact form above.

## What is deleted

- RM-1: the hand (row x atom) seed-column loops (at least 4).
- RM-2: the `s0`-only walk spelling (one function body generalised).
- RM-3: the `s0` constant in `pf_open` and in `dfa_s0_reentered`; the premise sentence "runs only at the START
  state" in `pf_close` becomes the row's.
- The feature: nothing deleted in pcrec. It PREVENTS a parallel mechanism: [LOOK-LOCATE] and any later
  left-context user join S10's statement instead of building a second path.

## What the design step must decide

- H1 (S10, S11): the left-context fact's exact definition and derivation from the priming/seed/step tables, its
  home (facts layer or dfa.c), and its precision (per-position sets are what the kit vocabulary carries; a joint
  condition over the window is not). The k+1 window for K > 0 (9 handoff patterns at T) and K < 0 (16) - the
  spike's one-byte rule was WRONG at K = 1.
- H2 (S10, theory): the condition must keep restart theory's row guarantee (§1.4): the landing is at or before the
  first start of BOTH the true match and the empty-past (assumed-past) match. A filter on TRUE left bytes can skip
  a landmark an assumed-past match uses where the window reaches behind the scan position; the design proves it
  cannot, or bounds the window there.
- H3 (S6, S1, theory): E's soundness: Lemma S0 generalised to every seed-image state; EN / `s0-fresh` over the
  image (RM-2's walk with the image as targets); whether E reaches one-byte seeded (unprimed) machines, where
  restart theory's W = 1 argument may already suffice (then checkers.md `seeded-edge-fire` is touched), and the
  DFA hat rows (S13). The witnesses that must stay red under any sabotage: the RESEED decline witnesses (C5), K182's
  `(?<!b)XYZ(?:bXYZ)*c`, `(?<=foobar)\d*x` (the K < 0 re-ask), `(?<=ab)c?d` (the spike's k = 1 finding).
- H4 (S3): `pf_close`'s minw early return and landing store re-argued at a fresh-start state.
- H5 (S8): precondition (8) under E: the scan-edge pass must see the widened block-fires population (a reseed into a
  scan-edge head is refused today by `seed_cell_not_edge_head`).
- H6 (all): the D186 kind of each mechanism and its per-regime evidence (rare, dense, the spike's lit subject,
  512-byte chunks), with the verdict rule frozen before the data (D206 add. 4's noise floor). The spike's costs to
  settle: B shrinks 11 of 85 dense wins (worst `(?<=.)x` x0.82 to x0.87 of the deny); E 8 of 87 (worst `(?<!.)x`
  dense x0.13 to x0.29; with the peek x0.24); BEP flips 2 to about x1.00. The rule that narrows E (which states,
  peek or not) is a declared row, never a run-time switch.
- H7 (S10): the kit request text (main files it, requests.md is single-writer): "does the PRE site's presence
  statement admit left-context window positions at negative offsets on an ASSIGN site, rendered as a check after
  the landmark hit; and what is the scalar form's cost per hit" - a kit ROW event if the vocabulary already
  carries it, a kit SEAM event otherwise (D146; a kit byte move is an abi event only when interface bytes move,
  D207).
- H8 (population): the census of (b) and E at T: 202 handoff patterns and 191 primed re-seeding patterns (C11),
  plus the jitloss lkb-pos cell (C13) and the VM consumers (S12), none of which the spike measured.
- H9 (flags): a public deny per mechanism or a test-only lever (the owner's flag rule: public only if the
  mechanism can be slower; the spike says both can be, in some regime); bit budget against [IFACE-PUSH]'s hard
  trigger; the kit-side deny if one (register row 47).
- H10 (S14): any new stamp value is an interface change (D207: an abi step with D76's re-pin); program-only
  changes re-pin (B) at the same abi.

## Open questions for the owner

- `flip-recovery-bar` (a CONFIRM). TODAY: the speed gate reads "no existing regex gets slower" with "a few percent
  on rare forms" allowed (architecture.md tier 1, the owner 2026-11-17); D186 (TRIAL) gives optimizations a
  stricter, per-regime bar: a unit change may not be slower in any regime beyond noise; a choice change narrows its
  row's condition where a regime loses, and a loss that cannot be narrowed comes to the owner as an EXCEPTION.
  EXAMPLE (measured by the spike, not re-run here): the seed-state skip takes `(?<!.)x` on a rare subject from
  x9.7 to x0.8 of the deny, and on a dense subject from x0.13 to x0.29 of the deny (still about 3x faster than the
  deny, but about twice today's time). LEANING: confirm D186 governs both mechanisms; the design narrows the skip's
  row (e.g. the peek) and brings any residual dense loss to the owner as a named exception, never as a side effect
  of a mean. Records: D186 and its addendum 2 (D186 over D144 for choice rows), D206 add. 4 (the frozen noise
  floor), flipspike_report.md "Verdict per idea" (e).

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT to the design (H6), not to this note; the note measured nothing but the
   population census C11 (deterministic compile stamps).
2. Independent control: RELEVANT to the design: the deny `-fno-long-lookaround-dfa` is not an independent control
   for (b)/E (it removes the hosted DFA); each mechanism's own deny or lever is (H9, D82).
3. What moves when data is regenerated: the population census (C11) moves with the corpus; nothing in this note is
   a pin.

## Appendix: declared-table census of the touched files (at T)

Command C17: for each of src/gen/emit_dfa.c, src/ir/dfa.c, src/opt/scanedge.c, src/opt/dfamemo.c,
src/gen/memfn_sites.c, src/gen/lmwalk.c: `GS FILE | grep -n -E '^\s*(static\s+(const\s+)?|const\s+)[A-Za-z_][A-Za-z0-9_ \*]*\b[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\[[^]]*\])*\s*=|^\s*\}\s*[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\]\s*='`
plus function-pointer arrays `grep -n -E '\(\s*\*\s*(const\s+)?[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\]\s*\)\s*\('`.
46 declaration lines + 2 function-pointer arrays; scanedge.c and dfamemo.c declare none. Classed against the
general form (HOME = the feature adds a row or field there; READER = it reads what the feature changes; SIBLING =
same decision family, untouched; - = unrelated, its readers show no gate on the feature's question):

| table | file | class |
|---|---|---|
| `cand_rows[]` | emit_dfa.c | HOME (RM-3's entry-set field; S2) |
| `next_keys[NK_N]` | emit_dfa.c | READER (keys the offset rows, which are re-seeding rows in E's population) |
| `dfa_seeds[]` | emit_dfa.c | READER (the seed forms write the cells RM-1 enumerates) |
| `dfa_accs[]` | emit_dfa.c | READER (the landing accept replay `acc_emit_top_at` a restart at a seed state also needs) |
| `dfa_edges[]` | emit_dfa.c | READER (scan-edge forms; precondition (8), H5) |
| `site_kinds[]` | emit_dfa.c | READER (the PRE site's kind per entry; S10) |
| `cand_nodes[]`, `cand_absent[]`, `pick_kind_name[]`, `find_table_tag[]`, `acc_value_kinds[]`, `dfa_reprs[]`, `dfa_views[]`, `revend_forms[]` | emit_dfa.c | - |
| locals `ins[]`, `machines[]`, `always_built[3]`, `vmh[]`, `hand[3]` | emit_dfa.c | - (non-static const locals, lists of entries/handoffs) |
| `decline_rows[PCREC_DSITE_N]` | dfa.c | HOME (E's hazard row and witness; S7) |
| `dfact_rows[]` (fn pointers) | dfa.c | HOME (E's fact bit; S7) |
| `prime_walk_rows[]`, `prime_machine[2]` | dfa.c | SIBLING (the priming walk that produces the rows the seed image spans) |
| `ctx_rows[]`, `decline_kinds[DK_N]`, `chk_resolve[2][3]`, `acc_admit[3]`, `build_kinds[]` | dfa.c | - |
| locals `v[2]`, `empty[2]`, `from[2]` | dfa.c | - |
| `pcrec_deleg_sites[DELEG_NSITES]` | memfn_sites.c | HOME for (b)'s statement through the PRE row (no new row) |
| `akind_state_map[]`, `akind_*_name[]`, `routed_kind_name[]`, `stmt_entry_name[]` | memfn_sites.c | - |
| `lm_next_declines[]`, `lm_next_read[]`, `lmwalk_conj[]` | lmwalk.c | SIBLING (the landmark walk: another consumer of a landmark hit followed by a verify) |
| `emit[3]` (struct member, fn pointers) | emit_dfa.c | - |

DELEG_SITE rows (12, C8): PRE = HOME of (b)'s facts; COVER = SIBLING (states a left context at -1); LMHIT =
SIBLING (the landmark walk's hit); STAY = SIBLING (the in-loop stay skip, the other "leave or stay" answer); OFS,
PF, VMRUN, EDGE, VMSPAN, VMSTRIDE, MLINE, N7 = -.
MF_H_* values (7, memfn.h): ASSIGN and ON_MISS = PRE's handoffs (HOME, unchanged); ON_CAND = the alternative seam
(unused by pcrec, C10); ADVANCE = STAY's; RETURN, BOOL, ON_DIFF = -.
