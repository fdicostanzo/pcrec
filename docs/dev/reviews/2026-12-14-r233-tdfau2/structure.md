# CRITIC STRUCTURE -- tdfau2 (r233)

## Findings

### STRUCT-1  `guard` is two questions (group-0 line shape x the fill's own `if (A)`); 2 of the 6 guard x fill cells are never used
SUSPECTED (by reading, no compile). Severity maintenance/design. Effort S. internal.h:10560-10582, emit_dfa.c:1924-1990.
`PcrecSuccGuard` bundles (a) the group-0 shape (one-line guarded / two unguarded lines / `if (A) {` block) and (b) whether the fill
carries its own `if (A)` (`emit_dead_group_fill`: `guarded = guard != BLOCK`, plus the `in` indent). Cells in use: (EACH,SEARCH) via
emit_search_success and emit_attempt, (FILL,SEARCH) the two retries, (BLOCK,ALWAYS) the anchored `_match_caps`. The product admits
(BLOCK,SEARCH), (EACH,ALWAYS), (FILL,ALWAYS): text no site ever emitted or tested. `.ret == NULL` ("no return") is also unused: all
five callers pass a return (D77: build under measurement). Fix shape: one field (or a table of the 3 legal rows), assert the rest,
drop the NULL-ret branch until a site needs it.

### STRUCT-2  Names do not describe behaviour (D174): `GUARD_FILL`, `GUARD_EACH`, `FILL_SEARCH`; `fill` field vs `FILL` enum spelling
SUSPECTED. Severity maintenance (readability). Effort S. internal.h:10561-10574.
`PCREC_SUCC_GUARD_FILL` reads "guard the fill" but means "group-0 lines unguarded, only the fill guarded" (the enum comment needs a
sentence to say so) and collides in spelling with `PCREC_SUCC_FILL_*` and the field `fill`. `PCREC_SUCC_FILL_SEARCH` names a CALLER, not
the behaviour (skip on a VM route or ncaps<=1); its sibling ALWAYS is behaviour-named. Suggest GROUP0_LINE_GUARDED / FILL_GUARDED /
BLOCK_GUARDED and SKIP_WHEN_NO_DEAD_GROUPS / ALWAYS.

### STRUCT-3  Text-splicing hazard: `(ptrdiff_t)%s` over an unparenthesised caller expression; the contract is unstated
CONFIRMED by reading the emitted text; NOT a present miscompile. Severity maintenance (latent answer risk). Effort S.
emit_dfa.c:1955-1956, 1973-1975. The anchored caller passes `.end = "ctx->pos + rx_len"`, emitting `(ptrdiff_t)ctx->pos + rx_len`: the
cast binds `ctx->pos` only. Value-equal today and byte-identical to the removed inline text (why it was kept), but the writer now
accepts arbitrary start/end; a future `a + unsigned_b` or `x ? y : z` silently changes meaning. The field comment says only "emitted
expressions". The `.ret` callers already parenthesise `(ptrdiff_t)(last - search_from)`. Fix: state in the struct comment that start/end
are spliced after the cast (single operand or pre-parenthesised); wrapping `(ptrdiff_t)(%s)` is a program-byte move (D207), not for a
byte-identity unit. The other four callers pass plain identifiers.

### STRUCT-4  Duplication left beside the writer: the EACH one-line write and `emit_group0_lines` are two spellings of the group-0 write
CONFIRMED by reading. Severity maintenance (defeats RF-3's own purpose). Effort S. emit_dfa.c:1953-1957 vs 1972-1975.
Both encode `A[0][0] = (ptrdiff_t)start; A[0][1] = (ptrdiff_t)end;`. RF-3's claim is "the capture write is one addition"; a tag write
added to `emit_group0_lines` would NOT reach the EACH shape, which is `emit_search_success`'s (the main success site, 10 callers plus
emit_attempt): a silent half-fix of exactly the hazard RF-3 removes. Byte identity needs only the joiner to differ: one helper
`group0_pair(c, s, sep)` with sep `"\n"+ind` or `" "`.

### STRUCT-5  `emit_dead_group_fill` / `emit_group0_lines` take `ind` while `s->ind` already exists
SUSPECTED. Severity nit. emit_dfa.c:1924, 1953, 1985-1986. In BLOCK `ind` = `s->ind + "    "`, otherwise `s->ind`: two indent sources
for one string; a helper called with `s->ind` in BLOCK mis-indents with no error. Also one arena `pcrec_sb_fragf` per BLOCK emit for a
4-space join. Fix: pass a copy of `*s` with `.ind = inner`, or have helpers read only `ind`.
The three-arm switch itself is exhaustive with no `default:` (coding.md 1.3 shape holds); no side effects in predicates seen.

