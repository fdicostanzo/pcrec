# CRITIC agg: flipcand2 (r237)

## Findings

Census first: agg/census.md (+ raw census_*.txt), taken before the Appendix diff. Compiles used: 0.

### AGG-1 [r235 C-3] RM-1's "enumeration with CALLER-STATED filters" is, as written, a PARAMETERISED SECOND MECHANISM, not one primitive
CONFIRMED (read). Severity: design/maintenance. Effort: S (note edit). Blast radius: RM-1, P-4, H3.
RM-1 (note l.362-365) gives the iterator six filters: live per `seed_cells_live`; reachable rows; a class mask; dead
cells; the `\G` family; `s0` in/out. Its JOIN list is three callers, and at T they read: `unanch_start`
(emit_dfa.c:5104-5108) plain row x atom; `reseed_cell_accepts` (8738-8746) plain row x atom; `dfa_form_derive`'s (8)
loop (14632-14637) row x atom plus `s1g`. So the joiners use ONE parameter (`\G` in). Live, reachable, class mask and
dead cells serve only callers the note itself says DO NOT JOIN (`dist_accept_walk`, `pcrec_dfa_s0_fresh`,
`dfa_seeded_entry_can_be_dead`, `pcrec_dfa_seedcol_has_dead`), which keep their hand loops. After RM-1 each of those
sets is spelled twice (a filter value with no caller beside the hand loop that computes it), and two filters re-spell
existing one-fact homes: "dead cells" = `dfa_seed_has_dead` (emit_dfa.c:4603-4613, its comment: "one fact, both
readers") over `pcrec_dfa_seedcol_has_dead`; "live" = `seed_cells_live` (dfa.c:3541). A filter vocabulary built
ahead of its readers (D77) and a second spelling beside each first (One question, one primitive).
Expected: RM-1 = the plain (row, atom, cell) iterator over `pcrec_dfa_seed_of` with the `\G` family as its one
opt-in; a filter enters the iterator in the SAME change that joins the caller that asks it (its hand loop deleted
then), never before. The image-membership accessor stays (RM-2/RM-3 read it); AGG-3 is about its name and meaning.

### AGG-2 [r235 C-3] the JOIN / DO-NOT-JOIN lists miss two existing seed-image readers; the join's order is unstated
CONFIRMED (read). Severity: maintenance/doc. Effort: XS. Blast radius: RM-1's lists and its checks.
(i) `dfa_seed_can_be_scan_head` (emit_dfa.c:14914-14927: every atom's `s1u[u]` and `s1g[u]`, after a primed
over-answer through `PCREC_DSITE_SCAN_HEAD`; tests/core/start_readers.tsv row 53, role SEED) and `dfa_seed_has_dead`
(4607-4613: `s1u` per class, then `pcrec_dfa_seedcol_has_dead`; start_readers row 46) enumerate the seed image and
are in NEITHER list (the note names `pcrec_dfa_seedcol_has_dead`, the callee, not this caller; it names the start
reader census as its source for RM-3 but not for RM-1). (ii) The three joiners iterate in different orders: the two
emit-side proofs row-major, the (8) loop ATOM-major with `s1g` interleaved per atom, and it stops at the first
`seed_cell_not_edge_head` refusal naming `(u, row)`. Joining under one iterator keeps emitted bytes but can change
which cell an internal-error text names; "JOIN AT BYTE IDENTITY" should say order is free (or a parameter).
Expected: both readers listed (with a join/not verdict), and the order sentence.

### AGG-3 NEW: "is state q a fresh start" gets THREE homes in the note, and the existing one-home accessor `pcrec_dfa_reseed_writes` is not a site
CONFIRMED (read) for the multiplicity and the omission; the answer risk is SUSPECTED (confirm: a design whose
"every fresh start" selector resolves to image membership alone). Severity: answer-risk (via the design) / design.
Effort: S (note). Blast radius: RM-1, RM-3, S6/S7, the E record-change paragraph, goal 1.
The note answers the question at: (1) RM-1's "membership accessor for 'q is a fresh start of this machine'" (l.364);
(2) E's per-state record (l.386-391, S6 widened); (3) S7's "a fact bit + a decline row" (l.161). The general form
(l.436-437) defines a fresh start as in the image AND proved fresh, but RM-1 lands BEFORE E's record, is "Separable:
yes (no answer or byte moves)" and "does NOT decide which image E reads": it can only answer image membership, yet
RM-3's selector "every fresh start" is "resolved by a dfa.c accessor (RM-1's)" (l.394). Read literally, the block
would open at unproved image states: the restart DFACT_S0_STALE exists to decline (RESEED witnesses, dfa.c:4485-4488).
(3) cannot carry the per-state fact: `dfact_rows[]` is `bool (*)(const Dfa *)` (dfa.c:4459), per machine; a
per-machine bit beside a per-state selector is one fact read at two granularities, unstated. And today's ONE home of
"does the restart write the state on this machine" is `pcrec_dfa_reseed_writes` (dfa.c:4205: `needs_seed ||
(primed && !declines(RESEED))`, in the SEED-FACT-ACCESSORS family, dfa.c:4186), read by `pf_emit_ofs_reseed`
(emit_dfa.c:8720, 8790), `pf_reseed_can_fire` (10492) and `pcrec_dfa_scan_state_written` (10499): it composes the
`s0-fresh` fact with the RESEED decline, i.e. exactly what E widens, and it appears only in the vocabulary list
(l.136), in no S-row, RM reader list or Seams row.
Expected: RM-1's accessor answers "q is in the seed image" (named so); ONE accessor in the SEED-FACT-ACCESSORS family
answers "q is a fresh start" from E's record, and RM-3's selector resolves through it; S7 states its decline as the
per-machine read of that same fact (the budget exit); `pcrec_dfa_reseed_writes` a site (WIDEN, E only) with its
three readers.

