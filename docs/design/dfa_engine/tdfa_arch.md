# Tagged DFA registers (captures reported by the DFA): architecture note

STATUS: DRAFT (lane tdfaarch, 2026-12-12; for the pcrec-critic skill's ARCHITECTURE mode)
PATH: docs/design/dfa_engine/ (the D205 family; the brief named docs/design/tdfa_arch.md, ruling R1)
FORM: full (trigger: at least 14 existing decision sites touched, site map rows 1, 2, 7, 8, 13, 15, 16, 17, 18,
19, 20 and the three hand-test families of rows 14, 15, 16; mechanisms added: tag edges in the NFA, a tag member in
the per-thread payload, an operation column on DFA transitions, the tagged finisher and, later, start tags in LOCATE)
TREE: bc98f65072a31d2ec4bcd9e09cb3574f0ba28e5b (`T`; build: `make -j16` in the lane worktree at `T`, binary
`build/pcrec`)
REQUIREMENTS: plan row [ENG-TDFA] @T; `docs/design/dfa_engine/dfa_captures_research.md` @T (stages 0-4, §5.2);
`docs/dev/lanes/capspike_report.md` + `studies/dfacap_spike/` @T (the spike, F3-F5); `docs/design/checkers/checkers.md`
Part 4 "Tag edges in the same state key" (unit U5) and §7.5 @T; `docs/design/checkers/checkers_arch.md` (ACCEPTED
2026-12-01) S9, S15, PR-4 @T; `docs/design/eng_compose_arch.md` rev 3.2 (accepted 2026-12-10 per the plan row
[ENG-COMPOSE] and commit 8a0b012a3; its own STATUS line still reads DRAFT, see the lane report) @T, its
tagged-dfa-registers block row and design questions 3, 8, 11; `docs/dev/pred/building_blocks.md` (blocks `tag-edges`,
`tagged-dfa-registers`, §10.1) @T; D208 and its addendum 1 @T; the owner's rulings rev4-or-capture (a)
(2026-12-12), capture-before-compose (b) (2026-12-11), compose-first (a) (2026-12-10); D26 (leftmost-first PCRE2
semantics exact).
REGISTER READ: `docs/dev/guide/architecture.md` ride-along register @T (rows 1-51).
REQ-OPEN: `captures-in-dfa-target` (building_blocks.md §10.1: "proposed 2026-11-30, not ruled"); `dfa-reports-captures`
(D42 item 2 is crossed, below). Sites resting on either are marked.

## Goals served

- **Goal 1 (one home per question).** Three questions the feature changes the answer of are asked in more than one
  place today: "does this artifact need live captures the chosen machine cannot report" (three spellings, site 2), "a
  DFA search succeeded: write the match" (four spellings, site 14), and "what does this start-table row's act do" (the
  register row 1 switches, sites 15-16). Each gets one home before the feature edits it (remodels RF-1..RF-3).
- **Goal 2 (data with its writer; accessors).** The feature adds the first OUTPUT field of a built machine that
  survives minimization (transition operations, site 10): checkers_arch PR-4's own event. `NfaLower` gains a member
  (site 5) whose generic writers and memo key are hazards.
- **Goal 3 (seams).** No new kit seam: tags live inside pcrec's NFA -> DFA -> emit layer chain, one way. The emitted
  artifact's contract (match_api, `RX_NCAPS`, `RX_ENGINE`) is the one module seam the feature moves (site 20).
- **Goal 4 (remodels ride along).** Register row 1 rides first; PR-4 (checkers_arch) rides first; two proposed rows.
- **Traded against:** none proposed. The gate above the goals is the hazard: the captures-only population (820
  patterns at T, C-38) leaves the VM hybrid for a new machine, so its speed changes by construction; every pattern
  without a live capture must emit byte-identical code (no tag, no operation column).

## Requirements read

**What the feature is** ([ENG-TDFA]; research memo §4-§5; checkers.md Part 4): capture (and later start) positions
carried as tags on NFA edges, resolved by the same priority subset construction (D3) that builds today's states, so a
pattern with declared captures can be answered with its captures by a DFA artifact. Stage 1 of the memo is an
anchored tagged FINISH in the hybrid window; stage 4 is start tags in LOCATE (removes the reverse pass, serves `\K`).
The spike measured 0 mismatches against libpcre2 on 70 hard cases and on 730 of 815 captures-only patterns (751,945
subjects); fixed-offset classes plus colouring made the machine copy-free (F4), optional-group doubling bounds the
state growth (F5, worst case 513 states for ten optional groups), K18's state identity rides the closure key (F3).