### STRUCT-6  Comment truth at SUBJECT
Severity doc. Effort S.
(a) writer comment: "no site can write group 0 without the fill" overstates: under `FILL_SEARCH` the fill is dropped on a VM route or
ncaps<=1 by design, and a caller can choose a gate that omits it (plant class V2). True: "without choosing a fill gate".
(b) emit_dead_group_fill's comment still says "THE SEARCH GATE's `fit.chosen == ENGM_DFA` IS LOAD-BEARING"; the code tests
`cand_finish_of(cx) == CAND_ROUTE_VM || dfa_artifact_ncaps(cx) <= 1`. The sentence was re-edited by this diff ("The search gate's ...")
and kept the stale predicate (pre-existing wording, newly re-asserted).
(c) emit_comb.c:506-509 still contrasts "the search-and-filter form: `emit_dead_group_fill`" with `_match_caps`, which this diff made the SAME
writer's ALWAYS gate; the contrast now reads as two writers where there is one. emit_dfa.c:679-681 (`dfa_artifact_ncaps` comment) names
`emit_dead_group_fill` as the writer of the fill: now reached via `pcrec_emit_dfa_success`.
(d) DFA_SELECT: the old "NULL is UNREACHABLE and deliberately not defended" fail-loud invariant became a silent fallback to the last
row, taken even if its deny bit were set. The new comment says every list ends in an undeniable `cand_always`; I saw `cand_always`
rows with deny 0 at 6774, 6893, 7281, 7523, 10653/10674/10727/10758/10777 (the six lists) but no check pins it (the totality
checks at :12958/:13079/:13132 cover the SLOT tables). A pin (structural check per list: last row `.deny==0 && .applies==cand_always`)
costs one test row; before it was a crash, now it is a wrong machine.

### STRUCT-7  Altitude: struct + enums in the 10k-line internal.h
SUSPECTED-weak. Severity nit. internal.h:10556-10583. Used only by emit_dfa.c and emit_comb.c. src/gen has local headers
(callsite_rows.h, clskit.h, known.h, memfn_sites.h, vm_stmt.h), but internal.h already carries every cross-file `pcrec_emit_*`
declaration (`pcrec_emit_dfa_anchored_match` is the line above), so house convention puts it there today. If it grows a tag field
(U3), a `gen/dfa_success.h` is the move; not now (D77).

### STRUCT-8  SIBLING OF A FAMILY (standing question 1)
Grep of src/ for `[0][0] =`, `[0][1] =`, `PCREC_UNSET`, `rx_g`, NCAPS loops (0 compiles used).
Folded through `pcrec_emit_dfa_success` at SUBJECT: `emit_search_success` (and so its callers), `emit_island_retry`,
`pcrec_emit_dfa_retry`, `emit_attempt`, emit_comb.c `emit_anchored_match_caps_def`. These ARE the design's site 14 / RF-3 set; none missing.
Not through it:
- emit_comb.c:462-476 `emit_match_caps_def` FILTER form (copies all NCAPS pairs out of `_search`'s result): legitimately separate;
  site 14 says "inherits the writer (no change)". HOLDS.
- emit_compound.c:111-117 `capture_spans[k][0] = capture_spans[k][1] = PCREC_UNSET` loop (k = facts[1].ncaps..NCAPS) and :142-157
  the part copy: a fifth spelling of "fill UNSET", different fact (groups the PART does not promise, site 25, which the design marks
  WIDEN/decline, not RF-3). Separate today, but it is the one fill spelling a later "fill reads the tag table" change (U3/U4) would
  miss: WATCH ITEM, trigger = site 25 admitting a part whose artifact reports a fixed/tagged group.
- emit_vm.c:13487-13500, vm_stmt.c:635-661: the VM family (sets its own groups, D75). Separate.
- emit_iter.c:423 `local[0][0] = local[0][1] = 0` is an initialisation, not a success write. Separate.
- emit_dfa.c:18276 the `--emit-main` printf, not an artifact write.
No iterator/set/controller path writes group 0 of a DFA success outside the writer.

### STRUCT-9  GENERAL FORM + UNLOCKS (standing question 2)
General form: one declared description of a success site (columns: array, group-0 shape, fill gate, start/end, return, indent) with
ONE writer owning the text; callers supply values for the ways bytes legitimately differ (One question, one primitive; sibling of
`PCREC_FIRST_ROW`'s "one walker, declared rows"). The struct is the row type; today's five callers are its rows.
Unlocks and triggers:
1. Tagged-DFA capture write as ONE addition (fixcap U3, first admitted pattern with ncaps>1 and a live tag; fires at U3's build go).
   Holds only if STRUCT-4 is fixed first (EACH must read the same helper).
2. The fill reading a tag/dead-group table instead of D75's "ncaps>1 means dead" premise (U3/U4): the `fill` gate becomes a row.
3. A normalising writer (3 shapes to 1; program-byte move per D207, no abi) once paired with another byte-moving event, so the
   identity re-pin and timing check are paid once (trigger: any U3 byte movement).
4. A second-language emitter (plan-as-text seam): the field set is the plan text for "success".

## PROBED-AND-HELD
- Static review of the SUBJECT diff in src/ (internal.h, emit_comb.c, emit_dfa.c): 0 compiles, 0 sweeps.
- DFA_SELECT over PCREC_FIRST_ROW: macro args parenthesised, `dsr_` scoped to the macro's block, six call sites (6785, 14224,
  14514-14517) pass arrays (sizeof needed) and unchanged argument shape.
- `pcrec_revend_form`: last row `overflow` uses `rf_always`, deny 0 (emit_dfa.c:15626).
- `pcrec_emit_dfa_success`: three-arm exhaustive switch, no `default:`.
- emit_attempt via `emit_search_success` at indent 12 with `.ret "1"`: text matches the removed inline write by reading
  (byte identity itself is the coordinator's sweep).
- No other DFA group-0 success emitter exists outside the five folded ones (grep).

## End
CRITIC COMPLETE
