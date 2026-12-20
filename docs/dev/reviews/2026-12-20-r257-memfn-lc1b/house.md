# house findings

## Findings

### house-1 CONFIRMED (by grep, no run needed) | maintenance | S effort | blast: kit only
The scalar-BODY set is spelled twice, in two vocabularies. presence.c:457-461 `pc_body_scalar` names
"fn-memchr"/"fn-pair"/"fn-every-pos" by strcmp on the row-id string; ofsskip.c:870-871 (the P4 assertion)
names memchr_body/pair_body/every_pos_body by render-function pointer. Neither derives from the other and neither
from a row flag: fn_rows[] (ofsskip.c:531-539) has an `ff` column (FF_NONE/FF_PAIR/FF_LIBC) but no "scalar,
checks its candidate" bit. The assertion is described as "P4 AS A CHECKED FACT", but it only checks the table
against a second hand list, so a new scalar BODY row needs both edits. Fail-safe direction: a forgotten
pc_body_scalar edit gives PC2 (safe); a forgotten assertion edit gives a kit_fail at define (loud). The class is
"one home per question". Fix shape: a `scalar` flag on fn_row, or a contract-pointer list in ofsskip.c, with
both sites reading it. Siblings: only these 2 (grep 'fn-memchr' memfn/src/*.c).
Related: kit_pc_ask takes `const char *body` although its one real caller holds `body->ct`
(ofsskip.c:863, `body->ct->row`), which forces strcmp. The render side already uses the contract pointer
(presence.c:567-568, `kit_arm_contract(k) == render->ct`), and `pc.body` is then recovered by strcmp
(presence.c:572-573). Two spellings of one lookup in 8 lines. (The precheck.c/compose.c callers pass NULL.)

### house-2 CONFIRMED | maintenance | S | kit only
`why` is re-derived after the walk by a hand ternary chain (presence.c:575-579: deny, render, body, rung)
that restates pc1_holds's conjunction (presence.c:466) term by term, in the same order. The deny test is a
second copy of kit_walk's own deny test (`kit_opt_denied(s->opts, pc_rows[0].opt)`, hard-wired to row 0). A
third PC1 condition (P5) must be added in 3 places: pc1_holds, this chain, and the `KIT_PCW_*` enum
(kit.h:266) plus pc_why_name (compose.c:1252) plus trace_format.md; the compiler will not point at the chain.
House shape (how sibling tables name a decline): the gate's verdict. Fix shape: one `static int pc1_why(const pc_in *)`
returning the KIT_PCW_* code, with pc1_holds defined as `pc1_why(x) == KIT_PCW_NONE` (single home), and
the deny read from the walk's result rather than re-asked. Note `x.render` is also strcmp'd twice
(see house-3).

### house-3 CONFIRMED | maintenance | S | kit only
`pc_render_keeps` (presence.c:452-455) names two arm rows by string ("precheck_assign_byte",
"precheck_assign"). The kept-landmark fact already has homes: precheck.c byte_landmark / the render rows'
`[FLD_floor] = 0` cells that the comment at presence.c:477 itself calls "THE FLOOR's one home"; the arms table
(compose.c:50) holds the contract pointers. A renamed row silently turns PC1 off for that render (PC2 `why=render`)
and is caught only by G2's reach/identity gates, not by the compiler. Siblings: arms are named by string in 4
other places (grep -c '"precheck_assign' memfn/src/*.c: 3 files), but every one is a contract-name declaration, not a
decision, so this is the only decision ladder on arm names. Fix shape: an `arm`-row flag (`keeps_landmark`)
or compare `render->ct` against the two `precheck_assign*_ct` pointers (they are file-static in precheck.c:569,586,
so export them or a predicate).

### house-4 CONFIRMED (a copy, house-normal) | maintenance | S | kit only
PC_SERVES (presence.c:481-499) is a full hand copy of the field enum (53 lines of `[FLD_x] = MF_ANY`). A new
FLD_ entry unlisted here DECLINES both pc rows wherever stated (the walk then fails with "no `pc` row serves
the site"). This is the house's norm, not a deviation: finder.c FD_SERVES_COMMON, window.h WF_SERVES_FRAME/REST/
LEGACY, ofsskip.c FN_BODY_SERVES and MF_SERVES_WINDOW_TODAY are the same hand copies (grep -n '_SERVES' memfn/src:
8 macro homes, now 9). finder.c:151-155 states that the failure is "loud in G2". So pc is the Nth copy, with no
extra loudness mechanism. A designated-initializer table cannot default-fill, so the
general fix is a `MF_SERVES_ALL` macro or a field-list X-macro over fields.def (the file the enum is built from,
kit.h:73), one home for every table's ANY cells. Not a pc-local fault; named so it is counted.
Unverified: whether G2 pctx would go red on a missed field (it would at the first site that states the field and
reaches pc; a field stated only by window sites would not reach pc at all) - SUSPECTED loudness gap.

### house-5 CONFIRMED | maintenance | S | kit only
PCTX `role` (compose.c:1264-1266) is a second derivation of a class fact that has a home: the link order
FD_ORDER_HEAD/RUN/REST (finder.c:386, set at finder.c:931-937) and kit_pres_head (presence.c:161-163), which
test `order == 0` too. pc_trace spells the mapping with bare literals `pl->order == 0` ("lead") where FD_ORDER_HEAD
exists (the enum is file-static in finder.c, so the literal is the reachable spelling; compose.c:805 already uses
the literal `order != 2`: pre-existing sibling). Role is also computed on every entry of every site in trace builds
only (#ifdef MF_TRACE), so it moves no emitted byte; the cost is drift: the order enum changing would silently mislabel
`role` in a trace that G2's join compares. Fix shape: export FD_ORDER_* in kit.h (3 literal sites become named).

### house-6 SUSPECTED | design/maintenance | S | kit only
precheck.c:283-285: the member landmark's ask is gated by `byte_landmark(s)` at the define while the run landmark's
is in ofs_fn_decide, and the close (compose.c:1291) catches the rest. Three asker sites each carrying a
different precondition for one population ("asked exactly once", enforced only by the `decided` guard that
kit_fail's at kit_pc_ask:553). The guard makes a double ask loud, but the population is not a single predicate
(kit_pc_asks is the one home, and each site additionally narrows it by its own test). Confirm: grep -n 'kit_pc_ask(' shows 3 call sites.
This is the design's chosen shape (ASK at the first point where the last input is fixed), so propose no change;
named only because a fourth render row that keeps a landmark must add a fourth ask site.

## PROBED-AND-HELD
- Table shape: `pc` is a true first-match kit_table (rows, contract, opt column, walked by kit_walk; presence.c:517-528),
  with pc_row_contract mirroring fn/fd/rc. HELD.
- P4 fail-safe: a new non-scalar BODY row defaults to PC2 on both homes (pc_body_scalar false, assertion refuses). HELD.
- Superlinear: kit_pc_ask loops are bounded by constants (kit_arm_contract/fn_row_contract row counts; w <= MF_MAX_BACK=8
  at presence.c:556, one 32-byte alloc per w). pc_trace (compose.c:1257-1286) is O(npspan * 8), npspan the host's span
  count, linear. Emitted PC1 loops: precheck.c:350-366 is O(hits * w), w<=8, each hit resumes at hit+1, so linear in n,
  not superlinear. kit_ctx_chain (ofsskip.c:220-230) O(w). None superlinear in a user size.
- G2 tooling cores: run_g2_pctx.sh default JOBS=6 passes, each pass compiles with `&` inside (line 82, wait line 84);
  plants run G2PC_PLANT_JOBS=3 (default) x hardcoded `JOBS=11` (line 309) = 33 concurrent pass jobs, and
  G2PC_JOBS does not govern them (mild finding: the documented knob does not reach plant mode; this box has 10 cpus).
  run_pctx_card.sh JOBS default 8 (line 35), env name `JOBS` unscoped. Neither takes the boxlock or sets nice; run_g2.sh
  siblings default to online CPUs, so this is house-normal. I did not time a run (a plain `kit.sh g2` is ~1 min per COMMON).
  Repeated/long use saturates the cores for the run; wrap in scripts/boxqueue/boxlock per the root CLAUDE.md.

## SIBLING OF A FAMILY
`pc` is the 5th hand pass in reach_print (gate.c:907-914: arms, rc, fn, fd, pc), and the fifth declared table walked
by kit_walk outside the hand chain's first four; the four window tables (wf_atable window_stop.c:233, wf_etable
window_frame.c:106, wf_mtable window_margin.c:77, wf_spantable window_span.c:160) are walked by kit_walk and never
reach reach_print: that population is ARV-8's. architecture.md register row 46 already states: LC-1b adds the fifth
pass (ruled, trigger kept); a sixth pass makes the next table carry ARV-8 instead (trigger iii). Cost of a fifth hand
pass now: one ternary arm in the chain (gate.c:911-914) + the loop bound `pass < 5` (gate.c:908), both literal; the loop
bound is a bare 5 that a sixth table must remember, and a missing pass is SILENT (the table's rows never print REACH
lines, which rows.tsv would catch only for tables it lists). So the cost is 2 literals + the rows.tsv row; compliant with
row 46's ruling, at the threshold. Not a finding; the next table is the trigger.

## GENERAL FORM + UNLOCKS
General form (design "General form and unlocks"): a context is a signed-start span (start -w, a set per position, a core,
a per-position EXACT/HULL mark); pc is the CHOICE table over "check the stated span or skip it", whose first form has no
narrowing. What the code builds toward it: one accessor `kit_pres_ctx` returning the span view for both spellings
(member terms, run span) and one chain writer `kit_ctx_chain` that both renders call (precheck.c:363, ofsskip.c:269):
that part is a genuine single home (grep: 2 callers, 1 definition). Unlocks and triggers per the design: (i)
[CTX-FACTS-NEG]'s absent cell, trigger: [CTX-FACTS-NEG] unparked or a negative-member census; then members move to span spelling
and only kit_pres_ctx + builder + validator change, which holds in code (all readers go through kit_pres_ctx; pc_trace
and kit_pc_ask both call it); (ii) D198's N trigger (exact + hull) FIRES, not answered (Q-8); the code checks every
position to MF_MAX_BACK as a FILTER only, no narrowing. Caveat to the general form: kit_ctx_chain's bound is
`cand >= w` assuming every position is CORE (ofsskip.c:213-218); an absent cell breaks that, so the unlock edits
kit_ctx_chain too, not "no other reader" (it is the second reader after kit_pres_ctx). SUSPECTED design note, not a defect.

## End
CRITIC COMPLETE house
