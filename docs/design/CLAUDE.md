# docs/design/ — living design documents

Documents that describe a design AND the learning of building it (panel
outcomes and refutations inline, not edited away). Living: revised as the design is reviewed and built, unlike
docs/dev/'s append-only or historical records. Each note's status (PROPOSED /
PANELED / RULED / BUILT / SUPERSEDED) is in its own header; read a note's
PANEL OUTCOME / "REVISION n" / "§R" block before any section.

## Standing questions every design note answers (Frank, 2026-10-05)

**Every design note opens with GOALS** (Frank, 2026-10-23): 3-5 goals, each
with who benefits and a measurable form (comparison + margin), a priority
order for conflicts, and non-goals. Rule and example:
`docs/dev/guide/architecture.md`. Not retroactive: a note gains the section
at its next revision.

A design that introduces a MEASURED quantity, a CHECK or a DATA file answers
each of these in its own short section. First say whether the question is
RELEVANT; if not, say why in one line.

1. **The measurement regime.** For every number read or produced: the regime
   (latency vs throughput, hit vs miss, dependent vs independent calls, which
   box, compiler, libc) and whether a different regime would flip a decision.
2. **The independent control.** For every check or selection: what it is
   checked AGAINST, with proof the expectation does not share a source with
   the subject (`docs/dev/learnings.md` §3). Also who counts the population
   (K35) and whether each sabotage witness reaches its site ([MECH-REACH]).
3. **What moves when the data is regenerated.** For every table, calibration,
   stamp or generated file: which emitted bytes, pins or selections move on
   regeneration/re-measurement, and whether that is an abi event (D76/D94:
   readers found by grep, the byte-count reader class included) and a spec
   change (D80).

## Standing rules

- Update this file when files are added/removed or their roles change.
- A design document's own revision is its own change (D80): when a build
  meets and refutes a note, record it first in the lane report
  (`docs/dev/lanes/<lane>_report.md`) and edit the note in a separate,
  deliberate revision; mark corrections inline with the panel/round tag.
- `*_d27_extract.md` files (`la_d27_extract.md`, `sr_d27_extract.md`,
  `utf8_d27_extract.md`, `checkers/checkers_d27_extract.md` [CHECKERS] U2f) are the D27 blinded extracts of a
  design note: regenerate ONLY by re-cutting from the source; never edit them
  independently of it.
- `*_impl/` and `*_measurements/` directories are kept separate from the
  design lane's directory on purpose (design-lane numbers come from
  prototypes, build-lane numbers from the shipped compiler); never merge or
  confuse them. Instruments read pcrec only where their own CLAUDE.md says so.
- Adopted critic instruments (e.g. `assertions`/`subroutines` probes,
  `simvm.py`) are kept AS THE CRITIC WROTE THEM; do not soften them.
- A rename must preserve the PROPERTIES names carry (greppable families a
  test asserts an absence through), not just readability (`m6read_samples/`).
- A bounded gate over a sorted corpus (`head -n N`) is a fixed fixture, not a
  population; an instrument needs a way to FAIL.
- A note's abi bump is "the next number at landing", never a literal.
- A NEW note goes in its family subdirectory, not top level (D205; a family of one: `PCREC_FAMILY_OF_ONE`).
- Every subdirectory has its own CLAUDE.md; follow it.

## Files and subdirectories (one line each; status in the note's header)