**Vocabulary** (each grepped at T; zero-hit terms are new shapes): A_CAP, `want_caps`, `ncap`, `forces_captures`,
`PF_KIND_LIVE_CAPTURE`, `ENGM_VM`/`ENGM_DFA`, `analyses[]`, `island_refuse`, `ast_bare`, `trie_key`, `NfaLower`,
`N_CLASS..N_ACCEPT` and `N_TAG` (0 hits, C-7), `Prod`/`PAY_DIST`/`PAY_OBL`, `build_kinds[]`, `dhash`/`intern`/
`pay_same`/`view_same`, `DView`, `DState.tr`, `pcrec_refine_coarsest`, `PcrecBuildSite`, `decline_kinds[]`,
`fit_rungs[]`, `Dfa.tagged` (D164 B3, a DIFFERENT "tagged", site 24), `acc_value_kinds[]`, `dfa_reprs[]`,
`cand_rows[]`, `CRA_*`, `CAND_FIN_*`, `CAND_ROUTE_VM`, `cand_finish_of`, `start_landing_applies`/`land_char`,
`emit_search_success`, `emit_dead_group_fill`, `dfa_artifact_ncaps`, `iter_retry_rows[]`, `nfa_splice`,
`M_match_start_reset` (`\K`), `br_strip_caps`, `RX_NCAPS`, `RX_ENGINE`, `RX_ENGINE_WHY`, match_api §3.3 and §5,
"tdfa"/"tag_reg" (0 hits, C-33).

**Rulings this note crosses or relies on** (plain grep of decisions.md for the vocabulary and the frame's nouns
"engine", "captures", "admission", "tag"):
- D3 (priority subset construction; Revisit-when captures): relied on; its trigger is met, the tagged construction is
  D3's own generalisation (general form below).
- D9 (trie same-branch sharing; Revisit-when "captures land"): trigger MET, site 4.
- D31 (A_CAP born only when `want_caps`): relied on, unchanged.
- D42 item 2 ("RX_NCAPS > 1 implies the VM", ruled at ASK-12; relaxed only for dead groups by wave G): CROSSED, site 20,
  owner question `dfa-reports-captures`.
