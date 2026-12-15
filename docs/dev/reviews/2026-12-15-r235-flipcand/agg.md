# CRITIC agg: flipcand (r235)

## Findings

Own census first (committed before reading the appendix): agg/census_raw.txt (347 one-line `const T name[...] =`
over src/) plus the anonymous-struct families (`} name[] =`, 19), non-static tables (3: pcrec_look_rows,
pcrec_deleg_sites, pcrec_cls_posix_map), the DfaDir ROW-PREFIX family (5 `static const DfaDir dfa_dir_*`),
memfn_sites.def (12 DELEG_SITE), memfn.h MF_H_* (7) and mf_entry (PARKED/RESEED), facts.def (20 PF_FACT rows),
and the mutable computed sets that hold a column (scanedge.c `seedtgt[]`, known.c `MkEnd`). Diffed against the
note's appendix (C17 covers 6 files; known.c, facts.def and the DfaDir family are outside it).

### AGG-1 — an EXISTING machine-derived left-context producer (known.c `cc_entry` -> `MkEnd.ctx_before`) is mis-classed "AST-derived", and the feature adds a second derivation beside it
CONFIRMED (read). Severity: design. Effort: S (note edit; the design then homes H1 there or argues the split).
Blast radius: S11, H1, the general form, the appendix, goal 1's claim.
Note S11 ("today" cell): "two AST-derived producers ... no machine-derived producer"; general form item 2: (b)
"derived from the machine's priming, seed and step tables ... not from the AST" as a NEW producer; H1 leaves its
home to "facts layer or dfa.c". At T: src/gen/known.h:3-12 says `MkEnd` is "a MACHINE fact read off the route's
anchored machine A"; src/gen/known.c:288-323 `cc_entry` computes `ctx_before` = {b : `kn_live(d->s1u[class(b)])`}
-- the bytes at -1 whose SEED is live, i.e. exactly (b)'s left-context condition for the one-row (seeded) machine --
with absence (`absent_before`) and a primed decline (`PCREC_DSITE_COVER_ENTRY`, dfa.c:4515, asked at known.c:295).
It is admitted through the declared table `cover_conj[]` (known.c:495) and stated at signed offset -1 through
`cover_window`'s `side[2]` {off,set,absent} local (known.c:640). So (b)'s general form is THIS derivation widened
from {row 0, offset -1} to {primed rows, offsets -1..-(K+ctx)}; building (b) in "facts layer or dfa.c" is a second
mechanism beside the first (rule "One question, one primitive"; goal 1, which the note's Goals claim to serve for
S11). The remodels list has no S11 row, so goal 1's "puts each in ONE home before the feature adds a member" is not
delivered for the third question. Expected: S11 classed SHARED with known.c's cc_entry/kn_live as the existing
producer (a remodel lifting it to the shared home before (b) adds the primed/K>0 member, or H1 stating why it stays
private); an appendix row for known.c (`cover_conj[]`, `MkEnd`); [MATCH-KNOWN] named (AGG-5).

