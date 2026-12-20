# CRITIC house: memfn-lc1a (r256)

## Findings

### HOUSE-1 (CONFIRMED by reading; maintenance, small; blast: kit only)
The presence-fact field list is now spelled in THREE clear sites with three messages: compose.c pres_pred_clear
(~l.563) and pres_span0_clear (~l.574) are line-for-line twins (same field list, same text; only the
`span_class == MF_SPAN_PRESENCE` vs `span_class` test differs), and window_check.c wf_old_fields (~l.351) spells
`omin`/`member_order`/`ctx_exact` a third time with a differently worded text ("a window site states a presence fact").
The subject added `ctx_exact` to all three by hand (and 3 mech/G2 rows now pin each wording). A shared
`pres_facts_stated(const mf_pred *)` (true iff omin, member_order or ctx_exact; span_class left to its callers) in kit.h
would make the next field (LC-1b's walker-kind, RM-1) a one-site edit; coding.md "one place per fact". Fix: name the
helper, keep one message per tier. Effort: S. Design: landctx_design "The statement" (clear sites listed there).

### HOUSE-2 (CONFIRMED by reading; maintenance, small)
`ctx_exact` is a uint8_t whose 8 bits are exactly MF_MAX_BACK (memfn.h:322, `#define MF_MAX_BACK 8`), and `kit_ctx.exact`
(kit.h:395) is the same width, yet no `_Static_assert(MF_MAX_BACK <= 8 ...)` ties them (the kit's own habit: finder.c:976,
window_efind.c:34). Raising MF_MAX_BACK to 9+ would make `p->ctx_exact >> w` in pres_member_ctx/pres_run_check
trivially 0 and the accessor silently drop a mark: exactly the silent clamp r255 F10 forbids. Fix: one _Static_assert next
to the field (or kit_pres_ctx). Effort: XS.

### HOUSE-3 (CONFIRMED by reading; doc/error text, small)
pres_member_ctx (compose.c ~l.215): `unsigned w = p->nterm - 1u;` with nterm 0 would wrap to UINT_MAX and then refuse as
"deeper than MF_MAX_BACK (`nterm` over MF_MAX_BACK + 1)". It is unreachable today (kit_presence_check routes nterm 0
to the run rules first) but the function's contract does not say so and its text would be false for nterm 0. Either state
"nterm >= 1 (the run is routed before)" in its header or guard. Effort: XS.

### HOUSE-4 (stale-number sweep, sub-part a; doc, small)
Grep of every reader of MF_SITE_ABI's number at SUBJECT: all LIVE readers moved to 31 (memfn.h:39 define, NOTES.md:97,
kit.h, compose.c, presence.c, trace_format.md, integration.md, architecture.md row 47, run_g2_pres.sh, g2_pres_gen.c,
S4661). No test, pin, stamp, script or generated file compares the number (grep of src/, tests/, scripts/, memfn/tests:
0 hits for a numeric compare; the only definition is memfn.h). Remaining "30 as current" statements, all in dated or
main-owned records, none live: docs/design/dfa_engine/flipcand_arch.md:285 and :652 (S24 row's `MF_SITE_ABI` 30; main's
file, the Addendum 2026-12-19 supersedes it, but the row text itself still reads 30 in the present tense), landctx_design.md
:436 ("`MF_SITE_ABI 30` on main and the kit branch", a fact-at-T), memfn/docs/arch_review_2026-11.md:111/543 and
docs/design/memfn/window_split.md:991 (G7 base values, dated gate rows). Suggest only a "(was 30, now 31 at R-55 LC-1a)"
note on flipcand_arch.md:285/652 when main next touches the file; not the lane's to edit (main's file, D146).

### HOUSE-5 (CONFIRMED; test code, small)
g2_pres_gen.c adds a third copy of the 64-bit LCG (`crnd`, ~l.746) beside `rnd` (l.151) and `rnd2` (l.163), each a
separate state with the same constant pair. The separation is deliberate (the comment says the streams never move
existing sites) but the step could be one `lcg_draw(uint64_t *st, unsigned n)` taking the state. Effort: XS.

### HOUSE-6 (sub-part b; design, informational, no defect)
General form check. The widened entry is NOT a special case of the window statement: a member is a term list (offsets
-w..0), while the run is a window span with `start` -w, which IS the existing general facility
(window_check.c's `start >= -MF_MAX_BACK`, wf `WF_LO`), now admitted on the presence run with the L = `len` + `start`
re-base. Both spellings meet in ONE reader (kit_pres_ctx/kit_ctx), so the context fact is stated in two vocabularies
but read once, as the design says; the cost is the two spellings in pres_member_ctx vs pres_run_check (offset/need/table
rules enforced per-term in one and per-span in the other: the run's set/table/core rules at span indexes 0..w-1 are the
shared pres_run_check lines ~l.620-638). Unlocks as the design lists: LC-1b's pc table (filter checks), R-55 unit 4
(pcrec states a context); each trigger is later work and no code here reads a context (kit_ctx.exact has no reader;
kit_pres_landmark/ofs_fn_decide ask unread, ruled D77 at LC-0). Nothing in the subject is built ahead of a measured
need beyond the ruled unit, except the PCTX FORMAT text in trace_format.md with no writer (design-ruled; format only).

## PROBED-AND-HELD
- Shifts/integer types: `ctx_exact >> w` and `>> -w->start` operate on a promoted int with w <= MF_MAX_BACK (8): defined;
  `(int32_t)w->len + w->start` cannot overflow (len uint16); `-(int64_t)sp->start` in kit_pres_ctx safe for any start;
  start < -MF_MAX_BACK refused before `-start` is used. Reading only: no probe compiles (0 of 100 used); witnesses
  considered w = 0, 1, 8, 9, nterm = 0.
- Check order in pres_run_check (start > 0, start < -MAX_BACK, own length, len cap, ctx_exact bits) each with a message
  naming its field; no clamp in kit_pres_ctx (w retained, sets NULL, exact 0 on bypass), comment matches code.
- kit.h / memfn.h / compose.c / presence.c comments checked against code: ctx_exact bit convention (bit i = offset -(i+1))
  identical in memfn.h, kit.h, integration.md, trace_format.md. No side effects in the new predicates.
- No table-as-if-chain: pres_member_ctx's per-term clauses are independent facts, not a dispatch.
- memfn.h comment on `nterm` (1..MF_MAX_TERM) still true; the removed `nterm != 1` refusal is covered by
  pres_member_ctx + pred_kinds ordering (pres_member_ctx reads term[<=7] only after the w bound).

## End
CRITIC COMPLETE