- D46, D67 (engine verdict shape): relied on; the `captures` row stays a row.
- D77 (build under measurement): relied on; start tags (stage 4) are an unlock with a trigger, not a unit.
- D80 (spec in the same change): site 20 moves the contract.
- D124 (one recorded verdict, read by refusals): relied on by RF-2.
- D156 addendum 3 (start tags replace landing's admission in place): relied on, site 15.
- D158, D163 addenda 1-3 (compound client 2: captures by DFA LOCATE + VM FINISH; one captures array): sibling, not
  crossed.
- D164 B3 (end-mark tagged machines): name collision only, site 24.
- D185, D186 (VM island; checker build): no consequence (the VM island is not touched).
- D194 addendum (2026-11-12: COND-FAMILY and ENG-TDFA one body; the product's state identity carries tags): relied
  on; the tag member joins the checker product payload (site 7).
- D195 (public flags: 6 free bits; IFACE-PUSH at 4 or fewer): bears on a deny flag, owner question
  `tagged-admission-gate`.
- D205, D206, D207 (an emitted-form change is an abi event only when it changes interface or scaffolding bytes):
  relied on, site 13.
- D208 and addendum 1 (main's reading: REPORTING a capture is independent of MATCHING a backreference on the DFA):
  relied on; backreference matching is out of scope except as a sibling.

**Built or superseded at T** (`git log --oneline --grep='ENG-TDFA\|dfacap\|capspike' bc98f6507`): the research memo
and census (db0d874aa), the spike (13bd7c026), the [START-LANDING] filing (afb8da843), the plan chaining (e102f5c48,
c30007d5d, a63bf9e23). No product code: `N_TAG` 0 hits (C-7), "tdfa"/"tag_reg" 0 hits (C-33). The checker product
payload it joins is BUILT (dark, checkers U2: `PAY_DIST`, `PAY_OBL`, C-9). Wave G's dead-capture elision is BUILT
(`dfa_artifact_ncaps`, `emit_dead_group_fill`, C-24, C-17) and already SUPERSEDES the text "NCAPS is 1 on any
DFA-compiled artifact ... NCAPS > 1 implies the VM engine" in lib/pcrec.h (C-25) and match_api §5 (a dead-group DFA
artifact reports `RX_NCAPS` 2 today, `tests/mech/sabotages/S439_k78_dead_group_fill_at_entry.sh`'s reach line): stale
text, a fix the feature's spec hunk carries anyway.

**Today** (build/pcrec at T, `-p rx -o - --pattern P`, the `#define` lines read):
- `(a|b)c`: `RX_ENGINE "vm"`, `RX_ENGINE_WHY "capture group at pattern offset 0"`, `RX_VM_PREFILTER "hybrid"`.
- `(a+)(b*)` and `x(a|b)+y`: the same (offset 1 for the second).
- `(?:a|b)c` and `(a|b)c --no-captures`: `RX_ENGINE "dfa"`.
- `(a|b)c --engine=dfa`: refused, "this pattern requires captures (on by default); pass --no-captures for a DFA-only
  artifact, or omit --engine=dfa (pattern offset 0)".
- Census at T (C-38, the research memo's own instrument re-run): population 6,508 distinct patterns (corpus 6,230,
  pcrec-bench 278); 2,856 VM; 1,734 VM for "capture group"; 820 of those compile to the DFA under `--no-captures`
  (captures-only: 798 corpus, 22 bench; 714 of them run the VM with the hybrid prefilter, 106 with none).

## Site map

| # | site (file, function or table) | command | today | class | goal/rule |
|---|---|---|---|---|---|
| 1 | select_engine.c `analyses[]` row `captures` / `forces_captures` | C-1 | ENGM_VM when `want_caps && ncap > 0` and a live capture; why "capture group at pattern offset N" | ROW (the row's applies reads the tag-admission answer; REQ-OPEN `captures-in-dfa-target`) | goal 1; Decisions are declared tables |
| 2 | select_engine.c the `--engine=dfa` override's captures branch and `island_refuse`'s captures text | C-2, C-3 | both re-derive `want_caps && ncap > 0` beside row 1 (3 spellings of one question: row 1 and these two) | SHARED (question: "live captures the chosen machine cannot report?"; answers: `forces_captures` and two inline tests; survivor: row 1's recorded verdict) -> RF-2 | goal 1; One question, one primitive |
| 3 | nfa.c `ast_bare` and its call lines | C-4 (11 hits: definition, 8 calls, comments) | A_CAP is invisible to the NFA: the capture-erased machine equals the capture-free one | WIDEN (the lowering reads a tags record; designed: checkers.md U5, checkers_arch S15, conditional on `tag-edges`) | goal 2; A shape states the inputs it covers |
| 4 | nfa.c trie spine (`trie_key`, the same-branch prefix share) | C-5 | shares byte-equal branch prefixes; capture boundaries are not in the key (D9) | WIDEN, CONDITIONAL: the key covers tag identity, or the trie declines a tagged branch (the design's) | goal 2; D9 trigger met |
| 5 | internal.h `NfaLower` {tails, ntails, body, look, island} | C-6 | the lowering record; generic writers: positional initializers in nfa.c (`pcrec_nfa_lower_erase`/`_product`/`_island`), compile.c, and dfamemo.c's two record copies (whose comment anticipates "a later `tags`"); the memo key compares `lower.look` only, and bypasses island/checker builds | WIDEN (a `tags` member) + memo-key FEATURE OBLIGATION (checkers_arch S9: a new construction input joins the memo key in the same change) | goal 2; A shape states the inputs it covers |
| 6 | NFA node kinds and their switch readers: dfa.c (two `switch (st->k)`, the kind tests near the tagged-accept writer), kset.c, dfamemo.c's kind list | C-7, C-8, C-8b | no tag kind; 3 switches and 4 `case N_ACCEPT` sites | WIDEN (a new node kind; every reader listed by C-8/C-8b decides it) | goal 2 |
| 7 | dfa.c checker product payload: an interned `IdTab` tuple (dist, then sorted (checker, state) obligation pairs), positions `PAY_DIST`, `PAY_OBL` (an enum, not a row table; comment above `chk_resolve`: "the span rows (U7) and the PEEK row (§7.5) join above these") | C-9 | a per-thread payload id interned into the state key, present only when a checker exists (`nchk > 0`); written positionally (`pr->tmp[PAY_DIST]`) | WIDEN (the tuple's positional layout covers distance and obligations; a tag version vector joins it, and payload presence widens to "a checker OR a live tag") ; CONDITIONAL CHAIN->TABLE if the design makes members declared rows, as checkers.md plans | goal 2; A shape states the inputs it covers; D194 add. |
| 8 | dfa.c `build_kinds[]` | C-10 | three state forms: checker-free (no payload), product-upcoming, product-consumed | ROW (the tag-bearing form, or the checker-free row's applies reads "no payload member" rather than "no product") | Decisions are declared tables |
| 9 | dfa.c state identity `dhash`/`intern`/`pay_same`/`view_same` | C-11 | keys on per-atom views + payload id | AS-IS, CONDITIONAL: tags enter only as a payload member (checkers.md G4: no key code changes but members); if the design puts tags in the view, WIDEN | goal 2 |
| 10 | internal.h `DState` transitions (`tr`) and their generic copiers (dfa.c realloc/memset, minimize.c calloc/memcpy, scanedge.c malloc/memcpy, dfamemo.c whole-record copies) | C-12 | a transition is a target state, no operation | WIDEN (an operation per transition) + ACCESSOR (checkers_arch PR-4: this is its named event) -> RF-4 | goal 2; accessors |
| 11 | minimize.c labels over the partition primitive | C-13 | labels: byte classes, EOL view, END view, SW twin; accept values keyed; payload dropped after minimization | WIDEN (the label covers the transition's operations) | goal 2 |
| 12 | "a self-loop is a stay" readers: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered` (`tr_cell` is the table writer); scanedge.c; known.c | C-14, C-15, C-16 | infer stay/no-op from `tr[s][c] == s` (at least 8 functions; scanedge.c reads `tr[` 28 times, not all stay tests) | SHARED, CONDITIONAL: only if the design lets an operation-bearing machine take a scan, skip or stay form; else a decline row. Proposed register row | goal 1; One question, one primitive |
| 13 | emit_dfa.c emitted forms: `dfa_reprs[]`, `emit_attempt`, the island tables | C-36 | table/branch forms emit target states only | ROW (an operation-bearing form per repr, or a repr declines) ; an abi event (D207, roadmap H-ABI) | Decisions are declared tables |
| 14 | emit_dfa.c success sites: `emit_search_success` ("THE ONE SUCCESS SITE of a DFA search body", 10 callers) and three other group-0 writers (`emit_island_retry`, `pcrec_emit_dfa_retry`, `emit_attempt`), all four calling `emit_dead_group_fill` | C-17, C-18 | four spellings of "write the match, fill the dead groups" | SHARED (survivor: one success writer; the capture write joins it) -> RF-3 | goal 1; One question, one primitive |
| 15 | emit_dfa.c `cand_rows[]` RECOVER `landing` (`start_landing_applies`, fact `land_char`) and the `CRA_*` switches | C-19, C-22 | landing admits a start by a landing byte; acts dispatched by 29 switch/test lines | ROW (start tags replace landing's admission in place, D156 add. 3; stage 4, an unlock) ; register row 1 | Act through the row |
| 16 | emit_dfa.c `cand_rows[]` FINISH (`CAND_FIN_*`) and the `cand_finish_of == CAND_ROUTE_VM` tests | C-20, C-21 | five finish acts; verify-at on the VM route is today's hybrid finisher; 27 act tests + 27 route tests | ROW (a tagged FINISH taking SPAN/AT) or an `acc_value_kinds[]` row (C-23) - eng_compose design question 3 ; register row 1 rides first (RF-1) | Act through the row |
| 17 | `Job` machines (dfa/rdfa/adfa/nedfa/lmdfa/chkdfa) and dfamemo.c `PcrecBuildSite` objects | C-31 | one Job field and one build site per machine | ROW (a build-site row for the tagged machine) ; Job field vs A-REV S1M's machine table (checkers_arch S13) | goal 2 |
| 18 | dfa.c `decline_kinds[]` and compile.c `fit_rungs[]` | C-30 | 9 decline kinds; no register or operation cap exists | ROW (a decline kind for the tag cost; a fit rung that falls back to the VM) | Decisions are declared tables |
| 19 | emit_iter.c `iter_retry_rows[]` (none / notempty-machine / guarded-matcher) | C-27 | the notempty retry builds `nedfa`, which carries no captures | WIDEN (the retry machine carries tags) or a decline row for tagged artifacts | goal 2 |
| 20 | the artifact contract: `dfa_artifact_ncaps`, lib/pcrec.h's NCAPS comment, match_api §3.3 and §5, `RX_ENGINE`/`RX_ENGINE_WHY` | C-24, C-25, C-26 | `RX_NCAPS > 1` implies the VM except dead groups; checks assert it | WIDEN of a reply contract (REQ-OPEN `dfa-reports-captures`): hazards are `tests/codegen/run_vm_identity.sh` (D42.2's assertion) and `tests/axes/run_axes.sh`'s refusal pattern (C-26) | goal 3; D80 |
| 21 | nfa.c `nfa_splice` (subroutine splice) | C-28 | splices a callee's body | WIDEN: the spliced copy strips the callee's tags (spike result) | goal 2 |
| 22 | registry.c `\K` row (`M_match_start_reset`, VM_ONLY) | C-29 | VM only | AS-IS (a start tag is its unlock, stage 4) | - |
| 23 | mod_backrefs.c `br_strip_caps` | C-35 | removes captures no backreference reads (under `--no-captures`) | AS-IS (upstream of lowering; the tags follow the A_CAPs that remain) | - |
| 24 | `Dfa.tagged` (D164 B3 end-mark machines), `acc_value_kinds[]` row "tagged", the invariant forbidding a checker-bearing build that is also tagged | C-32 | "tagged" means distance-set accept values | AS-IS, hazard: name collision and an invariant the tag payload meets; the design names the new machine distinctly and restates the invariant | goal 1 |

**Commands** (run at `T`; each is `git -C <worktree> grep -n <pattern> T -- <paths> | wc -l` unless written
otherwise; script `$PCREC_TMPDIR/scratch/tdfaarch/cmds.sh`, re-run last):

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
| C-21 | `cand_finish_of(cx) *[!=]= *CAND_ROUTE_VM` | src | 27 (all emit_dfa.c) |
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
| C-32 | `d->tagged\|->tagged\b` | src | 10 |
| C-33 | `tdfa\|TDFA\|tag_reg\|tagreg` | src cli lib memfn/src | 0 |
| C-35 | `br_strip_caps` | src | 12 |
| C-36 | `dfa_reprs\[\] = \|isl_tables\|^static void emit_attempt` | src/gen/emit_dfa.c | 8 |
| C-37 | `git show T:docs/dev/guide/architecture.md`, register rows 1-51 | - | read |
| C-38 | `PCREC=build/pcrec TESTS=tests BENCH=<pcrec-bench>/bench python3 docs/design/dfa_engine/dfa_captures/census.py` (under `scripts/boxlock run`) | - | 8,242 compiles, population 6,508; 820 captures-only |
| C-39 | the declared-array census (appendix A) | src cli lib memfn/src | 567 arrays |

## Register rows looked up

Searched: the register (C-37) for every site-map file and function, for "ENG-TDFA", "captures", "tag", "NfaLower",
"DState", "build_kinds", "decline"; the accepted notes' proposed rows (checkers_arch PR-1..PR-4, eng_compose rev 3.2
PR-B..PR-L); roadmap §1 for the files.

| register row | why it matches | verdict |
|---|---|---|
| 1 (act through the row) | `cand_rows[]`, `unanch_scan`, `emit_landmark_walk`, `emit_rev_end`, the `cand_finish_of` tests (sites 15, 16); event "the next new recover or finish act"; eng_compose rev 3.2 already says it "RIDES tagged-dfa-registers' OWN LANDING" | RIDES FIRST (RF-1). WHERE drift at T: `cand_rows[]` emit_dfa.c:11587 (row says :10517), `unanch_scan` :15219 (:13814), `emit_rev_end` :16269 (:14816), `emit_landmark_walk` :16439 (:14985); 27 `cand_finish_of` tests (row says 26); 29 act-dispatch lines (C-19) |
| 2 (engine identity asked one way) | the feature changes which engine a captures pattern gets; readers of `fit.chosen` | NOT CARRIED: the feature adds no engine value (`RX_ENGINE` stays "dfa" under the `dfa-reports-captures` leaning) and no new reader; a new reader the design adds asks the row (constraint stated for the design step) |
| 3 (refusal table) | select_engine.c's refusals (site 2) | NOT CARRIED: its event is [FLAG-DEMOTE] or the next force flag; RF-2 is narrower (one recorded answer, wording unchanged). JOINS if the design adds a force or deny flag |
| 6a (Job field writers/readers) | a new machine on `Job` (site 17) | NOT CARRIED: its event is an emitter-to-driver flag; the tagged machine is a driver-to-emitter field. If the design adds an emitter-to-driver flag (a tagged-form decline reported back), it RIDES FIRST |
| 7a (decisions listed from the Job) | a new decision stamp (e.g. the FINISH stamp's new value) | CONDITIONAL: RIDES FIRST if the design adds a decision stamp; a new value of an existing stamp is not its event |
| 12 (roadmap areas) | A-VERDICT (the captures row), A-REV (start tags remove the reverse pass, stage 4), A-ISL (its trigger lists [ENG-TDFA]), A-DFATOP, A-ENTRY, H-ABI | A-VERDICT: the row stays a row, no verdict reshaping, NOT CARRIED; A-REV: stage 4 is the area's unlock, NOT CARRIED at stage 1; A-ISL: trigger met by name, NOT CARRIED (the VM island is not touched, as eng_compose rev 3.2 already expects); H-ABI: JOINS (site 13, D207) |
| 15 (internal deny word) | a deny flag for the tagged form | NOT CARRIED unless the owner rules a public deny (D195: 6 free bits); see `tagged-admission-gate` |
| 18 (rx_info remodel) | the contract move of site 20 touches match_api's rx_info section | NOT CARRIED (trigger is the owner's word); the feature changes a value's meaning, not rx_info's shape |
| 19 (first-row walker) | `iter_retry_rows[]` is named among its remaining hand walkers; the next new declared table | JOINS as a ride-along on its file's next edit (site 19) and on any new table the design declares |
| checkers_arch PR-4 (`Dfa` through its owner's accessors; not yet in the register) | event "the first OUTPUT field ... first candidate: [ENG-TDFA]'s transition operations" (site 10) | RIDES FIRST (RF-4) |
| checkers_arch S9 (memo-key obligation) | the `tags` member and transition operations are construction inputs (sites 5, 10) | feature obligation (not a remodel): joins dfamemo.c's memo key in the same change |
| eng_compose PR-C (one outcome column for every decline) | a tagged decline that must reach a specific fit row (the VM fallback) is its trigger shape | CONDITIONAL: RIDES FIRST if the design's decline routes to a named fit row ahead of the generic overflow rows |
| eng_compose PR-D (per-attempt counts as `decline_kinds[]` columns) | a register/operation count | CONDITIONAL: JOINS if the design adds a per-attempt count |
| eng_compose PR-J (compound hand-off as FINISH rows) | compound client 2 (captures by DFA LOCATE + VM FINISH) is a sibling | NOT CARRIED (A-ENTRY's further-client event; this feature is not a compound client) |
| eng_compose PR-L (VM route FINISH asks as data) | the tagged FINISH | NOT CARRIED unless the FINISH rows change the VM route's asks (its own words) |

Noted-deviation rows on touched sites: rows 30 (landmark-move emitters), 49-51 (kit files): none on a site the feature
edits (row 30's predicate is not in sites 15-16's act paths; C-19 lines are not the landmark-move emitters).

**Rows this note PROPOSES** (register columns):

| remodel | shape (rule) | where | event | size, gate | deletes |
|---|---|---|---|---|---|
| one "is this edge a pure stay" question | One question, one primitive | site 12: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered`; scanedge.c; known.c (C-14..C-16) | the design admits an operation-bearing machine to a scan, skip or stay form | M, no-mover (byte identity: today the predicate is `tr[s][c] == s`) | the inline self-loop tests |
| the trie's key states what it covers | A shape states the inputs it covers | site 4, nfa.c `trie_key` | the design keeps the trie on tagged branches (rather than declining) | S, no-mover | none (a widening), the D9 caveat text |

## Remodels that land first

**RF-1. Start-table rows carry their recover/finish act (register row 1).** What changes shape: the `CRA_*` switch
in `unanch_scan`, the act tests in `emit_landmark_walk`, `emit_rev_end`, the attempt loop and the
`cand_finish_of(cx) == CAND_ROUTE_VM` tests become per-row data read through the row (C-19, C-20, C-21). Gate:
no-mover, byte identity (`scripts/emit_sweep.py` over the corpus, as the register states). Size M. Checks that bind
the moved code (grep of `tests/mech/sabotages` for `CRA_*` and `CAND_FIN_*`): S223 (pinned assert routing call),
S787 (dispatch forks from a stamp), S741 (finish order swapped), S777 (VM verify takes the end set); the unit
re-anchors any row whose anchor moves. Separable: yes, it lands answer-identical with no tagged machine (the register
row's own event is generic). Speed gate: byte identity. Deletes: the `CRA_*` switches and the act-keyed prose.

**RF-2. One recorded captures verdict.** What changes shape: the override's captures branch and `island_refuse`'s
captures text read the verdict the `captures` row of `analyses[]` already records, instead of re-testing
`want_caps && ncap > 0` (C-2). Gate: no-mover, wording unchanged (byte identity of artifacts; refusal text identical,
`tests/axes/run_axes.sh`'s refusal pattern is the check). Size S. Binding checks: no sabotage anchors these lines
(grep of `tests/mech/sabotages` for `want_caps && cx->ncap` and the refusal text: 0 files); S174 binds the
live-capture fact upstream (`pcrec_has_live_capture`, atomic.c), not the moved lines. Separable: yes, the three
spellings agree today. Speed gate: none (compile-side). Deletes: two re-derivations. Why now: the feature changes this
answer (a tag-admitted pattern is no longer refused); with three spellings it would be edited three times.

**RF-3. One DFA success writer.** What changes shape: the four group-0 writers (site 14) go through one writer
that writes the match and fills dead groups; the capture write is then one addition. Gate: no-mover, byte identity.
Size S-M. Binding checks: S788 (`emit_search_success` without the fill), S439 (the fill at the search entry), S510
(an unlisted search form planted in `emit_dead_group_fill`; its reach line pins the function's name, so a rename
re-pins it). Separable: yes. Speed gate: byte identity. Deletes: three hand spellings of the success write.

**RF-4. `Dfa` through its owner's accessors (checkers_arch PR-4).** As that row states (M, no-mover, its gate and
anchor rule). Generic writers it must guard (WIDEN, site 10): dfa.c's realloc/memset of the state array,
minimize.c's calloc/memcpy, scanedge.c's malloc/memcpy, dfamemo.c's whole-record copies (C-12, a floor). Separable:
yes, PR-4 names its own event as this feature's first field, and the accessor lands before the field. Deletes:
direct field access outside the owner (at least the copies' implicit "every field is copyable" contract).

Not units (the feature's own work, no remodel): the WIDEN sites whose new member has no content without tags and so
cannot land separably: sites 3 and 5 (`ast_bare`'s record and `NfaLower`'s `tags`), 6 (the node kind), 7 (the payload
tuple), 10 (the operation column itself; its accessor is RF-4), 11 (the minimizer label), 19 (the retry machine), 21
(the splice), and 20 (the contract, behind owner question `dfa-reports-captures`). Each row of the site map names its
generic writers, which the design guards. Also not units: the tagged FINISH row, the decline and fit rows (ROW sites).
Site 4 and site 12 are CONDITIONAL and carry the two proposed register rows instead.

## The general form and its siblings

**General form:** one priority subset construction whose per-thread payload carries named members, each member a
declared row (its interning, its equality, its effect at accept); a tag version vector is one member, as the
checker's distance and obligation are. The DFA's transitions then carry the operations the payload's members imply,
and the minimizer and every emitter read them through one accessor. The finisher and the locator are start-table rows
that ask the machine for SPAN, AT and now CAPTURES.

**Family members at T** (the payload tuple and the accept-value table): `PAY_DIST`, `PAY_OBL` (C-9; positional
members of one tuple at T, declared rows only in checkers.md's plan); D164 B3's
distance-set accept values (`acc_value_kinds[]` tagged/dist/plain, C-23); the checker product's state forms
(`build_kinds[]`, C-10). Planned rows extending the same shape (grep of plan.md and checkers.md): `clos` and
`verdict` payload members (checkers U9, §7.5); label tags at runtime and label tests in the product (building blocks
`label-tags-runtime`, `label-test-in-product`, a TAG-ONLY node); effects capture (`effects-capture`); compound
client 2 (D163 add. 1); [BACKREF-FINITE] and [BREF-SPAN] (reporting a span is the same tag; matching it is D208's
sibling, out of scope). Each fits the member-row shape; the label tag-only node widens the node kind once more (site 6
lists its readers).

**Unlocks** (each with its trigger): start tags in LOCATE replacing landing's admission and removing the reverse pass
(stage 4; trigger: a tagged machine landed and the reverse-pass cases measured, D77); `\K` on the DFA (trigger: start
tags); one-pass captures without the VM for the 616 zero-register anchored cases (spike F4; trigger: the tagged
FINISH landed); the captures row of the engine verdict deleted for admitted patterns (trigger: the admission covers
the captures-only population).

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| AST -> NFA lowering (`NfaLower`) | compile.c / nfa.c lowering entries | dfa.c construction, dfamemo.c memo | which captures are live, as tag slots | none | none new (lowering is called by the driver as today) | yes: the record is a small set of slot lists |
| NFA -> DFA (node kinds, payload) | nfa.c | dfa.c, kset.c, dfamemo.c | tag edges | none | none | yes (an NFA listing already exists) |
| DFA -> emit (`Dfa`, `DState` through PR-4) | dfa.c, minimize.c | emit_dfa.c, scanedge.c, known.c | transition operations, final operations at accept | none | accessor calls emit -> ir (downward) | yes |
| start table (`cand_rows[]`) | emit_dfa.c rows | the act executors | the CAPTURES ask beside SPAN/AT | none | none | yes (rows are data after RF-1) |
| artifact contract (match_api) | emitted code | callers | `RX_NCAPS > 1` on a DFA artifact; captures filled | none | none | n/a |
| kit (memfn) | - | - | NO new facts: tags never cross the kit seam | - | - | - |

## What is deleted

RF-1: the `CRA_*` switches and act-keyed prose. RF-2: two re-derivations of the captures question. RF-3: three
spellings of the success write. RF-4: direct `Dfa` field access outside the owner. The feature: for admitted
patterns, the VM finisher in the hybrid window (research stage 1 replaces `rx_match_anchored` there); D42.2's
assertion text and the stale lib/pcrec.h / match_api §5 sentence; later (stage 4) landing's admission and the reverse
pass for tagged patterns.

## What the design step must decide

- Site 3/5: the `tags` record's content and who writes it (checkers.md U5 designs the shape; reconcile).
- Site 4: trie key vs trie decline on tagged branches.
- Site 6: the tag node's kind(s) (open/close; reset for labels) and each switch reader's case.
- Site 7/8: payload presence without a checker; the tag-bearing state form.
- Site 9: whether tags stay inside the payload (keeps the key AS-IS) or enter the view.
- Site 10/11: the operation representation, the copy-free colouring (F4) and register allocation, and the
  minimizer's label over operations.
- Site 12: scan/skip/stay forms on an operation-bearing machine: admit (fires the proposed row) or decline.
- Site 13: per-repr emission of operations; the abi bump at landing.
- Site 14: where the capture write sits in RF-3's writer.
- Site 16: FINISH row vs `acc_value_kinds[]` row (eng_compose design question 3); the CAPTURES hand.
- Site 17/18: the machine's home (Job field vs A-REV S1M's machine table), its cap(s), decline kind and fit rung.
- Site 19: the notempty retry on a tagged artifact (tagged `nedfa` or decline).
- Site 20: the spec hunk (match_api §3.3, §5, lib/pcrec.h), and the replacement of D42.2's check.
- Site 21: the splice's tag stripping.
- Test design: the oracle (libpcre2 differential over the captures-only population, as the spike), the sabotage
  witnesses, the timing check for the gate.

## Open questions for the owner

1. **`captures-in-dfa-target`** (CONFIRM). Is "a pattern whose only reason for the VM is its capture groups gets a DFA
   artifact that reports the captures" the target? TODAY: 820 of 6,508 patterns (C-38) go to the VM only for their
   captures, e.g. `(a|b)c` -> `RX_ENGINE "vm"`, why "capture group at pattern offset 0" (run at T). EXAMPLE
   (hand-worked): after the feature, `(a|b)c` on "xbc" -> `RX_ENGINE "dfa"`, match 1..3, group 1 = 1..2, the same
   answer PCRE2 gives. Records: building_blocks.md §10.1 (proposed 2026-11-30, not ruled); D194 addendum; D208
   addendum 1; the rulings capture-before-compose (b) and rev4-or-capture (a). LEANING: confirm; the records already
   point there.
2. **`dfa-reports-captures`**. May a DFA artifact report live captures (`RX_NCAPS` > 1, `RX_ENGINE` stays "dfa", no
   third engine value), and may `--engine=dfa` compile a captures pattern where admitted? This crosses D42 item 2
   ("RX_NCAPS > 1 implies the VM"). TODAY: `(a|b)c --engine=dfa` is refused ("this pattern requires captures (on by
   default) ...", run at T); dead groups already break D42.2 (`RX_NCAPS 2` on a DFA artifact, wave G). EXAMPLE
   (hand-worked): `(a|b)c --engine=dfa` compiles; `#define RX_ENGINE "dfa"`, `#define RX_NCAPS 2`. LEANING: yes,
   with the spec hunk replacing D42.2's sentence by "the engine does not change what is reported".
3. **`tagged-admission-gate`**. Where a captures pattern qualifies for the tagged DFA, does it always take it (the
   landing gated by a timing check over the captures-only population, per the owner's gate "no existing regex gets
   slower"), or only where a price says it is faster? And is the off switch a public deny flag or a test-only lever?
   TODAY: these patterns run the VM with the hybrid prefilter (714 of 820, C-38). EXAMPLE (hand-worked): `x(a|b)+y`
   today VM-hybrid; with the feature, tagged DFA by default, `--deny` returns it to the VM. Records: memory-of-record
   rules on pricing (the pilot is the pricing baseline, deferred), D195 (6 free public bits), the flag-follows-caller-
   effect rule (public deny only if it can be slower). LEANING: always take it where admitted, landing gated by a
   timing check; a public deny only if the timing check finds a class it slows, else a test lever.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** Relevant for two numbers only: the census counts (C-38) are compile-side COUNTS read off
   the compiler's own stamps (no timing, no regime); the spike's mismatch counts are answers, not timings. The speed
   gate's timing check is the design step's (owner question `tagged-admission-gate`): its regime must cover hit and
   miss subjects and the hybrid prefilter's window, since the VM-hybrid baseline it replaces is window-bound.
2. **Independent control.** The census is counted by the compiler's own `RX_ENGINE_WHY` stamps: it shares a source
   with the verdict it measures, so its 820 is the compiler's own word, not an independent count; the spike's
   population (815, an older tree) is the independent cross-check and agrees in size. The feature's answer control is
   libpcre2 (D26), not the VM (a VM-vs-DFA agreement check shares the lowering).
3. **What moves on regeneration.** No table, calibration or data file is introduced at the architecture level. The
   emitted-form change (site 13) is an abi event (D207) and the contract change (site 20) a spec change (D80).

## Appendix A: declared-table census at T (C-39)

Command: `git grep -n -E '^\s*(static\s+)?(const\s+)?[A-Za-z_][A-Za-z0-9_ ]*[ \*]+(const\s+)?[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\s*\[[^]]*\])*\s*=' T -- src cli lib memfn/src`
(567 declarations; a floor of spellings: arrays declared without an initializer, and macro-generated rows, are not
counted). DELEG_SITE rows: 13 in src/gen/memfn_sites.def (`git grep -c 'DELEG_SITE(' T -- src memfn/src`); MF_H_*
values: 8 distinct (`git grep -h -o 'MF_H_[A-Z0-9_]*' T -- memfn/src src | sort -u`); none is read by a site-map
file (`git grep -n 'DELEG_SITE\|MF_H_' T -- src/ir src/opt/minimize.c src/opt/dfamemo.c src/opt/select_engine.c
src/gen/emit_iter.c`: 0), consistent with tags not crossing the kit seam.

**Classed against the general form** (payload members as declared rows, read by one construction and one emitter):
- MEMBERS (the form's own family, touched): dfa.c `build_kinds` (site 8), `decline_kinds` (site 18), the payload
  tuple (site 7: positional, an enum `PAY_DIST`/`PAY_OBL`, not a declared table at T, so it is counted here by name); emit_dfa.c `acc_value_kinds` (sites 16, 24),
  `dfa_reprs` (site 13), `cand_rows` (sites 15, 16); compile.c `fit_rungs` (site 18); emit_iter.c `iter_retry_rows`
  (site 19); select_engine.c `analyses` (site 1).
- NEIGHBOURS (same files, decision tables the feature reads but does not join): dfa.c `ctx_rows`, `acc_admit`,
  `prime_machine`, `chk_resolve`; emit_dfa.c `dfa_views`, `machines`, `dfa_seeds`, `dfa_accs`, `revend_forms`,
  `dfa_edges`, `cand_nodes`, `cand_absent`, `site_kinds`; select_engine.c `engine_answer_rows`, `island_excls`,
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