### AGG-4 NEW (r235 C-4's sibling): RM-3 reader 5 would add a THIRD scan-head predicate beside the existing seed-family one, and "entry set" collides with DfaForm FORM W's fields
CONFIRMED (read). Severity: design/maintenance. Effort: S (note). Blast radius: RM-3 reader 5, S17, the general
form's family list.
RM-3 reader 5 (l.407-408) says the block's edge-path placement "asks 'is any entry state a head'"; S17 names only
`dfa_start_is_scan_head`. At T `emit_scan_loop` already reads TWO head predicates (emit_dfa.c:14987-14988): `s0head`
and `seedhead = ... f->entry_set ? f->entry_head : dfa_seed_can_be_scan_head(f->d)`. `dfa_seed_can_be_scan_head`
(14914) asks "is any member of the seed family (s0, `s1u`, `s1g`) a head", over-answering TRUE on every primed
machine through `PCREC_DSITE_SCAN_HEAD` (14919; dfa.c:4504). tests/core/start_readers.tsv row 63 calls it
`dfa_start_is_scan_head`'s "seed partner"; the comment at 14880-14896 records that STEP 1.1 SPLIT these two questions
once ("a different question wearing the same predicate"). E's entry set is a subset of the seed family on exactly
the primed machines where the partner is constant TRUE, so the design must either reuse the partner's over-answer or
add an exact third predicate; the note names neither. Separately, RM-3's name "THE NEXT BLOCK'S ENTRY SET" collides
with `DfaForm.entry_set / entry_head / entry_dead` (6433-6440, D164 B3 FORM W: a walk "may be entered at ANY state";
`entry_head` = "some entry state is a scan-edge head"), a different meaning (the caller declared the state variable).
FORM W is the tree's existing "loop entered at a non-`s0` state" member and is absent from the general form's family
list (l.448-452).
Expected: S17 / reader 5 name `dfa_seed_can_be_scan_head` + the SCAN_HEAD over-answer and say reuse or replace; the
selector takes a name that is not `entry_set`; the family list names FORM W as a sibling (not extended).

