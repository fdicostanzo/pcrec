# tests/lookaround — module `lookaround` ([M6.6.2])

`(?=X)` `(?!X)` `(?<=X)` `(?<!X)` and the non-atomic spellings `(?*X)` `(?<*X)`. Design: `docs/design/lookaround_design.md`. All six constructs are built (wave D).

editing here: read NOTES.md first (binding rules: a block python cannot verify is marked `# pcre2-only` (gen_corpus.py computes it, never hand-declared); a `.gen.py`-generated .rxt is regenerated from its spec, not hand-edited; refusal diagnostics live in tests/reject/, not here).

## Files

- alpha_spellings.rxt — all twelve `(*` alpha spellings (wave F), `# pcre2-only`.
- captures.rxt — polarity/outcome combinations with `g` lines (retention, undo, discard).
- card_decline_cost.sh — U3 step 3's opt-in compile-pin card: declined vs today's instructions per pin.
- decline_witnesses.py — the one reader of the `decline_rows[]` witness column, for run_product_emit.sh.
- edit_memo.rxt / edit_memo.gen.py — ten lookaheads pending at once: the answers of the remembered payload edits (libpcre2-generated).
- expand_corpus.py / run_expansion_diff.sh — the substitution driver (wave E2).
- gated.rxt — the module gate and the `built` column, cell by cell.
- gen_corpus.py — the generator, exists for the `# pcre2-only` marking.
- lever_ierr_census.py / lever_ierr_cousins.txt — K186's opt-in lever internal-error census.
- lever_mover_check.py / lever_movers_3db.tsv — U3 3d-B's C-B3/C-B4 lever-mover check and its declared mover list (opt-in).
- k262_needed_proof.rxt / k262_needed_proof.gen.py — K262: no give-up where a needed byte or run is absent, and the give-ups that must stand (libpcre2-generated).
- k262_giveup_sweep.py — K262's opt-in generated give-up sweep of two compilers against libpcre2.
- lookahead.rxt — `(?=` and `(?!`: bodies, contexts, degenerate forms.
- lookbehind.rxt — `(?<=` and `(?<!` with fixed bodies and same-length alternatives.
- lookaround_count.rxt / lookaround_count.gen.py — K275: an unlimited count on a lookaround is min + 1, a group around it is not (libpcre2-generated).
- landctx_answers.rxt / landctx_answers.gen.py — [FLIP-LOSSES] unit 4: the landmark context's answer rows (T-LC23/T-LC24, the check's subject edges; libpcre2-generated).
- landctx_fixtures.tsv / run_landctx_fixtures.sh — [FLIP-LOSSES] unit 4: the `lookbehind_descs`/`landmark_ctx` facts' values from the design (run by tests/codegen/run_facts_checks.sh [facts-landctx]).
- lookbehind_group_alt.rxt / lookbehind_group_alt.gen.py — K123: a lookbehind alternative that is a group of alternatives (libpcre2-generated).
- lookbehind_run_start.rxt / lookbehind_run_start.gen.py — K277: the start of a counted run beside a lookbehind that may be left out (libpcre2-generated).
- k277_run_sweep.py — K277's opt-in answer sweep: generated runs beside lookarounds, all short texts, three forms, against libpcre2.
- lookbehind_variable.rxt — [VLOOKBEHIND] stage 1: bounded variable-width bodies, libpcre2-answered.
- lookbehind_variable_witness.rxt / lookbehind_variable_witness.gen.py — sabotage witnesses W1-W16.
- lookbehind_widths.rxt — different-length branches, `# pcre2-only`.
- nonatomic_ahead.rxt — `(?*` only, `# pcre2-only` in its entirety.
- nonatomic_behind.rxt — `(?<*`, `# pcre2-only`, with its measured witness and atomic control.
- prefilter.rxt — the qualifying shapes for the prefilter; cells chosen by measuring a compiler.
- product_edge.rxt / product_edge.gen.py — U2e-2 (d) edge-emit's own file.
- product_never.rxt / product_never.gen.py — K178: lookbehind products that never match.
- product_prime.rxt / product_prime.gen.py — U2e-2 (a) prime's own file.
- product_reseed.rxt / product_reseed.gen.py — U3 3d-B the primed reseed.
- product_resolve.rxt / product_resolve.gen.py — U2e-2 (b) resolve's own file.
- product_state_count.tsv — U2e-2 gate item 4: single-occurrence lookbehind rows with their state-count pins.
- product_value.rxt / product_value.gen.py — U2e-2 (c) the accept value's own file.
- product_walk.rxt / product_walk.gen.py — U3 3d-A the one priming walk.
- quantified.rxt — `(?=a)*` and family, including the empty-iteration cells.
- refused.rxt — the `perr` cells: unbounded width, `\K` refusal, unterminated forms.
- run_decline_pins.py / run_decline_pins.sh — [CHECKERS] U3 step 3's binding pins and their sanitizer shim.
- run_lookaround_diff.sh — the behavioural instrument, `make test-lookaround` (twice: default and the deny).
- run_product_emit.sh — U2e-2 gate item 3a: each emitter commit's own .rxt under `--engine=dfa` (the product, default).
- startpos.rxt — `ms`/`ns` cells over a lookbehind (the start-position axis).
- vlb2_cells.py — [VLOOKBEHIND] stage 2 cell set: backreferences in a lookbehind.
- lb_count_check.py — K168: `rx_VALID_LB` never below libpcre2, every difference of the U26 class by a rule (generated family, opt-in).
- lb_cycle_check.py — K143: call cycles through lookbehinds in lookaheads, verdict and offset against libpcre2 (opt-in).
- vlb_accept.py — the accept set inside libpcre2's and the width judgment.
- vlb_cells.py / vlb_one.sh — the bounded variable lookbehind cell set and its per-pattern compare against libpcre2.
- workbudget.rxt — long-subject leading multi-branch lookbehind work-budget shape.
- d27/ — the [M6.6.3] blinded corpus (D27) plus stage-2 `vlb2_*` cells.
- d27_l1/ — span_arms L1's blinded witnesses and their listing check.
- d27_l2/ — span_arms L2's blinded promise cells and `l2_check.py`.
- d27_l3/ — span_arms L3's blinded witnesses.
- d27_restart/ — scan-restart blinded corpus (its deny arm here).
