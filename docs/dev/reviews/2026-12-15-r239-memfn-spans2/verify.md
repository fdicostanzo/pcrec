# verify: r239 memfn-spans2

## V1: FIRSTUNIT-1

Verdict: PARTLY. The code claim HOLDS for STAY vs unbounded EDGE (and VMSPAN at stride 1 up to one hook); it is overstated for VMSTRIDE and counted EDGE, which existing mf_site fields already discriminate.

Read at T:
- src/gen/memfn_sites.def:67-74: STAY, EDGE, VMSPAN, VMSTRIDE each `MF_OP_SKIP, DELEG_H(MF_H_ADVANCE), MF_TK_SET, DELEG_LOOP, MF_USE_POSITION, DELEG_ENTRY_NONE`. Identical.
- memfn_sites.c:492-505 `pcrec_memfn_site`: writes abi, ret_pred, span_hi, cand_ppm_hi, pred.plan_hint, `s->policy = pcrec_deleg_sites[id].budget == DELEG_LOOP ? MF_P_INLOOP : 0u`, denies, opts. The only row-dependent field is policy, and it is equal for all four (DELEG_LOOP).
- memfn_sites.c:1058-1092 `pcrec_memfn_advance_site`: writes body, form, op, handoff, reverse, empty, use, `span_hi = a->span`, `count_by_caller = a->count != NULL`, pred.nterm = stride, the terms' sets. It writes no `site_kind` (grep `site_kind =` over src: only known.c:672 REPORT, emit_dfa.c:7869 and 9915). No DelegSite id goes into mf_site. `pcrec_memfn_emit` (memfn_sites.c:978-991) takes `id` but passes it only to `deleg_check` and (trace) `routed_record`. `mf_emit(art, s, h, &ps.s, NULL, ...)` receives no id.
- emit_dfa.c:10519-10531 `stay_advance`: stride 1, span MF_SPAN_UNBOUNDED, no count, no subject. emit_dfa.c:14317-14330 `edge_advance`: `.count = span < 0 ? NULL : "scan_run_length"`, `.span = span < 0 ? MF_SPAN_UNBOUNDED : span`. So with span < 0 the stated facts equal STAY's. They differ only in the set contents and hook texts (`more`).
- emit_vm.c:4956 `vm_span_advance`: `.subject = "subject"`. emit_vm.c:4991 `id = stride == 1 ? DELEG_VMSPAN : DELEG_VMSTRIDE`.

Where the claim fails ("the kit cannot tell the STAY site from EDGE/VMSPAN/VMSTRIDE"):
- VMSTRIDE has `pred.nterm = stride > 1`. A stride-1 site is told apart by an existing field.
- A COUNTED edge (span >= 0) has `count_by_caller = 1` and a bounded `span_hi`, which are existing fields.
- VMSPAN at stride 1 differs from STAY only in the hook `h->s` ("subject"). That is a hook, not a stated fact. No field discriminates it.
- STAY vs UNBOUNDED EDGE: no field at all discriminates them (the same policy, site_kind 0 UNSTATED, op/handoff/form/use/span/count/nterm).
So the scoping gap is real for STAY vs unbounded EDGE (and VMSPAN stride 1 unless the row reads a hook). It is not real for VMSTRIDE or counted EDGE.

select_arm / fd_find: compose.c:176-214. `select_arm` returns early only for `s->site_kind == MF_SK_REPORT` (196). Otherwise it calls `fd_find(art, s, def, NULL, E_STMT, ...)` (200) for every site. It has 4 callers (compose.c 228, 246, 1114, 1209). finder.c:683-689 `fd_find`: `if (!st && !(fd_scope(s) & (1 << FD_FIND))) return FD_NO_ROW;`. fd_scope (finder.c:626-632) admits only `MF_OP_FIND && MF_FORM_STMT && !reverse && nterm == 1`, or ALL_PRESENT with pspans. HOLDS: fd_find runs for every non-REPORT site, and fd_scope is the only filter.

The consequence ("would also run at EDGE/VMSPAN") follows by construction only if the widened K2 admits on op/handoff alone. That is a design choice. The facts above show that for STAY vs unbounded EDGE no existing field lets it do otherwise.

## V2: RULING-1 / FIRSTUNIT-2 (and FIXCHECK F6 "WHATEVER DIS-2 rules")

Verdict: HOLDS on (a) and (c). (b) HOLDS, with one nuance: flipcand states the difference by implication, not as an explicit denial of a reply.

(a) Code at T:
- memfn_sites.c:985-991: `#ifdef PCREC_CAND_TRACE ... mf_emit(art, s, h, &ps.s, NULL, r); routed_record(id, s, r->row); #else kit_check(cx, art, mf_emit(art, s, h, &ps.s, NULL, NULL)); #endif`. No reply outside the trace build. HOLDS.
- emit_dfa.c:14861-14863: `const char *stay_tag = ...; for (int k = 0; k < f->nskip; k++) emit_stay_table(f->cx, c, p, stay_tag, f->skip[k], f->d);`. No condition other than nskip. HOLDS.
- Order: emit_unanchored (fn at 15418) calls `emit_machine_tables(c, &fwd)` 15528 and `rev` 15529, then `unanch_scan(...)` 15531, which calls `emit_scan_loop` 15311. Same at 16381/16382, 16554-16557 then 16596, and 16654 then 16674. Tables precede the scan loop. HOLDS.