### AGG-5 NEW (doc): stale site numbers point goal 1's "one home" claim at the wrong sites
CONFIRMED (read). Severity: doc. Effort: XS. Blast radius: header, Goals, Rulings list.
Rev 2 renumbered the site map, but: header l.4 "(b) ... S10/S19"; goal 1 l.31 "fresh start (S5/S20: ... and a
raw-column set in opt/)"; l.34 "landmark (S19: ONE ruled producer, D168 add. 4 ...)"; l.70 "RELIED ON: (b)'s home
(S19)"; l.83 "(S19's family)". In the table S15 is the left-context producer, S19 is scanedge.c `in_degrees`, S20
the RE-SEED reply bit. Expected: S10/S15; S5/S19; S15 (x3).

### AGG-6 [r235 AGG-4] nit: P-2's WHERE omits where the row is reduced to a token
CONFIRMED (read). Severity: maintenance/doc. Effort: XS. Blast radius: P-2.
P-2 WHERE says "lmwalk.c 215-225". The by-name copy is made at emit_dfa.c:13380 (`lw->cf_tok = r->tok` in
`pcrec_cand_lmwalk_next_cf`), which reads `r->u.pf.scan` itself two lines later (13382), and stored in
`PcrecLmwalk.cf_tok` (internal.h:10686). The remodel is "carry the row's scan class (or the row) in PcrecLmwalk";
`st->detail` and the dump at lmwalk.c:397 keep the token. Size stays S; WHERE gains emit_dfa.c:13380 and internal.h.

## PROBED-AND-HELD

- Census vs the note's Appendix (C17 + DfaDir family): every table the Appendix lists exists at T and its class holds.
  Outside the Appendix and unrelated: req.c `rn_choice_rows`/`rr_alt_rows`/`rb_rep_rows`/`rb_zero_rows`, known.c
  `kn_all_ones`, lmwalk.c singleton `lm_ungated`, compile.c (S8/P-1's caller; not in C17) `ns_reserved`/`fit_rungs`/
  `pflw_rows`/`st_whys`. No new HOME/READER found among them.
- By-name copies: every NEXT/FIRST row token literal grepped outside `cand_rows[]`: lmwalk.c:216 is the ONLY copy
  (P-2 covers it). 179 strcmp lines in src read; none other in the touched files gates on a row token.
- compile.c's 5 calls are one idiom `pcrec_scanedge_dfa(d, pcrec_dfa_scan_state_written(d))` x5; E widens inside the
  callee: no call-site branch.
- `rb_top_rows[]` (req.c:1823): branch A changes the CELL `rb_top_back_displaces` of an existing column: no branch.
- `decline_rows[]`/`dfact_rows[]`: a new decline row for a new site is the table's own mechanism (a row, not a
  branch); the granularity question is AGG-3.
- MF_H_* (7), mf_entry PARKED/RESEED, 12 DELEG_SITE rows: no new value or site row; ON_CAND correctly framed as a
  METHOD against D157. Branch B un-narrows the member-span refusal (a kit seam event), not a pcrec table copy.
- RM-3 selector vs checkers `reseed-kind`: DEPENDENT rather than identical ("every fresh start" implies kind
  "column"), but one column with combined values works and the note leaves the derivation to the design: held.
- Unlocks U-a, U-b, U-c each carry a trigger; [OPT-3-RUNEND] correctly a stay-skip sibling, not E's; RECOVER
  `landing` (PCREC_DSITE_LANDING, DFACT_PRIMED) reaches E only through S3's landing store, which RM-3 reader 2 / H4
  carry: held.
- r235 C-3: PARTLY. Fixed: enumeration shape asked for, E's image handed to H3, `seedtgt[]` named (S19, conditional
  join), checks by anchor (C26). Open: AGG-1 (the filter set is a second mechanism), AGG-2 (lists incomplete).
- r235 AGG-4 (`lm_next_declines[]`): FIXED as proposed row P-2 (manager ruled PLAN); WHERE nit AGG-6.
- r235 AGG-1/AGG-5 i-ii (producer, [MATCH-KNOWN]): handled in the note per D168 add. 4 (RULING's to verify); no
  second producer added by the note: held at this lens. AGG-2 (seedtgt): FIXED. AGG-3 (stay-skip exclude): FIXED
  (S16, reader 4). AGG-5 iii (U-a trigger): FIXED. AGG-5 iv: FIXED as H11.
- Standing questions: sibling-of-a-family held except FORM W (AGG-4); general form + unlocks with triggers held.

## End

CRITIC COMPLETE