Option sets, selection, cost
- `option_sets.md` — [OPT-SETS] named bundles of options (rev 2 applies panel r1); `option_sets_measurements/` — its cross-source probes.
- `sel_cost.md` — [SEL-COST] step 1 / [SEL-SIZE] (refuted); admission rule for compile-time selection terms; `sel_cost/` — census and drivers.
- `opt_dial_inventory.md` — [OPT-DIAL] step 0 inventory; `opt_dial_design.md` — [OPT-DIAL] step 1 design (paneled r60).
- `search_reread.md` — STUDY (2026-12-23): searches that read the same text again (K195, K199, K201, K202): reach, cures, the scan memory; evidence `docs/dev/lanes/reread_evidence/`.
- `caret_scan_arch.md` — [ENG-ABS-CARET] (D228) architecture note: `^` on some branches takes the ordinary scan (ACCEPTED 2026-12-23, rev 3); evidence `docs/dev/lanes/caretarch_evidence/`, `caretarch2_evidence/`, `caretarch3_evidence/`.
- `caret_scan_design.md` — its design (BUILT, on by default; rev 3 + "as built"): the backward pass's nearer floor, the table, the row, the second run, the switch; evidence `docs/dev/lanes/caretdesign3_evidence/`, `caretdesign2_evidence/`, `caretdesign_evidence/`.
- `choice_ties_arch.md` — [CHOICE-TIES] (D234 add. 1) architecture note: a choice depends on the data it needs, not on the method that made it (DRAFT); evidence `docs/dev/lanes/tiearch_evidence/`.
- `choice_join_plan.md` — [CHOICE-TIES] (D234 add. 2) plan: the join on data in four phases, the choice algorithm measured (DRAFT, rev 2); evidence `docs/dev/lanes/joinplan_evidence/`.
- `state_code_arch.md` — architecture note: DFA states written as code: one writer, and one table for who finishes a match (ACCEPTED, r419); evidence `docs/dev/lanes/statearch_evidence/`.
- `choice_ways_back.md` — [CHOICE-TIES] its phase 3: every choice names its way back when a compile is too large (reviewed r420; NOT to be built now); evidence `docs/dev/lanes/tieback_evidence/`.
- `regime_tables.md` — search-form selection by regime (draft rev 0).
- `prior_cost_unify.md` — [PRIOR-COST-UNIFY] one priced scan decision; `prior_cost_unify/` — instruments.
- `measure_sets.md` — [MEASURE-SET] measurement-set format/store/loading (rev 3); store lives in `measure_store/`.
- `decision_families_survey.md` — survey of if/else decision families; `decision_families/` — stamp inventory, `decfb0/` census.
- `dec_fallback.md` — [DEC-FALLBACK] one fallback ladder; `dec_fallback/` — edit set, anchor map, reach prototype.
- `pricing_rulepilot.md` — [PRICE-BAKEOFF] rule-list pilot: <= 3 rules reach 95 % of best (`docs/dev/lanes/rulepilot_evidence/`).
- `flag_demote_map.md` — [FLAG-DEMOTE] internal deny word + flag map.

Memory functions, kit, compound, iterator
- `memfn/` — [MEMFN] design record (requirements, ISA selection, survey, integration revisions through 4.9, twins, Linux results, later r17 notes); own CLAUDE.md; revision history in `memfn/NOTES.md`.
- `compound.md` — [COMPOUND] compound artifact (rev 2.2), first client [MATCH-SPLIT]; `compound/` — twin; `compound_callout_alignment.md` — compound/callout seams (D163 add. 5); `compound_entries.md` — every entry as a compound controller; `compound_entries/` — probes.
- `inline_c/` — inline c design notes; its CLAUDE.md lists the files.
- `match_split_requirements.md` — [MATCH-SPLIT] requirements; `match_split_pinonly.md` — SUPERSEDED (D163) by `compound.md`.
- `findall_iterator/` — find-all iterator design, probes, I4 (its CLAUDE.md lists them). `MOVES.tsv` — old->new paths.
- `kit_notes/` — kit notes design notes; its CLAUDE.md lists the files.

Search, start, scan and engine optimization notes
- `dfa_engine/` — dfa engine design notes; its CLAUDE.md lists the files.
- `pf_know.md` — [PF-KNOW] what a prefilter proves to the VM.
- `startset.md` + `startset/`, `where_to_start.md` + `where_to_start/`, `start_table.md` + `start_table/`, `start_landing.md`, `locate_finish.md` (D156), `revend.md` ([OPT-REVEND]), `endmark.md` + `endmark/` (D164) — the start/locate/finish family.
- `literal_scan/` — literal scan design notes; its CLAUDE.md lists the files.
- `alt_dispatch_study.md` — [ENG-ISL.S0] alternation-dispatch study (`studies/alt_dispatch/`).
- `alt_normal_form.md` — [RUN-POS-SET] one rewrite owner for alternations and one description per fixed-width piece for facts; positions as sets at the seam; `run_pos_set_stage3_readiness.md` — stage 3 readiness (S2); `span_arms.md` — its REP, EMPTY, LOOKAROUND arms; `req_lookaround_arch.md` — L1-L3's arch note.
- `stream/` — "one instruction stream" end state: `manifesto.md`, `roadmap.md`, `approach.md`, `arev.md`, `round1/` (full entry in NOTES.md).
- `emit_backends_notes.md` — FORWARD NOTES only (Frank 2026-10-30, nothing scheduled): record-level cleanups, other code targets, a bytecode VM, a matcher IR with backend libraries, memfn on the backend side.
- `cls_tree_design.md` — [CLS-TREE]; `poss_arms.md` — [ART-POSS-ARMS] (+ `poss_arms_measurements/`); `altcls_pinned_impl/` — [OPT-ALTCLS] pinned instrument.
- `dense_hit_arch.md` — [REQ-PAST-LAST] dense-hit remedy: architecture note.
- `arena_scopes_arch.md` — [ARENA-SCOPES] scoped arenas: architecture note; `arena_scopes.md` — its design (a LIFO registry per arena, scopes as marks).
- `c3_three_way.md` — C3 tier narrowing (built); `tt4m_harness_batching.md` — [TT-4M] step 2b.