(b) The flipcand texts:
- flipcand_arch rev 3:641 (Seams STAY), facts up: "REQ-OPEN R-54: which states the row chose (pcrec emits each chosen state's stay table, entry guard and accept store, and its form-time check (b) reads the chosen list)". New calls: "none new (gen states facts; the kit renders)".
- H12 (722-724): "pcrec's consumer of R-54's reply: the stay tables, the entry guards and the accept stores per chosen state, the form-time check (b) ... and the 4-state cap's readers (`skip[4]`, `nskip`) once the choice is the kit's."
- flipcand_design rev 0:205 "WHAT IS FIXED on pcrec's side, whatever the DIS rulings say:", and :220 "WHAT pcrec EMITS once the choice is known, per chosen state, as today: the stay table (`emit_stay_table`), the entry guard, the accept store and the brace".
- The note's Seams STAY row (603): "AND, per SITE, `mf_result.reads_table` ... the moment any kit form does not read `stay<K>` ... so this second reply moves STAY to a define-then-use pattern WHATEVER DIS-2 rules". DIS-2's last bullet (725-726): "Independent of the reading: the per-site `reads_table` reply ... moves STAY off the one-call door".
- So flipcand holds that every chosen state's table is always emitted ("as today", "whatever the DIS rulings say") and that there is no second reply. The note holds that the emission is conditional on a per-site reply plus a define/defined. That is a different seam fact.
- Nuance: neither flipcand text discusses a kit form that does not read `stay<K>`, so the difference is by implication, not an explicit contrary sentence. `grep -n reads_table` over flipcand_arch rev 3 and flipcand_design rev 0 gives 0 hits.
- In DIS-1..5 (677-791), the only mentions are 701-703 (flipcand's facts-up quoted, not contrasted), 725 ("Independent of the reading") and 732 (H12's cap clause only). No DIS item lists the table-emission / second-reply difference. HOLDS.

(c) `grep -n reads_table spans_arch.md` gives 11, 88, 207, 564, 603, 604, 605, 725. RM-1 spans 452-490, FU-1 493-509, "What is deleted" 613-630, H-items 631-676: no hit in any of them. RM-1's UNBOUND list (RM-1 +33-34 = ~484-485) names "`pcrec_memfn_define`, `pcrec_memfn_defined`, ... `emit_machine_tables` (the table loop that reads the reply)", without the word reads_table. Its own reply (RM-1 +5) is "reads a reply UP before it writes the stay tables", i.e. the CHOICE reply. The note books the reads_table reply to no unit; its trigger is "the moment any kit form stops reading `stay<K>`" (header 11). HOLDS.

## V3: RULING-3 / FIXCHECK-1 / AGG-1 / AGG-2 / AGG-3

