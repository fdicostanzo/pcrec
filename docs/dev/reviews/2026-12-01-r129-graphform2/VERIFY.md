# VERIFY r129 graphform2


## FIXIND-1
Quoted: graph_form_rev1.md:153 "U4 moves the walk to PR-2's sub-position exactly as ARCH states it (after `pcrec_parse`'s resolution, before `pcrec_callout_sites`, `pcrec_altcls` and `pcrec_discharge_atomic`), as a no-mover at that position"; grep of rev1 for `br_strip`/`pcrec_parse_info` hits only :151 (product does not read br_strip_caps), not the placement. ARCH graph_form_arch.md:247 PR-2: "SUB-POSITION: inside `pcrec_parse_info` ... after `pcrec_bref_resolve`'s resolution half and before its strip half (`br_strip_caps`, mod_backrefs.c:839) ... Any position after the strip MOVES AN ENGINE ... `a(?=(b))` `--no-captures` is vm today".
Verdict: HOLDS (the parenthesis is the window's bounds; strip bound and in-parse_info placement absent from rev 1).

## FIXIND-2
Quoted: rev1:99 "If the owner reads the ruled text literally, `A_BOOL` (1.3) lands with or before U3 with no writer but the lowering: U1-U3 do not change, because row 3 already lowers `A_LOOK` into the same checker rows a node would." rev1:121 `KIND_ROW(A_BOOL, OWN, TRANSPARENT, NONE, NFA_ERASED_LOOK, BODY)` "TEXT OWN: it consumes its host's text ... TRANSPARENT's other license ... UNSOUND for a consuming kind"; rev1:524 U7 content (AKind switch arms, S19, register rows 4/23); rev1:130/138 table "builds" A_LOOK for product.
Verdict: HOLDS as a text/structural claim (consequence sentence conflicts with 1.3 and the table). The "73+ arms / 13 S19 arms" counts not re-counted here (13 S19 arms is quoted in rev1:121).

## FIXIND-3
Quoted: rev1:540 register row 19 "FIRES at U1 and RIDES FIRST: the first-row walker lands with (or before) U1 as its own no-mover step". ARCH:227 row 19 "RIDES FIRST only if the design adds a new table". ARCH:255-257 "Remodels that land first ... None (manager ruling 2026-12-01 on r120 F2)". grep "walker" in rev1: only :540. U1 row (rev1:518) needs "nothing", content names engine_answer_rows[] but no walker.
Verdict: HOLDS.

## FIXIND-4
Quoted: rev1:211 "**PR-4 fires at U2** ... U2 adds the accessor pair ... for the NEW readers and the minimize/emit sites it touches; the 40 existing truth readers migrate when each next changes (PR-4's interim shape)"; rev1:358 "U5 extends its accessors to the `ops` column". ARCH:249 PR-4 row has no interim shape; `grep -n -i interim` on ARCH hits only :235 (H-LADDER), :236 (H-FLAGS), :251 (P3 interim Job field, dropped).
Verdict: HOLDS.

## FIXIND-5
Quoted: rev0:298 "PER ARTIFACT (D164 add. 4/5: every path-final bounded lookahead of the artifact, and a `$` in it lowers too)"; `grep 'lowers too'` hits rev0 only, none in rev1. rev1:461 "chosen PER ARTIFACT (add. 4/5)" (clause absent); rev1:187 "a build whose record has `look = PRODUCT` with a checker that has an UPCOMING side does not also lower end-mark tails: B3's tail lowering takes its existing decline"; rev1:135 end-mark DFA host "the product (its path-final case)".
Verdict: HOLDS textually (clause dropped, rule added). The interpretive consequence (E2 artifact `$` declines B3) is a reading; SUSPECTED status fair.

## FIXIND-6
Quoted: rev1:520 U3 needs "[DFA-MIN-FAST]'s minimizer landed (D4, 3.3)"; rev1:521 U4 needs "U1, U2 (its DFA column), E1, PR-2 (unconditionally)", gate "its own mover gate ...; bytes; three-way oracle" (no D4/min dependency); rev1:461 "independent of U3 except through the table and U2's machine"; rev1:277 "an abi event, the next number at U3's landing (the first default compile that emits them)"; rev1:436 abi bullet "one abi bump, the next number at landing" (under U3's 6.3); rev1:217 "Remedy (a) ... applies only if [DFA-MIN-FAST] slips past U3".
Verdict: PARTLY. (i) D4 dependency/CPU pin on U3 only: HOLDS. (ii) abi booked at "U3's landing" (3.6): HOLDS. (iii) REFUTED in part: rev1:31 "the MOVER units are U3, U4 (E2's row, VM artifacts' bytes) and U6 ...; a moved bench cell slower than its VM-forced twin is RED unless its deny is PUBLIC (D195)" -- U4 IS under the D195 slower-cell rule via the gate above every goal, though 6.3's timing bullet (rev1:435) is written for U3's cells. The U4-before-U3 ordering hazard in (i)/(ii) stands.

## FIXIND-7
Quoted: rev1:130 "Widened (U1 for the shape, U2 for row 3 behind its lever, U3 for row 3's default admission, U4 for row 2) ... Row NAMES identify rows; no code reads a row's position [r126 D10]"; table rows in order ctx-node, end-mark (U4), product, lookaround (rev1:131-137). `grep -n -E '\brow [1-4]\b'` minus "register row": hits at lines 11,12,50,99,108,130,217,220,248,258,265,277 (11 lines contain "row 3").
Verdict: HOLDS (positional at U2/U3 "row 3" is the fallback; count is 11 lines not exactly 10).

## FIXIND-8
Quoted: rev1:283 "under `--engine=dfa` it is refused with today's message (\"pattern too complex for the DFA engine ... try --engine=vm\", C-61)"; rev1:286 "`--engine=dfa` (refuse past the DFA: C-61's message) ... are today's three VALUES of one restriction" and "In the design, now: ... a product overflow is a compile error, never a decline; the refusal carries the artifact's count vs the cap, each checker's own minimized count ... and the checkers' node offsets"; rev1:13th bullet "until then the restriction has exactly today's three values and no unit of this design reads a fourth". Units table U1-U3 (rev1:518-520) list no diagnostic change.
Verdict: HOLDS (text conflict is real; whether the "now" bullets bind U1-U3 is genuinely unstated). R-1 message text itself not re-quoted (line 24 R-1 cut off in my grep; not needed for the conflict).

## FIXIND-9
Quoted: rev1:474 "It runs on EVERY definition, including unused library ones (unused-definition-error, RULED: an error; libraries checked)". COND-FAMILY ruling file lines 14010-14014: "Class: RULING (an error: a definition that cannot be formed fails the compile, used or not ...). Also RULED: the check covers the program's definitions AND loaded libraries. QUESTION with a LEAN (not ruled): whole library vs referenced components; his lean, the whole library. The manager's answer (a reading ...): ... WELL-FORMEDNESS ... on the WHOLE loaded library".
Verdict: PARTLY. "used or not" and "libraries" are RULED, so "unused library ones ... libraries checked" is mostly within the ruling; only the whole-library-vs-referenced scope is lean/reading, and rev1's sentence does not say "whole". The overstatement is arguable, at most a doc nit.

## FIXIND-10
Quoted: `grep -c 'noacc\|notempty\|nedfa'` rev1 = 0, ARCH = 0. At T: src/ir/dfa.c:1646 `bool noacc; /* [FINDALL-NEXT] a start state that never accepts */`, :1753 `vw[v][u].accept = m->noacc ? 0 : acc;`, :1940-1949 (`ne.noacc = true; ... sm = d->notempty ? &ne : &m`); src/core/internal.h:3068 `bool notempty;`, :3709 `Dfa nedfa;`.
Verdict: HOLDS (sibling exists and is unnamed). The unification is a proposal, not a claim.

## FIXIND-11
Quoted: rev1:106 "both of which test `!atomic`-shaped facts of the copy (READING, checked at U1 ...) ... Built at U8 (its first reader is the place-walk); U1 does not need it." At T: src/opt/altnf.c:469-472 `case A_CTX: if (a->u.ctx.fn != ... || a->u.ctx.written || b->u.ctx.written || ...) return false;` (presence test); src/opt/callout.c:128 `wr ? co_choice(cx,(Ast*)wr) : NULL` with co_choice A_LOOK arm `!a->u.look.atomic && ...` (:124); writer src/parse/mod_lookaround.c:571 `if (!k->atomic)`. `grep -rn 'ctx.written' src` = exactly those two readers + writer.
Verdict: HOLDS (altnf.c:471 tests presence, not atomicity; the stated READING is false for it).

## FIXIND-12
Quoted: r126.md:383-384 "(e) The D193 re-count's independent classifier is built by a separate D27-style author lane at U3, never by the U2/U3 builder." rev1:425 "split by an INDEPENDENT text classifier ..., never by `product`'s `applies` code"; `grep -n -i author` rev1 hits :45, :432, :519, :524, :567 (all D27 test author); none assigns the classifier; rev1:520 U3 needs has no such lane.
Verdict: HOLDS.

## READYU1-1
Quoted: rev1:170 "Its action writes the node's stamp FROM the column (`pcrec_ast_stamp(a, row->mask, at)`: the stamp becomes the recorded copy of the column on the node ...)". At T: src/parse/parse.c:166 `void pcrec_ast_stamp(Ast *a, const RegRow *rw, size_t at) { a->reg = rw; ...`; src/opt/select_engine.c:166-168 "The row -- not a copy of its `engines` mask, because a copied mask is a second home for a registry fact and because `why`'s text has to come from the row anyway"; :247 `if (a->reg && !(a->reg->engines & ENGM_DFA)`; :346-352 `const RegRow *r = n->reg; ... THE TEXT IS THE ROW'S OWN syntax`; mod_lookaround.c:681 `pcrec_ast_stamp(a, rw, at);`.
Verdict: HOLDS (signature takes RegRow*, not a mask; the "recorded copy" wording contradicts select_engine.c:166). The 18-witness registry_check claim not re-read.

## READYU1-2
Quoted: rev1:170 "registry.c's `GROUP_LA`/`GROUP_LA_T` rows keep VM_ONLY ... `registry_check.c` asserts it equal to the `lookaround` row's column". At T registry.c: GROUP_LA/_T rows :907,:908,:926,:927,:928,:1034 (6); VERB_LA rows :1288-:1311 = 12 (pla, positive_lookahead, nla, negative_lookahead, plb, positive_lookbehind, nlb, negative_lookbehind, napla, non_atomic_positive_lookahead, naplb, non_atomic_positive_lookbehind), macro :1281-1285 `M_lookaround, FLAV_PCRE2, VM_ONLY ... pcrec_laport_group`.
Verdict: HOLDS.

## READYU1-3
Quoted: rev1:167 "| `discharged` | the atomic discharge's rewritten nodes | ANY | the born-unstamped rule (D67) |"; rev1:518 U1 names `discharged`. At T: src/opt/atomic.c:381-385 "D67 CONTRACT NOTE 3 HOLDS BY CONSTRUCTION: this is a DELETION. The nodes that survive are the body's own and keep their own `Ast.reg` stamps ... and no NEW node is born"; :525 `if (ds_has(d, a) && a->l->k == A_REP) return a->l;`; src/core/internal.h:5970-5973 `pcrec_ast_engines`: `a->reg ? a->reg->engines : (ENGM_DFA | ENGM_VM)`.
Verdict: HOLDS (no node is born; the unstamped default is the only home). "Unfailable row" is the critic's inference.

## READYU1-4
Quoted: rev1:144 "`pcrec_look_erased(row, lower)` ... or the build's lowering record says `look = ERASE` (3.1)"; rev1:159 "host = `checker components` and `look = PRODUCT` -> the checker node (3.1); otherwise today's `frag_row` superset"; rev1:177 S1640 "once nothing reads that cell for `A_LOOK`". At T: `grep -rn NfaLower src` -> nothing; nfa.c:632-641 frag_row `const KindRow row = pcrec_ast_row(a); ... b->nfa->erased |= row.erase;`; nfa.c:1030 `case A_LOOK: return frag_row(b, a);`; kindrow.def:92 `KIND_ROW(A_LOOK, ZERO, GATE, NONE, NFA_ERASED_LOOK, BODY)`. rev1:519 puts `NfaLower` in U2's content.
Verdict: HOLDS.

## READYU1-5
Quoted: rev1:518 U1 content "reach columns"; rev1:145 BYTES BEFORE/AFTER readers = forward priming, reverse below-from scan, `dist` bound (all U2-section mechanisms, 3.2/3.6/3.9); rev1:146 "the `lookaround` row's action raises `pcrec_lb_raise` at the port (today's mod_lookaround.c:669 ...)". At T mod_lookaround.c:313 `static LbVerdict la_widths`, :394 `static void la_width_refusal`, :428 `static void la_lb_raise`, :656-670 width block with `REFUSE(at, "%s", buf)`; internal.h:6791-6796 REFUSE = `return res_` of an ExtResult with `.answered_at = want`.
Verdict: HOLDS (cites hold; the three helpers are static and the refusal is a return from the doorway). "No U1 reader of the byte columns" is the critic's reading of 2.1 and fits rev1:145.

## READYU1-6
Quoted: rev1:166 `look-row` row "the registry's VM_ONLY decision for `A_LOOK`"; rev1:178 "The 'engine table ignores `look-row`' plant is U2's"; select_engine.c:247 `if (a->reg && !(a->reg->engines & ENGM_DFA)` still present at T and rev1 does not say it is deleted; rev1:170 ties the registry VM_ONLY display to the row column.
Verdict: HOLDS as structure (both homes live at U1; plant deferred to U2). Whether the U1 gate goes red under an unwired look-row is the critic's thought-run, not re-run.

## READYU1-7
Quoted: rev1:176 binding list "S1668, S1669 ...; S413, S1985-S1987, S128; S338, S339, S342; S746; S126" and :177 S1640; `grep -c 'S1638\|S3470\|S170'` on rev1 = 0. At T: tests/mech/sabotages/S1638_kindrow_look_path_transparent.sh SAB_BEFORE='KIND_ROW(A_LOOK,    ZERO, GATE,        NONE,   NFA_ERASED_LOOK, BODY)' COUNT=1, identical to S1640's (S1640_...sh:14); S3470_nfa_arms_inlined.sh SAB_FILE=src/ir/nfa.c SAB_COUNT='10' SAB_BEFORE='static PCREC_OWN_FRAME ' SAB_SUITES="compilestack" (nfa.c has exactly 10 such definitions: :590,670,695,737,840,845,860,874,896,905); anchor_map.tsv: S170_deferred_recheck_never_refuses mod_lookaround.c line=479 fn=pcrec_lookaround_fix_widths.
Verdict: HOLDS (the three rows exist, are anchored as stated and are absent from rev 1). That U1's new arm must be an own-frame function (count 11) is the critic's inference from coding.md; not verified.

## READYU1-8
Quoted: rev1:518 U1 "needs: nothing"; rev1:540 "FIRES at U1 and RIDES FIRST: the first-row walker lands with (or before) U1 as its own no-mover step". At T: docs/dev/guide/architecture.md row 19 names `pflw_walk` compile.c:1622 (code at :1620), `st_why_walk` :1697 (code :1695), `pf_admit_walk` select_engine.c:859; `grep -rn first_row src` -> nothing built.
Verdict: HOLDS.

## READYU2-1
Quoted: rev1:211 "a SEPARATE column `adist` ... leaves those 40 truth readers untouched, gives the new member exactly the readers that need it"; `grep -n 'scanedge\|class_invariant\|state_acc_varies\|acc_of'` on rev1 -> no hit (none of these readers named). rev1:519 U2 binding "the accept readers (the `accept <= 1` invariant, `pcrec_dfa_accepts_nowhere`) re-checked against tentative accepts; emit_dfa.c's rows (anchor check)". At T: src/opt/scanedge.c:230-233 `class_invariant` `if (st->up[u].accept != st->up[0].accept) return false;`; :259 `pcrec_state_view_invariant` (used emit_dfa.c:10101, :10110); :314 `acc_of` -> `d->st[s].up[UPC_PLAIN].accept` (comment "a chain whose members differ in it would merge different ends"), :319 `end_acc_of`; src/gen/emit_dfa.c:4323 `state_acc_varies` ("The VALUES are compared (D164 B3 ...)"), callers :4468, :5241, :15997 (verified); :13305-13306 `accval`/`faccval`. Count: `git grep -nE '\.accept\b' -- src` minus dfa.c/minimize.c = 48 lines (compile.c 1, internal.h 2, kset.c 5, emit_dfa.c 32, known.c 5, scanedge.c 3), not 52 (a pattern difference; the critic's "at least 8 value comparators" still holds).
Verdict: HOLDS (omission and the value-comparator sites); the answer witness is SUSPECTED and not verified (needs U2's lever).

## READYU2-2
Quoted: rev1:519 "over the census's single-occurrence LOOKBEHIND rows only (`eng_look_growth_61cbc894.tsv`'s `forward_sigma_star` rows, 54), the lever-on minimized forward state count <= the census's unminimized `n_after`". Re-derived at T (docs/dev/lookaround_census/): `awk -F'\t' '$4=="forward_sigma_star"' eng_look_growth_61cbc894.tsv | wc -l` = 54, all kind=lookbehind, all resolved=True, n_after (col 7) within 3..10 for all. Joined to shapes_9399d927.tsv on id: n_occ=1 for 51, n_occ=2 for exactly 3: tests/lookaround/lookbehind.rxt:212 `(?<=a)b|(?<=bc)d`, :257 `(?<=a)(?<=ab)c`, :264 `(?<=ab)(?<=b)c`. eng_look_growth.py:21-22 "n_after = live reachable states of the EXACT product of the two REAL automata above (lac_engine.product_reachable, a BFS over live ...)".
Verdict: HOLDS for the 54 / 3 multi-occurrence / ungated-product text. The 7-state witness `(?<=ab)[bc]{0,3}z` and the "one-sided" argument not re-run (needs compiles; reasoning only).

## READYU2-3
Quoted: rev1:519 U2 binding "`clo_walk` S341, `clo_open` S262, `ctx_vec_of_byte` S337, `isl_set_index` S3034 ...; `make_state`/`pcrec_build_dfa`'s S1307, S882, S69, S1151, S1159; ...; emit_dfa.c's rows (anchor check)". Anchor map ($RD/kit/anchor_map.tsv and readyu2/work/anchor_extra.tsv) confirms each cited extra row exists with the stated enclosing function: S1171 cr_ctx_reads dfa.c:174; S71 ctx_collect :307; S3599 pcrec_minimize_dfa minimize.c:238; S234 pcrec_nfa_wrap_unanchored nfa.c:1495; S236 pcrec_startgate_needed internal.h:7696; S746 compile_ast nfa.c:1030; S890/S884/S885 revend_build_marked compile.c:489/517/528; S888 acc_of scanedge.c:314; S887 acc_cell emit_dfa.c:4094; S73 acc_emit_tail_by_class :6732; S901 :3720; S186 pf_emit_ofs_reseed :7908; S758/S760/S764/S780/S883 emit_rev_end_one_seed :14494-14516; S01/S78 pick_skip_states :5213/:5241; S614/S72 dir_fwd_skip/dir_rev_skip :9619/:9648; S218/S219/S220 start_pinned_applies :10098-10103. S341 is clo_walk line 1312 (the N_CTX absent-side arm), while the three dedup/prune sites are dfa.c:1218-1222 (`seen0`/`pmemo_add`), so "re-run S341" does not bind them.
Verdict: HOLDS (the rows exist at those functions; the critic's list of what U2 should name is a judgement).

## READYU2-4
Quoted: rev1:519 "`--list-axes` gains the `product` row (shown with its lever) and renumbers the fallback's listed index, declared to emit_sweep's stream 5 (a `KEY@F` declared-changed row; the tool change if needed is U2's)". At T: `build/pcrec --list-axes` prints `ctx-node<TAB>1<TAB>ctx-node ...` and `ctx-node<TAB>2<TAB>lookaround ...` (first field `ctx-node` twice); `--list-axes | grep -c harness` = 0; scripts/emit_sweep.py:1588-1622 `dumps_declared_delta`: `key = lambda x: (flag, x.split("\t")[0])` (first field only) and `new` demands exactly one HEAD row per key ("declared new row %s is listed %d times in the HEAD dump (one expected)"), else "line count %d -> %d".
Verdict: HOLDS for (a) and (b) at the structural level; (c)/(d) (cli/main.c, run_axes.sh INTERNAL_ARMS, run_lookaround_diff.sh §4 population) not re-read.

## READYU2-5
Quoted: rev1:186 "Every machine of an artifact is built with the artifact's one record (D164 add. 4: one lowering per artifact; the DFA engine's machines take PRODUCT, a VM artifact's prefilter machines take ERASE)". At T `grep -rn 'pcrec_build_nfa\(_marked\)\?('`: `pcrec_build_nfa_marked` called only at compile.c:489 and :493 (`revend_build_marked`, takes `const EolLower *lower`, internal.h:8048-8056); every other build is `pcrec_build_nfa(cx, root, nfa, reverse, collapse)` (nfa.c:1182, no record): compile.c:3105, :3223, :3234, :555 (`pcrec_build_nfa(cx, pcrec_lmwalk(cx)->pl, &job->lmnfa, true, false); if (job->lmnfa.erased == 0 && revend_build_one(...))`), src/gen/lmwalk.c:113 (`lm_prefix_nfa`). NOTE the finding's paths lmwalk.c/known.c are src/gen/ at T, not src/facts/. src/gen/lmwalk.c:183 `return st->erased == 0;`; src/gen/known.c:260 `if (job->nfa.erased) { st->detail = "erased"; return false; }`. rev1:346 landmark row "DECLINE". dfamemo.c:64-70 `nstate_same` compares k,t1,t2,loop,exit_is_t2,ctxfn,tail,dist,cls field by field. N_CHK-reader sites exist (dfa.c:938 `eps_edge` [finding says :940], nfa.c:1544 `pcrec_nfa_has_bot` [:1552], kset.c:112 `wdrain`, lmwalk.c:117 N_CLASS read) with 2-8 line drift.
Verdict: HOLDS for the lists and the "every machine takes the record" vs `erased == 0` structure; the landmark consequence (lever build passes lc_g1) is a SUSPECTED reasoning step, not verified.

## READYU3-1
Quoted: rev1:520 U3 binding checks "the `look-row` plant (U2's) re-aimed ...; `tests/registry/registry_check.c` (the product deny line); S122-S125, S127, S129-S132, S140 ...; `run_lookaround_diff.sh` §4 re-pinned": no mention of tests/ucp/run_ctxnode_tests.sh, ctxnode_route.tsv, or S342 (S342 appears only in U1's list, rev1:176). At T: tests/ucp/run_ctxnode_tests.sh:64-86 §3 reads ctxnode_route.tsv rows `id enc flags want_def want_den pat` and requires `got_den == want_den` under `-fno-ctx-node`; manifest (NF>=6 data rows) = 499 rows: dfa/vm 148, vm/vm 350, dfa/dfa 1 (the finding's 144/239/111 split is its capture-classification; not re-split); tests/mech/sabotages/S342_t3_denial_falls_to_unsound.sh:20 SAB_REACH compiles `(?<=a|b)x` under `-fno-ctx-node` and greps `RX_ENGINE "vm"` (EXPECT 1); registry_check.c:2105-2118 comment names run_ctxnode_tests.sh §3 as the other half of the `-fno-ctx-node` tie.
Verdict: HOLDS (omission and sibling assertions exist). That the manifest's 144 denied-column rows go red at U3 is a consequence argued from the design (a denied lookaround falling to `product`), not run.

## READYU3-2
Quoted: rev1:438 plants "each with a witness admitted by `product` and REACH-checked to the PRODUCT"; standing question 2(e) (rev1:45) "its witness's REACH reaches the PRODUCT (RX_ENGINE \"dfa\", no VM_ONLY why)". Compiled at T (4 compiles): `bar(?=b)` -> RX_ENGINE dfa, RX_DFA_SCAN "cover", RX_DFA_START "attempt-start"; `(?<=o)bar` -> dfa / cover / attempt-start; `bar` -> dfa / cover / attempt-start; `(?<=c)a*` -> dfa / "unanchored" / "reverse-pass".
Verdict: PARTLY. The criterion text HOLDS (it names only RX_ENGINE "dfa") and the width-1 twins I compiled reproduce the critic's rows (cover/attempt-start for fixed-width, reverse-pass for variable-width). Not verified: the other twins, and whether the real witnesses (admitted by `product`, e.g. `bar(?=baz)`) take the same LOCATE/RECOVER rows (the finding itself marks that SUSPECTED).

## READYU3-3
Quoted: rev1:166 `look-row` "its lowering row's mask column | the registry's VM_ONLY decision for `A_LOOK`"; rev1:170 "Its action writes the node's stamp FROM the column (...: the stamp becomes the recorded copy of the column on the node ...); `ctx-node`, `end-mark` and `product` write no VM_ONLY stamp"; rev1:178 "The 'engine table ignores `look-row`' plant is U2's (it needs the lever's witness `a(?=bc)b?`: RX_ENGINE "vm" planted, "dfa" correct)"; T select_engine.c:247 `if (a->reg && !(a->reg->engines & ENGM_DFA)` (generic stamp test reads `a->reg` for every node).
Verdict: HOLDS by the text (a node that took `product` has no stamp, so skipping the row still answers ANY/dfa; one that took `lookaround` carries the stamp from the same mask). No build exists to run the plant.

## READYU3-4 (part 1 only)
Quoted: min_fast_rev0.md:29 "`up[natoms].accept` (a `uint8_t` VALUE: 0/1 on untagged machines, a distance-bit set on D164 B3 tagged machines)" (no `adist`/twin/start-index among read fields); :30 "Initial partition (:93-138): states keyed by their accept VALUE vector over the atoms"; :67 "refine by the set {states whose `up[u].accept` has bit b} for every atom u and every bit b ... no key list and no hash table"; :170 B2 "build the initial partition by bit-set refinement (deletes the key list :93-138)"; :126 "label = (column, op-list id)". `grep -n 'adist\|twin\|RESOLVE'` on min_fast_rev0.md -> no hit. rev1:211 "ONE compare and ONE hash helper (`accept_same`/`accept_hash`) cover (`accept`, `adist`) for `view_same`, `dhash` and minimize.c's partition".
Verdict: HOLDS for part (1) (B2's initial partition is accept bits only and deletes the key code the helpers were to extend). Parts (2) and the candidate witness not verified (out of scope).

## READYU3-5
Quoted: rev1:519 U2 needs "U1; PR-4 (fires here, 3.2)" (no [DFA-MIN-FAST]); rev1:217 "CPU pin on a row-3 width ... with a pin the U2 lane measures on the dev box"; rev1:520 U3 needs "[DFA-MIN-FAST]'s minimizer landed". min_fast_rev0.md:170 B2 "Re-measure and LOWER `K7_CPU` and `SIZECAP_CPU` to about 3x ..." (only those two); :148 S-b "Red: ONLY the new tests/resource witness section. This row is the witness's reach proof ([MECH-REACH])".
Verdict: HOLDS (text of both designs; landing order U2-vs-B2 is open in rev1).

## READYU3-6
Quoted: rev1:434 "The VM lookaround rows [r126 A10, READINESS-10]: S122-S125, S129-S132, S140 (emit_vm.c's `vm_look` plants) and S127 (mrl.c)"; rev1:520 U3 binding list repeats exactly those. At T: `grep -lE '^SAB_REACH=.*\(\?(<?[=!*])' tests/mech/sabotages/*.sh | wc -l` = 87 (critic says 85). Compiled at T: `[a-z](?=the)` -> vm "(\?=...) at pattern offset 5"; `(?<=qz)ab` -> vm "(\?<=...) at pattern offset 0"; `^(?<=xy)a` -> vm "(\?<=...) at offset 1"; `-e utf8 (?<=é)x` -> vm "(\?<=...) offset 0". REACH lines: S495/S605/S609 compile `[a-z](?=the)` at the DEFAULT engine and grep RX_VM_RESEED "adaptive-dense"; S371/S372 `-e utf8 (?<=é)x` default engine; S746/S1640 `\w{1,2}(?:(?=)|)$` default engine; S901 `-e utf8 -futf-check --pattern '^(?<=xy)a|b$'` (compiled: vm, offset 1). REFUTED in part: S3413's REACH uses `--engine=vm` (`... -p rx --engine=vm ... --pattern '(?<=qz)ab'`), so its reach is not lost by the default engine moving; and S746/S1640 are named in U1's list (rev1:176-177), not just omitted.
Verdict: PARTLY. The omission of the REACH-on-default-engine rows (S495, S605, S609, S371, S372, S901 at least) HOLDS; S3413 is not an example of lost REACH; the count "at least 11" is therefore not established by this check (about 8-10 rows). What U3 does to each row's detector not run.

## READYU3-7
Quoted: rev1:146 "U1 adds a sabotage row over the ..." / rev1:178 plants incl. "the deferred lookbehind's raise skipped (witness `(?<=x(?1))b(ab)`, `rx_VALID_LB 3`)". At T: tests/utfcheck/gen_cases.py:30-35 LB_PATTERNS (28 patterns, none a lookbehind containing a call: only `(?(DEFINE)(?<x>(?<=...)))b` and `(?(DEFINE)(?<x>\b))b(?&x)`); `cut -f2 tests/utfcheck/cases_10.46.tsv | sort -u | grep '(?<'` = 19 lines (includes named-group definitions), none with `(?1)`/`(?&`-in-lookbehind; tests/mech/sabotages/S413 header "WHAT SEES IT: tests/utfcheck's LB table (rx_VALID_LB vs PCRE2_INFO_MAXLOOKBEHIND per pattern)". Compiled `-e utf8 '(?<=x(?1))b(ab)'` at T: rc 0, RX_ENGINE "vm", `#define rx_VALID_LB 3`.
Verdict: HOLDS.

## SEEDSIM-4
Quoted: rev1:348 "DECLINE means: the site's selecting row reads the machine's seed form (AXIS D's chosen row) and does not apply when it is `primed`, so the artifact takes its next row (a plain scan, no reseed); it is never wrong, only possibly slower than with the site"; rev1:519 U2 content "3.10 (seed-site columns, DECLINE)" only. At T src/gen/emit_dfa.c: `DFA_SELECT(DfaSeed, dfa_seeds, &s, flags)` only in `dfa_form_derive` (:13427); `CandSel` (:3878-3926) has no seed field (the only "seed" hit in it is a comment about per-seed point requests); `cand_select(CAND_SLOT_NEXT, ...)` outside dfa_form_derive at :4674, :8408, :8451, :9376, :9495, :9568, :16514 (7 askers, + the one inside dfa_form_derive :13446 = 8); :13449 `if (us->wr_stated && us->wr.reseed && !f->pf->u.pf.reseeds) pcrec_ctx_fail(... "internal error: the window family's reply sets RE-SEED ...")`; :6966-6968 `pf_window_of` sets `bool reseed` from kset facts; :8190-8200 `pf_dfa_start_set` begins `if (!s->forward || !ss || ...) return false;` (guard `dfa_needs_seed`, as cited).
Verdict: HOLDS (no seed-form read exists in the other askers; the crash scenario itself is a reading).

## SEEDSIM-5
Run: `$T/build/pcrec --list-axes | grep '^seed'` -> `seed 1 seeded list ... mechanism 4: the start state depends on a context byte` and `seed 2 constant list ... always (fallback)`. At T src/gen/emit_dfa.c:6633-6636 `static const DfaSeed dfa_seeds[] = { { {"seeded", 0, seed_applies}, true, seed_emit_seeded }, { {"constant", 0, cand_always}, false, seed_emit_constant } };` and :15030-15031 "so the axis's `constant` object is the form. */ if (formw) rev.seed = &dfa_seeds[1];" (0-based index 1 = `constant` today; with `primed` first it becomes `seeded`, whose second field `true` is the `table` flag read at :13594 `if (f->seed->table) emit_seed_table(...)`). rev1:277 "a new AXIS D row, `primed`, first in `dfa_seeds[]`"; rev1:519 declared delta lists only "`--list-axes` gains the `product` row ... and renumbers the fallback's listed index" (no `primed`/seed row mentioned); `grep dfa_seeds` rev1 hits :275/:277/:339 only.
Verdict: HOLDS (positional index, the list-axes renumber, and the undeclared second delta).

## SEEDSIM-6 (grep count)
Run: `grep -rnE '\bs1[ug]\[' src --include=*.c` at T = 79 lines: emit_dfa.c 56, dfa.c 8, scanedge.c 7, minimize.c 4, known.c 4 (exactly the finding's split). minimize.c:233-236 remaps only `d->s1u[u]`/`d->s1g[u]` via `seq[part[...]]` (and s0 above); scanedge.c:348-363 "THE SEED FAMILIES ARE ALSO A ROOT SET ... indeg[d->s1u[u]]++; ... seedtgt[...]" counts only s1u/s1g; emit_dfa.c:4388 `dfa_seed_has_dead`; known.c:280 `cc_entry` (C6 "entry-const"). rev1 mentions of the column: :277 ("start-index column (tuple x context atom -> start state)") and :436 only; no storage or reader list (`grep s1u|s1g` on rev1 hits only :277 and :436 via "start-index").
Verdict: HOLDS for the 79-line count and that rev 1 lists no readers; status SUSPECTED stands for the consequence (the column does not exist at T).

## SEEDSIM-8
Quoted: rev1:339-347 rows "RETRY's reseed | `CandReseed` (internal.h:9719; emit_dfa.c:5865, emit_vm.c:11515) | retry machine | DECLINE" and "the rev-end walk's relocated start | `revend_seed_state` (:14451) | reverse | DECLINE". At T: internal.h:9712-9718 "THE RETRY SLOT's PAYLOAD, `CandRow.u.reseed` ... what the hybrid's retry does after a failed attempt, and where a call's adaptive state starts" (struct CandReseed :9719); emit_vm.c:11508-11510 `vm_plan_reseed`: `if (!v->cx->job->fit.prefilter) return;`; emit_dfa.c:14442-14449 `revend_seed_state` comment "D164 B3 FORM W's SEED STATE ...: the reverse machine's state at a seed with its position views taken at compile time" (the seed n / n-1 start state, not a relocation). rev1:186 makes every VM artifact's prefilter ERASE-lowered.
Verdict: HOLDS (the sites are the VM hybrid's retry payload and the rev-end seed state; the "relocate is the forward re-scan at :15026" detail not re-read).

Summary: 36 sections. HOLDS except PARTLY on FIXIND-6 (item iii refuted: rev1:31 puts U4 under the D195 slower-cell rule), FIXIND-9 (whole-library wording mostly within the ruled 'used or not' / 'libraries'), READYU3-2 (4 twins reproduced; real witnesses' routes unverified), READYU3-6 (S3413's REACH forces --engine=vm so it is not a lost-REACH row; count of 11 not established). Count drifts: `.accept` readers 48 (finding 52); 'row 3' on 11 lines; REACH-lookaround rows 87 (finding 85). Compiles used: 11 of 20.

VERIFY COMPLETE 36
