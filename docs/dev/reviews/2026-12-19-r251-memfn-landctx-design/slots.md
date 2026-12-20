# r251 memfn-landctx-design — lens slots

## Findings

### Census (written BEFORE reading the subject's answer (3) / "THE READERS RAISED"; review tree 6c2473822)

Readers of a pspans entry's MEMBER term (`term[0]`, `nterm`, `offset`, `omin`, `member_order`):
- K1 memfn/src/presence.c:66-77 `one_byte`/`member_key` (term[0].set, member_order) -> P3 pick; :266-274, :292 (P4 mass), :323 (landmark mass) read `s->pspans[best].term[0].set` DIRECTLY (not via one_byte).
- K2 memfn/src/finder.c:833-860 fd_pres per-span loop (sp->need, kit_pos_count(sp->term[0].set) for q.members); :930 coverage rule `kit_pos_first(s->pspans[i].term[0].set)`; :938-948 MFTRACE FD slot=PRES record (sp->term[0].set count).
- K3 memfn/src/compose.c:654-690 kit_presence_check member branch (nterm==1, omin>=0, term[0].offset==0, kind SET, one member, member_order); :696-704 part_is_byte, :706-709 span_byte (term[0].set) read by pres_layout_check :741-756.
- K4 memfn/src/finder.c:630 fd_scope (npspan/pspans presence only).
- P1 src/gen/emit_dfa.c:1614-1618 req_pres_byte (THE pcrec entry-byte accessor; readers :1388-1389 req_set_rest_members, :1717 gate, :10100, :10254 req_landmark_k maxoff[byte], :10293, :12783-12785, :12852-12854 pick shadow).
- P2 src/gen/memfn_sites.c:690-693 pcrec_memfn_pres_kind (nalt/nterm classifier); readers emit_dfa.c:1617,:1626, memfn_sites.c:831.
- P3 src/gen/emit_dfa.c:1723 `s->pspans[head].need` (direct field read).
- P4 src/gen/memfn_sites.c:818-838 MFPRES record (kind, runlen=alts[0].spans[0].len, pspans[0].need).
- P5 src/gen/memfn_sites.c:880-889 MFWSTMT record (pspans[p].alts: start, len, core_lo, core_len, set[j] for every part incl. the presence run).