Verdict: HOLDS on all four code parts (a)-(d). The classification consequences (AGG-1 "second table", RULING-3's per-reading qualifier) are judgments the code does not settle. The facts they rest on are as stated.

(a) memfn.h:1407-1433, the `mf_result` fields: `form_id[48]` ("opaque; consumers never parse it"), `handle`, `moved` ("never a pcrec guard input"), `reads_table`, `includes`, `cls` (mf_class), `row[8]` ("never a selection input"). There is no list or array of states.
- memfn.h:1547: "End it: fails if a defined handle was never used (§14.0 item 1)".
- memfn_sites.c:923: `uint32_t pcrec_memfn_define(Ctx *cx, DelegSite id, const mf_site *s, const mf_hooks *h, StrBuf *file)`, one site per call. `mf_define(mf_art *, const mf_site *, ...)` (memfn.h:1572) and `mf_ask(const mf_art *, const mf_site *site, ...)` (1637) are also one site each.
- So with the existing API, B yields one mf_result per defined site, i.e. per-state results. Only a new field or call would carry a per-machine ordered list. HOLDS (FIXCHECK-1's code basis).
- Note text confirmed: RM-1 (459-461) "B: define/defined per eligible state ... Under C, pcrec keeps the order and the cap; under B and D the kit's row reproduces them". K1 (254) "Under DIS-2 reading D a per-machine pick is a different decision shape ... which this table's per-site walk does not express today". K1 says that only of D, not of B.
- RULING-3's quoted unqualified sentences are verbatim at Goals 82-83 ("its kit home is a row of K1 (or a slot of the same table), not a new table"), General form 523-524 ("the skip-or-step choice is a search-piece decision (pick `FF_NONE` = step) in K1") and What is deleted 625 ("a second kit selection table beside `fd_rows[]`"). None of them carries a reading qualifier.

(b) ofsskip.c:481-499 `fn_rows[]`: `{ FN_BODY, every_pos_holds, ..., FF_NONE }` (482), `pair_holds ... FF_PAIR` (483), `mfind_holds ... FF_MFIND` (487), `memchr_holds ... FF_LIBC` (488), then FN_PREFIX SIMD rows (FF_UNSTATED). The holds are chosen by member shape: `every_pos_holds` `x->a < 0` (431-434), `memchr_holds` `x->a >= 0 && x->b < 0` (443-446), `pair_holds` "a two-member cube" (436-437), `mfind_holds` = memchr_holds && lever (455). `fn_table` (523) is a `kit_table`; `fn_select` (534-546) calls `kit_walk(&fn_table, slot, ...)`. `ofs_fn_serves` (555) has callers window_ask.c:128 and window_ren.c:97.
- `grep -n FF_NONE memfn/src/*.c *.h` gives ofsskip.c:482 (the only pick) and the kit.h:725 enum. finder.c has 0 FF_NONE. The fd_rows picks over 252-360 are FF_HORS, FF_LIBC, FF_LIBC_BACK, FF_PAIR, FF_WALK (x2). No fd_rows row picks FF_NONE. HOLDS.
- The note itself classes `fn_rows[]` + `fn_table` as SIBLING (909) and cites fn-every-pos FF_NONE in K1 (254). AGG-1's dispute is the class, not the facts.

(c) window_ren.c:216-224 comment: "... The unbuilt picks (V1, W64, A3, NONE) have no row: they feed no stream, so no frame renders them." Verbatim. `wf_support[]` (225-241) has rows LIBC, LIBC_BACK, WALK, PAIR, HORS and "floor" (`WF_NO_SEARCH`, "the floor tests each position in turn"). kit.h:789 has `#define WF_NO_SEARCH FF_UNSTATED`. `table_s` (281-292) gives sup = 0 for a pick with no wf_support row, so the stream is 0. `wf_renders` (297-304) returns WF_RENDERS_NOT unless the stream count gives ST_ONE/ST_MANY.
- finder.c:549 `fd_holds`: `if (r->slot == FD_FIND && wf_renders(q->frame, fd_pick_of(r, q), q->site) == WF_RENDERS_NOT) return 0;`. So an FF_NONE row on slot FIND declines. HOLDS (assuming ST_* requires a non-zero popcount; I did not read `wf_srows[]`' holds, but the comment states the outcome).

(d) compose.c:200 `int fa = fd_find(art, s, def, NULL, E_STMT, quiet, &pick, &rid);` and 203 `wf_stmt_row(s, pick)`. window_ren.c:313-317 `wf_stmt_row` = `ren_find(REN_ROWS(ren_search), E_STMT, ren_pick(pick), s)`, which is E-stmt only ("its E-stmt row"). compose.c:196 `if (s->site_kind == MF_SK_REPORT) return NULL;` precedes it. HOLDS. Note K3 (256) reads "AS-IS (... no new branch is needed if K1 answers)", verbatim.

(V3 addendum) window_ren.c:267-275 `wf_srows[]` has an ST_NONE row: "the frame renders no stream the search feeds". So a pick with no wf_support row gives ST_NONE, and `wf_renders` returns WF_RENDERS_NOT. Confirmed.

## V4: AGG-4 / AGG-5

Verdict: HOLDS on the code (all items). AGG-4's "the one the note does not call the renderer" is PARTLY: the note does name `stmt_advance` at 261-262 ("ADVANCE pastes pcrec's hooks"). Its "ONE loop" sentence (61-63) does not mention it.

AGG-4, at T:
- generic.c:711-714 in `generic_body`: `if (s->handoff == MF_H_ADVANCE) { if (!h) return kit_fail(...); return stmt_advance(&rc, body); }`. This comes before `need_subject` and the form switch (716+).
- `core()` (generic.c:278) has two callers: 347 `expr_text` and 651 `func_define`. Its switch (284-287) is `case MF_OP_FIND: case MF_OP_SKIP: find_loop(rc, b, &s->pred, 0, s->reverse, s->op == MF_OP_SKIP, ...)`.
- compose.c vocab rows 1669-1671: `{ MF_OP_SKIP, MF_H_RETURN, MF_TK_SET }`, `{ MF_OP_SKIP, MF_H_ASSIGN, MF_TK_SET }`, `{ MF_OP_SKIP, MF_H_ADVANCE, MF_TK_SET }`. So a SKIP reaches `find_loop` only with RETURN/ASSIGN. ADVANCE goes to `stmt_advance`.
- memfn_sites.def 67-74 (V1): STAY/EDGE/VMSPAN/VMSTRIDE are SKIP + ADVANCE only.
- `stmt_advance` (generic.c:578; header 570-577: "the cursor moved past the run of members by pcrec's `more` ..., `peek` and `step`") calls `member_test` (612). `member_test` (133-142) uses pcrec's `h->member` hook if present, else `kit_set_test`.
- Note 59-63: "the kit's generic RENDERER runs both through ONE loop (`memfn/src/generic.c` `find_loop(..., s->op == MF_OP_SKIP, ...)`)". Note 261-262: "generic.c `find_loop` and `stmt_advance` (FIND and SKIP share one renderer loop; ADVANCE pastes pcrec's hooks)". The code claim HOLDS. The note half-states the split; the "ONE loop" sentence holds only for SKIP/RETURN-ASSIGN, which no DELEG row uses.

AGG-5, at T:
- finder.c:586-596 `set_facts`: `q->members = kit_pos_count(set); ... if (q->members == 1) q->facts |= SF_ONE_MEMBER; if (q->members == 2) q->facts |= SF_TWO_MEMBER;`, the count of the STATED set. finder.c:607-612 `find_facts` reads `&q->site->pred.term[0]` and calls `set_facts(q, t->set, t->offset)`.
- pffind.c:74-77 `set_size` returns `kit_pos_count(t->set)`. pffind.c:83-91 `pf_shape_at` requires `s->form == MF_FORM_STMT && s->op == MF_OP_FIND && s->handoff == MF_H_ASSIGN && !s->reverse && ...`. pffind.c:113-117 `memchr_shape`: `pf_shape(s) && set_size(&s->pred.term[0], &b) == 1`. Verbatim.
- kit_pos.c functions at T: `kit_pos_in` 13, `kit_pos_count` 15, `kit_pos_shape` 24, `kit_pos_class_of` 38, `kit_pos_spelled` 49, `kit_pos_two` 55, `kit_pos_full` 62, `kit_pos_first` 69 (plus kit_mass/kit_run_* per the header). `grep -in 'complement\|invert\|~' kit_pos.c` gives one hit (104, a comment about `zzzzzzz~J`). There is no complement primitive. HOLDS.
- Note: `grep -n 'kit_pos\|set_facts\|find_facts\|pf_shape'` over spans_arch.md gives 0 hits. pffind.c is named only for `pf_memchr*`/`pf_walk*` (262, 540) and the uses tables (919). HOLDS.
- I did not re-read the extra count-readers AGG-5 lists (ofsskip.c:120, 201, 874; precheck.c:63).

## V5: FIXCHECK-2

Verdict: PARTLY. The quoted rule is real text, but it is the file's STALE top-of-file header. The operative part 3 is not keyed on the name. So the conclusion "a labelled pcrec-side 4 is policed" HOLDS, and more widely than FIXCHECK-2 says. The name-shape condition it implies is wrong.

- The quoted header, tests/registry/limits_check.sh:38-47: "3. dump-vs-CODE: every numeric `#define`/enum-member whose NAME matches a policy-limit shape (MAX/CAP/LIMIT/BUDGET/_LEN/DEPTH/NEST) anywhere under src/, cli/, lib/ OUTSIDE src/core/limits.def itself must be one of limits.def's own 45 names, OR be on the small NAMED, CITED allowlist below ... the sabotage shape S208 exists to catch: a new policy number introduced as a bare literal instead of a table row." Verbatim at T.
- The operative rule, limits_check.sh:251-267: "D107 ... INVERTED this arm. It used to grep for a CEILING VOCABULARY in the constant's NAME ... THE SCAN IS NOT KEYED ON THE NAME AT ALL. It takes EVERY object-like `#define NAME <numeric literal>` and EVERY explicitly numeric-valued enum member under src/, cli/ and lib/, and requires each one to be a `limits.def` row, on the LIMIT allowlist, or on the NON-LIMIT allowlist. A constant that is on none of the three FAILS."
- Implementation: 571-575 is the grep `#define NAME [(]-?[0-9]` over masked src/cli/lib, plus enums.awk. 660-666 (3a) fails any ident not in TABLE_NAMES / LIMIT_ALLOWLIST / NONLIMIT_ALLOWLIST. The success line (669) reads "The scan is NOT keyed on the constant's name (D107)".

What a name must look like to be caught: ANY name. `#define STAY_SKIP_CAP 4`, `#define NSKIP 4` and `#define FOO (4)` are all caught, and so is a non-ordinal enum member (`enum { SKIP_STATES = 4 }`; the ordinal-enum exemption at 281-291 covers only initializers exactly 0,1,2,... in member order). NOT caught (271-296, stated blind spots): an expression-valued constant (e.g. `(sizeof skip / sizeof *skip)` or `3 + 1`), an ordinal-enum member, comment/string text, and anything not a #define or an enum (e.g. `static const int k = 4;`, or an array bound written as a bare literal, `skip[4]`, as at T).

Structural allowlist: YES. LIMIT_ALLOWLIST (579-591, 13 names, e.g. TRIE_MAX_RDEPTH, VM_MAX_STRIDE, SELECT_MAX_ROUNDS) is "limit-SHAPED numbers excluded from limits.def BY RULE" (309), citing limits.h's "local algorithmic bounds whose correctness argument lives beside them" / "structural constants" (43-44). NONLIMIT_ALLOWLIST (593-613) holds sentinels, API enum values, schema versions and cardinalities. Sub-arm 3c (679-689) fails an allowlist entry the scan never reaches.

So under DIS-2 C, a pcrec-side 4 LABELLED as a #define or enum member fails 3a unless it becomes a limits.def row (a `--list-limits` row, a caller-listed mover) or a cited allowlist entry. FIXCHECK-2's consequence holds; its description of the rule as name-keyed does not. Side fact: the file's own header (38-47) is stale against its body (251+), which is the main repo's doc drift, not the note's.

## V6: FIXCHECK-3

Verdict: PARTLY. The trigger text and the code HOLD. That RM-1 under DIS-2 C / DIS-3 (ii) keeps the count inside a changed `pick_skip_states`, which meets row 52's "else" clause on its literal text, HOLDS. FIXCHECK-3's carve-out ("only under readings where the count leaves pcrec is RM-1 outside the trigger") does not follow from the same literal reading.

- Register row 52 at T, docs/dev/guide/architecture.md:664: "| 52 | one "is this edge a pure stay" question | One question, one primitive | emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered`; scanedge.c; known.c (tdfa_arch.md site 12) | CONDITIONAL: the [ENG-TDFA] design admitting an operation-bearing machine to a scan, skip or stay form; else any other change to those readers | M, no-mover (byte identity: today `tr[s][c] == s`) | the inline self-loop tests | open ...". Matches FIXCHECK-3's quote.
- The code: emit_dfa.c:5505 `static int pick_skip_states(const Dfa *d, int exclude, int out[4])`. The count is at 5560-5562: `int stay = 0; for (int cl = 0; cl < d->ncls; cl++) if (d->st[i].tr[cl] == i) stay += cls_size[cl];`. It is an inline `tr[...] == i` pure-stay test, i.e. "the inline self-loop tests" the row deletes. `bestcnt = 191` at 5511.
- The note's line (spans_arch.md:374): "RM-1 does NOT wait for it: within RM-1's reach the only inline pure-stay read is `pick_skip_states`' count (5562), which RM-1 moves or keeps as DIS-2/DIS-3 rule". It concedes "keeps" as an outcome.
- Is a kept count inside a rewritten `pick_skip_states` "a change to those readers"? The row's WHERE names the FUNCTION `pick_skip_states` as a reader. Under DIS-2 C (RM-1 457-461: per-state `mf_ask` verdicts, "pcrec keeps the order and the cap") and DIS-3 (ii) (the 192 becomes a budget row), the function's body changes (the 192 rule and/or the verdict source), while its inline `tr[cl] == i` read survives. On the literal text ("any other change to those readers"), YES: a change to a listed reader meets the trigger, whether or not the count line itself moves.
- Where FIXCHECK-3 fails: by the same literal reading, deleting `pick_skip_states` whole (DIS-3 (i)) or moving its count out is ALSO a change to that reader. So RM-1 changes a row-52 reader under every reading that changes the function, not only C/(ii). The carve-out holds only under a narrower reading ("a change to the pure-stay read itself"), under which a kept, unmodified count line would NOT trigger, which reverses FIXCHECK's C/(ii) claim. The two readings of "change to those readers" give opposite answers for C/(ii). Row 52's text does not settle which one is meant.
- Not checked: whether RM-1 under DIS-2 reading A changes `pick_skip_states` at all ("pcrec still pre-picks", RM-1 458).

## V7: RULING-5 / RULING-6

Verdict: RULING-5 HOLDS. RULING-6 HOLDS on the question mismatch. The unsourced-quote part was not verified here (RULING-6 itself marks it SUSPECTED; the r238 review is denied).

RULING-5, all three DIS-4 readings conclude the frame fails (spans_arch.md:758-778):
- Reading A (766-770): "the seam's FACTS round-trip, its FRAME does not, and A-PLAN's principle-9 check stays failing for this site."
- Reading B (771-774): "the callback and the opaque pointer stay, so the frame still fails principle 9 unless H2 also retires `adv_member` and `.u`."
- Reading C (775-776): "keeps `.s/.n/.lo` text hooks and the `table_name` callback: the frame still fails."
- 777-778: "This note's Seams column now states FACTS yes / FRAME no and names what crosses; whether FU-1 or A-PLAN's step must change the frame is main's."
- flipcand_arch rev 3:641 round-trip column: "THE FACTS: yes (256-bit sets, a kind enum, bounds). THE FRAME: no (hooks)."
- flipcand_design rev 0:239: "| DIS-4 OPEN | ... | facts cross as data, and the frame as hooks (the arch note's "FRAME: no") vs naming what still crosses | either way pcrec's hooks for the stay table read and the accept store stay. The ruling decides only what the round-trip column says |".
- All three readings give the same verdict (frame fails), and both notes' columns now say FACTS yes / FRAME no. HOLDS. (B carries an "unless H2 also retires ..." condition, but that is a design option, not a different verdict at T.)

RULING-6, the question mismatch:
- Note DIS-5 (779): "DIS-5, WHERE THE WALKER KIND AND THE BOUND ARE BOOKED ... Coupled to FU-1's event." Readings: A "booked with E", B "a separate unit ... whose event is the first kit form that reads them", C "they ride RM-1". This is WHICH UNIT/EVENT.
- flipcand_design rev 0:240: "| DIS-5 OPEN | the walker kind and the bound: STAY facts (the arch note, this note's "fixed" list) or a separate field (the kit note's FU-1) | either | pcrec states the same two facts. Only their carrier differs |". This is the CARRIER (STAY fact vs separate field). Also fd:342 "the seed fact on the STAY statement (its carrier per DIS-5)" and fd:424 "[DIS-5: as STAY facts or in a separate field]".
- So the two documents both label "DIS-5" but ask different questions (booking unit vs carrier). HOLDS.
- The quote in reading A (785-786), "the verifier's reading: "a difference in how the facts are BOOKED, not in the delegation's own scope text"": not verified. The source would be the denied r238 review. `grep -c 'BOOKED, not'` over the export tree: I did not repeat it.

(V7 addendum, quote source) I ran `grep -rl 'BOOKED, not' $R/tree/ | wc -l`, which gives 0, and `git -C /Users/claude/pcrec grep -c 'BOOKED, not' d2821e351 -- . ':!docs/dev/lanes/spansarch*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!docs/dev/reviews/2026-12-15-r238*'`, which gives no output (rc=1). The quote has no source outside the denylist at T or d2821e351. RULING-6's quote part HOLDS as stated: no source outside the denied set. Whether the r238 review holds it is not verifiable here.

## V8: FIRSTUNIT-3

Verdict: HOLDS.

- tests/core/start_readers.tsv:59: `src/gen/emit_dfa.c	dfa_form_derive	EMIT	s0,s1g	skip states and seed targets of the emitted form: dark (U2e-2 (a), the emitted column); ...`. The check's stated rule, tsv header 3-5: "tests/core/start_readers_check.py fails on a reader missing here and on a row whose function stopped reading."
- The s0 read in dfa_form_derive: `awk 'NR>=14481&&NR<=14649' emit_dfa.c | grep -n '\bs0\b\|\bs1g\b'` gives 14568 (`f->nskip = pick_skip_states(d, dir->prefilter_owns_start ? d->s0 : -1, f->skip);`), 14620 and 14626 (comments), and 14637 (`seed_cell_not_edge_head(f, d->s1g[u], "s1g", u, 0);`). So the only direct CODE `s0` read is the skip exclusion at 14568. The row's `s1g` comes from 14637. HOLDS.
- The note: `grep -n start_readers spans_arch.md` gives 0 hits. RM-1's CHECKS (474-485) do not name the census. HOLDS.
- Sabotage anchors: `grep -l -E 'prefilter_owns_start|scan_span != 0\) continue' tests/mech/sabotages/*.sh | wc -l` gives 0. HOLDS.
- S227 (tests/mech/sabotages/S227_scan_edge_entry_s0_only.sh): SAB_FILE src/gen/emit_dfa.c (42). SAB_BEFORE (73) is `pcrec_sb_printf(c, "%sif (%s_%s_is_stop(%s))"`, which matches emit_dfa.c:15047 in `emit_scan_loop`. Header title: "THE SCAN LOOP'S ONE PER-SEARCH ENTRY DISPATCH GOES BACK TO ASKING "IS THE STATE EXACTLY s0" INSTEAD OF "IS IT A HEAD"". Header line 27 states "no stay skip fires at a head (`pick_skip_states` declines them)", a premise of the plant's failure narrative, not its plant site.
- The note's RM-1 (477-479): "S227's anchor is CODE, the seeded scan-edge entry, and its header states "no stay skip fires at a head (`pick_skip_states` declines them)": it binds the `scan_span` decline RM-1 keeps pcrec's". The plant replaces the is_stop entry test. Removing the `scan_span` decline is not S227's plant, and S227's witness runs on a tree with only its own plant applied. So "it binds the `scan_span` decline" overstates: S227 at most relies on the decline as a premise. FIRSTUNIT-3 HOLDS.

## V9: FIRSTUNIT-7

Verdict: HOLDS (code and text). I did not re-run FIRSTUNIT's stay-loop counts (w2/w4/w5). Its mitigation (cap and tie reached at default flags) is not re-verified.

- scripts/emit_sweep.py DIFFER_PINS, the dict at 479-639. The unique flags in it are `-fcomments`, `-fmemfn-simd=x86-64`, `-fno-end-window`, `-fno-hyb-reseed`, `-fno-length-prune`, `-fno-offset-skip`, `-fno-req-byte`, `-fno-req-handoff`, `-fno-req-run`, `-fno-req-run-fold`, `-fno-run-prefilter`, `-fno-start-pinned`, `-fno-start-set`, `-fno-vm-anchor-bound`, `-fprefilter-collapse`. `grep -c scan-edge` over 479-639 gives 0, and over the whole script also 0. No `-fno-scan-edge` arm.
- The `--extra` floor rule (help, emit_sweep.py 172-177): "--extra=ARGS repeatable; ... With --extra the run is ONE ARM: streams 1-2 also count DIFFER against --extra-base, and fail unless DIFFER_PINS has a floor for it (--no-differ-floor to waive, loudly)." Verbatim. So `--extra=-fno-scan-edge` fails without a floor unless waived.
- tests/codegen/run_codegen_tests.sh:96-102: "# ---- skip states (src/gen/emit_dfa.c pick_skip_states) ---- ... # [SCANEDGE-SET] a scan edge now takes the set-shaped stay states this fixture # is about ('.*' is classes 0 and 2), so the fixture denies the edge pass and # keeps testing pick_skip_states; the edge form has its own census. if gen skip '.*=.*' -fno-scan-edge; then". The fixture runs under `-fno-scan-edge`. HOLDS.
- The note's GATE (spans_arch.md:443-447) names emit_sweep "over the corpus at both bases (`-e` byte and `-e utf8`)" and `make test-codegen`. `grep -n scan-edge spans_arch.md` gives 239, 478, 610 and 733, none a deny arm in a gate. RM-1's gate names no deny arm. HOLDS.

## V10: REGISTER-1 / REGISTER-4 / REGISTER-6

Verdict: REGISTER-1 HOLDS. REGISTER-4 HOLDS on the texts (that rows 8/7a "should" be cited is the critic's step-4 judgement; the facts it rests on are as stated). REGISTER-6 PARTLY: the "about three dispersed members" wording is the guide's RULE "Notice siblings" (architecture.md:221), quoted inside row 22. It is not row 22's own wording. The substance (three FIND describers exist at T by the note's own S11) holds.

REGISTER-1, architecture.md at T:
- 661: "| 49 | NOTED (ARV-14): formhash.c kept in libpcrec with no product caller | Product first, harness minimal | formhash.c | a measured library-size or link cost (main's R-1) | small: one site (file), no reader, no seam | the deviation itself | noted ...".
- 663: "| 51 | NOTED (ARV-14): vany.c kept in libpcrec with no product caller | ... | vany.c | its routing | small: ... | noted ...".
- Note 395-396: "49-51 are kit files this note does not class". `grep -n 'formhash\|vany' spans_arch.md`: vany.c at 189-190, 216, 325, 537, 546, 886, 922 (Appendix: "`ops_of[]` (vany) | vany.c:100 | SIBLING ([MEMFN-PAIRSIMD]'s generalisation, unrouted)"). formhash.c at 884 and 921 (Appendix: "`entries[]`, `shapes[]`, ... | formhash.c:58-379 | READER (form ids per row: a new kit form adds an entry)"). So the note DOES class both files' tables. The sentence is false for 49 and 51. HOLDS.

REGISTER-4:
- 621, row 8: "| 8 | CLI non-axis option table, like `axes.def` | ... | `cli_parse` cli/main.c:1278 ...; `cli_dispatch` :2904 | [IFACE-PUSH] (hard trigger: at most 4 free flag bits; 5 at bc98f6507, r227) | M, CLI identical | hand option arms | open |".
- 619, row 7a: "| 7a | Decisions listed from the Job, not parsed from `#define`s | ... | `fd_decisions` facts_dump.c:129 | a new decision stamp or a change to the `decisions` section's `#define` parse ... | S, listing identical | one text protocol | open |".
- Note H9 (667-670): "A deny for the row (D195: ...; a kit bit is a pcrec.h bit, row 47; ...). D81's owed stamp candidate for the M2.1 skip: once the kit chooses, any stamp naming it is an interface event (D207)". `grep -n 'IFACE-PUSH\|7a\|A-VERDICT\|STAMP-REVIEW' spans_arch.md` gives 0 hits.
- So H9 foresees both a public bit (row 8's event counts free flag bits) and a stamp (row 7a's event is "a new decision stamp"), and neither row is looked up. HOLDS. Caveat: per the FREEZE DRIFT ruling `flip-flag-budget` ("no public bit at design time"), the bit branch may not fire at design time (RULING-14). That bears on whether row 8 fires, not on whether it is looked up.

REGISTER-6:
- The words "At about three dispersed members, propose the unified table": architecture.md:220-222, the rule "### Notice siblings of a decision family": "Before adding a predicate or a small table, ask whether it is a sibling of an existing decision family, and say so. At about three dispersed members, propose the unified table." Also 226-227: "BEFORE DESIGN: count the CALL SITES that ask the same question, not only the tables; at about three, the note proposes the table." Row 22 (635) QUOTES the rule in its rules column: "Notice siblings ("At about three dispersed members, propose the unified table"; this is the fourth)". So it is the guide's rule (tier text), cited by row 22. REGISTER-6's "the register's own wording for row 22" is loose; the binding text is the rule at 221.
- SP-3 (note 433-438): "an R-53 k >= 2 form goes through ONE of the describers that exist (`PcrecFind` widened from one term to k, OFS's window statement, or COVER's), so it is not a fourth | One question, one primitive, from the second caller | ... | R-53 k >= 2's first product form, or [CAND-SPAN]'s ... | ... | the extra describer | open". S11 (247): "TWO k-term FIND describers exist beside S10: COVER (... harness-only ...) and OFS (a PRODUCT site ...)".
- So three describers exist at T (S10 + COVER + OFS, by the note's own text), and SP-3's "deletes: the extra describer" names a fourth that does not exist. The substance HOLDS. Note that the note itself marks COVER "harness-only", which bears on whether it counts as a dispersed member. REGISTER-6 names that as a possible out.

## V11: AGG-6 / AGG-9 / AGG-11

Verdict: AGG-6 HOLDS. AGG-9 HOLDS on the code; that K6 omits `serves` holds on the note's text. AGG-11 HOLDS on the code. The Appendix does class `wf_wsearch[]` as "-" (930).

AGG-6:
- memfn/src/fields.def has per-kind MF_CLASS rows: 162 `MF_CLASS(DFA_SCAN, "site kind: a DFA body's forward scan")`, 163 DFA_HAT, 164 HYB_PF, 165 VM_ATTEMPT, 166 DFA_ATTEMPT, 175 `MF_CLASS(REPORT, "site kind: the candidate is the answer ...")`.
- fields.def:285-287: `MF_FIELD(site_kind, MF_PH_DEFINE, HOOK, cl_site_kind, CM(DFA_SCAN) | CM(DFA_HAT) | CM(HYB_PF) | CM(VM_ATTEMPT) | CM(DFA_ATTEMPT) | CM(REPORT) | CM(OTHER), ...)`.
- finder.c:140 `#define KD_ALL  (CM(DFA_SCAN) | CM(DFA_HAT) | CM(HYB_PF) | CM(VM_ATTEMPT) | CM(DFA_ATTEMPT))`, and KD_STOP (133, "KD_ALL and REPORT").
- compose.c:853 and window_check.c:109 have the same check: `if (!in_enum(s->site_kind, MF_SK_REPORT)) return "`site_kind` outside mf_site_kind";`. Each file has its own `in_enum` (compose.c:443, window_check.c:16 `return v <= last;`). A value appended after MF_SK_REPORT (memfn.h:513-514, REPORT is last) is refused by both until they are edited. HOLDS.
- Note S13 (249): "four copies of one name table (two pcrec, two kit; gate.c's `class_names[]` is generated from fields.def and is not a copy)". It does not name the fields.def MF_CLASS/MF_FIELD enumerations, KD_ALL/KD_STOP or the two `in_enum` range checks. HOLDS.

AGG-9:
- kit.h:123-124: "A row's contract. `serves[f]` is the class set of field f the row's text is right for; a field it does not list serves nothing." Verbatim.
- gate.c:822-835 `gate_check`: for each field with `fields[f].phase & phase`, `k = class_of(f, in)`. If k < 0 (unstated) and used, r1 is set; `else if (class_set_of(f, in, k) & ~c->serves[f]) v.r2 |= ...`. A STATED field whose class the contract does not serve sets r2. HOLDS.
- Note K6 (259): "each fact FU-1 adds is a row here with its `absent` class ... and a `uses` entry". It has no mention of `serves`. `grep -n serves spans_arch.md` gives only 641 (an H2 sentence on "serves FIND and SKIP", unrelated). HOLDS. I did not count the `[FLD_moved]` / `[FLD_reverse]` footprints.

AGG-11:
- window_ask.c:26-30: `static const uint8_t wf_wsearch[] = { [FF_LIBC] = MF_WSEARCH_LIBC, [FF_LIBC_BACK] = ..., [FF_WALK] = ..., [FF_PAIR] = ..., [FF_HORS] = MF_WSEARCH_HORS, [FF_MFIND] = MF_WSEARCH_NONE, /* the inline one-member finder renders no search piece */ };`. Comment 24-25: "every other pick renders no search, NONE".
- 35-36: `_Static_assert(sizeof wf_wsearch / sizeof wf_wsearch[0] == FF__COUNT, "wf_wsearch declares every fd_form");`.
- memfn.h:1803-1804: `typedef enum { MF_WSEARCH_NONE = 0, MF_WSEARCH_LIBC, MF_WSEARCH_LIBC_BACK, MF_WSEARCH_WALK, MF_WSEARCH_PAIR, MF_WSEARCH_HORS } mf_wsearch;`, 6 values.
- So FF_NONE (and V1/W64/A3, not designated) read as 0 = MF_WSEARCH_NONE, the same reply value as "no search rendered". HOLDS. The Appendix row (930) lists `wf_wsearch[]` under "- (the window site's own decisions ...)". AGG-11's COPY+READER class is the critic's judgement.

## V12: FIXCHECK-4 / FIXCHECK-9

Verdict: FIXCHECK-4 HOLDS. FIXCHECK-9 HOLDS as stated (SUSPECTED is apt): the spec paragraph lists "a moved table" as a bump cause and also carries a selection exclusion. Both readings are textually available, and the note does not cite ¶18.

FIXCHECK-4:
- D207 Decision (docs/dev/decisions.md, D207 at 10417, Decision at +4 = 10421): "`abi` steps for a change to the INTERFACE: entries, symbols, `rx_info` layout and members, stamp macro names and their value sets, and the file's scaffolding (declarations, comment blocks, layout). It does NOT step for a change that only alters which matcher program, or what program text, a pattern gets (selection, a fix, an optimization)." The owner's question (+3): "abi marks the interface (entries, rx_info, stamp names/values, scaffolding: D76 unchanged)".
- The note's Standing Q3 (spans_arch.md:843-845): "a regenerated value that moves only program bytes re-pins (B) at the same abi, and one that moves a stamp value or a `--list-limits` row is an interface event (D207)".
- D207 names stamp macro NAMES and their value SETS. It does not name a stamp VALUE on one artifact or any `--list-limits` row. The owner's question's "stamp names/values" is the looser wording, but the Decision line is "stamp macro names and their value sets". `--list-limits` is a CLI dump, absent from D207's list. A regenerated threshold that changes which existing stamp value one pattern gets is "which matcher program ... a pattern gets (selection)", i.e. not a step. So the Standing Q3 sentence widens D207. HOLDS. (A regenerated value that adds a NEW value to a stamp's set would be interface. The note's "a stamp value" does not distinguish the two.)

FIXCHECK-9:
- docs/spec/match_api.md [6¶18] (1825-1835): "**What changes at a bump:** any change to the emitted INTERFACE for identical inputs: an entry, a symbol, the `rx_info` layout or its members, a stamp macro's name or its set of values, and the file's scaffolding (declarations, comment blocks, layout), whether or not a struct offset moves — a new stamp line, a moved table, a changed comment, an appended field. ... **What does not change it:** a change that only alters which matcher program, or what program text, a pattern gets (an engine or route selection, a fix, an optimization); such a change re-pins (B) and leaves `abi` where it is (D207)." Verbatim.
- So "a moved table" is listed under scaffolding (bump), and a selection-driven change is excluded. A stay table omitted because a kit form no longer reads it is both a declaration that disappears and a selection consequence. The note (603: "a removed table is program bytes, a (B) re-pin under D207, not an abi bump") picks the selection reading without citing ¶18. `grep -n '6¶18\|s6-p18\|moved table\|match_api' spans_arch.md` gives 248, 311, 416, 421 and 424. Only 424 cites §6¶18, and it does so for SP-2's comment rewrite ("a changed comment"). The 603 sentence cites only D207, and no line cites ¶18's "a moved table". FIXCHECK-9's description of the two readings HOLDS. Which governs is the manager's ruling, not verifiable from text.

VERIFY COMPLETE