### AGG-2 — RM-1's "seed image" primitive omits the existing seed-image set in opt/ (scanedge.c `in_degrees` -> `seedtgt[]`)
CONFIRMED (read). Severity: design/maintenance. Effort: S. Blast radius: RM-1, S5, S8/H5 (precondition (8)).
Note S5/C3 counts only `pcrec_dfa_seed_of(` callers (9) and RM-1 makes "the hand double loops" its callers. At T,
src/opt/scanedge.c:384-432 `in_degrees` builds `seedtgt[]` -- "is this state one the start dispatch or the
prefilter's reseed can INSTALL" -- from RAW `d->s1u[]`, `d->s1g[]`, `d->seedcol[]` (bypassing `pcrec_dfa_seed_of`,
so C3's grep cannot see it), minus `s0`; read at scanedge.c:566 (with the primed exemption `!pcrec_dfa_primed(d)`,
checkers.md `seeded-edge-fire`) and :596 for precondition (8). That is the seed image (with the `\G` family) as a
per-state set -- the column RM-1 creates. Further raw `seedcol` walks: dfa.c:4567 `pcrec_dfa_primed`, dfa.c:3580
(with `seed_cells_live`). RM-1 as written leaves `seedtgt` a second spelling beside the new primitive; and under E
the block-fires population H5 widens is consumed THROUGH `seedtgt` + the :566 exemption, a site the note never
names (S8 names compile.c's 5 calls and `seed_cell_not_edge_head` only). Expected: RM-1's caller list includes
`in_degrees` (seedtgt = image minus s0) and the raw-seedcol readers, or the note argues why opt/ keeps its own;
S8/H5 name scanedge.c:566's primed exemption.

### AGG-3 — a fourth reader of the NEXT block's entry set is omitted: the stay-skip picker's `exclude` = `s0` via the DfaDir column `prefilter_owns_start`
CONFIRMED (read; no emitted witness: `(?<!.)x` at T, agg/nlb_x.c, has no stay-skip state). Severity: answer-risk /
design. Effort: S (note); the design decides. Blast radius: RM-3, S1, the STAY sibling.
RM-3 lists three readers of the entry set (`pf_open`, `pf_close`, block-fires). At T emit_dfa.c:14568
`pick_skip_states(d, dir->prefilter_owns_start ? d->s0 : -1, ...)` excludes the state the prefilter OWNS so the
in-loop stay skips "leave it alone" (DfaDir field comment, emit_dfa.c:6238-6245; `dfa_dir_forward` sets it true,
emit_dfa.c:10666-10670). That is a narrowed (single-int, `s0`) private copy of the entry set: once a row opens at
every seed-image state, a stay skip can be picked at a state the NEXT block also owns -- the double ownership the
field exists to prevent. The note names `pick_skip_states` only as a SIBLING ("leave or stay"), and the appendix's
C17 regex cannot see the DfaDir family (`static const DfaDir dfa_dir_*`, 5 rows, not arrays). Expected: RM-3 names
it as the fourth reader (exclude the row's entry set, or the design states the order). Related (SITEMAP's to
weigh): `pf_open`'s own comment (emit_dfa.c:7560-7567) says `last == -1` is NOT load-bearing because `st == s0`
implies it; at a non-s0 entry state that premise must be re-made.

### AGG-4 — `lm_next_declines[]` (lmwalk.c:215) is a by-name private copy of the NEXT rows' `u.pf.scan` column, classed SIBLING
CONFIRMED (read). Severity: maintenance (pre-existing; live if the design adds or re-classes a NEXT row). Effort: S.
Blast radius: the landmark walk's `next-landmark` conjunct.
The list {run-pinned, run-pinned-bounded, offset-set, offset-set-bounded, handoff} equals the cand_rows NEXT rows
with `.scan` in {PF_SCAN_OFS, PF_SCAN_LANDMARK} (emit_dfa.c:11889-11928); `lc_next` matches by
`strcmp(lw->cf_tok, lm_next_declines[i])` (lmwalk.c:224) -- the shape CandPf's comment forbids ("IT IS A FIELD ON
THE FORM AND NOT A LIST OF NAMES", emit_dfa.c:5935; K84) and the one [cand-no-name-strcmp] cannot see
(tests/codegen/cand_rows_check.py:45). The design may add a NEXT row (H6: E's narrowing "a declared row"; U-b:
memchr/byte-class rows becoming re-seeding rows); such a row escapes the walk's decline silently. Expected: class
it a by-name column copy (rides RM-3: read `.u.pf.scan`), or the note states no NEXT row is added.

### AGG-5 — sub-part 2: the general form misses its existing one-row member and the [MATCH-KNOWN] family; `\b` is not a primed case; U-a has no real trigger
CONFIRMED (read) for (i)-(iii); (iv) SUSPECTED. Severity: design/doc. Effort: S.
(i) "The general form and its siblings" omits known.c's `cc_entry` (AGG-1), which IS (b) at k = 1 on seeded
machines. The form is stated for "any primed hosted DFA: positive and negative lookbehinds, classes, `\b`" -- `\b`
and one-character contexts are SEEDED (one row, `s1u`), not primed (`pcrec_dfa_seed_rows(d) > 1`, dfa.c:4181), so
the form should range over every seed-row count, with the seeded member already built.
(ii) "Planned rows that extend the same shape" omits [MATCH-KNOWN] (plan.md, PARKED: "one general record of
what is already known about the subject at each emitted point"; known.h:2 calls the cover record "[MATCH-KNOWN]'s
first member"), whose TRIGGER is "the third consumer that would otherwise take a private path". (b)'s left-context
fact is plausibly that third consumer (cover ctx_before, PRE's omin run, (b)); the note must say whether it fires
the trigger (an owner discussion) or why not.
(iii) U-a's trigger reads "none needed" while its VM cells are "unmeasured": the trigger is H8's census naming a VM
mover; as written it is an unlock without a trigger.
(iv) SUSPECTED: E's re-seeding offset rows are selected off the PF/OFS window statement (`pf_window_of`,
emit_dfa.c:7748; its `parked` set and `MF_ENTRY_PARKED`, memfn.h:652), stated for the start state. Whether that
statement's premise survives a non-s0 entry is unnamed in S2/S10/seams (confirm: read `pf_window_of`'s `parked`
derivation against RM-3's entry set).

## PROBED-AND-HELD
- `cand_rows[]` NEXT slot: 14 rows, 7 `.reseeds = true` (matches C2); `.reseeds` <-> RESEED/HAT_RESEED decline is a
  self-check (emit_dfa.c:12921). RM-3's field on the row is the right home (no existing entry-set column there).
- `decline_rows[]` (10) + `dfact_rows[]`: E's hazard as a fact bit + row holds; `DFACT_S0_STALE` is the one stale
  test. WINDOW_RESEED/PINNED/LANDING/LANDMARK/HAT_RESEED decline on DFACT_PRIMED (dfa.c:4494-4532): consistent with
  the note's population split.
- `next_keys[NK_N]`, `dfa_seeds[]`, `site_kinds[]`, `dfa_reprs[]`, `dfa_views[]`, `acc_value_kinds[]`,
  `prime_walk_rows[]`, `ctx_rows[]`: classes in the appendix hold (no gating strcmp found on their rows).
- memfn_sites.def: 12 DELEG_SITE rows (matches C8); PRE is the only ASSIGN+ON_MISS site and the only landmark site;
  COVER states context at -1 (agreed SIBLING as a SITE; its producer is AGG-1). MF_H_* 7 values match; ON_CAND
  unused by pcrec (C10 holds: 0 hits in src).
- facts.def (20 PF_FACT rows): no left-context/lookbehind fact exists; H1's "facts layer" option would add a row
  there (not named by the note, minor; folded into AGG-1's expectation).
- `lb_rows[]` (mod_lookaround.c), `pcrec_look_rows[]` (ctxnode.c), `pf_admits[]`/`engine_answer_rows[]`
  (select_engine.c), req.c `rn_choice_rows`/`rr_alt_rows`/`rb_*`: no column of the general form.
- `pcrec_dfa_s0_fresh` (S6): one function, one fact field, one trace; no second fresh-start derivation found.
- Compiles used: 1 (`(?<!.)x`, agg/nlb_x.c; header checked).


## End
CRITIC COMPLETE
