# Tagged DFA registers (captures reported by the DFA): architecture note

STATUS: ACCEPTED 2026-12-12 by the manager (rev 3, r227 fixes diff-checked: every r227 id applied; owner CONFIRMs dfa-reports-captures, tag-default, tag-loss-bar, tag-cap-dial asked) (lane tdfaarch3, 2026-12-12; rev 2 lane tdfaarch2 eaf9f6ddd, reviewed by r227
`docs/dev/reviews/2026-12-12-r227-tdfa-arch2.md`, READY WITH LISTED TEXT FIXES, no further critic round; rev 1 lane
tdfaarch 921b5eab8, reviewed by r226 `docs/dev/reviews/2026-12-12-r226-tdfa-arch.md`, NOT READY)
PATH: docs/design/dfa_engine/ (the D205 family; the brief named docs/design/tdfa_arch.md, ruling R1)
FORM: full (trigger: at least 22 existing decision sites touched (rev 2's 20 plus rows 33, 34), site map rows 1, 2, 7, 8, 13, 15, 16, 17, 18,
19, 20, 26, 27, 29, 33, 34 and the hand-test families of rows 14, 15, 16, 17, 25; mechanisms added: tag edges in the NFA, a tag
member in the per-thread payload, an operation column on DFA transitions, the tagged finisher and, later, start tags
in LOCATE)
TREE: bc98f65072a31d2ec4bcd9e09cb3574f0ba28e5b (`T`, unchanged from rev 1: main moved only plan.md and review
files after T, no cited site moved; build: `make -j16` in the rev 2 lane worktree, whose src/cli/lib/memfn equal
T's (`git diff --stat bc98f6507 HEAD -- src cli lib memfn Makefile`: empty), binary `build/pcrec`)
REQUIREMENTS: plan row [ENG-TDFA] @T; `docs/design/dfa_engine/dfa_captures_research.md` @T (stages 0-4, §5.2, §5.4);
`docs/dev/lanes/capspike_report.md` + `studies/dfacap_spike/` @T (the spike, F3-F5); `docs/design/checkers/checkers.md`
Part 4 "Tag edges in the same state key" (unit U5) and §7.5 @T; `docs/design/checkers/checkers_arch.md` (ACCEPTED
2026-12-01) S9, S15, PR-1..PR-4 @T; `docs/design/eng_compose_arch.md` rev 3.2 (accepted 2026-12-10 per the plan row
[ENG-COMPOSE] and commit 8a0b012a3; its own STATUS line still reads DRAFT) @T: its tagged-dfa-registers block row
(S16, S35, S7/S22, the plan-time card P-66), design questions 3, 8, 11, and its ANSWERED owner question
`vm-guest-under-restriction`; `docs/dev/pred/building_blocks.md` (blocks `tag-edges`, `label-tags-runtime`,
`tagged-dfa-registers`, §10.1) @T; D208 and its addendum 1 @T; the owner's rulings rev4-or-capture (a)
(2026-12-12), capture-before-compose (b) (2026-12-11), compose-first (a) (2026-12-10); the owner's speed gate
(`docs/design/plan_row_bodies/ARCH-STEP.md`, "2026-11-17, the owner on the speed gate") @T; D26.
REGISTER READ: `docs/dev/guide/architecture.md` ride-along register @T (rows 1-51).
REQ-OPEN: none left open by the records for WHAT the feature does; one CONFIRM (`dfa-reports-captures`) and one
question with D195/D186/D206 as background and three open parts (`tagged-admission-gate`: default on or off, which
loss bar, a public dial for the tag cap) go to the owner (Open questions). Sites resting on the first are marked
`CONFIRM dfa-reports-captures`; sites resting on the second, `REQ-OPEN tagged-admission-gate`.
SCOPE (r226 RULING-8): this note is the architecture note for the dfa capture work the owner's capture-before-compose
(b) names ("tag-edges, label-tags-runtime, tagged-dfa-registers"), for PCRE CAPTURES. `tag-edges` is in (sites 3, 5,
6); `tagged-dfa-registers` is in (the rest). `label-tags-runtime` ("a label's value at match time: reset on entering
a branching, last pass's own value", building_blocks.md) is OUT: its construct, a label-only group, does not exist at
T (`git grep -n -E '\(\?<:|label-only|A_LABEL' T -- src`: 0 hits) and PCRE captures do not reset on entering a
branch. building_blocks.md lists it as a dependency of `tagged-dfa-registers`; for stage 1 that dependency is not
exercised. The tag node kind (site 6) must admit a later reset operation; that is a design item, and its order is
main's to set (D193 addendum 6).

## Review r226 outcome (inline, as docs/design/CLAUDE.md asks of living notes)

r226 (2026-12-12, five lenses: aggregation, site-map completeness, register, first-unit identity, ruling check):
NOT READY, text revision by a fresh architect. 39 findings, 32 after consolidation; every count of rev 1 reproduced
at T; no answer-level finding against the tree. The manager ruled every disposition AS PROPOSED (all FIX-NOW to this
revision; REGISTER-8 NOTED; FIRSTUNIT-4 text now, witness to the design step as a PLAN item) and reshaped the owner
questions (Q1+Q2 merged into one CONFIRM; Q3 a CONFIRM in D186/D206 shape with the free-bit count). What rev 2
changed, by finding (each record a finding cites was re-run or re-read at T before it went in; details in
`docs/dev/lanes/tdfaarch2_report.md`):
- Site map: site 14 widened to the success/fill spellings in emit_comb.c (SITEMAP-1, AGG-8); new rows 25 (compound,
  SITEMAP-6), 26 (compile.c's lowering choice, AGG-3, SITEMAP-2), 27 (the `fit.chosen` readers and the `--emit-ir`
  refusal, AGG-7), 28 (caps, levers, fact homes, AGG-4, SITEMAP-5), 29 (`site_kinds[]` and the finisher narrowings,
  AGG-1), 30 (the hand vocabulary, AGG-2), 31 (the payload member's effect at accept, AGG-5), 32 (test re-pin
  population, SITEMAP-4); site 6's command is the union of switch and test spellings (SITEMAP-3); site 17 lists all
  machines and names `adfa` as the precedent (SITEMAP-7, AGG-1 second half); the stage-1 route is stated
  ("Stage 1's route" below).
- Register: rows 30, 6a, 6c, PR-I disposed naming emit_dfa.c:8849 (REGISTER-1, -2); rows 5, 6b, 9, 10, 21, 46
  (REGISTER-3); checkers_arch PR-1..PR-3 and eng_compose PR-B, PR-E, PR-F, PR-I (REGISTER-4); roadmap A-SEAM,
  A-DFATOP, A-ENTRY, A-REV, A-ISL, H-LADDER, H-FLAGS (REGISTER-5); RF-1 CONDITIONAL (REGISTER-6, FIRSTUNIT-5); the
  trie row folded into site 4, the stay row CONDITIONAL, a status column (REGISTER-7).
- Remodels: RF-1 binding rows by anchor location (FIRSTUNIT-1); RF-2 states its divergence and is a diagnostic mover
  (FIRSTUNIT-4); RF-3 binding rows, byte shapes and its order with RF-1 (FIRSTUNIT-2, -3); RF-4 its own rows at T
  (FIRSTUNIT-6); new RF-5, the payload members as declared rows (AGG-5).
- Rulings: D-row list re-glossed (RULING-3, -10: D46, D75, D158, D163 addenda 2-3, D185, D186, D193, D206 added or
  re-classed); D208 addendum 1's third sentence quoted and both tag-set writers named (RULING-4); a rev 3.2 S-id
  mapping and dispositions of its questions 8, 11 and P-66 (RULING-5); the scope sentence above (RULING-8); the free
  bits 5, not 6 (RULING-2); the owner questions reshaped (RULING-1, -6, -7, -9).
- One correction to a finding as written: FIRSTUNIT-3 calls a normalising success writer an abi bump (D76/D94); D207
  (2026-12-09) makes a program-text change a program-only byte move, not an abi step. RF-3 says which.

## Review r227 outcome (inline)

r227 (2026-12-12, short arch re-check, three lenses: aggregation, register, ruling/owner questions; the coordinator
ran the anchor map over the remodels' ranges in place of a first-unit lens): READY WITH LISTED TEXT FIXES, no
further critic round. 22 findings (21 after consolidation), no answer-level finding; r226 closed in substance (29
CLOSED, 2 PARTLY, 1 NOTED). The manager ruled every disposition AS PROPOSED (all FIX-NOW, text), the two r226 PARTLY
items to close here, and `tagged-admission-gate` RESTATED WHOLE (D195 as background; open: default on or off, which
loss bar, a public dial for the tag cap). What rev 3 changed, by finding (every record a finding cites was re-read
or re-run at T first; commands C-52..C-60; details in `docs/dev/lanes/tdfaarch3_report.md`):
- Aggregation: new site 33, the entry table and the finish-at form behind `_match_caps`, and its remodel RF-7
  (AGG-1); site 24 re-classed a sibling with a PROPOSED noted-deviation row and an unlock (AGG-2); new site 34, the
  declined-optional-DFA-move mechanism D206 built, classed SHARED, its remodel RF-9 and PR-C re-read (AGG-3, with
  RULING-5(c)'s decline face); site 17 names the Job's private machine lists, the start table's machine column and
  the tagged NFA's home, CONDITIONAL remodel RF-8 (AGG-4, AGG-5); D75's elision named the zero-tag member, with its
  hazard and unlock (AGG-6); a Seams row "DFA build -> engine selection" (AGG-7).
- Register: row 19 per walker in a touched file, row 46 with it (REGISTER-1); A-VERDICT and A-REV disposed against
  their real trigger lines (REGISTER-2; closes r226 REGISTER-5, PARTLY); A-KIND, A-SKIP, A-FACTS, H-COUNTS, H-SITES,
  A-REC rows (REGISTER-3); rows 3 (the `--emit-ir` arm), 8, 22, 47 and PR-K (REGISTER-4); the lowering choice is a
  remodel that lands first, RF-6, and its proposed register row is withdrawn (REGISTER-5; closes r226 AGG-3 +
  SITEMAP-2, PARTLY).
- Rulings: D44 item 6 CROSSED and relied on (RULING-1); D67 (1)'s node-why precedence an RF-2 invariant, the unlock
  reworded (RULING-2); D1 CROSSED (RULING-3); D163 client 7 (RULING-7); D19 and D119's addendum relied on
  (RULING-8); Q2 restated whole (RULING-4, -5); Q1's predicate-side record, the owner's 2026-11-30 words and its
  "what remains" list (RULING-6); the open A-VERDICT frame named in Q1 and the A-VERDICT row (RULING-9).
- Coordinator: RF-3's binding list by anchor location adds S190, S235, S82 (COORD-1); every remodel's list re-run
  with main's `scripts/anchor_map.py` (C-52).

## Goals served

- **Goal 1 (one home per question).** Questions the feature changes the answer of are asked in more than one place
  today: "does this artifact need live captures the chosen machine cannot report" (three spellings, site 2, plus the
  `--emit-ir` refusal's explanation, site 27), "a DFA search succeeded: write the match, fill the groups it cannot
  set" (four writers in emit_dfa.c plus emit_comb.c's anchored `_match_caps` fill, site 14), "what does this
  start-table row's act do" (register row 1, sites 15-16), and "what does a payload member do at accept" (inline in
  `clo_accept`, site 31), "which body answers `_match`/`_match_caps`" (a narrowed copy of the FINISH acts mapped by a
  ternary and re-tested for `match_own`, site 33), "an optional DFA move declined: retry without it, carry its WHY"
  (one single-purpose mechanism for the lookaround product, site 34), "which lowering builds the exact NFA" (a
  ternary chain, site 26) and "which machines does this Job hold" (four hand lists, site 17). Each gets one home
  before the feature edits it (RF-1..RF-3, RF-5..RF-9; RF-1, RF-5, RF-8, RF-9 CONDITIONAL on the design's branch).
- **Goal 2 (data with its writer; accessors).** The feature adds the first OUTPUT field of a built machine that
  survives minimization (transition operations, site 10): checkers_arch PR-4's own event. `NfaLower` gains a member
  (site 5) whose generic writers and memo key are hazards; the lowering CHOICE (site 26) is an inline chain today.
- **Goal 3 (seams).** No new seam. Tags live inside pcrec's NFA -> DFA -> emit layer chain, one way. Two existing
  module seams carry moved VALUES: the emitted artifact's contract (match_api, `RX_NCAPS`, `RX_ENGINE`, site 20) and
  the kit seam, whose site kind moves for the patterns that leave the VM hybrid (site 29; no new fact).
- **Goal 4 (remodels ride along).** Register row 1 rides first IF the design adds a FINISH act (RF-1, conditional);
  PR-4 rides first (RF-4); eng_compose PR-C rides first with RF-9 (conditional); RF-2, RF-3, RF-5..RF-9 are this
  note's own units; one proposed register row (site 12), CONDITIONAL, and one proposed noted-deviation row (site 24).
- **Traded against:** goal 1's "One question, one primitive" at site 24, for now: D164 B3's end-mark distance set
  stays a separate position-carrying mechanism beside the tag registers (a PROPOSED noted-deviation row, Register
  section; its correcting event is an unlock). The gate above the goals is the hazard: the captures-only population (820
  patterns at T, C-38) leaves the VM hybrid for a new machine, so its speed changes by construction; every pattern
  without a live capture must emit byte-identical code (no tag, no operation column).

## Requirements read

**What the feature is** ([ENG-TDFA]; research memo §4-§5; checkers.md Part 4): capture (and later start) positions
carried as tags on NFA edges, resolved by the same priority subset construction (D3) that builds today's states, so a
pattern with declared captures can be answered with its captures by a DFA artifact. Stage 1 of the memo is an
anchored, copy-free tagged FINISH "in place of `rx_match_anchored` inside the hybrid's window protocol" (memo §5.2);
stage 4 is start tags in LOCATE (removes the reverse pass, serves `\K`). The spike measured 0 mismatches against
libpcre2 on 70 hard cases and on 730 of 815 captures-only patterns (751,945 subjects); fixed-offset classes plus
colouring made the machine copy-free (F4), optional-group doubling bounds the state growth (F5, worst case 513
states for ten optional groups), K18's state identity rides the closure key (F3).

**Stage 1's route (r226 AGG-1 second half; an architecture fact, not left open).** Two readings of "a tagged FINISH
in the hybrid window" grow different columns: (A) the artifact stays a VM hybrid (`RX_ENGINE "vm"`, `fit.chosen ==
ENGM_VM`) and only its finisher changes, which grows the VM route's FINISH asks (eng_compose S37, PR-L) and keeps a VM
program in an artifact that never runs it; (B) the artifact is a DFA artifact (`fit.chosen == ENGM_DFA`, `RX_ENGINE
"dfa"`) whose FINISH is a tagged anchored machine at the place the hybrid calls `rx_match_anchored`, i.e. D156's
LOCATE x FINISH with a DFA finisher. This note takes (B): the records require it (D208 addendum 1, the owner: "it
doesn't cause a drop to vm"; `vm-guest-under-restriction`, answered: under `--engine=dfa` "a piece with a proved DFA
route compiles"; D185: `RX_ENGINE "dfa"` iff no choice-family record other than ACCEPT and no barrier is reachable),
and (A) would leave `--engine=dfa` refusing the patterns the owner's answer says compile. Consequences carried by the
map: the columns that grow are the DFA side's (`cand_rows[]` FINISH or `acc_value_kinds[]`, site 16; the machine on
`Job` beside `adfa`, site 17; the lowering choice, site 26), and every `fit.chosen` reader that reads "DFA artifact"
as "no live captures" changes meaning (site 27). The precedent home is `adfa`: the DFA artifact's anchored
match-here machine (`pcrec_bs_match_here`, `build_anchored_dfa`, `Job.adfa`), which the tagged anchored machine
widens or sits beside (site 17; a design item). This is confirmed with the owner inside `dfa-reports-captures`.

**Vocabulary** (each grepped at T; zero-hit terms are new shapes): A_CAP, `want_caps`, `ncap`, `forces_captures`,
`PF_KIND_LIVE_CAPTURE`, `ENGM_VM`/`ENGM_DFA`, `fit.chosen`, `analyses[]`, `island_refuse`, `ast_bare`, `trie_key`,
`NfaLower`, `pcrec_nfa_lower_product`/`_erase`/`_island`, `N_CLASS..N_ACCEPT` and `N_TAG` (0 hits, C-7),
`Prod`/`PAY_DIST`/`PAY_OBL`, `clo_accept`, `acc_admit[]`, `adist`, `build_kinds[]`, `dhash`/`intern`/`pay_same`/
`view_same`, `DView`, `DState.tr`, `pcrec_refine_coarsest`, `clo_walk`, `PcrecBuildSite`, `decline_kinds[]`,
`fit_rungs[]`, `limits.def`, `axes.def`, `harness_levers.def`, `facts.def`, `tag_shape` (0 hits), `Dfa.tagged`
(D164 B3, a DIFFERENT "tagged", site 24), `acc_value_kinds[]`, `dfa_reprs[]`, `cand_rows[]`, `CRA_*`, `CAND_FIN_*`,
`CAND_ROUTE_VM`, `cand_finish_of`, `pcrec_cand_finisher_dfa`, `site_kinds[]`, `CT_*`/`CAND_HAND_*`,
`start_landing_applies`/`land_char`, `emit_search_success`, `emit_dead_group_fill`, `emit_anchored_match_caps_def`,
`dfa_artifact_ncaps`/`pcrec_dfa_ncaps`, `iter_retry_rows[]`, `nfa_splice`, `M_match_start_reset` (`\K`),
`br_strip_caps`, `RX_NCAPS`, `RX_ENGINE`, `RX_ENGINE_WHY`, match_api §3.3 and §5, "tdfa"/"tag_reg" (0 hits, C-33);
rev 3 (r227): `entry_rows[]`, `PcrecEntryShape`/`match_own`, `PcrecFinForm`, `dfa_match_form`, `comb_finish_at`
(C-53); `prime_pool_emit`, `dfa_prime_of`, `job_cleanup` (C-54); `CandMach` bits `CAND_M*`, `CandRow.needs[].mach`,
`cand_path_of`, `always_built[]`, `anchored_ok` (C-55); `decline-product`, `FIT_DECLINE_PRODUCT`,
`FIT_CARRY_LOOKWHY`, `look_decline_why`, `look-declined`, `ESEL_DECLINED_LOOK_DFA`, `product.dfa` (C-56);
`PF_KIND_LIVE_CAPTURE` (C-58).

**Rulings this note crosses or relies on** (plain grep of decisions.md at T for the vocabulary and the frame's nouns
"engine", "captures", "admission", "tag", "group 0", "NCAPS"; each re-read at T for rev 2; rev 3 adds D1, D19, D44
item 6, D67 (1), D119's addendum, D163 client 7 and D195's rule, each re-read at T, r227 RULING-1..-8):
- D1 (two engines; "Hybrid: DFA prefilter/islands, VM for captures and irregular constructs"): CROSSED, in its
  "VM for captures" part, which D185 (one stream, `RX_ENGINE` derived) and D208 addendum 1 (a declared capture
  described in DFA states "doesn't cause a drop to vm") already supersede; APPROACH.md's feature table reads "VM (or
  tagged-DFA later)" at T.
- D19 (thread-safety; Revisit-when: generated mutable state, "a captures buffer ... must be caller-provided or
  stack-local, never static"): relied on. Tag registers are new mutable state in a DFA artifact: they live on the
  stack or in caller-provided memory, never at file scope (binds site 13's emitted forms).
- D3 (priority subset construction; Revisit-when captures): relied on; its trigger is met, the tagged construction is
  D3's own generalisation (general form below).
- D9 (trie same-branch sharing; Revisit-when "captures land"): trigger MET (site 4). A met Revisit-when is a
  decision-log matter: the design step records D9's addendum with its choice (key or decline), not a register row.
- D31 (the capture group's erasure in the NFA): relied on; the tags record (site 3) is the place it stops being total.
- D42 item 2 ("`RX_NCAPS > 1` implies the VM"): CROSSED at site 20; already moved once, by D75 (below). CONFIRM
  `dfa-reports-captures`.
- D44 item 6 (E-7: "`--engine=dfa` on a captures-default pattern REFUSES cleanly (never silently implies
  --no-captures), diagnostic names `--no-captures` as the way to get a DFA artifact"): CROSSED in its first half (a
  tag-admitted captures pattern compiles under `--engine=dfa`, and the diagnostic no longer always names
  `--no-captures`), the origin of the refusal Q1 moves and RF-2 rewrites; RELIED ON in its second half: a pattern the
  tags do not admit still REFUSES under `--engine=dfa`, never silently downgraded (consistent with the
  `vm-guest-under-restriction` answer). Its text moves with D42.2's in the spec hunk (site 20).
- D46 (every strategy-selection point is OBSERVABLE and FORCEABLE): relied on, and it DECIDES two things rev 1 left
  conditional: the tagged choice is reported by a stamp (a new value of an existing stamp at least; register row 7a
  below) and is forceable by a lever (site 28). Which stamp and which lever table are the design's.
- D67 (engine verdict shape): relied on; the `captures` row stays a row. Its Contract (1) is CROSSED-adjacent and
  binds RF-2: "`forces_captures` is REQUEST-derived ... and does NOT retire", and the `--engine=dfa` ordering fix
  "take the captures branch only when no NODE-derived analysis contributed a why" (select_engine.c's "THE ORDERING
  FIX", the `!node_why` conjunct at :1675). RF-2 KEEPS that precedence as an invariant (a node-derived why wins over
  the captures text); the unlock below NARROWS the captures row's applies for admitted patterns and does not retire
  `forces_captures`.
- D75 (dead-capture elision, owner-CONFIRMED 2026-08-25: "the dead group stays DECLARED ... only the engine choice
  moves"): the precedent for site 20 (a DFA artifact with `RX_NCAPS > 1`, contract otherwise unchanged); rev 1
  attributed it to "wave G" without citing the ruling.
- D77 (build under measurement): relied on; start tags (stage 4) are an unlock with a trigger, not a unit.
- D80 (spec in the same change): site 20 moves the contract; RF-2 moves refusal text (its spec hunk).
- D119's addendum (2026-09-23, the owner: "compare capturing vs capturing and non-capturing vs non-capturing engine
  runs ... a cell never crosses classes"): relied on. The timing check of `tagged-admission-gate` and Standing
  question 1 is CLASS-PURE: the tagged capturing artifact against today's capturing VM hybrid, never against the
  `--no-captures` DFA.
- D124 (an engine-local copy of a shared decision is a defect): relied on by RF-2.
- D156 addendum 3 (start tags replace landing's admission in place): relied on, site 15.
- D158 (optimizations never reduce any pattern's ability to complete): BINDS sites 17-18 and 28: every tagged cap or
  decline falls back to an artifact that completes wherever today's VM hybrid completes (a give-up may become an
  answer, ONE_WAY; never the reverse). Rev 1 cited it as compound client 2 (that is D163 addendum 1).
- D163 addendum 1 (client 2: captures by DFA LOCATE + VM FINISH): sibling (the composite form of the same pair).
  D163 addenda 2-3: CROSSED (text made stale): addendum 3's limit "a DFA part produces no group spans" stops holding
  for a tagged part, and addendum 2's CAPTURES ON DEMAND "otherwise to the VM" gains a DFA alternative. Client 7
  (CONCATENATION SPLIT, filed the same day, PARKED): CROSSED likewise (r227 RULING-7): its admission (2) "only where
  A's group spans are produced (VM part or derivable)" and (3) "A capture-free unless (2) applies" restate addendum
  3's limit, and a tagged DFA part produces group spans. The design's spec hunk names all three; compound's own sites
  are row 25.
- D164 B3 (end-mark tagged machines): a SIBLING, not a namesake (r227 AGG-2): today's mechanism for carrying a
  position through the subset construction as a distance set at accept; site 24 disposes it.
- D185 (one stream; `RX_ENGINE` a DERIVED stamp, "a later value change is a D80 event"): relied on, the record for
  "`RX_ENGINE` stays dfa, no third engine value" (CONFIRM `dfa-reports-captures`); rev 1 glossed it as the VM island.
- D186 (unit vs choice changes; a choice change is a row, "no regime loses beyond noise; a losing regime narrows the
  row's condition"; addendum 1 A1 "No cost-based departure ships until the cards are measured"): the bar for the
  tagged admission (CONFIRM `tagged-admission-gate`); rev 1 glossed it as the checker build.
- D193 (the group-0 rule: "inside an alternation it needs one capture's tracking (VM today)"; addendum 1, a
  non-adjacent `(*scan_substring:...)` likewise; addendum 6, main orders the shared blocks): CROSSED as an unlock
  (both "VM today" routes become tagged-DFA routes once tags exist; General form, unlocks) and relied on for the
  scope sentence.
- D194 addendum (2026-11-12: COND-FAMILY and ENG-TDFA one body; the product's state identity carries tags): relied
  on; the tag member joins the checker product payload (sites 7, 31).
- D195 (public option bits follow caller effect; IFACE-PUSH's hard trigger at 4 or fewer free): RELIED ON, and it
  RULES the deny-vs-lever half of `tagged-admission-gate` (r227 RULING-4): its context records the owner's
  2026-10-29 rule, "a public deny flag only for a mechanism that can be SLOWER on real input; a work-removing change
  whose risk is a wrong answer gets a test-only lever", applied in the decision ("Let's do the 20 plus drop"). Free
  bits at T: 5 (bits 59-63; bit 55 the kit's), command C-42; rev 1's "6" was stale (bit 58 went to U3's deny).
- D205, D207 (an emitted change is an abi event only when it changes interface or scaffolding bytes): relied on, site
  13 and RF-3.
- D206 (U3): the shape precedent for `tagged-admission-gate` and, in code, for site 34 (r227 AGG-3). Its four
  rulings: (1) one cells budget, every overflow exit declining to today's artifact; (2) a PUBLIC deny
  `-fno-long-lookaround-dfa`; (3) "The cells budget gets a PUBLIC size dial now"; and addendum 1 (the dial is
  RAISE-ONLY), addendum 2 (no `--tune` cell until after the bench), addendum 4 (the frozen bench verdict rule with a
  noise floor). The decline it built (`decline-product`, site 34) is the mechanism a tagged decline would join.
- D208 and addendum 1: relied on. The owner's words (verbatim): "It's declared a capture, but because it's able to be
  described in dfa states, it doesn't cause a drop to vm". Main's reading, its three sentences: (i) REPORTING a
  declared capture is tagged-dfa-registers' job; (ii) MATCHING a backreference on the DFA needs its own proof
  ([BACKREF-FINITE], [BREF-SPAN]), out of scope here except as a sibling; and "Per-group demand (this entry's (1)) only
  decides whether an UNREAD group pays for (i)". So the tag set has TWO writers over time: today's whole-pattern
  strip (the live (D75) A_CAPs that survive `br_strip_caps`, site 23) and the future per-group input ([GROUP-DEMAND],
  STATE:not-started at T), which couples to [BACKREF-FINITE]'s expansion (`([ab])c\1` -> `(a)ca|(b)cb`, group 1
  tagged in each branch). Sites 3/5 carry it.
- Checked and no consequence: D44's other items (NULL caps for existence-only callers, unchanged), D49 (supersedes only D42.3), D59
  (`slot` keyed on `want_caps`, not the engine: a tagged artifact stamps real slots unchanged), D134, D196 (cite D194
  for unrelated reasons) (r226 ruling lens's sweep, re-read).

**rev 3.2 (eng_compose) re-checked by the sites its tagged-dfa-registers row names (rev4-or-capture (a); r226
RULING-5):**

| rev 3.2 | what it says capture touches | this note | held / changed |
|---|---|---|---|
| S16 | `cand_rows[]` (`landing`, FINISH rows), `cand_nodes[]`, `decline_rows[]` | sites 15, 16, 30 | held; rev 3.2's "a new FINISH act" is CONDITIONAL here (design question 3; RF-1) |
| S35 | `acc_value_kinds[]` (`tagged`, `dist`, `plain`) and `revend_forms[]`' `tagged` form | sites 16, 24 | held (the value-kind branch of design question 3) |
| S7 | `decline_kinds[]` (9 rows) | site 18 | held: a decline kind for the tag cost |
| S22 | `PcrecBuildSite` + the DECLINE frame (an optional machine's decline in place) | sites 17, 18 | held; D158 binds the decline's target (today's artifact) |
| plan-time card (P-66) | registers as plan data; the DFA graph as a midstep carrying its stretches (unlock 3, trigger "the first realizer other than today's CPU emitter") | none at stage 1 | untouched: stage 1 emits through today's CPU emitter, so P-66's trigger does not fire. The register COUNT is a plan-time fact the card would carry; whether it is stated before text (6c's direction) is a design item (site 18) |
| question 3 | FINISH row or accept value kind | site 16 | handed to the design (unchanged) |
| question 8 | where backreferences on the DFA live; lockstep-or-lazy | none | untouched: backreference MATCHING is out of scope (D208 add. 1 (ii)); lockstep-or-lazy is size-policy's; this feature's caps decline to today's artifact (D158), consistent with either answer |
| question 11 | the engine-switch cost and the run-wide choice | CONFIRM `tagged-admission-gate` | not needed at stage 1: under route (B) an admitted pattern runs no engine switch; tagged-vs-VM is a whole-pattern D186 choice row judged by the timing check. Question 11 binds when a tagged stretch sits beside a VM stretch in one artifact (D163 client 2's composite), not here |
| "needs NONE of PR-B..PR-J" | - | Register table | held, with two CONDITIONAL departures marked there: PR-C (rev 3: its event is met by a tagged decline that joins D206's `decline-product` rung, site 34, RF-9; rev 3.2 did not consider that mechanism) and PR-D (only if the design adds a per-attempt count) |

**Built or superseded at T** (`git log --oneline --grep='ENG-TDFA\|dfacap\|capspike' bc98f6507`): the research memo
and census (db0d874aa), the spike (13bd7c026), the [START-LANDING] filing (afb8da843), the plan chaining (e102f5c48,
c30007d5d, a63bf9e23). No product code: `N_TAG` 0 hits (C-7), "tdfa"/"tag_reg" 0 hits (C-33). The checker product
payload it joins is BUILT (dark, checkers U2: `PAY_DIST`, `PAY_OBL`, C-9), and a first slice of PR-4 is built with
it: `pcrec_dfa_view_accept`/`_adist`/`_edge` (internal.h, "PR-4's accessor pair", C-43). Dead-capture elision (D75)
is BUILT (`dfa_artifact_ncaps`, `emit_dead_group_fill`, C-24, C-17) and already SUPERSEDES the text "NCAPS is 1 on
any DFA-compiled artifact ... NCAPS > 1 implies the VM engine" in lib/pcrec.h (C-25) and match_api §5 (`(a){0}b`
reports `RX_NCAPS 2`, `RX_ENGINE "dfa"` at T, run): stale text, a fix the feature's spec hunk carries anyway.

**Today** (build/pcrec at T, `-p rx -o - --pattern P`, the `#define` lines read; re-run for rev 2):
- `(a|b)c`: `RX_NCAPS 2`, `RX_ENGINE "vm"`, `RX_ENGINE_WHY "capture group at pattern offset 0"`, `RX_VM_PREFILTER
  "hybrid"`.
- `x(a|b)+y`: the same, offset 1.
- `(a){0}b`: `RX_NCAPS 2`, `RX_ENGINE "dfa"` (D75's dead group).
- `(a|b)c --engine=dfa`: refused, "this pattern requires captures (on by default); pass --no-captures for a DFA-only
  artifact, or omit --engine=dfa (pattern offset 0)".
- `--emit-ir` on `abc` and on `(a){0}b` (no `-o`): both refused with the same text, "... this pattern compiles to the
  DFA engine because every capture slot it promises is permanently UNSET (a zero-count repeat, reached only through a
  call). Pass --engine=vm for the VM program". For `abc`, which promises no slot, the explanation is wrong today
  (site 27; reported to the manager as a diagnostic observation, not this feature's).
- Census at T (C-38, the research memo's own instrument, run by rev 1 under `scripts/boxlock run`; not re-run by rev
  2, r226's site-map lens reproduced every C-n): population 6,508 distinct patterns (corpus 6,230, pcrec-bench 278);
  2,856 VM; 1,734 VM for "capture group"; 820 of those compile to the DFA under `--no-captures` (captures-only: 798
  corpus, 22 bench; 714 of them run the VM with the hybrid prefilter, 106 with none).

## Site map

| # | site (file, function or table) | command | today | class | goal/rule |
|---|---|---|---|---|---|
| 1 | select_engine.c `analyses[]` row `captures` / `forces_captures` | C-1 | ENGM_VM when `want_caps && ncap > 0` and a LIVE capture (D75's elision through the live-capture kind bit); why "capture group at pattern offset N" | ROW (the row's applies reads the tag-admission answer; CONFIRM `dfa-reports-captures`) | goal 1; Decisions are declared tables |
| 2 | select_engine.c the `--engine=dfa` override's captures branch (:1675) and `island_refuse`'s captures text (:605) | C-2, C-3 | both re-test `!node_why && want_caps && ncap > 0` beside row 1, LIVENESS-BLIND (row 1 is liveness-aware): the three spellings DIVERGE when every capture is dead and a non-node row (`look-declined`, `dfa_overflow`) excludes the DFA | SHARED (question: "live captures the chosen machine cannot report?"; survivor: row 1's recorded verdict) -> RF-2, a diagnostic mover | goal 1; One question, one primitive; D124 |
| 3 | nfa.c `ast_bare` and its call lines | C-4 (11 hits) | A_CAP is invisible to the NFA: the capture-erased machine equals the capture-free one | WIDEN (the lowering reads a tags record with TWO writers over time: today's whole-pattern strip and [GROUP-DEMAND]'s per-group input, D208 add. 1; designed: checkers.md U5, checkers_arch S15) | goal 2; A shape states the inputs it covers |
| 4 | nfa.c trie spine (`trie_key`, the same-branch prefix share) | C-5 | shares byte-equal branch prefixes; capture boundaries are not in the key (D9) | WIDEN, the feature's own (no content without tags): the key covers tag identity, OR the trie declines a tagged branch (design item; D9's met Revisit-when recorded as its addendum). Not a register row (r226 REGISTER-7) | goal 2; D9 trigger met |
| 5 | internal.h `NfaLower` {tails, ntails, body, look, island} | C-6 | the lowering record; generic writers: positional initializers in nfa.c (`pcrec_nfa_lower_erase`/`_product`/`_island`), compile.c, and dfamemo.c's two record copies (whose comment anticipates "a later `tags`"); the memo key compares `lower.look` only, and bypasses island/checker builds | WIDEN (a `tags` member, two writers as site 3) + memo-key FEATURE OBLIGATION (checkers_arch S9) | goal 2; A shape states the inputs it covers |
| 6 | NFA node kinds and their readers, switch AND test spellings: dfa.c, nfa.c, kset.c, dfamemo.c's kind list, known.c, lmwalk.c | C-7, C-8, C-8b, C-8c | no tag kind; 3 `switch (st->k)`, 4 `case N_ACCEPT`, 22 `->k ==/!= N_` tests (nfa.c 7, dfa.c 13, known.c 1, lmwalk.c 1) | WIDEN (a new node kind; every reader of C-8 + C-8b + C-8c decides it; known.c and lmwalk.c read the forward NFA's kinds for their walks: AS-IS if the tag kind is epsilon-transparent to them, a design item) | goal 2 |
| 7 | dfa.c checker product payload: an interned `IdTab` tuple (dist, then sorted (checker, state) obligation pairs), positions `PAY_DIST`, `PAY_OBL` (an enum; comment above `chk_resolve`: "the span rows (U7) and the PEEK row (§7.5) join above these") | C-9 | a per-thread payload id interned into the state key, present only when a checker exists (`nchk > 0`); written positionally (`pr->tmp[PAY_DIST]`) | WIDEN (a tag version vector joins; payload presence widens to "a checker OR a live tag"); its member shape is RF-5 | goal 2; D194 add. |
| 8 | dfa.c `build_kinds[]` | C-10 | three state forms: checker-free (no payload), product-upcoming, product-consumed | ROW (the tag-bearing form, or the checker-free row's applies reads "no payload member" rather than "no product") | Decisions are declared tables |
| 9 | dfa.c state identity `dhash`/`intern`/`pay_same`/`view_same` | C-11 | keys on per-atom views + payload id | AS-IS, CONDITIONAL: tags enter only as a payload member (checkers.md G4); if the design puts tags in the view, WIDEN | goal 2 |
| 10 | internal.h `DState` transitions (`tr`) and their generic copiers (dfa.c realloc/memset in `intern`, minimize.c calloc/memcpy, scanedge.c malloc/memcpy, dfamemo.c whole-record copies) | C-12 | a transition is a target state, no operation | WIDEN (an operation per transition) + ACCESSOR (checkers_arch PR-4: its named event) -> RF-4 | goal 2; accessors |
| 11 | minimize.c labels over the partition primitive | C-13 | labels: byte classes, EOL view, END view, SW twin; accept values keyed; payload dropped after minimization | WIDEN (the label covers the transition's operations; checkers_arch PR-1's primitive takes it as an input) | goal 2 |
| 12 | "a self-loop is a stay" readers: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered` (`tr_cell` is the table writer); scanedge.c; known.c; and the kit's stay/edge sites they front (`DELEG_STAY` emit_dfa.c:10503, :10532; `DELEG_EDGE` :14344) | C-14, C-15, C-16, C-40 | infer stay/no-op from `tr[s][c] == s` (at least 8 functions; scanedge.c reads `tr[` 28 times, not all stay tests) | SHARED, CONDITIONAL: only if the design lets an operation-bearing machine take a scan, skip or stay form (its admit arm reaches the kit's DELEG_STAY/DELEG_EDGE sites, a self-loop with an operation is not a stay); else a decline row. Proposed register row | goal 1; One question, one primitive |
| 13 | emit_dfa.c emitted forms: `dfa_reprs[]`, `emit_attempt`, the island tables | C-36 | table/branch forms emit target states only | ROW (an operation-bearing form per repr, or a repr declines); an abi event only where it changes interface or scaffolding (D207, roadmap H-ABI) | Decisions are declared tables |
| 14 | success writers: emit_dfa.c `emit_search_success` ("THE ONE SUCCESS SITE of a DFA search body", 10 callers) and three other group-0 writers (`emit_island_retry`, `pcrec_emit_dfa_retry`, `emit_attempt`), all four calling `emit_dead_group_fill`; emit_comb.c `emit_anchored_match_caps_def`'s own inline UNSET loop (:543-544, `_match_caps` on `_search`'s success) and `emit_match_caps_def`'s copies | C-17, C-18, C-44 | at least SIX spellings of "write the match, fill the groups it cannot set" (four writers, one fill, emit_comb.c's inline fill); three byte shapes among the four writers | SHARED (survivor: one success writer; the capture write joins it; emit_comb.c's fill reads the same answer, else `_match_caps` reports UNSET groups `_search` reports live) -> RF-3. Hazard (r227 AGG-6): the fill's gate (`cand_finish_of == CAND_ROUTE_VM \|\| dfa_artifact_ncaps <= 1`, emit_dfa.c:1921) rests on D75's premise "A DFA artifact with `ncaps > 1` is exactly that pattern: every group above 0 is PERMANENTLY unset" (:679-681), which a tagged DFA artifact breaks: the one writer's fill reads the tag set, never that premise. emit_comb.c's anchored `_match_caps` body is not only a fill: it DELEGATES to `_match`, which returns a length only (site 33) | goal 1; One question, one primitive |
| 15 | emit_dfa.c `cand_rows[]` RECOVER `landing` (`start_landing_applies`, fact `land_char`) and the `CRA_*` switches | C-19, C-22 | landing admits a start by a landing byte; acts dispatched by 29 switch/test lines | ROW (start tags replace landing's admission in place, D156 add. 3; stage 4, an unlock); register row 1 | Act through the row |
| 16 | emit_dfa.c `cand_rows[]` FINISH (`CAND_FIN_*`) and the `cand_finish_of == CAND_ROUTE_VM` tests | C-20, C-21 | five finish acts; verify-at on the VM route is today's hybrid finisher; 27 act tests + 27 route tests (one of them inside `pf_emit_handoff`, :8849, the writer of `Job.req_handoff_vm`) | ROW (a tagged FINISH taking SPAN/AT) or an `acc_value_kinds[]` row (C-23): eng_compose design question 3; register row 1 rides first only on the FINISH-row branch (RF-1) | Act through the row |
| 17 | `Job` machines and dfamemo.c `PcrecBuildSite` objects | C-31, C-31b | ten `Dfa` fields (dfa, rdfa, adfa, nedfa, xdfa, xrdfa, xadfa, xprio, lmdfa, chkdfa) and 13 build sites; `adfa` (`pcrec_bs_match_here`, `build_anchored_dfa`) is the DFA artifact's anchored match-here machine, read by compile.c, known.c, lmwalk.c | ROW (a build-site row for the tagged machine); the PRECEDENT is `adfa`: the tagged anchored FINISH widens it or sits beside it (design item); Job field vs A-REV S1M's machine table (checkers_arch S13). r227 AGG-4/5: the Job's machine set is also spelled by FOUR private hand lists none of which reads `PcrecBuildSite` (C-54, C-55): `prime_pool_emit`'s `machines[]` (emit_dfa.c:7167-7170, the same ten fields); `dfa_prime_of`'s role chain (:7053-7054, machine -> the NFA it was built over; a primed machine it does not name is an internal error, :7162-7163); `job_cleanup`'s per-field frees (compile.c:282-315); the start table's machine column `CandRow.needs[route].mach` (six `CAND_M*` bits, internal.h:10903-10910, 33 lines) with `cand_path_of`'s built-set if-chain (emit_dfa.c:13672-13676) and `always_built[]` (:12993-12995). SECONDARY class SHARED, CONDITIONAL: if the design ADDS a machine, each list gains a member and the chains an arm -> RF-8 (one declared machine table the four read; A-REV S1M's table is the survivor if built first); if it WIDENS `adfa`, the lists are AS-IS but `CAND_MA` and its writer `anchored_ok` change meaning ("anchored, maybe tagged"), a design item. Also omitted by rev 2: the tagged machine is built over a TAGGED NFA while route (B)'s LOCATE stays on `Job.nfa` (site 26's choice), so the tagged NFA needs a home (a sixth `Nfa` field beside nfa, rnfa, xnfa/xrnfa, lmnfa, chknfa, internal.h:4165-4239, or tags in `Job.nfa` the LOCATE build ignores): a design item | goal 2; goal 1 (Notice siblings) |
| 18 | dfa.c `decline_kinds[]` and compile.c `fit_rungs[]` | C-30 | 9 decline kinds; no tag cap exists | ROW (a decline kind for the tag cost); the fit rung that falls back to today's VM hybrid (D158) is NOT a new rung beside D206's: it joins the declined-optional-move mechanism of site 34 (RF-9) | Decisions are declared tables; D158 |
| 19 | emit_iter.c `iter_retry_rows[]` (none / notempty-machine / guarded-matcher; `fit.chosen` read at :36, :41) | C-27 | the notempty retry builds `nedfa`, which carries no captures | WIDEN (the retry machine carries tags, registers reset at the retry) or a decline row for tagged artifacts | goal 2 |
| 20 | the artifact contract: `dfa_artifact_ncaps`, lib/pcrec.h's NCAPS comment, match_api §3.3 and §5, `RX_ENGINE`/`RX_ENGINE_WHY` | C-24, C-25, C-26 | `RX_NCAPS > 1` implies the VM except dead groups (D75); checks assert it | WIDEN of a reply contract (CONFIRM `dfa-reports-captures`): hazards are `tests/codegen/run_vm_identity.sh` (D42.2's assertion) and `tests/axes/run_axes.sh`'s refusal pattern (C-26) | goal 3; D80 |
| 21 | nfa.c `nfa_splice` (subroutine splice) | C-28 | splices a callee's body | WIDEN: the spliced copy strips the callee's tags (spike result) | goal 2 |
| 22 | registry.c `\K` row (`M_match_start_reset`, VM_ONLY) | C-29 | VM only | AS-IS (a start tag is its unlock, stage 4) | - |
| 23 | mod_backrefs.c `br_strip_caps` | C-35 | removes captures no backreference reads (under `--no-captures`) | AS-IS (upstream of lowering; today it is the tag set's one writer; [GROUP-DEMAND] adds the second, site 3) | - |
| 24 | `Dfa.tagged` (D164 B3 end-mark machines), `acc_value_kinds[]` row "tagged", the invariant forbidding a checker-bearing build that is also tagged | C-32, C-57 | "tagged" means distance-set accept values: `Dfa.tagged` set when an `N_ACCEPT` carries a mark distance (dfa.c:3703-3707), accept values the `tagged` row of `acc_value_kinds[]` (emit_dfa.c:4237-4240); two invariants keep it apart from the checker product's `PAY_DIST`/`adist` (`dist` row): dfa.c:3766-3767 and :4060-4062 | SIBLING, not a namesake (r227 AGG-2): D164 B3 already carries a POSITION (the end mark, i.e. group 0's end) through the subset construction as a fixed distance back from the accept, the fixed-offset tag class F4 makes copy-free. At T two position-carrying mechanisms exist (B3's distance set; the product's `PAY_DIST`, which RF-5 makes a declared member row); the tag registers would be a third. Disposition: `PAY_DIST` and tags share RF-5's member-row shape; B3 stays separate FOR NOW as a PROPOSED noted deviation (Register section), corrected by the unlock "the end mark re-expressed as group 0's end tag" (General form). The two non-combination invariants become three-way (tags x end mark x checker): a design item; the new machine's flag is named distinctly from `Dfa.tagged` | goal 1; One question, one primitive (traded, noted) |
| 25 | compound: compound.c `a1_attempt_all` (`fit.chosen == ENGM_DFA` conjunct, :236), its slot-coverage check (:465-471, reads `pcrec_dfa_ncaps`), emit_compound.c's pad rule (:110-116) and `_match_caps` copies | C-41, C-44 | compound admits only a DFA-compiled P; a capture-bearing P is VM today, so the pad rule has never met a part that WRITES groups 1..n from a DFA | AS-IS, CONDITIONAL (SITEMAP-6, SUSPECTED by r226, code-read here): the pad and the coverage check read part `ncaps`, engine-blind, so a tagged P becomes admissible with no change of shape; the design confirms with one witness or declines tagged parts in `a1_attempt_all` (a WIDEN of the conjunct). D163 addenda 2-3 move with it | goal 2 |
| 26 | compile.c the exact NFA's lowering CHOICE: `exact_lo = fit.chosen == ENGM_DFA ? &pcrec_nfa_lower_product : &pcrec_nfa_lower_erase` (:3315) and the island/collapse ternaries at its three build calls (:3329, :3453, :3465-3466) | C-45 | an inline ternary chain picks one of three lowering records by engine, island route and collapse; `PcrecBuildSite` has no lowering column | CHAIN->TABLE -> RF-6, a remodel that LANDS FIRST (r227 REGISTER-5, closing r226 AGG-3 + SITEMAP-2): the feature's own tagged lowering is the chain's fourth arm, so the event fires with the feature itself and the rev 2 proposed register row is withdrawn. CONDITIONAL only on a design that adds no lowering record (tags selected by a field of an existing record); then RF-6 is not a unit and the chain stays three-armed | goal 1; Decisions are declared tables |
| 27 | readers of "a DFA artifact has no live captures": the 23 code lines testing `fit.chosen ==/!= ENGM_*` (41 lines with comments), and the `--emit-ir` refusal (compile.c:3582-3598) | C-41 | 16 read engine identity only (prefilter, premul, size ladder, emit dispatch, re-entry, kit hybrid fact) and hold for a tagged DFA artifact; 7 read it as "no live captures" (compile.c :3315 lowering, :3582 `--emit-ir` text, :3965 `pf->ncaps`; compound.c :236; emit_dfa.c :4051 `cand_finish_of`; emit_iter.c :36, :41) | each of the 7 is a site of this map (26, RF-2, 20, 25, 16/29, 19); the 16 AS-IS. compile.c:3739 (the size ladder runs only for the VM) and :2903 (the overflow retry's latch) hold but feed site 18's rung question. Register row 2 re-argued below | goal 1 |
| 28 | homes for the tag caps, the lever and the fact: `src/core/limits.def` (compile-budget rows), `src/core/axes.def` + an option bit (a public deny) or `src/core/harness_levers.def` (a test lever), `src/facts/facts.def` (`tag_shape`: copy-free / fixed-offset / general) | C-46 | none exists (`tag_shape` 0 hits); research §5.2 names all three | ROW (each in its declared table); the lever's table is CONDITIONAL on CONFIRM `tagged-admission-gate`; D46 decides that a lever and a stamp exist | Decisions are declared tables; D46; D158 |
| 29 | emit_dfa.c `site_kinds[]` (:1485, the kit consumer kind) and its narrowing of the 3-valued `CandRoute` to bool `finish_vm` (:1509); `pcrec_cand_finisher_dfa` (:13478) read by known.c:241 and lmwalk.c:130 | C-40, C-47 | the kit site kind of a hybrid's sites is MF_SK_HYB_PF (first match on `hybrid`) | AS-IS in shape, VALUE moves: for the patterns leaving the VM hybrid (714 at T, C-38) `finish_vm` and `hybrid` flip and the first match moves to a DFA kind; the kit sees a different kind for those sites (a kit seam value event, Seams) | goal 3 |
| 30 | the hand vocabulary: `CT_*` bits (emit_dfa.c :11169-11180), `CAND_HAND_*` aliases and `cand_hand_alias` (:12769), `cand_nodes[].accepts` read by the structural self-check | C-48 | hands are SPAN, AT/WINDOW, ENDSET, LOWER, NOMATCH, EXISTS (7 alias spellings) | AS-IS: CAPTURES is FINISH's OUTPUT (written by the success writer, site 14), not a hand between slots; the tagged FINISH takes SPAN or AT as today's finishers do. If the design makes captures a hand (a LOCATE delivering group spans, D163 client 2's shape), ROW in `CT_*` + `cand_nodes[]` + the self-check, and roadmap A-SEAM's analogous trigger is raised | goal 1; Notice siblings |
| 31 | a payload member's effect at accept: dfa.c `clo_accept`'s CERTAIN arm (:2447-2453, writes `cp->adist`), `acc_admit[]` (keyed by admission, not by member), `DView.adist` and its accessors | C-49 | the one member with an accept effect (distance) is inline; obligations act through `acc_admit[]` | CHAIN->TABLE, CONDITIONAL on site 9's payload branch: a tag member is the THIRD member and the second with an accept effect (final operations at accept) -> RF-5 | goal 1; Notice siblings; Decisions are declared tables |
| 32 | tests pinning today's captures route: 19 files contain "capture group at pattern offset" (15 `tests/codegen/manifests/ir_listing_baseline` goldens, `tests/vm/run_vm_tests.sh`, `tests/codegen/run_prefilter_collapse.sh`, `tests/checkers_d27/cases.py`, `tests/bench/compare/floors.tsv`, whose floor j's premise is "capture-bearing forces the hybrid") + match_api's worked stamp example | C-50 | they assert the VM route for captures-only patterns | TESTS: re-pinned in the landing change; floor j is an input to the timing gate (its premise changes) | D80; Delivery bar |
| 33 | the artifact's entry table and the finish-at form (r227 AGG-1): entries.c `entry_rows[]` (:255-262: on a plain DFA shape `_match_caps` is `pr_to_match` when `match_own`, else `pr_to_search`) and its `sh_*` shape predicates (:97-122, DFA shapes split only by vm/compound/`match_own`); internal.h `PcrecFinForm` {FILTER, VERIFY, NOMATCH, PART} (:10497-10504); emit_dfa.c `dfa_match_form`'s ternary (:12408-12411) and the `.match_own` re-test (:18618-18619); emit_comb.c `comb_finish_at`'s switch (:557-586) and `emit_anchored_match_caps_def` (:520-549) | C-53 | `PcrecFinForm` is a NARROWED COPY of the five `CAND_FIN_*` acts, mapped by a ternary and re-derived for `match_own`; on VERIFY/NOMATCH, `_match_caps` delegates to `_match` (a length) and fills UNSET; the entry table's derived linkage closure sees only edges named in rows (its header: a missing edge "would omit a callee") | CHAIN->TABLE -> RF-7 (the finish-at form read off the FINISH row as a datum, not a narrowed enum mapped by a ternary; `match_own` reads the same datum) + ROW (a tagged shape's `_match_caps`/`_search` are `entry_rows[]` rows, never an emitter call the table does not see). Either answer of design question 3 reaches it: a FINISH row adds a sixth act the form must map; an `acc_value_kinds[]` row makes the VERIFY delegate branch on the value kind, a second dispatch beside axis G's "ONE dispatch" (:18676-18680). Under route (B) the delegate body cannot report captures: a caps-reporting form is the feature's own row | goal 1; Decisions are declared tables; One question, one primitive |
| 34 | the declined optional DFA move (r227 AGG-3, D206): compile.c `fit_rungs[]` row `decline-product` (:1385-1403: act `FIT_DECLINE_PRODUCT`, carry `FIT_CARRY_LOOKWHY`, the retry run with `PCREC_NO_LONG_LOOKAROUND_DFA` set, cell `ESEL_DECLINED_LOOK_DFA`, axis value `declined-lookaround-dfa`, applies `fit_decline_product_applies` :1345) and its driver arms (:1830, :2008-2015, :2643-2644, :2854, :2881, :2892, :3188); select_engine.c `forces_look_declined` and the `look-declined` row of `analyses[]` (:529-548); the latch `cx->product.dfa` (:1708) | C-56 | one single-purpose mechanism: "a declined optional move is no fallback of today's artifact" (compile.c:1392-1393), retry with the move denied, its WHY carried into the retry's verdict and stamped | SHARED (question: "an optional DFA move declined: retry without it, carry its WHY, stamp it"; survivor: ONE declined-optional-move rung, row, carry and stamp value parameterised by the move, the lookaround product its first member, the tagged DFA its second) -> RF-9, CONDITIONAL on the tagged decline being a BUILD outcome (a cap met while building, register row 6a's constraint); if admission is decided before the build (a `tag_shape` fact, site 28), no retry and no rung. eng_compose PR-C's event is met by it (Register) | goal 1; One question, one primitive (from the second caller) |

**Commands** (run at `T`; each is `git -C <worktree> grep -n <pattern> T -- <paths> | wc -l` unless written
otherwise; rev 1's script `$PCREC_TMPDIR/scratch/tdfaarch/cmds.sh`; rev 2's added commands re-run by the rev 2 lane):

| C | pattern | paths | hits |
|---|---|---|---|
| C-1 | `forces_captures` | src | 15 |
| C-2 | `want_caps && cx->ncap > 0` | src | 4 (select_engine.c 2, internal.h comment 1, mod_backrefs.c's `!cx->want_caps` 1) |
| C-3 | `requires captures (on by default)` | src | 2 |
| C-4 | `ast_bare(` | src/ir/nfa.c | 11 |
| C-5 | `trie_key` | src/ir/nfa.c | 6 |
| C-6 | `NfaLower` | src | 27 |
| C-7 | `N_TAG\b` | src | 0 |
| C-8 | `switch (st->k)` | src | 3 |
| C-8b | `case N_ACCEPT` | src | 4 |
| C-8c | `(\.\|->)k (==\|!=) N_` (-E) | src | 22 (nfa.c 7, dfa.c 13, known.c 1, lmwalk.c 1) |
| C-9 | `PAY_DIST\|PAY_OBL` | src/ir/dfa.c | 16 |
| C-10 | `^static const BuildKind build_kinds` | src/ir/dfa.c | 1 |
| C-11 | `pay_same\|view_same\|dhash(` | src/ir/dfa.c | 10 |
| C-12 | `memcpy(.*DState\|sizeof (DState)\|sizeof(DState)\|sizeof \*ns\b` | src | 9 (a floor of copier spellings) |
| C-13 | `pcrec_refine_coarsest` | src | 7 |
| C-14 | `tr\[` (count, `grep -c`) | src/opt/scanedge.c | 28 |
| C-15 | `tr\[` (count) | src/gen/known.c | 2 |
| C-16 | `^static .*\b(stay_set\|pick_skip_states\|cand_from_escapes\|dfa_reseed_exact\|dfa_s0_reentered\|tr_cell)(` | src/gen/emit_dfa.c | 6 |
| C-17 | `emit_dead_group_fill(` | src/gen/emit_dfa.c | 5 (1 definition, 4 callers) |
| C-18 | `emit_search_success(` | src/gen/emit_dfa.c | 11 (1 definition, 10 calls) |
| C-19 | `case CRA_\|act == CRA_\|u\.recover\.act` | src/gen/emit_dfa.c | 29 |
| C-20 | `u\.finish\.act` | src/gen/emit_dfa.c | 27 |
| C-21 | `cand_finish_of(cx) *[!=]= *CAND_ROUTE_VM` | src | 27 (all emit_dfa.c; incl. :1509, :1921, :8849) |
| C-22 | `start_landing_applies` | src | 2 |
| C-23 | `^static const AccValueKind acc_value_kinds` | src/gen/emit_dfa.c | 1 (rows tagged, dist, plain) |
| C-24 | `dfa_artifact_ncaps` | src | 8 |
| C-25 | `NCAPS > 1 implies the VM` | lib docs/spec | 1 (lib/pcrec.h; match_api §5 words it differently, read) |
| C-26 | `requires captures (on by default)\|RX_NCAPS > 1 implies` | tests | 2 |
| C-27 | `iter_retry_rows` | src/gen/emit_iter.c | 3 |
| C-28 | `nfa_splice` | src/ir/nfa.c | 3 |
| C-29 | `M_match_start_reset` | src/parse/registry.c | 2 |
| C-30 | `decline_kinds\[DK_N\]` | src/ir/dfa.c | 1 (9 rows, read) |
| C-31 | `PcrecBuildSite` | src/opt/dfamemo.c | 19 |
| C-31b | `git show T:src/core/internal.h \| grep -n -E '^\s+Dfa\s+[a-z_, ]+;'` and `^const PcrecBuildSite pcrec_bs_` in dfamemo.c | - | 7 lines naming 10 `Dfa` fields; 13 build-site objects |
| C-32 | `d->tagged\|->tagged\b` | src | 10 |
| C-33 | `tdfa\|TDFA\|tag_reg\|tagreg` | src cli lib memfn/src | 0 |
| C-35 | `br_strip_caps` | src | 12 |
| C-36 | `dfa_reprs\[\] = \|isl_tables\|^static void emit_attempt` | src/gen/emit_dfa.c | 8 |
| C-37 | `git show T:docs/dev/guide/architecture.md`, register rows 1-51 | - | read |
| C-38 | `PCREC=build/pcrec TESTS=tests BENCH=<pcrec-bench>/bench python3 docs/design/dfa_engine/dfa_captures/census.py` (under `scripts/boxlock run`; rev 1's run) | - | 8,242 compiles, population 6,508; 820 captures-only |
| C-39 | the declared-array census (appendix A) | src cli lib memfn/src | 567 arrays |
| C-40 | `DELEG_[A-Z_]+\|MF_H_\|MF_SK_` (-E, `-c`) | the site-map files (src/ir, minimize.c, dfamemo.c, select_engine.c, scanedge.c, emit_iter.c, emit_dfa.c, known.c, lmwalk.c, emit_comb.c, emit_compound.c, compile.c, compound.c) | emit_dfa.c 50, known.c 3, every other file 0 |
| C-41 | `fit\.chosen *[!=]= *ENGM_` (-E) | `src/*.c` `src/*.h` | 41 lines; 23 not comment lines (`grep -v -E '^\s*(/?\*)'`): compile.c 12, compound.c 1, kset.c 1, emit_dfa.c 6, emit_iter.c 2, select_engine.c 1; each read in context |
| C-42 | `git show T:lib/pcrec.h \| grep -o 'PCREC_BIT([0-9]*)' \| sort -u`, the unused values of 0-63 | - | 55, 59, 60, 61, 62, 63 (55 is the kit's, "Bit 55 is the kit's", pcrec.h): 5 free |
| C-43 | `pcrec_dfa_view_[a-z_]+\(` (-E) | src/core/internal.h | 3 (`_accept`, `_adist`, `_edge`) |
| C-44 | `UNSET\|_match_caps` | src/gen/emit_comb.c, src/gen/emit_compound.c | emit_comb.c :543-544 inline fill in `emit_anchored_match_caps_def` (:520); emit_compound.c :115 pad, :143-156 copies (read) |
| C-45 | `pcrec_nfa_lower_(product\|erase\|island)` | src/core/compile.c | the ternaries at :3315-3317, :3329, :3453, :3465-3466 (read) |
| C-46 | `tag_shape` | src | 0; `git ls-tree -r --name-only T \| grep -E '(limits\|axes\|facts\|harness_levers)\.def$'`: 4 files |
| C-47 | `site_kinds\[\|finish_vm\|pcrec_cand_finisher_dfa` (-E) | src | emit_dfa.c :1479, :1485, :1509, :1515, :13478; internal.h :10609; known.c :241; lmwalk.c :130 |
| C-48 | `CAND_HAND_[A-Z_]+` (-o, `sort \| uniq -c`) | src/gen/emit_dfa.c | 7 names (AT, ENDSET, EXISTS, LOWER, NOMATCH, SPAN, WINDOW) |
| C-49 | `acc_admit\[\|adist` (-E) | src/ir/dfa.c | `acc_admit[3]` :2417, read :2441; `adist` written :2452, :2792, :2972 |
| C-50 | `capture group at pattern offset` (-l) | tests; docs/spec | 19 files; docs/spec/match_api.md |
| C-51 | `python3 -I scripts/anchor_map.py --tree <worktree> FILE:FROM-TO` (sabotage rows anchored in a line range) | the ranges named in RF-1, RF-4, RF-5 | counts in those units |
| C-52 | rev 3: main's `scripts/anchor_map.py` (b6c37d3ad, skips forward prototypes) `--tree` the rev 3 worktree (src and tests equal T: `git diff --stat bc98f6507 HEAD -- src cli lib memfn tests` empty), FILE:FUNC or FILE:FROM-TO, rows with a count other than 0 | every remodel's functions and ranges (RF-1..RF-9) | RF-3 6 rows over its seven functions (S190, S235, S3031, S510, S788, S82); RF-4 11/11; RF-5 2/2; RF-1's `cand_rows[]` range 25 rows; RF-6 1; RF-7 2; RF-8 4; RF-9 11 on the `decline-product` row and `look-declined` (listed per unit) |
| C-53 | `PcrecFinForm\|dfa_match_form\|comb_finish_at` (-E); `match_own`; `entry_rows\[` | src; src; src/gen/entries.c | 10; 4; 6 (each site read) |
| C-54 | `prime_pool_emit\|dfa_prime_of` (-E); `job_cleanup`'s frees read (compile.c:282-315) | src/gen/emit_dfa.c | 15 |
| C-55 | `CAND_M(F\|R\|A\|ATT\|VM\|L)\b` (-E) | src | 33 |
| C-56 | `FIT_DECLINE_PRODUCT\|FIT_CARRY_LOOKWHY\|look_decline_why\|ESEL_DECLINED_LOOK_DFA\|product\.dfa\b` (-E) | src | 33 (compile.c 23, select_engine.c 5, internal.h 4, emit_dfa.c 1; comment hits included, read) |
| C-57 | `git show T:src/ir/dfa.c \| sed -n '3703,3707p;3764,3767p;4056,4062p'`; `git show T:src/gen/emit_dfa.c \| sed -n 4237,4247p` | - | B3's tag write, the two invariants, `acc_value_kinds[]` (read) |
| C-58 | `PF_KIND_LIVE_CAPTURE` | src | 2 (kinds.c:39 writer, select_engine.c:148 reader); D75's other spellings read at emit_dfa.c:674-685, :1919-1937, emit_comb.c:534-545 |
| C-59 | `git show T:docs/design/stream/roadmap.md`, every area's "Ride-along triggers." line (`grep -n 'Ride-along triggers'`) | - | read; the lines quoted in the roadmap table |
| C-60 | `git show T:docs/dev/decisions.md`, sections D1, D19, D44, D67, D119, D163, D195, D206 (`awk '/^## Dn /,/^## Dn+1 /'`) | - | read; quotes in Requirements read and Open questions |

## Register rows looked up

Searched: the register (C-37) for every site-map file and function, for "ENG-TDFA", "captures", "tag", "NfaLower",
"DState", "build_kinds", "decline", "CandRow", "retry", "Job"; rev 3 (r227) also for entries.c, emit_comb.c,
`fit_walk`, `dfa_select`, `pcrec_revend_form`, `cli_parse`, `axes.def`, `compile_driver`, `NfaLower.island`, "RETRY"; the NOTED rows (`grep -n 'NOTED'` of the register: 6c,
29, 30, 31, 32, 49, 50, 51); the accepted notes' proposed rows (checkers_arch PR-1..PR-4, eng_compose rev 3.2
PR-B..PR-L); roadmap §1 for the files and every area's "Ride-along triggers" line.

| register row | why it matches | verdict |
|---|---|---|
| 1 (act through the row) | `cand_rows[]`, `unanch_scan`, `emit_landmark_walk`, `emit_rev_end`, the `cand_finish_of` tests (sites 15, 16); event "the next new recover or finish act"; eng_compose rev 3.2 says it "RIDES tagged-dfa-registers' OWN LANDING" | CONDITIONAL (r226 REGISTER-6, FIRSTUNIT-5): RIDES FIRST (RF-1) if the design answers question 3 with a FINISH row (a new finish act). If it takes an `acc_value_kinds[]` row, stage 1 adds no act and row 1 is NOT CARRIED by this feature (stage 4 replaces `landing`'s admission IN PLACE, D156 add. 3, also no new act); it waits for its own event. WHERE drift at T: `cand_rows[]` emit_dfa.c:11587 (row says :10517), `unanch_scan` :15219 (:13814), `emit_rev_end` :16269 (:14816), `emit_landmark_walk` :16439 (:14985); 27 `cand_finish_of` tests (row says 26), several outside the named functions (:1509, :1921, :8849); 29 act-dispatch lines (C-19) |
| 2 (engine identity asked one way) | the feature changes which engine a captures pattern gets | NOT CARRIED, re-argued (r226 AGG-7): the feature adds no engine VALUE (`RX_ENGINE` stays "dfa", D185) and no new reader; but the MEANING of `ENGM_DFA` widens from "a DFA artifact, no live captures" to "a DFA artifact, live captures possible". Of the 23 code readers (C-41), 7 read the old meaning; each is a site of this map (row 27). The design step re-reads those 7, and any new reader asks the row |
| 3 (refusal table) | select_engine.c's refusals (site 2); its WHERE also holds `compile_driver` (compile.c:2046), whose `--emit-ir` refusal arm (:3582-3598) RF-2 edits (r227 REGISTER-4) | NOT CARRIED: its event is [FLAG-DEMOTE] or the next force flag, neither fired; RF-2 is narrower (one recorded answer) and leaves both arms REFUSAL arms (the `--emit-ir` arm only chooses its explanation from the recorded verdict), so row 3's later table takes them as they are. JOINS if the design adds a force or deny flag |
| 5 (kind defaults as a kindrow.def column) | site 6 adds a "kind" | NOT CARRIED: an NFA node kind is not an AST kind; kindrow.def is untouched |
| 6a (Job field writers/readers) | a new machine on `Job` (site 17); RF-1 converts the route test at :8849 whose body writes `Job.req_handoff_vm` | NOT CARRIED: its event is "the next feature that adds an emitter-to-driver flag"; the tagged machine is a driver-to-emitter field, and RF-1 converts only the READ (`cand_finish_of(cx) == CAND_ROUTE_VM` -> the row's datum) and leaves the write `req_handoff_vm = true` where it is. Constraint for the design: the tagged decline is decided compile-side on the built machine, never as a new emitter-written flag; if it must be one, this row RIDES FIRST |
| 6b (stage outputs as typed records) | same `Job` | NOT CARRIED: "as roadmap areas migrate, never standalone" |
| 6c NOTED DEVIATION (emitter-written facts the driver reads; size caps on emitted text, `fit_rungs[]`) | site 18's fit rung; :8849 is its fact 1's writer | NOT CARRIED: its correcting events are [VMREC] and H-FLAGS; the feature adds no emitter-written fact (constraint above). The tagged machine's cap is a compile-budget row (site 28) checked on the built machine, i.e. in plan units, 6c's own target direction |
| 7a (decisions listed from the Job) | the tagged choice's stamp | DECIDED by D46 (r226 RULING-3): the tagged choice is reported by a stamp; RIDES FIRST if that is a new decision stamp; a new VALUE of an existing stamp (e.g. the FINISH stamp) is not its event. Which: design item |
| 8 (CLI non-axis option table; event [IFACE-PUSH], "at most 4 free flag bits") | site 28: a public deny is one more option bit (r227 REGISTER-4; the register's count, fixed by the manager at main to "5 at bc98f6507, r227", agrees with C-42) | CONDITIONAL, REQ-OPEN `tagged-admission-gate`: RIDES (with [IFACE-PUSH]) if a public deny is ruled, since it leaves 4 free bits and fires the row's own event; with a test-only lever (D195's default for a mechanism that is not slower) NOT CARRIED. A raise-only size dial (the open part (c)) is an options FIELD and a CLI option, not a flag bit: it does not move the count, but it is a `cli_parse` arm, which the design adds to `raise_only_limits[]` as D206's dial did |
| 9 (split the shared artifact emitter) | RF-3 and site 20 edit the NCAPS prologue territory | NOT CARRIED: event A-SEAM / H-HEADER only |
| 10 (`struct CandRow` widened for signed start offsets) | RF-1 adds per-row act data to `CandRow` | NOT CARRIED: event [LOOK-LOCATE]; RF-1's widening is for acts, not offsets, and must leave the offset widening's place free |
| 12 (roadmap areas) | below, per area | see the roadmap table |
| 15 (internal deny word) | a deny flag for the tagged form | NOT CARRIED unless the owner rules a public deny: 5 free public bits at T (C-42); one more leaves 4, [IFACE-PUSH]'s hard trigger. See `tagged-admission-gate` |
| 18 (rx_info remodel) | the contract move of site 20 touches match_api's rx_info section | NOT CARRIED (trigger is the owner's word); the feature changes a value's meaning, not rx_info's shape |
| 19 (first-row walker) | its six remaining hand walkers, "each a ride-along on its file's next edit" (r227 REGISTER-1; eng_compose rev 3.2 reads it as firing on this feature's emit_dfa.c edit) | per walker: emit_dfa.c `dfa_select` (:6388) and `pcrec_revend_form` (:15610): JOIN on the first unit that edits emit_dfa.c (RF-3 by the order below, else RF-1 or RF-7); compile.c `fit_walk` (:1607): JOINS on the first unit that edits compile.c (RF-9 or RF-6); entries.c's walker (:310): JOINS with site 33's entry rows; emit_iter.c `iter_retry_rows` (:64): JOINS on site 19's edit; findings.c's walker and req.c's `RB_ROW_SCAN`: NOT CARRIED (files not edited). Also JOINS on any new table the design declares (RF-5's member rows, RF-6's lowering rows, RF-7's form datum, RF-8's machine table) |
| 21 (where the search resumes after a failure) | site 14's retry writers (`emit_island_retry`, `pcrec_emit_dfa_retry`), site 19 | NOT CARRIED: event "a SECOND re-entry form selectable", [START-DENSE], or a K105/K88 fix; the feature adds no re-entry form. Constraint: tag registers are reset at every re-entry and retry, a design item on sites 14 and 19 |
| 22 (one rule for the asking cadence; `cand_rs_dense_applies`, RETRY rows) | site 14's retry writers reset the tag registers (r227 REGISTER-4) | NOT CARRIED: its event is the dense-hit feature's own design step, unfired; a register reset at re-entry is not a cadence rule |
| 46 (REACH from declared tables) | its event is row 19's ("the next new declared table") | JOINS with row 19: the first new declared table among RF-5..RF-9 fires it (RF-6 and RF-8 declare tables at the latest) |
| 47 (one deny mechanism at the seam; event [FLAG-DEMOTE], the next `MF_SITE_ABI` layout event, or a second `MF_D_*` bit) | site 12's admit branch, if it reaches DELEG_STAY/DELEG_EDGE with a kit deny (r227 REGISTER-4) | NOT CARRIED: fires only if the design admits operation-bearing stay/edge sites AND gives them a kit deny bit (a second `MF_D_*` bit); then JOINS |
| 30 NOTED (landmark-move emitters re-test K's state; WHERE includes `pf_emit_handoff`) | RF-1 converts the route test at emit_dfa.c:8849, inside `pf_emit_handoff` (r226 REGISTER-1) | NOT CARRIED: its correcting event is the A-POSDOM table's landing; RF-1 changes how `pf_emit_handoff` reads its route (a row datum), not the landmark-move predicate the deviation records. Named so the RF-1 diff keeps the deviation's text and the `req_handoff_vm` write intact |
| 29, 31, 32, 49-51 NOTED | - | no site of this map (29: desc.c, not taken; 31-32: kit finder.c/window.c; 49-51: kit formhash.c/k1_ref.c/vany.c) |
| checkers_arch PR-1 (one partition-refinement primitive) | site 11's operation label is a new `refine_by`-style input | NOT CARRIED: event [DFA-MIN-FAST]'s landing; its placement line already says "tags in the DFA need its operation-list input" |
| checkers_arch PR-2 (lowering table decides after name resolution) | - | NOT CARRIED: tags read no post-resolution fact (group numbers are known at parse) |
| checkers_arch PR-3 (one epsilon-closure walk) | a tag-edge closure | CONDITIONAL, the likeliest of the four to fire: RIDES FIRST if the design writes a separate closure walk for tags ("a fourth NFA epsilon-closure walk"); this note's leaning is that tags ride `clo_walk` itself (D3's own generalisation: the priority closure is where tag order is decided), which widens `clo_walk` and does not fire it |
| checkers_arch PR-4 (`Dfa` through its owner's accessors; not yet in the register) | event "the first OUTPUT field ... first candidate: [ENG-TDFA]'s transition operations" (site 10) | RIDES FIRST (RF-4); a first slice is built (C-43) |
| checkers_arch S9 (memo-key obligation) | the `tags` member and transition operations are construction inputs (sites 5, 10) | feature obligation (not a remodel): joins dfamemo.c's memo key in the same change |
| eng_compose PR-B (a `grain` column over budgets) | the tag caps | NOT CARRIED: its events are the optional-attempt budget table, U4's budget, [SIZE-ISLANDS]; the tag caps are compile-budget rows (site 28). JOINS if the design makes a tag cap a per-attempt budget |
| eng_compose PR-C (one outcome column for every decline; event u8's "the second `decline_kinds[]` row whose arrival must reach a specific fit row ahead of the generic overflow rows") | the tag-cost decline kind (site 18) whose arrival must reach the declined-move rung (site 34) | CONDITIONAL (with RF-9), re-read against the precedent (r227 AGG-3): `decline-product` already IS a named fit row every product-bearing arrival meets FIRST (compile.c:1385-1388), reached by the `lookaround-cells` kind. A tag-cost kind routed to the same (RF-9-shared) rung is the SECOND such row, so PR-C RIDES FIRST if the tagged decline is a build outcome; a departure from rev 3.2's "needs NONE of PR-B..PR-J" (rev 3.2 did not consider this mechanism). With admission decided before the build, no arrival and NOT CARRIED |
| eng_compose PR-D (per-attempt counts as `decline_kinds[]` columns) | a register/operation count | CONDITIONAL, a DEPARTURE as PR-C: JOINS only if the design adds a per-attempt count; a compile-time count leaves rev 3.2's sentence true |
| eng_compose PR-E (one "allowed under the caller's restriction" column) | the tagged admission under `--engine=dfa` | NOT CARRIED: its events are the restriction's own trigger or [FLAG-DEMOTE]; the tagged row is read through the existing override (RF-2 makes that one reading) |
| eng_compose PR-F (conjunct/form rows; [ROWCONJ] carried on touch of `revend_forms` and its siblings) | RF-1 edits act tests inside `emit_rev_end`, which reads `revend_forms[]` | NOT CARRIED unless RF-1 or the design edits `revend_forms[]` itself (then carried on touch, [ROWCONJ]'s rule) |
| eng_compose PR-I (hand-off presence decided before emission) | :8849's `req_handoff_vm` write (writer B) | NOT CARRIED: its event is row 6a's; the feature adds no emitter-to-driver flag (6a's constraint) |
| eng_compose PR-J (compound hand-off as FINISH rows) | compound client 2 is a sibling | NOT CARRIED (A-ENTRY's further-client event; this feature is not a compound client; row 25 is AS-IS) |
| eng_compose PR-L (VM route FINISH asks as data) | the tagged FINISH | NOT CARRIED: under route (B) the tagged FINISH is a DFA-route FINISH and leaves the VM route's asks unchanged (its own words: "only if its FINISH rows change the VM route's asks") |
| checkers_arch/eng_compose PR-K (the char-step fact through ONE accessor; event "the first time a reader must tell two islands apart") | site 5 widens `NfaLower`, which holds `island` (r227 REGISTER-4) | NOT CARRIED: the `tags` member reads no island and tells no two islands apart. Constraint: the tags member adds no bare `lower.island` read |

**Roadmap areas** (row 12; each against its own "Ride-along triggers" line in `docs/design/stream/roadmap.md` at T):

| area | trigger line (excerpt) | verdict |
|---|---|---|
| A-VERDICT | "[SEL-COST]; [STAMP-REVIEW]; [IFACE-PUSH]; [RXINFO-REMODEL]; [ENG-PGO]" (r227 REGISTER-2(a)) | CONDITIONAL on [IFACE-PUSH] only: fires if a public tagged deny is ruled (5 free bits -> 4; REQ-OPEN `tagged-admission-gate`), and then A-VERDICT's step rides that push (the manager's). Otherwise NOT CARRIED: the feature adds a stamp VALUE (D46), not a stamp review ([STAMP-REVIEW]), and the captures row stays a row. The area's OPEN owner frame (2026-11-05, "not ruled"; "a lens ..., not a rule": every artifact IS the general matcher and a DFA stretch an optimization section, engine selection as D186 admission rows) is NOT answered by this note; route (B) is compatible with it: its condition (a) holds (every pattern without a live capture emits today's artifact byte for byte) and (b) holds (a tagged DFA artifact keeps linear time, no stack, no budget error, derived as today) (r227 RULING-9) |
| A-SEAM (owns `cand_rows[]`, `CandRow`, `CT_*` hands, the self-check) | "... every [LANDWALK] child that adds a hand or a take cell" | NOT CARRIED: [ENG-TDFA] is not on the line and, at the architecture level, adds no hand (site 30). If the design adds a CAPTURES hand or a take cell, the line's shape is met by analogy and the manager rules whether A-SEAM's step rides |
| A-DFATOP | "[OPT-REVEND]; [REVBLOCK-VIEW]; [OPT-ENDTERM]; [OPT-3-RUNEND]; [ENG-ABS-CARET]; [OPT-ENDWIN-ENC]; [EDGE-STAMP]" | NOT CARRIED: none fires, although RF-1 and RF-3 edit code its "Today" describes |
| A-ENTRY | "[ITER-RETRY-ELIDE]; [ITER-BLOCK]; [FINDALL-REENTRY]; [FINDALL-NEXT]; [ITER-REVIEW-PLAN]; [MATCH-SPLIT]; [ENTRY-TABLE] (E1-prime); further [COMPOUND] clients; [EMIT-ENTRIES]" | NOT CARRIED, re-read with the entry table (r227 AGG-1): none of the tags fires ([EMIT-ENTRIES] is its own plan row, STATE:not-started; this feature adds rows to the entry table it names, site 33, and adds no `PcrecEntry`; the feature is not a compound client). If the design adds a `PcrecEntry` or an entry-shape bit for the tagged form, the line's [EMIT-ENTRIES]/[ENTRY-TABLE] shape is met by analogy and the manager rules whether the area's step rides. Note for site 19: the area's next step X15 (the retry rows read a declared "what the artifact offers" fact, not the engine) is the shape that removes site 19's `fit.chosen` reads; the design may take it there (a choice, not a trigger) |
| A-REV | "S1: [REVBLOCK-VIEW] (likeliest first), [LANDWALK-ALLACC], [LANDWALK-WINDOW], rev-inner (D151), the proof step's own build. S2: a revdet widening ... S4: [LANDWALK-VM], [LANDWALK-FWD], [LANDWALK-ALLACC] ... S5: [LANDWALK-WINDOW]. Also [LANDWALK-FOLD], [LANDWALK-CARD], [LANDWALK-CENSUS], [LANDWALK-EDGEPRICE], [OPT-REVEND], [KIND-FACT-GK], [LB-EXIST]" (the trigger line, roadmap.md at T; rev 2 quoted the §1 table's next-step cell, r227 REGISTER-2(b), closing r226 REGISTER-5) | NOT CARRIED: no listed trigger is this feature, RF-1 or RF-8. RF-1 changes how a walk CHOOSES its act, not the walk record; S1M (the machine table) is RF-8's survivor only if built first, not a trigger. Stage 4 (start tags removing the reverse pass) is the area's later unlock: when stage 4 is chartered, its note re-reads A-REV |
| A-ISL | "[ENG-ISL-S2]; [DEC-RUNG]; [ENG-DIRECT]; [VM-LEN-HOIST]; [ENG-TDFA]; [CAPS-KNOWN]; [OPT-VMLIT]" | the trigger names this feature, but the area is HELD (P-g): it has no unit to ride, so nothing rides (eng_compose rev 3.2 reads it the same way) |
| H-LADDER | "Any new droppable row ([LANDWALK]'s `drop-landmark-walk`); ..." | CONDITIONAL: JOINS if site 18's fit rung for the tagged machine is a droppable row |
| H-FLAGS | "[RUNG-HYB-GROW]; [LANDWALK] (its machine); any [COMPOUND] client that builds a sub-artifact" | CONDITIONAL: the tagged machine on `Job` is a driver-built machine, [LANDWALK]'s precedent shape (X-6); JOINS if the design adds a `Job` field rather than A-REV S1M's machine table (site 17) |
| H-ABI | "Every byte-moving change; [STAMP-REVIEW]; [IFACE-PUSH]" | JOINS, read through D207: an abi step where the landing changes interface (a new stamp value, D46) or scaffolding |
| A-KIND | "That proof [the first proof that moves a kit byte]; any [MEMFN] request that touches site kinds ([MEMFN-REGIME], [MEMFN-POSCOST]); a [MEASURE-SET] re-key" (r227 REGISTER-3) | NOT CARRIED: the feature adds or renames no site kind, files no [MEMFN] request and re-keys nothing (the kinds stay; 714 patterns move between existing kinds, site 29), and it is not the stream's proof step. The moved kit bytes are a kit seam VALUE event (Seams) whose pins re-pin in the landing (H-SITES, H-COUNTS) |
| A-SKIP | "[CAND-SPAN]; [OPT-3-RUNEND]; [OPT-5-PERIODK]; [OPT-NEG]; [FIND-BOUNDARY-SIDE]; [VM-CLSMASK]; [EDGE-STAMP]; [MEMFN-SKIPSWITCH] (Boonies); new [OPT-SIMD] skip forms" (r227 REGISTER-3) | NOT CARRIED: none fires; sites 10 and 12 edit scanedge.c's copier and decide whether an operation-bearing machine takes a scan/skip/stay form, which adds no skip FORM. If the design admits one with a new form, that is "new skip forms" by analogy and the manager rules |
| A-FACTS | "[KIND-FACT-GK]; [BREF-SPAN] (row G's BREF arm ...); [DEC-KINDATTR]; [START-D2B]; [POSS-CTX-TABLE]" (r227 REGISTER-3) | NOT CARRIED: none fires ([BREF-SPAN] is a sibling, out of scope, D208 add. 1 (ii); [GROUP-DEMAND], the tag set's second writer, is not on the line). The capture erasure is language-neutral and is NOT an `Nfa.erased` bit at T (internal.h:2912-2922: look, atomic, count, callout), so the tags record (sites 3, 5) adds no erase bit, consistent with the area's r3-A4 |
| A-REC | "[VMREC]; [ART-TRAIL-ELIDE]; [VM-SAFEPOINT]; [LATCH-HOOK]; [VM-LEN-HOIST]; [READ-BYTES]; [EMIT-ALIGN]; [FREESTANDING]" (r227 REGISTER-3, lesser) | NOT CARRIED: none fires; RF-3 edits the DFA's direct writer, which the area's X-0 step deletes later, and adds no record vocabulary |
| H-SITES | "[LANDWALK] (`LMHIT`); [CAND-SPAN] ...; [KIT-VERIFY]; [MEMFN-ENTRYSINK]; [MEMFN-PAIRSTOP]; new [OPT-SIMD] sites" (r227 REGISTER-3, lesser) | NOT CARRIED: the feature adds no site; the per-site pins of the 714 moved patterns (`tests/memfn/site_manifest.tsv` and kin) re-pin in the landing under H-COUNTS' interim rule |
| H-COUNTS | "[CAPDIFF-DRIFT]; [TEST-METRICS]; [RECID-A]; [K50-DD12AI-MANIFEST]; the next change that re-pins any of them" (r227 REGISTER-3; its Today: "every change that moves a pattern's strategy re-pins them") | JOINS by the line's last clause: the feature moves at least the 820 captures-only patterns' strategy (C-38), and RF-2 moves refusal text `tests/axes/run_axes.sh` reads; the landing re-pins by the mover census its report names (the area's interim shape). Whether the end-state step (pins keyed by row NAME) rides is the manager's |

**Rows this note PROPOSES** (register columns):

| remodel | shape (rule) | where | event | size, gate | deletes | status |
|---|---|---|---|---|---|---|
| one "is this edge a pure stay" question | One question, one primitive | site 12: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered`; scanedge.c; known.c (C-14..C-16) | CONDITIONAL on the design: fires only if it admits an operation-bearing machine to a scan, skip or stay form (a self-loop carrying an operation is then not a stay). With a decline row it never fires and stays open on its own merits (the second-caller threshold passed long ago, so the row also waits for any other change to those readers) | M, no-mover (byte identity: today the predicate is `tr[s][c] == s`) | the inline self-loop tests | (manager's) |
| NOTED DEVIATION (r227 AGG-2): D164 B3's end-mark distance set stays a separate position-carrying mechanism beside the tag registers | against One question, one primitive (goal 1) | site 24: dfa.c `Dfa.tagged` (:3703-3707) and the invariants :3766-3767, :4060-4062; emit_dfa.c `acc_value_kinds[]` row `tagged` (:4237-4240) | correcting event: the end mark re-expressed as group 0's end tag (the unlock; trigger: the tagged machine landed with a fixed-offset tag class). Why small: each mechanism is one row of `acc_value_kinds[]`, the invariants keep them apart, and folding needs the tagged machine first | M at the correcting event; answer-identical end-mark artifacts, or a timing check | B3's distance-set build and its invariants | (manager's) |

Rev 2's second proposed row (the lowering choice) is withdrawn: its event was the feature's own landing, so it is
RF-6, a remodel that lands first (r227 REGISTER-5). Rev 1's second proposed row (the trie key) is withdrawn: it is the feature's own WIDEN (site 4), and D9's met
Revisit-when is a decision-log matter (r226 REGISTER-7).

## Remodels that land first

Order among them where two edit the same line: RF-3 before RF-1 (both edit `emit_dead_group_fill`'s gate,
emit_dfa.c:1921, a C-21 line; RF-3 makes it one site, RF-1 then converts it once). RF-7 before RF-1 (`dfa_match_form`
and the `match_own` re-test are `u.finish.act` lines, C-20: RF-7 makes the form a FINISH-row datum, RF-1 then reads
it with the other acts; if RF-1 does not land, RF-7 stands alone). RF-6 and RF-9 both edit compile.c on disjoint
lines (:3313-3467; :1345-3192), in either order. RF-5 and RF-8 are independent of the others. Every unit's binding
list below was re-run at rev 3 with main's `scripts/anchor_map.py` (C-52).

**RF-1. Start-table rows carry their recover/finish act (register row 1). CONDITIONAL**: lands first only if the
design answers eng_compose question 3 with a FINISH row; otherwise not a unit of this feature (register table).
What changes shape: the `CRA_*` switch in `unanch_scan`, the act tests in `emit_landmark_walk`, `emit_rev_end`, the
attempt loop and the `cand_finish_of(cx) ==/!= CAND_ROUTE_VM` tests become per-row data read through the row (C-19,
C-20, C-21), including the test at :8849 inside `pf_emit_handoff` (read converted, the `req_handoff_vm` write kept,
register rows 30, 6a). Gate: no-mover, byte identity (`scripts/emit_sweep.py` over the corpus, as the register
states). Size M. Checks that bind the moved code, BY ANCHOR LOCATION (r226 FIRSTUNIT-1; each row file re-read at T,
its `SAB_BEFORE` the cited statement): on a C-21 line S1820 (`cand_recover_asker`), S566 (`emit_unanchored`), S778
(`cand_project`); inside `unanch_scan`'s act cases S221 (CRA_SEARCH_FROM), S786 (CRA_END_MINUS_W), S785 and S789
(CRA_LANDING), S4081 (CRA_REVERSE); inside an act branch S765, S766, S886 (`emit_rev_end_tagged`'s `CAND_FIN_PRIO`
branch), S3073 (`emit_unanchored`'s non-VM block); the identifier-found S223, S787, S741, S777; and, if the acts
become `cand_rows[]` columns, the 25 rows anchored in `cand_rows[]` (C-51 over emit_dfa.c:11587-12144). Rows a few
lines from an act test in the same functions (r226 lists S07, S883, S759, S3728, S1821, S1827, S235, S82, S1135,
S1144, S222, S791, S742) are RE-RUN, re-anchored only if moved; the unit runs `python3
scripts/m6read_check_sab_anchors.py`. Separable: yes, it lands answer-identical with no tagged machine. Speed gate:
byte identity. Deletes: the `CRA_*` switches and the act-keyed prose.

**RF-2. One recorded captures verdict (a diagnostic mover).** What changes shape: the override's captures branch
(:1675) and `island_refuse`'s captures text (:605) read the verdict the `captures` row of `analyses[]` already
records, instead of re-testing `!node_why && want_caps && ncap > 0` (C-2); the `--emit-ir` refusal (compile.c:3582)
chooses its explanation from the same verdict (site 27). KEPT INVARIANTS (r227 RULING-1, -2): D67 Contract (1)'s
ordering, "take the captures branch only when no NODE-derived analysis contributed a why" (the `!node_why` conjunct,
:1669-1675): row 1's verdict alone does not carry it, so the override still tests the node why FIRST and a node why
wins; D44 item 6's second half: a request the pattern cannot honour is REFUSED, never silently downgraded (the
comment at :1664-1665 cites it). The divergence it moves (r226 FIRSTUNIT-4, code read at T):
row 1 is LIVENESS-aware (D75's elision returns `ENGM_DFA | ENGM_VM` when every capture is dead), the two inline tests
are not. When every capture is dead AND a non-node row excludes the DFA (`look-declined` on both paths,
`dfa_overflow` on `island_refuse`'s), today's text advises `--no-captures`, which cannot help; reading row 1's verdict
gives the generic "%s requires the VM engine" text instead. So RF-2 is NOT "wording unchanged": it is a fix moving
refusal text on that population (no witness found by r226's three probes; the WITNESS is a PLAN item handed to the
design step) and on `--emit-ir`'s explanation for capture-free DFA patterns (`abc`, run at T). Keeping a
liveness-blind second spelling instead would leave two answers to one question (D124). Gate: artifacts byte-identical
(no-mover for emitted code); refusal text moves: its `docs/spec/` hunk (D80; the section that states each refusal,
found by grep at the design step), `tests/axes/run_axes.sh`'s `REFUSAL_PATTERN` re-read, and the witness. Size S.
Binding checks: no sabotage row anchors the moved lines (grep of `tests/mech/sabotages` for `want_caps && cx->ncap`
and the refusal texts: 0 files); S3035 (`island_refuse`'s `--engine=vm` branch) and S40 (the auto branch) sit in the
same functions, re-run; S174 binds the live-capture fact upstream (`pcrec_has_live_capture`, atomic.c). Separable:
yes, it lands without the feature. Speed gate: none (compile-side). Deletes: two re-derivations. Why now: the
feature changes this answer (a tag-admitted pattern is no longer refused); with three spellings it would be edited
three times.

**RF-3. One DFA success writer.** What changes shape: the four group-0 writers (site 14) go through one writer that
writes the match and fills the groups it cannot set, and emit_comb.c's `emit_anchored_match_caps_def` fill reads the
same writer's answer; the capture write is then one addition. The four writers emit THREE byte shapes at T (read
at :1946-1952, :16261-16266, :16776-16780, :17450-17458): `emit_search_success` a guarded one-line write then
`return 1;`; the two retry writers two unguarded lines and `return (ptrdiff_t)(last... - search_from);`;
`emit_attempt` a guarded line inside an `if (__builtin_expect(...)) {` block. Gate: no-mover with byte identity ONLY
as a PARAMETERISED writer (the guard, the line shape and the return expression become its arguments). A normalising
writer moves program bytes in every DFA artifact: under D207 that is a program-only byte move (no abi step; the
identity gate's (B) re-pinned at the same abi), loses the byte-identity proof and needs a timing check; this note
takes the parameterised form (r226 FIRSTUNIT-3, corrected for D207: the finding read it as an abi bump). Size S-M.
Binding checks: S788 (`emit_search_success` without the fill), S439 (the fill at the search entry), S510 (an
unlisted search form planted in `emit_dead_group_fill`; its reach line pins the function's name), S3031 (its
`SAB_BEFORE` is the first line of `emit_island_retry`'s write statement RF-3 rewrites), S1135 and S1144
(`emit_cover`'s `emit_search_success` call; S1135's AFTER is the no-fill write RF-3 makes impossible), S221 (a call
site); and, BY ANCHOR LOCATION over RF-3's seven functions (C-52; r227 COORD-1): S190
(`S190_anchored_dead_group_fill_empty`, emit_comb.c:533, inside `emit_anchored_match_caps_def`: the very fill loop
RF-3 makes read the one answer), S235 and S82 (emit_dfa.c:17198, :17258, inside `emit_attempt`, one of the four
writers), with S3031, S510, S788 found again. A changed signature re-anchors every row on the 10 calls (C-18). Separable: yes. Speed gate: byte identity.
Deletes: the hand spellings of the success write and emit_comb.c's private fill loop.

**RF-4. `Dfa` through its owner's accessors (checkers_arch PR-4).** As that row states (M, no-mover, its gate and
anchor rule), from the slice already built (C-43: `pcrec_dfa_view_accept`/`_adist`/`_edge`). Generic writers it must
guard (WIDEN, site 10): dfa.c's realloc/memset of the state array in `intern`, minimize.c's calloc/memcpy,
scanedge.c's malloc/memcpy, dfamemo.c's whole-record copies (C-12, a floor). Binding checks at T, its own list (r226
FIRSTUNIT-6; PR-4's C-69 counts are stale): 11 rows anchored inside the four copier ranges (C-51 over dfa.c:2890-2999,
minimize.c:135-247, scanedge.c:657-901, dfamemo.c:186-208 and :457-596): S215, S3599, S3797, S3844, S3864, S3865,
S3870, S3872, S3905, S3934, S4480. Files naming the path in `tests/mech/sabotages` (`git grep -l`): dfamemo.c 8
(PR-4 says "no kit row anchors dfamemo.c"), minimize.c 8, scanedge.c 15, emit_dfa.c 281; the unit runs
`scripts/m6read_check_sab_anchors.py`. PR-4's dfamemo.c sentence is corrected when PR-4 enters the register (the
manager's). Separable: yes, PR-4 names its own event as this feature's first field, and the
accessor lands before the field. Deletes: direct field access outside the owner (at least the copies' implicit "every
field is copyable" contract).

**RF-5. Payload members as declared rows (new in rev 2, r226 AGG-5). CONDITIONAL** on site 9's payload branch (tags
as a payload member; if the design puts tags in the view, this is not a unit). What changes shape: the two members
at T, distance (`PAY_DIST`) and obligations (`PAY_OBL`), positional in one interned tuple, with the distance's accept
effect inline in `clo_accept`'s CERTAIN arm (writes `cp->adist`) and `acc_admit[]` keyed by admission, become
declared member rows (each with its interning, its equality and its effect at accept), the shape checkers.md already
plans for its U9 `clos`/`verdict` members. The tag version vector is then the third row, not a third positional
slot. Rule: "Notice siblings" at the third member; tier-2's BEFORE-DESIGN question wants the note to say which, and
it says this. Gate: no-mover, byte identity (compile-side only; every built machine unchanged). Size M. Binding checks:
2 rows anchored on the payload code (C-51 over dfa.c:1354-1540 and :2437-2458): S3816, S3868; the checker suites
that exercise the product (checkers U2's) re-run. Separable: yes, two members as rows are answer-identical with no
tag. Speed gate: byte identity of artifacts plus compile-time parity on the checker corpus (a positional tuple
becoming rows may cost compile time; the design measures it). Deletes: the positional enum and the inline accept arm.

**RF-6. The exact NFA's lowering choice as declared rows (new in rev 3, r227 REGISTER-5; closes r226 AGG-3 +
SITEMAP-2). CONDITIONAL** only on a design that adds no lowering record (site 26). What changes shape: the five
ternaries at compile.c:3315-3317, :3329, :3453, :3465-3466 (engine, island route, collapse) become one declared
choice (a lowering column of the build-site rows or a lowering-choice row set: a design item) the three build calls
read; the tagged lowering is then one row. Gate: no-mover, byte identity (the same record is chosen for every
pattern). Size S. Binding checks (C-52 over compile.c:3310-3470): S4481 (`S4481_hybrid_lowered_from_product`,
anchored at :3315, the engine ternary itself). Separable: yes. Speed gate: byte identity. Deletes: the ternary chain.

**RF-7. The finish-at form read off the FINISH row (new in rev 3, r227 AGG-1).** What changes shape: `PcrecFinForm`'s
value for each FINISH act stops being derived by `dfa_match_form`'s ternary (emit_dfa.c:12408-12411) and re-derived
for `PcrecEntryShape.match_own` (:18618-18619); the act's row states it (a datum read by `comb_finish_at`'s switch and
by `match_own`), so a new act or value kind adds a row value, not a chain arm. Gate: no-mover, byte identity. Size S.
Binding checks (C-52): S1074 and S1075 (`comb_finish_at`, emit_comb.c:578, :564: VERIFY/NOMATCH swapped, VERIFY as
filter); `dfa_match_form`, `dfa_match_is_unwrapped`, the `match_own` lines and `entry_rows[]` carry no anchored row
(re-run at the unit). Separable: yes. Speed gate: byte identity. Deletes: the ternary map and the `match_own`
re-derivation. Not the unit: the caps-reporting form under route (B) and the entry rows for a tagged shape (site 33,
the feature's own rows).

**RF-8. The Job's machines as one declared table (new in rev 3, r227 AGG-4, -5). CONDITIONAL** on the design ADDING a
machine (site 17; widening `adfa` instead is not this unit). What changes shape: the four private hand lists
(`prime_pool_emit`'s `machines[]`, `dfa_prime_of`'s role chain, `job_cleanup`'s frees, the `CAND_M*` bits with
`cand_path_of`'s built-set chain and `always_built[]`) read one declared machine table (field, the NFA it is built
over, side, start-table bit, built-when); A-REV S1M's machine table is the survivor if it lands first. Gate: no-mover,
byte identity. Size M. Binding checks (C-52 over the four functions and emit_dfa.c:12990-12996): S3571 (`job_cleanup`,
compile.c:319), S4032 and S4065 (`dfa_prime_of`'s role map, emit_dfa.c:7054, :7053), S4093 (`prime_pool_emit`,
:7178). Separable: yes. Speed gate: byte identity. Deletes: three hand copies of the machine set and the role chain.

**RF-9. One declared-optional-DFA-move decline (new in rev 3, r227 AGG-3 and RULING-5(c)'s decline face).
CONDITIONAL** on the tagged decline being a build outcome (site 34). What changes shape: D206's single-purpose
`decline-product` rung, its `FIT_CARRY_LOOKWHY` carry into `look_decline_why`, the `look-declined` row of
`analyses[]`, the `ESEL_DECLINED_LOOK_DFA` cell and the `product.dfa` latch become one mechanism parameterised by
the MOVE (which optional move, its deny, its WHY, its stamp value), the lookaround product its first member; the
tagged DFA is then a second member, not a parallel rung, row, carry and cell. eng_compose PR-C rides first with it
(Register). Gate: no-mover, byte identity (every stamp and axis value unchanged). Size S-M. Binding checks (C-52 over
compile.c:1345-1405, :1828-1832, :2006-2016, :2478-2492, :2640-2646, :2852-2900, :3186-3192, select_engine.c:529-549,
:1704-1709, emit_dfa.c:454-458): S4425, S4426, S4427, S4428 (`look-declined` row removed), S4429, S4431, S4432,
S4433, S4434, S4441, S4442; S627, S631 (the next `fit_rungs[]` row, :1405) and S3984 (:2478) sit at the ranges' edges,
re-run. Separable: yes. Speed gate: byte identity. Deletes: the single-purpose spellings (one carry, one row, one
latch per move).

Not units (the feature's own work, no remodel): the WIDEN sites whose new member has no content without tags and so
cannot land separably: sites 3 and 5 (`ast_bare`'s record and `NfaLower`'s `tags`), 4 (the trie key or decline), 6
(the node kind), 7 (the payload tuple's new member), 10 (the operation column itself; its accessor is RF-4), 11 (the
minimizer label), 19 (the retry machine), 21 (the splice), and 20 (the contract, behind CONFIRM
`dfa-reports-captures`). Each row of the site map names its generic writers, which the design guards. Also not units:
the tagged FINISH row, the decline kind, cap, lever and fact rows (ROW sites 16, 18, 28), the entry rows and the
caps-reporting form (site 33). Site 12 is CONDITIONAL and carries the proposed register row instead; site 24 carries
the proposed noted-deviation row.

## The general form and its siblings

**General form:** one priority subset construction whose per-thread payload carries named members, each member a
declared row (its interning, its equality, its effect at accept); a tag version vector is one member, as the
checker's distance and obligation are (RF-5). The DFA's transitions then carry the operations the payload's members
imply, and the minimizer and every emitter read them through one accessor (RF-4). The finisher is a start-table row
whose OUTPUT is the match and now its captures (written by the one success writer, RF-3); the hands between slots
stay SPAN, AT and their kin (site 30). Which groups carry tags is an input with two writers over time: today's
whole-pattern strip and [GROUP-DEMAND]'s per-group demand (D208 add. 1: per-group demand "only decides whether an
UNREAD group pays").

**Family members at T** (the payload tuple and the accept-value table): `PAY_DIST`, `PAY_OBL` (C-9; positional
members of one tuple at T, declared rows only in checkers.md's plan and RF-5); D164 B3's distance-set accept values
(`acc_value_kinds[]` tagged/dist/plain, C-23); the checker product's state forms (`build_kinds[]`, C-10). Planned rows
extending the same shape (grep of plan.md and checkers.md): `clos` and `verdict` payload members (checkers U9, §7.5);
label tags at runtime and label tests in the product (building blocks `label-tags-runtime`, `label-test-in-product`,
a TAG-ONLY node; out of this note's scope, header); effects capture (`effects-capture`); compound client 2 (D163 add.
1); [GROUP-DEMAND] (the tag set's second writer); [BACKREF-FINITE] and [BREF-SPAN] (reporting a span is the same tag;
matching it is D208's sibling, out of scope). Each fits the member-row shape; the label tag-only node widens the node
kind once more (site 6 lists its readers).

**Two further members at T, named in rev 3 (r227 AGG-2, AGG-6).** (1) D164 B3's end mark: a position (group 0's end)
carried through the same subset construction as a distance set at accept (`Dfa.tagged`, the `tagged` row of
`acc_value_kinds[]`, site 24): the fixed-offset tag's degenerate form. It stays separate for now (the PROPOSED
noted-deviation row), corrected by the unlock below. (2) D75's dead-capture elision: the ZERO-TAG member. A dead group
is a declared group that carries no tag, and a tagged success writer reports it UNSET as it reports any group whose
tag never fired (PCRE semantics). At T it is three spellings of "this group can never be set": `forces_captures`'
`PF_KIND_LIVE_CAPTURE` arm (select_engine.c:148), `dfa_artifact_ncaps`'s premise (emit_dfa.c:679-681) and
`emit_dead_group_fill`'s gate and loop (:1919-1937, copied in emit_comb.c:534-545; RF-3 unifies the writers). After
the feature the question "can this group be set" has two answers (the live-capture kind bit for the engine choice;
the tag set for the machine) unless the tag set's first writer reads the same live-capture fact: a design item on
site 3, and the unlock below folds the rest.

**Unlocks** (each with its trigger): start tags in LOCATE replacing landing's admission and removing the reverse pass
(stage 4; trigger: a tagged machine landed and the reverse-pass cases measured, D77); `\K` on the DFA (trigger: start
tags); one-pass captures without the VM for the 616 zero-register anchored cases (spike F4; trigger: the tagged
FINISH landed); D193's two "VM today" routes (group 0 inside an alternation; a non-adjacent `(*scan_substring:...)`)
as tagged-DFA routes (trigger: the tagged machine landed and [COND-FAMILY]'s group 0 built); the captures row's
applies NARROWED to the patterns the tags do not admit (trigger: the admission covers the captures-only population;
`forces_captures` itself does NOT retire, D67 Contract (1): it is request-derived, r227 RULING-2); D75's elision
folded into the tag set's empty case: `forces_captures`' live-capture arm and `dfa_artifact_ncaps`'s "every group
above 0 is PERMANENTLY unset" premise become "no group carries a tag" (trigger: the tagged admission covers the
captures-only population, r227 AGG-6); the end mark re-expressed as group 0's end tag, folding D164 B3's distance set
into the tag registers (trigger: the tagged machine landed with a fixed-offset tag class; the noted deviation's
correcting event, r227 AGG-2); an NFA /
DFA text listing that shows tag edges and operations (trigger: the design's tests or a second realizer need to read
them as text, manifesto principle 9; Seams).

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| AST -> NFA lowering (`NfaLower`, chosen at site 26) | compile.c / nfa.c lowering entries | dfa.c construction, dfamemo.c memo | which captures carry tags, as tag slots (two writers over time, site 3) | none | none new (lowering is called by the driver as today) | writable (small slot lists); no listing today |
| NFA -> DFA (node kinds, payload) | nfa.c | dfa.c, kset.c, dfamemo.c, known.c, lmwalk.c | tag edges | none | none | NO at T (r226 AGG-6): no NFA or DFA listing exists (src/dump has none; `--emit-ir` lists only a VM program and refuses a DFA pattern, run at T). A listing is new work: whether stage 1 owes it is a design item; otherwise an unlock with its trigger |
| DFA -> emit (`Dfa`, `DState` through PR-4) | dfa.c, minimize.c | emit_dfa.c, scanedge.c, known.c | transition operations, final operations at accept | none | accessor calls emit -> ir (downward) | writable (plain records); no listing today |
| start table (`cand_rows[]`) | emit_dfa.c rows | the act executors | the tagged FINISH (row or value kind); no new hand (site 30) | none | none | yes (rows are data; the trace lists them) |
| DFA build -> engine selection (new in rev 3, r227 AGG-7; tied to site 34 / RF-9) | compile.c's fit walk, on a tag-cap arrival while building the tagged machine (site 18's decline kind) | select_engine.c's declined-move row of `analyses[]` (today `look-declined`), the stamp writer | none new | YES: which optional move declined and its WHY (the tag cost met), carried into the retry's verdict, as `FIT_CARRY_LOOKWHY` carries the lookaround product's today | none new: the existing retry-with-carry channel (ir build -> driver -> opt selection through a re-compile), one way per compile | yes: the WHY renders as `RX_ENGINE_WHY` and the axis value (`declined-...`), as today. If admission is instead decided BEFORE the build (a `tag_shape` fact, site 28), the admission is a fact DOWN and only the decline crosses up |
| artifact contract (match_api) | emitted code | callers | `RX_NCAPS > 1` on a DFA artifact; captures filled; a stamp value for the tagged choice (D46) | none | none | n/a |
| kit (memfn) | pcrec (site facts) | the kit planner | NO new fact; a VALUE moves (r226 AGG-1): for the patterns leaving the VM hybrid, `site_kinds[]`' `hybrid`/`finish_vm` facts flip and the site kind moves off MF_SK_HYB_PF; if site 12 admits an operation-bearing machine, its stay/edge sites (DELEG_STAY, DELEG_EDGE) front it | none | none | as today (the site facts are already text in the site manifest) |

A kit-visible value move on existing facts is a kit seam VALUE event: the landing names the moved sites and their
pins in the same change (D146/D147; a kit byte move lands with its pins), with no kit ROW added (D157: facts, not
methods).

## What is deleted

RF-1 (if it lands): the `CRA_*` switches and act-keyed prose. RF-6: the lowering ternary chain. RF-7: the
`dfa_match_form` ternary and the `match_own` re-derivation. RF-8 (if it lands): three hand copies of the Job's
machine set and the role chain. RF-9 (if it lands): the single-purpose decline carry, row, cell and latch. RF-2: two re-derivations of the captures question and
the advice that cannot help. RF-3: the hand spellings of the success write and emit_comb.c's private fill loop. RF-4:
direct `Dfa` field access outside the owner. RF-5: the positional payload enum and the inline accept arm. The feature:
for admitted patterns, the VM program and its hybrid finisher (route (B): the artifact carries no VM); D42.2's
assertion text, D44 item 6's always-refuse text, and the stale lib/pcrec.h / match_api §5 sentence; D163 addendum
3's "a DFA part produces no group spans" and client 7's (2)-(3) restatement; later (stage 4) landing's admission and
the reverse pass for tagged patterns; at the unlocks, D75's elision arm and premise and D164 B3's separate distance
set.

## What the design step must decide

- Site 3/5: the `tags` record's content and its two writers (today's strip, [GROUP-DEMAND]'s per-group input);
  checkers.md U5 designs the shape; reconcile.
- Site 4: trie key vs trie decline on tagged branches; record D9's addendum with the choice.
- Site 6: the tag node's kind(s) (open/close; a later reset for labels) and each switch and test reader's case
  (C-8, C-8b, C-8c), known.c and lmwalk.c included.
- Site 7/8: payload presence without a checker; the tag-bearing state form.
- Site 9: whether tags stay inside the payload (keeps the key AS-IS, RF-5 applies) or enter the view.
- Site 10/11: the operation representation, the copy-free colouring (F4) and register allocation, and the
  minimizer's label over operations.
- Site 12: scan/skip/stay forms on an operation-bearing machine: admit (fires the proposed row) or decline.
- Site 13: per-repr emission of operations; whether the landing changes interface (an abi step, D207).
- Site 14: where the capture write sits in RF-3's writer; the register reset at each retry writer.
- Site 16: FINISH row vs `acc_value_kinds[]` row (eng_compose design question 3), which decides RF-1.
- Site 17/18: the machine's home (widen `adfa` or a new machine beside it; Job field vs A-REV S1M's machine table;
  which decides RF-8), the tagged NFA's home (a new `Nfa` field or tags in `Job.nfa` the LOCATE build ignores), its
  cap(s) and decline kind (D158: the fallback is today's VM hybrid); whether the register count is stated before text.
- Site 3 (rev 3): whether the tag set's first writer reads the live-capture fact (`PF_KIND_LIVE_CAPTURE`), so "can
  this group be set" keeps one answer (AGG-6).
- Site 13 (rev 3): register storage per D19 (stack-local or caller-provided, never static).
- Site 24 (rev 3): the three-way non-combination invariant (tags x end mark x checker) and the new machine's flag
  name.
- Site 33 (rev 3): the caps-reporting finish-at form under route (B) and the entry rows (and any entry-shape bit) for
  a tagged shape.
- Site 34 (rev 3): build-outcome decline (RF-9, PR-C) vs pre-build admission (a `tag_shape` fact, no retry).
- Site 19: the notempty retry on a tagged artifact (tagged `nedfa` or decline).
- Site 20: the spec hunk (match_api §3.3, §5, lib/pcrec.h, D163 addendum 3's limit), and the replacement of D42.2's
  check.
- Site 21: the splice's tag stripping.
- Site 25: one witness that the compound's pad and coverage check hold for a tagged P, or a decline conjunct.
- Site 26: the lowering choice's home (RF-6: a build-site column or a row set) and who selects the tagged lowering.
- Site 27: each of the 7 "no live captures" readers' new reading.
- Site 28: the cap rows, the fact row, the stamp (D46) and the lever's table (after CONFIRM `tagged-admission-gate`).
- RF-2's witness (PLAN, ruled): a pattern whose captures are all dead plus a non-node DFA exclusion, compiled
  `--engine=dfa`, showing today's `--no-captures` advice; it pins the moved text.
- Test design: the oracle (libpcre2 differential over the captures-only population, as the spike), the sabotage
  witnesses, the re-pin of row 32's 19 files, the timing check for the gate (bench floor j's premise moves).

## Open questions for the owner

1. **`dfa-reports-captures`** (CONFIRM; merges rev 1's `captures-in-dfa-target` and `dfa-reports-captures`, r226
   RULING-6, -7; rev 3 adds the records r227 RULING-1, -3, -6, -9 name). The records already answer it; asked to
   confirm. The question: a pattern whose only reason for the VM is its capture groups gets a DFA artifact that
   reports the captures: `RX_ENGINE` stays "dfa" (no third engine value), `RX_NCAPS` > 1, and `--engine=dfa` compiles
   it where tags are admitted (and still refuses it where they are not). The owner's words, verbatim, D208 addendum 1
   (2026-12-10): "So for dfa captures, that wouldn't include backreferences unless the same could be proved? It's a
   slightly different take. It's declared a capture, but because it's able to be described in dfa states, it doesn't
   cause a drop to vm". His answer to `vm-guest-under-restriction` (eng_compose rev 3.2, 2026-12-10), verbatim:
   "Wouldn't we do this anyway? Always try and prove dfa and use it? I see this as just setting a "dfa or fail"
   option, no?" (recorded there: under `--engine=dfa` "a piece with a proved DFA route compiles and one without is
   refused", tag reporting named among the proofs). The predicate side's record of the same target:
   building_blocks.md §10.1's row "the captures-in-DFA target (proposed 2026-11-30, not ruled)", piece
   core/labels/labels-vs-captures, blocks tag-edges and tagged-dfa-registers; the proposal it records, his words
   verbatim (building_blocks.md §8 item 8): "Design it with captures in dfa as a target. Then build/prove captures in
   dfa is in fact buildable". Precedents: D75 (owner-CONFIRMED 2026-08-25) already moved D42.2 for dead groups: "the
   dead group stays DECLARED ... only the engine choice moves"; D185 derives the stamp: `RX_ENGINE "dfa"` iff no
   choice-family record other than ACCEPT and no barrier is reachable, "a later value change is a D80 event". D1's
   "VM for captures" is the part this crosses (APPROACH.md already reads "VM (or tagged-DFA later)"); D44 item 6 is
   the origin of today's refusal: its first half ("REFUSES cleanly", naming `--no-captures`) moves for admitted
   patterns, its second half (never silently downgrade) stays. TODAY (run at T, build/pcrec with src at T):
   `(a|b)c` -> `RX_ENGINE "vm"`, `RX_NCAPS 2`, why "capture group at pattern offset 0"; `(a|b)c --engine=dfa` is
   refused ("this pattern requires captures (on by default); pass --no-captures for a DFA-only artifact, or omit
   --engine=dfa (pattern offset 0)"); `(a){0}b` -> `RX_ENGINE "dfa"`, `RX_NCAPS 2` (D75). 820 of 6,508 patterns go to
   the VM only for their captures (C-38). EXAMPLE (hand-worked, nothing built; the answer checked with python `re`):
   after the feature, `(a|b)c` on "xbc" -> `RX_ENGINE "dfa"`, `RX_NCAPS 2`, match 1..3, group 1 = 1..2, the answer
   PCRE2 gives; `(a|b)c --engine=dfa` compiles. What remains to write (site 20's list): D42.2's sentence and its
   check `tests/codegen/run_vm_identity.sh`; match_api §3.3 and §5; lib/pcrec.h's NCAPS comment; D44 item 6's
   refusal text and `tests/axes/run_axes.sh`'s refusal pattern; D163 addenda 2-3 and client 7's (2)-(3). This
   answers the §10.1 target for PCRE captures; its LABEL half stays the predicate side's (label-tags-runtime). It
   does not answer the open A-VERDICT frame (2026-11-05, "not ruled": every artifact the general matcher, a DFA
   stretch an optimization section); route (B) is compatible with that frame's conditions (a) and (b) (Register,
   A-VERDICT row). LEANING: confirm; the spec hunk says "the engine does not change what is reported".
2. **`tagged-admission-gate`** (restated whole, r227 RULING-4, -5 and the manager's ruling; three OPEN parts, each
   with its own slug: `tag-default`, `tag-loss-bar`, `tag-cap-dial`). The question in plain words: when a captures
   pattern can use the tagged DFA, does it get it by default, by which speed bar is that judged, and does the tag cap
   get a public size dial?
   BACKGROUND (ruled; cited, not asked):
   - D195, the owner's rule of 2026-10-29: "a public deny flag only for a mechanism that can be SLOWER on real input;
     a work-removing change whose risk is a wrong answer gets a test-only lever". So a public `-fno-...` deny only if
     the timing check leaves a slower class; otherwise a test-only lever and no option bit.
   - D186 (TRIAL): a choice change is "a ROW in the declared choice table ... Bar: no regime loses beyond noise; a
     losing regime narrows the row's condition. A trade that cannot be made loss-free is an explicit EXCEPTION the
     owner approves"; addendum 1 A1: "No cost-based departure ships until the cards are measured" (so "only where a
     price says faster" is not open).
   - The speed gate, his words verbatim (2026-11-17, `speed-gate`): "It's closer to "no existing regex should get
     slower" with the caveat that in practice a few percentage on rare forms was ok and a turn off option was
     allowed. Plus, it was fully acceptable if default off". Recorded with three allowances: a few percent on rare
     forms; a turn-off option; default off.
   - The `vm-guest-under-restriction` answer ("Always try and prove dfa and use it?") gives the default's direction;
     the same record carries main's qualification (not his words): "under the default, the run-wide cost choice
     (general form item 8) may still pick the VM where it is cheaper; under the restriction it may not".
   - D206, the shape precedent (U3 moved a population from the VM to a product DFA): (1) one cells budget, every
     overflow declining to today's artifact; (2) a PUBLIC deny `-fno-long-lookaround-dfa`; (3) "The cells budget gets
     a PUBLIC size dial now"; addendum 1 "raise only"; addendum 2 "decide after bench" (no `--tune` cell yet);
     addendum 4 "b": SLOWER also needs the ratio above the bench's same-program noise (p95, about 1.04), the verdict
     rule frozen before the data.
   - D119's addendum: the timing check is class-pure (the tagged capturing artifact against today's capturing VM
     hybrid, never against the `--no-captures` DFA). D158: a declined pattern keeps today's VM hybrid.
   - FREE BITS: 5 public option bits are free at bc98f6507 (59-63; C-42); a public tagged deny would leave 4,
     [IFACE-PUSH]'s hard trigger (register row 8 then rides). A dial is an options field and a CLI option, not a bit.
   OPEN:
   - (a) `tag-default`: default ON (a D186 choice row, the `vm-guest` direction) or default OFF (the speed gate's
     "fully acceptable if default off")? LEANING: on, gated by the timing check; off only if the check finds a loss
     the row cannot narrow and he prefers no exception.
   - (b) `tag-loss-bar`: D186's "no regime loses beyond noise" (with D206 addendum 4's frozen noise floor) or the
     speed gate's "a few percentage on rare forms was ok"? LEANING: D186's bar with the noise floor, frozen before the
     data; a rare-form loss the row cannot narrow comes to him as a D186 EXCEPTION (the speed gate's allowance used
     through that door, not as a standing bar).
   - (c) `tag-cap-dial`: does the tag cap get a PUBLIC raise-only size dial now, as D206 (3) and addendum 1 gave the
     cells budget, or no dial? LEANING: yes, raise-only, mirroring D206 (its `--tune` cell after the bench, as
     addendum 2); no dial if the design's cap turns out structural rather than a size a caller can usefully raise.
   TODAY (run at T, build/pcrec with src at T): `x(a|b)+y` -> `RX_ENGINE "vm"`, `RX_VM_PREFILTER "hybrid"`, why
   "capture group at pattern offset 1"; 714 of the 820 captures-only patterns run the VM with the hybrid prefilter
   (C-38). No tag cap, lever, dial or fact exists (`tag_shape` 0 hits, C-46); D206's dial does
   (`max_lookaround_dfa_cells` in lib/pcrec.h's options, `raise_only_limits[]` in cli/main.c, git grep at T).
   EXAMPLE (hand-worked, nothing built), under the leanings: `x(a|b)+y` gets the tagged DFA by default (`RX_ENGINE
   "dfa"`, `RX_NCAPS 2`). The timing check compares it, class-pure, with today's capturing VM hybrid over the
   captures-only population. No regime slower beyond the noise floor: a test-only lever returns it to today's
   artifact and no option bit is spent. A regime slower that the row cannot narrow: the row narrows, or he approves
   an exception, or a public `-fno-...` deny ships (one of the 5 free bits, leaving 4 and firing [IFACE-PUSH]). A
   pattern whose tag cost exceeds the cap declines to today's VM hybrid with its WHY stamped (D158, site 34); a
   caller raises the cap with the dial (its spelling a design item). LEANING: (a) on, (b) D186's bar with the noise
   floor, (c) a raise-only dial.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** Relevant for two numbers only: the census counts (C-38) are compile-side COUNTS read off
   the compiler's own stamps (no timing, no regime); the spike's mismatch counts are answers, not timings. The speed
   gate's timing check is the design step's (CONFIRM `tagged-admission-gate`): its regime must cover hit and miss
   subjects and the hybrid prefilter's window, since the VM-hybrid baseline it replaces is window-bound, and it is
   CLASS-PURE (D119's addendum: capturing against capturing; never the `--no-captures` DFA as the baseline); D206
   addendum 4's verdict rule (frozen before the data, with its noise floor) is the precedent. RF-3 and RF-5 are byte-identity units, no
   regime; RF-5's compile-time parity is a compile-side measure.
2. **Independent control.** The census is counted by the compiler's own `RX_ENGINE_WHY` stamps: it shares a source
   with the verdict it measures, so its 820 is the compiler's own word, not an independent count; the spike's
   population (815, an older tree) is the independent cross-check and agrees in size. The feature's answer control is
   libpcre2 (D26), not the VM (a VM-vs-DFA agreement check shares the lowering). Sabotage reach: every binding row
   named in RF-1..RF-9 was found by anchor LOCATION (C-51, re-run at rev 3 as C-52), not by identifier, and r226 found the identifier grep
   missed most of them.
3. **What moves on regeneration.** No table, calibration or data file is introduced at the architecture level. The
   emitted-form change (site 13) is an abi event only where it changes interface or scaffolding (D207), otherwise a
   (B) re-pin; the contract change (site 20) and RF-2's refusal text are spec changes (D80); the 19 files of row 32
   and the kit site pins of row 29 re-pin in the landing change, by the mover census its report names (roadmap
   H-COUNTS' interim rule, which this landing JOINS). RF-6..RF-9 are byte-identity units and move nothing.

## Appendix A: declared-table census at T (C-39)

Command: `git grep -n -E '^\s*(static\s+)?(const\s+)?[A-Za-z_][A-Za-z0-9_ ]*[ \*]+(const\s+)?[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\s*\[[^]]*\])*\s*=' T -- src cli lib memfn/src`
(567 declarations; a floor of spellings: arrays declared without an initializer, and macro-generated rows, are not
counted). DELEG_SITE rows: 13 in src/gen/memfn_sites.def (`git grep -c 'DELEG_SITE(' T -- src memfn/src`); MF_H_*
values: 8 distinct (`git grep -h -o 'MF_H_[A-Z0-9_]*' T -- memfn/src src | sort -u`). Kit vocabulary read by the
site-map files (rev 2, r226 AGG-1: rev 1's grep omitted emit_dfa.c): C-40 counts emit_dfa.c 50 and known.c 3 lines
(`DELEG_*`, `MF_H_*`, `MF_SK_*`), every other site-map file 0. Tags add no kit fact; the values those lines carry
move for the patterns leaving the VM hybrid (site 29, Seams).

**Classed against the general form** (payload members as declared rows, read by one construction and one emitter):
- MEMBERS (the form's own family, touched): dfa.c `build_kinds` (site 8), `decline_kinds` (site 18), the payload
  tuple (site 7: positional, an enum `PAY_DIST`/`PAY_OBL`, not a declared table at T, so it is counted here by name); emit_dfa.c `acc_value_kinds` (sites 16, 24),
  `dfa_reprs` (site 13), `cand_rows` (sites 15, 16); compile.c `fit_rungs` (site 18); emit_iter.c `iter_retry_rows`
  (site 19); select_engine.c `analyses` (site 1); dfa.c `acc_admit` (site 31, read by the member rows RF-5
  declares; rev 2); rev 3 (r227): entries.c `entry_rows` (site 33: the tagged shape's entry rows); emit_dfa.c
  `machines` (site 17: `prime_pool_emit`'s private machine list, a local `const` array, RF-8) moves here from
  NEIGHBOURS, with emit_dfa.c `always_built` (site 17, a local `const unsigned[3]`, RF-8); compile.c `fit_rungs`'
  `decline-product` row (site 34, RF-9). Not an array, so counted here by name: the `CAND_M*` enum (site 17).
- NEIGHBOURS (same files, decision tables the feature reads but does not join): dfa.c `ctx_rows`,
  `prime_machine`, `chk_resolve`; emit_dfa.c `dfa_views`, `dfa_seeds`, `dfa_accs`, `revend_forms`
  (PR-F, on touch), `dfa_edges`, `cand_nodes` (site 30), `cand_absent`, `site_kinds` (site 29: its shape AS-IS, its
  value moves; rev 2); dfamemo.c `PcrecBuildSite` objects (site 26: RF-6's lowering column, if the design takes that home); select_engine.c `engine_answer_rows`, `island_excls`,
  `pf_admits`, `esel_ends`; dfamemo.c `rs`; known.c `cover_conj`; lmwalk.c `lmwalk_conj`, `lm_next_declines`.
- NOT OF THE FORM (text, data, other families; no site): every other entry below.

Per file (name list; repeated names are distinct local arrays):

- cli/main.c (6): cell, clen, get, gl, want, raise_only_limits
- memfn/src/compose.c (1): arms
- memfn/src/finder.c (6): ff_name, fb_name, use_none, use_kind, fd_rows, fd_named_id
- memfn/src/formhash.c (5): kept, DIGITS, WORD, entries, shapes
- memfn/src/gate.c (6): p, stmt_keywords, p, mf_miss_n, fields, class_names
- memfn/src/generic.c (5): param_decl, pname, arg, hook, generic_uses
- memfn/src/levels.c (2): level_table, level_c
- memfn/src/mismatch.c (4): need, have, hooks, inplace_uses
- memfn/src/ofsskip.c (4): hit, m, fn_rows, ofsskip_uses
- memfn/src/options.c (1): opt_table
- memfn/src/pffind.c (4): pf_memchr_uses, pf_memchr_bounded_uses, pf_walk_uses, pf_memchr_back_uses
- memfn/src/precheck.c (2): precheck_uses, precheck_assign_uses
- memfn/src/runcmp.c (3): rows, runcmp_uses, rc_uses
- memfn/src/targets.c (6): family_table, target_table, target_names, family_names, family_c_table, target_c_table
- memfn/src/vany.c (1): ops_of
- memfn/src/vrun.c (9): ops_of, vrun_over, vrun_w32_rungs, vrun_no_rungs, mfind_simd, back, mfind_over, mfind_w32_rungs, vrun_uses
- memfn/src/window.h (1): use_nothing
- memfn/src/window_ask.c (2): wf_wsearch, nop_decl_rows
- memfn/src/window_find.c (1): wf_find_uses
- memfn/src/window_floor.c (5): wf_param_decl, pname, arg, hook, wf_floor_uses
- memfn/src/window_frame.c (2): use_e_none, names
- memfn/src/window_margin.c (1): use_alts
- memfn/src/window_plan.c (1): seen
- memfn/src/window_ren.c (6): ren_skel, ren_search, ren_stream, ren_check, ren_fused, wf_support
- memfn/src/window_span.c (1): WF_SERVES_WINDOW
- memfn/src/window_stop.c (4): best_sel, sel, use_entry, wf_arows
- memfn/src/window_vform.c (6): nib_ops, c, lo_t, tbl_ops, c, v_levels
- src/core/case_tables.inc (2): pcrec_case_upper_map, pcrec_case_lower_map
- src/core/compile.c (14): fam, ns_subst_families, ns_reserved, SIZE_TERM_LADDER, fit_rungs, pflw_rows, st_whys, on, fb_axes, fit_trace_label_names, feat_label, feat_modules, hooks, bufs
- src/core/compound.c (6): part_engine, split_parts, a1_reads, split_conj, compound_rows, compound_place
- src/core/cpset.c (1): mem
- src/core/findings.c (2): find_derivs, le
- src/core/findings_store.inc (4): pcrec_find_store_text_0, pcrec_find_store_text_1, pcrec_find_store_text_2, pcrec_find_store
- src/core/findings_table.inc (12): pcrec_find_tbl_serves_0, pcrec_find_tbl_counts_0, pcrec_find_tbl_serves_1, pcrec_find_tbl_counts_1, pcrec_find_tbl_serves_2, pcrec_find_tbl_cps_2, pcrec_find_tbl_serves_3, pcrec_find_tbl_counts_3, pcrec_find_tbl_serves_4, pcrec_find_tbl_cps_4, pcrec_find_tbl, pcrec_find_tbl_bundles
- src/core/fold.c (1): pcrec_ascii_fold
- src/core/fold_tables.inc (1): pcrec_ucd_fold_links
- src/core/frame.c (2): unwind_rows, frame_receives
- src/core/ks_measures.c (19): meas_derivations, meas_owners, meas_tiers, meas_sections, meas_derived, meas_hdr_names, meas_hdr_req, card_cols, row_cols, cell_cols, cell_cols1, member_cols, row_fields, meas_formats, kv, c, c, sdf, item
- src/core/ksrc.c (2): tag, tag
- src/core/ksrc_kinds.c (1): pcrec_ks_kinds
- src/core/limits.c (3): has_lever, limit_name, limit_reads
- src/core/measures.c (1): meas_class_idk
- src/core/measures_store.inc (3): pcrec_meas_store_text_0, pcrec_meas_store_text_1, pcrec_meas_store
- src/core/measures_table.inc (10): pcrec_meas_s0_cards, pcrec_meas_s0_cells, pcrec_meas_s0_members, pcrec_meas_s0_rows, pcrec_meas_s1_cards, pcrec_meas_s1_cells, pcrec_meas_s1_members, pcrec_meas_s1_rows, pcrec_meas_store_tbl, pcrec_meas_defaults
- src/core/sb.c (3): kw, hex, ctext_num
- src/core/tune.c (2): TUNE_TABLE, VM_ENTRY_NAMES
- src/dump/axes_dump.c (12): AXIS_DESC, d, cells, cands, db, cells, pl_classes, pl_values, pl_ranks, b, cells, cells
- src/dump/callouts_dump.c (3): lc_cols, hex, cells
- src/dump/cpu_targets_dump.c (2): cells, cells
- src/dump/facts_dump.c (4): fd_name, fd_epoch, fd_kind, fd_owner
- src/dump/findings_dump.c (16): FIND_KINDS, decl_cols, prov_cols, freq_cols, cells, cells, cells, cols, kinds, cells, CHAIN_COLS, RES_COLS, tcols, ccols, rcols, cl
- src/dump/limits_dump.c (1): cells
- src/dump/measures_dump.c (2): cols, cells
- src/dump/schema_dump.c (3): g_surface, cells, cells
- src/dump/syntax_dump.c (5): flavour_names, want_names, engine_names, flag_names, all_kinds
- src/enc/enc.c (3): enc_table, enc_latin1_fold_table_sym, min_of
- src/enc/enc_byte.c (25): decls_byte_doc, decls_byte, defs_byte_doc, defs_byte, decls_bref_doc, defs_bref_doc, defs_bref, decls_bref_ci_doc, defs_bref_ci_doc, defs_bref_ci, decls_back_step_doc, defs_back_step_doc, defs_back_step, decls_fwd_step_doc, defs_fwd_step_doc, defs_fwd_step, decls_valid_upto_doc, decls_valid_upto, defs_valid_upto, defs_bref_ci_ucp_doc, defs_bref_ci_ucp, span_on_diff, sites_byte, entries_byte, advance_byte
- src/enc/enc_utf8.c (33): u8_decls_next_pos_doc, u8_decls_next_pos, u8_defs_next_pos_doc, u8_defs_next_pos, u8_decls_bref_doc, u8_defs_bref_doc, u8_defs_bref, u8_decls_bref_ci_doc, u8_defs_bref_ci_doc, u8_defs_bref_ci, u8_defs_decode_doc, u8_defs_decode, u8_defs_decode_back_doc, u8_defs_decode_back, u8_decls_back_step_doc, u8_defs_back_step_doc, u8_defs_back_step, u8_decls_fwd_step_doc, u8_defs_fwd_step_doc, u8_defs_fwd_step, u8_decls_var_valid_doc, u8_decls_var_valid, u8_defs_var_valid_doc, u8_defs_var_valid, u8_decls_valid_upto_doc, u8_decls_valid_upto, u8_defs_valid_upto, sites_utf8, entries_utf8, advance_utf8_doc, advance_utf8, start_cls_utf8, start_guard_utf8
- src/facts/desc.c (1): g
- src/facts/facts.c (7): pf_deny, pf_epoch, pf_name, walk_arm_name, walk_arm_facts, pf_epoch, pf_kind_name
- src/facts/req.c (1): rb_top_rows
- src/gen/callsite_rows.c (1): callsite_rows
- src/gen/clskit.c (5): LEAF, ROWS, TAB_ROWS, DENY_FLAG, FORM_NAMES
- src/gen/emit_code.c (2): span_helpers, code_keep
- src/gen/emit_comb.c (2): fwd_sigs, comb_names
- src/gen/emit_dfa.c (27): site_kinds, ins, acc_value_kinds, span, fcl, cls_size, dfa_reprs, dfa_views, machines, done, dfa_seeds, dfa_accs, find_table_tag, rsp, cand_nodes, cand_rows, qs, done, pick_kind_name, always_built, nask, vmh, cand_absent, dfa_edges, span, revend_forms, hand
- src/gen/emit_iter.c (1): iter_retry_rows
- src/gen/emit_subst.c (6): subst_types, subst_check_setup, support_names, support_decls, support_defs, support_case
- src/gen/emit_vm.c (23): vm_rung_bit, vm_rung_kindname, vm_strat_bit, vm_strat_kindname, vm_prune_bit, vm_prune_kindname, which, empty, vm_ctx_forms, cells, cells, vm_revdet_slot_desc, cells, cols, cols, cols, cols, cols, cols, cols, row, cells, vm_reseed_cal
- src/gen/entries.c (28): pr_dfa_search, pr_dfa_find, pr_dfa_own, pr_to_search, pr_to_match, pr_to_caps, pr_comp_search, pr_comp_find, pr_comp_match, pr_vm_search, pr_vm_search_fwd, pr_vm_search_in, pr_vm_match, pr_vm_match_fwd, pr_vm_match_in, pr_vm_caps, pr_vm_caps_fwd, pr_vm_caps_in, pr_vm_search_run, pr_vm_find, pr_vm_run, pr_next_dfa, pr_next_vm, pr_next_n_dfa, pr_next_n_vm, pr_var_valid, entry_rows, entry_names
- src/gen/known.c (2): cover_conj, kn_all_ones
- src/gen/lmwalk.c (3): lm_next_declines, lm_next_read, lmwalk_conj
- src/gen/memfn_sites.c (8): pcrec_deleg_sites, akind_state_map, akind_state_name, akind_source_name, akind_unmeasured_name, sum, routed_kind_name, stmt_entry_name
- src/gen/memfn_stamps.c (2): ks_marks, libc_names
- src/gen/memfn_targets.c (1): simd_rows
- src/gen/part_layout.c (11): class_tok, value_tok, rank_tok, why_tok, edge_rank_tok, owned, art_rows, fired, part_rows, wrap_rows, seen
- src/gen/stamp_kinds.c (1): stamp_rows
- src/gen/vm_stmt.c (1): vm_kind_rows
- src/ir/dfa.c (12): ctx_rows, decline_kinds, v, empty, chk_resolve, prime_machine, cls, seen, nxt, acc_admit, build_kinds, from
- src/ir/nfa.c (2): seen, fr
- src/opt/callout.c (1): co_culprit_rows
- src/opt/dfamemo.c (1): rs
- src/opt/lower_enc.c (1): lower_ops
- src/opt/possessify.c (1): qok
- src/opt/select_engine.c (9): engine_answer_rows, ISLAND_WHY, ISLAND_ANCHOR_WHY, ISLAND_PRODUCT_WHY, island_excls, analyses, pf_admits, esel_ends, note
- src/parse/cls_bits.inc (21): pcrec_cls_digit_esc, pcrec_cls_space_esc, pcrec_cls_word_esc, pcrec_cls_hspace, pcrec_cls_vspace, pcrec_cls_newline, pcrec_cls_px_alnum, pcrec_cls_px_alpha, pcrec_cls_px_ascii, pcrec_cls_px_blank, pcrec_cls_px_cntrl, pcrec_cls_px_digit, pcrec_cls_px_graph, pcrec_cls_px_lower, pcrec_cls_px_print, pcrec_cls_px_punct, pcrec_cls_px_space, pcrec_cls_px_upper, pcrec_cls_px_word, pcrec_cls_px_xdigit, pcrec_cls_posix_map
- src/parse/ctxnode.c (1): pcrec_look_rows
- src/parse/enabled.c (6): g_enabled_label, g_enabled_modules, STD1_MODULES, g_named_sets, kinds, langs
- src/parse/ks_analysis.c (4): cells, ihdr, cells, analysis_derived
- src/parse/mod_callouts.c (3): co_attr_names, seen, co_abi_names
- src/parse/mod_code.c (2): code_langs, all
- src/parse/mod_lookaround.c (1): la_rows
- src/parse/mod_ucp.c (15): t_nd, t_xsp, t_xps, t_xwd, t_l, t_xan, t_ll, t_lu, t_cc, t_blank, t_vspace, t_xdigit, t_punct, t_graph_not, t_print_not
- src/parse/mod_verbs.c (3): verb_upper, verb_lower, verb_tables
- src/parse/parse.c (2): nl_convs, fold_rows
- src/parse/registry.c (38): d_def, D_def, s_def, S_def, w_def, W_def, h_def, H_def, v_def, V_def, bare_N_def, R_def, wordb_def, nwordb_def, a_def, e_def, f_def, n_def, r_def, t_def, cx_def, bare_x_def, o_def, octal0_def, unicode_def, z_def, esc_rows, group_rows, verb_rows, posix_def, classbracket_rows, possessive_def, quantsuffix_rows, bol_def, eol_def, cap_def, bare_rows, posix_names
- src/parse/rxt_schema.c (1): g_rows
- src/parse/rxt_source.c (4): k, pfx, hx, rxt_columns
- src/parse/scans.c (1): delims
- src/parse/ucd_tables.inc (12): ucd_iv_blob, ucd_set_off, ucd_set_n, ucd_set_ck, ucd_ck_lo, ucd_ck_off, ucd_ck_prev, ucd_name_blob, ucd_row_name, ucd_row_ns, ucd_row_set, ucd_row_ci_set
