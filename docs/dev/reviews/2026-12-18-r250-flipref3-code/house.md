# CRITIC house: flipref3-code (r250)

## Findings

### house-1 (maintenance; SUSPECTED-by-reading, CONFIRMED by grep) pcrec_pd_node arms with no caller in this unit
desc.c `pcrec_pd_node` arms A_WCLASS, A_CAP, A_ATOMIC, A_REP, A_CAT, A_ALT, A_BREF/A_VAR (via wall) and the helper `pd_body` plus both "internal error" paths have no caller: grep of `pcrec_pd_node(` outside desc.c finds only req.c:987 (rb_gap_into: A_CALL/A_BREF/A_VAR/A_CALLOUT), :1127 (rb_class_into: A_CLASS only), :1169 and :1494 (zero kinds, A_EMPTY..A_LOOK/A_CTX). req.c walks A_CAP/A_ATOMIC/A_WCLASS transparently (req.c ~1577-1587) and A_REP goes through pcrec_pd_rep_form/pcrec_pd_of_rep directly (req.c:1335), never pd_node. So the `*pd_body(...)` arms, the A_REP arm (a second, un-called spelling of the same decision), the A_WCLASS arm (identical body to A_CLASS) and the "a CAT/ALT spine reached the rule" fail are dead and unreachable-by-construction; the internal-error text is reachable only from a future caller. Violates "arms or functions with no caller in this unit" (D77 build-under-measurement). Fix shape: the rule's real surface today is leaves + repeat form; either delete the dead arms (leave -Wswitch coverage via a grouped `case` list returning none/fail) or name the caller (unit 4). Also A_CLASS/A_WCLASS arms are byte-identical bodies kept apart on a citation ("wclass census [5b]") that no code in desc.c exercises.
Effort S. Blast: desc.c only; byte-identical either way.

### house-2 (maintenance) rb_gap_into now routes ANY kind reaching the gap through the per-kind rule, so the OWN fallthrough changed meaning
req.c rb_row_into (:1546-1548): `case KTEXT_OWN: break;` then `rb_gap_into(w, acc, a, ...)` with the comment "An OWN kind has its own arm; it would get the gap, which is always sound." Before, the gap wrote `pcrec_pd_none()` unconditionally; now it writes `pcrec_pd_node(a)`, which for an OWN-text kind that is zero-width returns `zero`, for a consuming-leaf A_CLASS with pos NULL none, and for A_CAP/A_ATOMIC/A_REP (body NULL) a loud internal error. The comment's "always sound" is no longer true of the description column; the fallthrough is unreachable today only because every kind routed to rb_row_into (A_EMPTY,EOL,CTX,GSTART,KRESET,LOOK,BREF,VAR,CALLOUT) is ZERO or ANY by its row. A fix keeps the gap's description a literal `pcrec_pd_none()` (a wall by definition; rb_gap_into's own comment says "a wall"), or states the precondition. Same coupling: rb_rep_gap_val (req.c:1243) and rb_rep_best_val still write literal `pcrec_pd_none()`, so the claim "its description is the per-kind rule's" in the changed comments is true of some but not all description writes.
Effort S. Blast: req.c; byte-identical today.

### house-3 (design/maintenance) restored-arm override is a parallel mechanism threaded through three call sites
req.c rb_rep_desc(w,q,own) with `w->restored ? own : q->form` and `rb_rep_width0` `if (!w->restored) ... else q->b->runs.maxw == 0`: any restored arm (even unrelated, e.g. `zero`) flips BOTH the row-1 predicate and the description off the rule onto the old form, and the three callers each hand the row's own form (PD_REP_UNIT/POW/NONE) as a literal that duplicates the row identity (row 1 == UNIT etc.) already in `rb_rep_rows`. Two sources of the repeat decision survive (maxw==0 vs rule) with a switch between them; the house rule (coding.md; memory general-mechanisms-not-special-cases) prefers the row table carry `own` as a column rather than three `rb_rep_desc(..., PD_REP_X)` literals. Effort S-M. Ruled F7 (B) allows overrides; this is about spelling, not existence.

### house-4 (nit, doc) comments claiming more than the code
(a) desc.c header: "spelled once here for every walker of the description" - the only walker is req.c (grep above); pcrec_pd_tail_head and altnf do not call pd_node. (b) desc.c `return pcrec_pd_none();   /* unreachable under -Wswitch */` (pd_of_rep and pd_node): -Wswitch warns on a missing enumerator, it does not make a line unreachable; the return is the fall-off guard after an exhaustive switch (coding.md 1.3 wants no `default:`). Wording should say "exhaustive switch; kept for a corrupted enum". (c) predicates `rb_rep_exact/min1/any` gained `(void)w;` churn solely so the table type fits row 1: a signature widened for one row.

### house-5 (note) CLAUDE.md shape and size
src/facts/CLAUDE.md is 12283 bytes (BASE 12237), limit 12288 (check_claudemd_size.sh --all: "503 CLAUDE.md file(s) within limits", exit 0): 5 bytes of headroom, so the next edit trips it. The desc.c/desc.h line grew by ~160 bytes and is one (very long) line, consistent with one-line-per-file but against D209's "one line per file (what it is)": its rationale text (r5 altcode SLOT-7, G-1) belongs in NOTES.md. Sentences checked TRUE: sabotage-anchor list now names S1905/S1906/S1920/S4640 desc (matches the moved rows per COMMON); `pcrec_pd_bytes` defined in desc.c; "the req walk's `req_pieces` and lookbehind item" is true.

### Names (D174)
`pcrec_pd_bytes`, `pcrec_pd_rep_form`, `pcrec_pd_of_rep`, `PdRepForm`, `PD_REP_UNIT/POW/NONE` describe what the caller sees; `rb_rep_width0` now answers "the rule's unit" at default arms yet keeps its old "width0" name and `maxw==0` meaning under restored arms: name now misdescribes the default behaviour (nit).

## PROBED-AND-HELD
- Shared abstraction: byte alphabet moved to desc.c once; req.c's rb_pd_* removed, 2 call sites (rn_common_head/tail) read pcrec_pd_bytes.join; no duplicate left (grep rb_pd_ = 0 hits in src). 
- Predicates side-effect free: rb_rep_width0/exact/min1/any, rb_zero_* read only (5 predicates). Row table (rb_rep_rows) retained as first-match table, not an if-chain.
- Header comments verified true: desc.h byte-alphabet sentence, pd_rep_form 'ONCE' sentence (req.c:1335 asks once), rb_zero_unit_into/rb_rep_* comments, `rb_zero` enum comments (A_EMPTY->unit, others zero) vs pd_node arms. CLAUDE.md within limit (12283/12288). Witness pool: reading only, 0 compiles used.

## End
CRITIC COMPLETE