Engines, bounded repeat, budgets
- `backtracking_vm/` — backtracking vm design notes; its CLAUDE.md lists the files.

Modules (design notes with `*_measurements/` siblings)
- `extension_design.md` — module/extension architecture (D34; Part II is the redesign of record); `design_notes_mod06.md` (`unicode-props`), `design_notes_mod07.md` (`--explain`).
- `assertions_design.md`, `atomic_groups_design.md`, `backrefs_design.md`, `lookaround_design.md` (each + `*_measurements/`), `vlookbehind.md` + `vlookbehind_pieces.md`, `subroutines_design.md`, `frame_buffer_design.md` (full entry in NOTES.md).
- `feature_families.md` — [FEAT-FAMILIES] basic/extended/pcre2 families over D37 (PROPOSED rev 0).
- `cond_family.md` — [COND-FAMILY] survey; `cond_family_syntax_survey.md` — spellings; `predicates_draft.md` — spec (DRAFT); `joint_condition.md` — (RULED); `condition_kind.md` — condition as its own kind (EXPLORATION); `predicates_future.md` — parked ideas; `fact_consumers_inventory.md` — [FACT-READS].
- `predicates/` — the predicate language as three base + details pairs (core, library, parked; own CLAUDE.md); `predicates_draft.md` stays the source until a section converts.
- `rx_module.md` — patterns without rx literals: an `rx` construct module, a sequence operator (item 21; PROPOSED).
- `checkers/` — checkers design notes; its CLAUDE.md lists the files.
- `data_plan.md` — [DATA-PLAN] large data paid only where used, shared where repeated: pcrec's own UCD tables (A) and Unicode data in matchers (B) (PROPOSED); `data_plan/` — its instruments.
- `uprop_more.md` — [UPROP-MORE] `\p{}` binary properties + Bidi_Class (PCRE2 catch-up) and Block/Age (extension) design (PROPOSED).
- `utf8_design.md` + `utf8_measurements/` + `utf8_d27_extract.md` ([M5.0]); `ucp_design.md` + `ucp_measurements/` ([UCP]); `utf_valid_design.md` + `utf_valid_evidence/` ([UTF-VALID], D133); `encoding_data_layout.md`.
- `wide_class_arch.md` — [WIDE-CLASS-STEP] (D227) architecture note: large non-ASCII classes on the character-stepped DFA (DRAFT).
- `definitions_table.md` — [DD-11]; `dd13_format/` — [DD-13] file format; `findings/` — [FINDINGS] (D83); `patfacts/` — [PATFACTS] (D120); `oracle_interface.md` — oracle interface/answer store.
- `variables_and_replace/` — variables and replace design notes; its CLAUDE.md lists the files.
- `design_registry_selectors.md` — SR-9 selectors (superseded by R6); `registry_built_status_memo.md` — registry built-status memo.
- `m6read_samples/` — [M6-READ] approved sample commented artifacts (style of record).
- `plan_row_bodies/` — long-form plan.md rows ([PLAN-LINT] step 2; the row is the status of record). `doc_index_format.md` + appendix — index + details (rev 3).

## Pointers

- `APPROACH.md`, `docs/dev/decisions.md` (D-ids cited per note), `docs/dev/plan.md` rows, `docs/dev/reviews/` (panel files), `docs/dev/lanes/` (lane reports), `docs/spec/` (the contract, D80), `docs/dev/learnings.md` §3, `memfn/CLAUDE.md`.

History (not auto-injected): docs/dev/history/claude_md/docs__design.md