Readers of the RUN's span (`alts[0].spans[0]`: start, len, set[], table_ref, core*):
- R1 memfn/src/presence.c:88-98 kit_pres_run / kit_pres_run_span (THE kit recognizer + span accessor).
- R2 memfn/src/presence.c:100-111 kit_run_floor (run's omin -> `max(0, lo+omin)` text); callers precheck.c:346 run_line, generic.c:316.
- R3 memfn/src/presence.c:255-333 kit_pres_picks: kit_run_decide over rs (len, set[j] via kit_wspan_at), scan mass rs->set[rr.scan], P2 lead kit_pos_count(rs->set[rr.scan]), landmark h over rs->set[ext->ver_lo..ver_lo+ver_len).
- R4 memfn/src/finder.c:814-815, :878-889 (kit_run_decide over rs, rs->len; scan-less reply {0,0,0,rs->len}), :918-924 coverage over rs->set[cls->run.ver_lo..].
- R5 memfn/src/compose.c:583-621 pres_run_check (start==0, len 2..MF_WSPAN_POS, verify NO, core STATED lo 0 len==len, table_ref 0, set nonempty).
- R6 memfn/src/window_parts.c:83-102 wf_parts_check (run presence); :124-200+ run_part_terms (run->set[a..b), term offset = j, plan_pos = scan - a, run_rank from set[a]).
- R7 memfn/src/precheck.c:83 run_part (term offset < 0 -> declines); :271-273 run_comment reads kit_pres_run_span(s,run)->len.
- R8 memfn/src/formhash.c:642-643 (kit-internal builder of a one-entry pspans, form-hash canonical site).
Readers of the run's REPLY indices (mf_class.run scan/ver_lo/ver_len, which are positions OF the run span):
- C1 src/gen/emit_dfa.c:8513-8528 ofs_test_verifies_run (base + rr->scan, i in [ver_lo, ver_lo+ver_len) indexed into pcrec's OWN ReqRun r->pos[i]).
- C2 src/gen/emit_dfa.c:17903-17908 req_run_at (returns cls->run.scan as a run offset).
- C3 src/gen/emit_dfa.c:1735-1738 trace "whole-run": ver_lo==0 && ver_len==whole_len (pcrec's own run length).
- C4 src/gen/emit_dfa.c:1757 struct MemfnPre pre->run = cls->run (the run part's note).
- C5 memfn/src/window_parts.c run_part_terms (ver_lo/ver_len/scan -> term offsets).
pcrec BUILDERS of pspans: src/gen/emit_dfa.c:1570-1606 req_pres_spans (the one constructor; omin via pcrec_run_omin), :9966 req_pres_site.
Test BUILDERS: tests/memfn/arm_fixtures.c:1674, :2820, :3437; tests/memfn/mass_check.c:289; tests/memfn/run_decide_check.c:159; memfn/tests/g2/g2_pres_gen.c:493-766 (mirrors req_pres_spans' shape; reads s.pspans[run].omin :766); memfn/tests/run_g2_pres.sh sabotages S3062 (:263), S3109 (:328) whose plant TEXT quotes `s->pspans[run].omin` and `s->pspans[head].need`.
Totals: kit 8 code sites (K1-K4, R1-R8 grouped by function: presence.c 5 functions, finder.c 2, compose.c 3, window_parts.c 2, precheck.c 2, generic.c 1, formhash.c 1); pcrec 2 classifiers/accessors + 3 direct reads + 2 trace records + 4 reply-index readers; 6 test builders + 2 sabotage texts.

### SLOTS-1 — CONFIRMED (code read; no compile) — the ROW-CONTRACT GATE is an unnamed reader of "a term below the candidate": precheck and the ofs FUNC rows will DECLINE the widened part, and the generic row renders it
- severity: design (and the trace-truth of PCTX); effort small-medium (contract cells + their gate tests); blast radius: every PC1 site's render row.
- Subject: §"The render at the scalar layer" lines 254-255 and 269-271 name the admission predicates to widen (`single_byte`, `byte_landmark`, `ofs_fn_applies`' derived scope, precheck.c `run_part`) and nothing else; (3) and the KR-1b row (line 345) name no contract.
- Code: the kit's one selection walk declines a row BEFORE its predicate when a stated field's class is outside the row's `serves` (memfn/src/gate.c:13-24, rule R2). The class of a site's parts is gate.c:311-317 `pred_dir` / :395-407 `cl_preds`: any term at offset < 0 makes the site CL_BACK. The contracts serve NONNEG only: memfn/src/precheck.c:440 PRECHECK_SERVES `[FLD_preds] = CM(NONNEG)` (every precheck row, incl. `precheck_assign_byte`), memfn/src/ofsskip.c:1002 `[FLD_pred] = CM(NONNEG)` (the FUNC body rows `fn-memchr`/`fn-pair`/`fn-every-pos`), and precheck.c:458-462 `[FLD_floor] = 0` whose comment states "a run part's function reads nothing below `pos`". The site the walk classifies is the PREPARED copy (compose.c:1193 `window_route` -> `wf_parts_prepare` writes the parts, THEN :1209 `select_arm`), i.e. exactly where the design writes the context terms (line 251-253).
- Failure: built as written (predicates widened, contracts not), every PC1 landmark site is declined by both precheck rows and falls to `generic` (memfn/src/generic.c:159-165 renders `cand >= d` for a negative term, so the ANSWER likely holds), but the bytes are not the design's shape and PCTX records `row=PC1 render=precheck_assign_byte` for a text another row wrote (the design's own `pctx-trace-lies` class, by construction). The gate is the kit's ONE home for "which shapes a row admits"; the design routes the question through the predicates only.
- Fix shape: name gate.c's CL_BACK class and the three contract cells (precheck.c:440, :458, ofsskip.c:1002) as readers in (3)/KR-1b, widened in the same commit as the predicates (the contract and predicate must name the same sites, precheck.c:416-419's own rule), with a gate witness.

### SLOTS-2 — SUSPECTED — two homes decide "is this context checked": the `pc` row (PC1 conditions on "the render row admits it") and the render-row walk (whose admission reads the terms PC1 causes to be written); the design states no order
- severity: design; effort small (state the order and one owner); blast radius: PC1/PC2 truth and PCTX `checked`.
- Subject: line 55-57 (PC1: "... and the render row admits it"), line 251-253 (`wf_parts_prepare` writes the context terms "under PC1"), line 267-268 ("Under `--memfn=no-precheck-assign-byte` the generic row renders the site and PC1 does not hold"), line 273-274 ("Not rendered ...: the generic row").
- Code: the order today is parts first, row second (memfn/src/compose.c:1193 then :1209; ask path :1087 then :1114). So the render row is not known when `wf_parts_prepare` runs, and once the terms are written the row's admission reads them (precheck.c:59-65 `single_byte`, :79 `run_part`, plus SLOTS-1's gate). If PC1 is decided first, `no-precheck-assign-byte` sends the widened part to `generic`, which DOES test negative terms (generic.c:159-165), contradicting line 268 and 273 ("PC1 does not hold", "not rendered"); if the row is decided first, PC1 cannot write the terms the row's admission is supposed to see.
- What would confirm: the design names which home owns "checked" and the evaluation order (e.g. PC1 reads a row-independent fact and every admitting row renders the chain, generic included; or a second selection pass), and PCTX's `render` column says how a generic render is recorded.

### SLOTS-3 — SUSPECTED — "which entry is the LANDMARK" gets a third home: the `pc` row and `wf_parts_prepare` must map a PART (`preds[ret_pred]`) back to a presence ENTRY, a map that today lives only inside a check
- severity: maintenance/design; effort small; blast radius: PC1's landmark condition, the member landmark render.
- Subject: line 55-56 (PC1 "the entry is the site's LANDMARK ... the head member under `precheck_assign_byte`, or the TESTED run's derived part"), line 251-253 ("writes the landmark entry's context terms into the kit's copy of the landmark part"), line 201-202 (`kit_pres_ctx(s, i, out)` is keyed by ENTRY index i).
- Code: the member landmark is not a pspans entry but a HOST-written part, `preds[0]` (`ret_pred` 0), one SET term (precheck.c:120-125 `byte_landmark`); the part<->entry correspondence is computed today only inside kit validation (memfn/src/compose.c:724-756 `pres_layout_check`: `head` from `c->pres[i].order == 0`, the run part as the one `fn_ref` part) and, separately, in finder.c:906-911 (head from `led`/`trun`/`set_pick`) and on pcrec's side (src/gen/emit_dfa.c:9983-9992 `req_pres_head`, :1757-1760 `ret_pred`). None is an accessor the render can ask. The design names no home for "the landmark part's entry"; the natural build re-derives it a fourth time in `wf_parts_prepare`.
- What would confirm: the design names the one function answering (site, class) -> landmark entry index (and its part), read by PC1, `wf_parts_prepare` and PCTX, with `pres_layout_check` reading it too.

### SLOTS-4 — SUSPECTED — the read-bound for a term below the candidate already has writers; the design adds a third beside them instead of naming the shared one
- severity: maintenance; effort small; blast radius: every negative-offset render.
- Subject: line 89-90 and 249-251 ("ONE writer of the check text: ofsskip.c's `verify_chain` ..., extended to put `cand >= w &&` in front").
- Code: memfn/src/generic.c:155-166 `pred_test` already writes, per negative term, `cand >= d` (or `cand >= FL + d` with a floor); memfn/src/pffind.c:224-226 holds a context-stop FIND to `floor == lo`; the window family classes a span at negative `start` (gate.c:592-603 CM(BACK)) and marks a below-candidate plan MF_SPAN_CONTEXT under "each is core: a read outside the subject fails its term, the one rule the rows render" (window_legacy.c:217-220, memfn.h:589-597). So "a CORE read below the candidate fails when c < d" is already one RULE with several renderings; `verify_chain` becomes another. The design's "one verify-chain writer" (G4, line 131) is true for the chain but not for the bound.
- Also: pffind's existing rule bounds a below-candidate read by `lo` (floor == lo), the design's by 0 (line 221-224, §14.7 default). Both readings of §14.7 exist after the build; the design does not say why the presence check is the one that reads below `lo` while a context-stop FIND may not.
- What would confirm: the design names the one bound helper (generic's spelling or a shared kit function) that both `generic` and `verify_chain` call, or argues why `verify_chain`'s `cand >= w` (one compare for a contiguous chain) is a different rule.

### SLOTS-5 — SUSPECTED — the existing span-at-signed-start statement (mf_wspan: start, CORE) is the family's one primitive and already carries D168's "includes-absent" cell; Q-1's TERM spelling for members cannot, so it narrows the home the named future reader needs
- severity: design; effort medium (if adopted) / doc (if argued); blast radius: the member spelling, [CTX-FACTS-NEG].
- Subject: line 41-47 (member in TERMS, run in SPAN), Q-1 line 373-375 ("A uniform window spelling for members would rewrite every member reader on both sides for no new fact"); line 91 ("Every context position is CORE").
- Records: D168 (decisions.md at the freeze, the Decision bullet) defines a context record as {set, includes-absent, exact}; D168 addendum 4 keeps the absent cell out of the item "until a reader needs them" and parks the width-1 negative lookbehind's complement (where ABSENT HOLDS: `(?<!x)` at c = 0) on [CTX-FACTS-NEG]. In the kit the absent fact already has a spelling: a position OUTSIDE a span's CORE may lie off the subject (memfn.h:613-617 THE CORE RULE; core_lo/core_len, memfn.h:703). An `mf_term` has no such cell (generic.c:159-165: a negative term ALWAYS fails off the subject).
- So the sibling family (presence member context, presence run context, R-53's k-position find, the window site's negative-start spans, MF_SPAN_CONTEXT stops) has one primitive with every D168 cell: the wspan. The design spells the run in it and the member outside it, and adds `ctx_exact` on `mf_pred` (a per-entry bitmask) rather than beside the per-position sets it qualifies. Q-1's "no new fact" holds only while [CTX-FACTS-NEG] is unbuilt; its first context with an absent cell would need a THIRD spelling for members (or the rewrite Q-1 declines).
- What would confirm: the design states the general form (a signed-start span with core and a per-position exact mark), names [CTX-FACTS-NEG]'s absent cell as an unlock with a trigger, and argues Q-1 against it.

### SLOTS-6 — SUSPECTED — the `pc` table is added beside the incumbent per-span presence decision table (finder.c's PRES slot) without the design arguing the split
- severity: design/doc; effort small (an argument, or a slot); blast radius: kit table count, trace records.
- Subject: line 53-58 and 234-236 ("a new kit table `pc` ... a `kit_table` walked by `kit_walk`, as finder.c's ... are").
- Code: the kit already has ONE first-match table deciding per presence span how it is rendered (memfn/src/finder.c:730-760 header, :805-950 `fd_pres`: slot FD_PRES, rows P0 P2 P3 P4 P9, per-span facts `fd_x`, deny per row, its own MFTRACE FD slot=PRES record per span, :935-948). A per-entry "check the context or not" choice keyed on the same entry, the same art denies and the same landmark facts is shaped like another slot of that table (fd_table is multi-slot). There may be a good reason (PRES links are PROVEN facts on the OFF layer, finder.c:767-768, and the firewall keeps the context out of them), but the design does not name the incumbent nor state that reason.
- What would confirm: one sentence in "The CHOICE table" naming fd PRES as the incumbent and why a filter choice must not be a slot there (or making it one).

### SLOTS-7 — SUSPECTED — PCTX is a new record kind beside three per-span presence records; the design states the join but not why no existing record carries it
- severity: maintenance/doc; effort small; blast radius: trace_format.md, C10/census readers.
- Subject: line 95-101 (new `MFTRACE PCTX ... entry=I` record; pcrec's MFPRES append; "the two join on (site, entry)").
- Code: per presence span today: kit `MFTRACE FD ... slot=PRES pred=<i>` (finder.c:935-948, define only), pcrec `MFROUTED PRE kind row` per span (memfn_sites.c:896-930) and `MFPRES` per site (memfn_sites.c:818-838), and `MFTRACE run_part_terms` per derived part (window_parts.c:132, :218). The standard SEL/ROW/END table=pc records the design also writes already name the chosen row. PCTX's `w/exact/bits/checked/render` are new facts, but `entry`, `kind`, `role` restate FD PRES's `pred=`/run fields.
- What would confirm: the design either appends its fields to the FD slot=PRES record (one record per span) or says why a separate kind is needed.

### SLOTS-8 — CONFIRMED (code read) — two pcrec trace readers of the RUN span are not routed and change meaning on a widened run
- severity: doc/maintenance (trace only, no artifact byte); effort small; blast radius: C10 presence fixtures, the cover-cap sweep's mover prediction.
- Subject: line 203 ("pcrec's side (2b) is already raised"), line 100 and 346 (MFPRES append at unit 4: `ctx_w`, `ctx_cut`, `ctx_exact`, `omin`).
- Code: src/gen/memfn_sites.c:831 MFPRES's `runlen` reads `p->alts[0].spans[0].len` directly, so a widened run prints w + L in the existing column (the design appends `ctx_w` but leaves `runlen`'s meaning silently changed; C10's presence fixtures, tests/memfn/c10_presence.tsv, pin it). src/gen/memfn_sites.c:880-889 `stmt_record` prints every pspans part's alternatives as `MFWSTMT ... part<I>` with `start`/`len`/sets, read by the cover-cap sweep's mover prediction (memfn_sites.c:842-852): a widened run adds `start` -w lines to a record whose reader predicts COVER movers. pcrec's raised accessor (`req_pres_byte`, emit_dfa.c:1614-1618, still `term[0]` today and documented as the one site to change) covers the member BYTE only, not these.
- Fix shape: unit 4 (or the design's note to main) names both records: `runlen` = L (own positions) with `ctx_w` beside it, and MFWSTMT's presence parts either own-positions or flagged.

### SLOTS-9 — SUSPECTED — two unlock triggers name quantities no planned record or run produces, so they cannot fire as written
- severity: design; effort small; blast radius: U-b, KR-2.
- Subject: units table line 347 (KR-2 trigger: "unit 4's representative cells showing the chain's own cost per rejected hit above the restart it replaces") and line 349 (U-b: "(b)1 data: an entry the admission declines whose context-weighted mass would admit it").
- U-b: the landmark admission ignores context by the firewall (line 242-243), PCTX carries no admission field and no mass (line 97-98), and (b)1's verdict reads whole-cell instructions/cycles. Nothing in KR-1b or unit 4 computes "context-weighted mass" for a declined entry, so no run can show the trigger. KR-2: the frozen verdict rule (flipcand) yields per-cell totals; "the chain's own cost per rejected hit" needs a decomposition the evidence plan (line 280-285) does not schedule. U-a's trigger is a census nobody is scheduled to run (fine as a trigger only if it names who runs it when). U-c's (the owner's SIMD lever) can fire.
- What would confirm: each trigger names the record/column or run that produces its number (e.g. PCTX gains the entry's hit mass with and without the context; the kit card's ALL-HOLD column reports cost per rejected hit).

### SLOTS-10 — SUSPECTED (low) — D198's revisit trigger fires on this design and is not cited
- severity: doc; effort trivial.
- Subject: line 45-51 (exact/hull mark carried to the kit), READS line 20 lists D198 but the body never cites it.
- Record: D198 (the freeze) "The hull and its N stay off the cover path until a reader offers the kit exact plus hull positions"; "Revisit when: ... a reader of exact-plus-hull positions is proposed (N's trigger)". R-55's context statement is the first host statement of exact plus hull positions to the kit. The design should say whether D198's N (the hull's length bound) applies (it uses MF_MAX_BACK = 8 instead) and record the trigger as answered.

## PROBED-AND-HELD

- H1 Census vs design (3): `kit_pres_run_span` callers = 4 (finder.c:815, presence.c:261, precheck.c:273, window_parts.c:143) — design's count holds. Kit reads of a pspans member's `term[0]` = 10 (presence.c 5: :76 via one_byte/member_key, :270, :274, :292, :323; finder.c 3: :858, :930, :947; compose.c `span_byte` :708 at 2 calls :742/:755) plus the validator — design's count holds.
- H2 Run recognizers (kit `kit_pres_run` presence.c:88-93; pcrec `pcrec_memfn_pres_kind` memfn_sites.c:690-693 via `req_pres_run` emit_dfa.c:1623-1628): LAYOUT-based (last, nalt 1, nterm 0); a widened member (nalt 0, nterm w+1) is never a run and a widened run keeps the layout — holds.
- H3 pcrec readers of the run REPLY (`mf_class.run` scan/ver_lo/ver_len): ofs_test_verifies_run emit_dfa.c:8513-8528, req_run_at :17903-17908, the run-tests trace :1735-1738, MemfnPre :1757. All index pcrec's OWN run (`ReqRun.pos`, `whole_len`); with the own-positions `kit_pres_run_span` and the firewall (no context in `mf_class.run`) they stay own-relative — holds, no routing needed.
- H4 `kit_run_floor` (presence.c:100-111; callers precheck.c:346, generic.c:316) reads `omin` only; the design keeps omin's meaning for span index w — holds.
- H5 `pres_layout_check` (compose.c:724-765) and the coverage rule (finder.c:918-934) reach member bytes via `span_byte`/`term[0]` and run positions via the run span — both covered by the two accessors.
- H6 Exactness mark home: no exact/hull field exists in memfn.h, kit.h or mf_wspan (grep `exact|hull`); pcrec's hull lives in src/facts/desc.c:16-123 (pcrec-side, not the seam). `ctx_exact` is not a duplicate of a kit home (SLOTS-5 questions its PLACEMENT, not its existence).
- H7 `MF_SPAN_CONTEXT` (memfn.h:588-601) is the RENDERER INTERFACE's class, written by translate/G2, refused from a host (compose.c:654-663, "BOUNDED and CONTEXT are reserved"): the design correctly does not reuse it for a host statement; it is a sibling for the render rule only (SLOTS-4).
- H8 generic.c renders negative-offset terms with a `cand >= d` bound (generic.c:155-166), so a widened part that falls to the generic row (SLOTS-1/2) keeps reads inside [0, n): the answer-risk of SLOTS-1 is low; the finding is about homes and trace truth.
- H9 Builders: pcrec has ONE (emit_dfa.c:1570-1606 `req_pres_spans`, via :9966); kit-internal one (formhash.c:609-650, MF_FH_RUNPART, unwidened); test builders 6 (arm_fixtures.c:1674/:2820/:3437, mass_check.c:289, run_decide_check.c:159, g2_pres_gen.c:493-766). None reads a context; all stay valid with `ctx_exact` zero-initialized only if each zeroes its struct (not checked per builder: SUSPECTED-free, noted).
- Probes: code reading only; 0 pcrec compiles, 0 gcc builds used of the 60 budget. Witness length: n/a (no subject run).

## End
CRITIC COMPLETE
