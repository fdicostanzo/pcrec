# CRITIC premise: memfn-landctx2-design (r252)

## Status of r251 findings

- A (SOUND-1, PREMISE-1, PREMISE-2, SLOTS-1, SLOTS-2, SLOTS-3), text claims (i)-(v):
  - (i) FIXED: rev 1 lines 162-168, 230-249. Premise test 2 reproduces at the review tree: `landmark()` memchr text at abcz.c:129 and :171, no `subject[cand`/`__body`, the trace has no `SEL table=fn` and no run_part_terms; `verify_chain(` callers are ofsskip.c 227/372/402/422 and vrun.c 617/647 as cited.
  - (ii) FIXED: lines 133-137. emit_dfa.c:1759-1763 writes `preds[0]` from `gate = req_pres_byte(s, head)` (`pcrec_memfn_term_byte(&p[np].term[0], 0, gate, gate_need); p[np++].nterm = 1;`), as quoted.
  - (iii) FIXED: lines 133-150. No context in `preds`, so precheck.c :55/:61/:63/:124, compose.c `part_is_byte` :711, gate.c `pred_dir` :316 and the NONNEG cells (precheck.c :440, ofsskip.c :1002) read today's part. The lines reproduce.
  - (iv) FIXED: lines 348-365. The order matches compose.c `define_sel`: window_route :1193, select_arm :1209, kit_class :1238, fd_pres :1297, pres_layout_check :1299, row->define :1343.
  - (v) PARTLY: lines 318-328 name the accessor, but the claim that `pres_layout_check`'s head loop "becomes the call; same answer, so byte-identical" is false. See PREMISE-1.
- B (PREMISE-3): FIXED. Lines 251-261, 377-381, 490-497. vrun.c:233 is as quoted. The `(?<=foo)(?i)bar` -fmemfn-simd trace reproduces (run_part_terms 0:RUN:3, BODY fn-pair, PREFIX vrun-w16 moved_from vrun-w32, FORMS "vrun@w16"; "none" at the default), and so does `(?<=item )done` (fn-memchr, PREFIX none, FORMS "none"). The derived part is not widened, so `vrun_applies` sees today's part.
- C (PREMISE-4, SOUND-2): PARTLY. `run_comment`'s branch and its lines are today's (part unchanged, line 500), which fixes the scaffolding move. But the TRUE-under-PC1 argument (lines 502-504) quotes "may begin", while the branches exact and masked runs take print "begins". See PREMISE-2.
- D (PREMISE-5): FIXED. Lines 299-300 make `start >= -MF_MAX_BACK` a NEW refusal in `pres_run_check`. window_check.c:61 and compose.c:604 (`start != 0`) reproduce. The same relaxation leaves the existing `len` rule reading the widened length: a NEW gap, PREMISE-3.
- E (PREMISE-7): FIXED. (a) Lines 124-126 and 310-312: by-value view, no arena. Note: 3 of the 4 callers bind a POINTER (finder.c:815 and presence.c:261 through `run >= 0 ? ... : NULL`, window_parts.c:143), and presence.c passes `rs` on as the `const void *` source of `kit_wspan_at`. So the caller edit is "hold a local view", not just `->` to `.`. That is trivial and not filed. (b) Moot: no context term enters `run_part_terms` (lines 145, 484-486).
- X (PREMISE-6 only): FIXED. The line 128-129 command prints exactly 10 lines at the review tree (presence.c 77, 268, 274, 292, 323; finder.c 850, 930, 945; compose.c 742, 755). The precheck.c grep prints 55, 61, 63, 124, 273, as line 137 says.

## Findings

### PREMISE-1: `kit_pres_landmark` is not `pres_layout_check`'s head; "its inline loop becomes the call; same answer, so byte-identical" is false
- CONFIRMED (code + trace). Severity: design (an LC-0 refactor that breaks `mf_define` on corpus patterns, under a byte-identity claim). Effort: S (text). Blast radius: every ON_MISS pre-check site, and every tested-run site with a LEAD member.
- Subject: lines 318-328 (`kit_pres_landmark` rule; "`pres_layout_check` reads it for its `head` ... same answer, so byte-identical"), line 355 (step 3 "pres_layout_check (through `kit_pres_landmark`)").
- Code: compose.c:724-764 `pres_layout_check`. `head` is the verified non-run entry with `order == 0`, computed for EVERY handoff and whether or not a run is tested. That entry is the LEAD when `trun` (part 0, need = the span's), else the head byte. The rule at lines 320-325 answers something else: the run entry where `ret_pred` names the FUNC, the head only where `ret_pred == 0` is a byte part, and -1 on ON_MISS.
- Repro (trace compiler, `PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -o X.c --pattern P`):
  - `(a|b)c*z`: `END table=arms site=3 phase=define chosen=precheck` (ON_MISS), `FD site=3 slot=PRES pred=0 ... link=v1p0m1o0` (verified, order 0, no run). Today head = 0. `kit_pres_landmark` gives -1 (third arm, ON_MISS). With `head = -1`, `!trun && member && head < 0` returns "no run is tested and a member is verified, yet no presence link is the HEAD", so mf_define FAILS and pcrec dies with an internal error.
  - `x[0-9]+done` and `q.*done`: `chosen=precheck` (ON_MISS), pred 0 `row=P3+P4 link=v1p0m1o0` (the LEAD), pred 5 `link=v1p0m0o1` (the tested run). Today head = 0. Under ON_MISS the accessor gives -1. On an ASSIGN site of the same layout the first arm gives the RUN index, and `span_byte(&s->pspans[run])` then reads `term[0]` of an `nterm` 0 entry.
- Expected: two questions, two answers. (1) "which entry is the HEAD part" (order 0, verified, not the run): `pres_layout_check`'s and pcrec `req_pres_head`'s question. (2) "which entry is the landmark": the run where `ret_pred` is the FUNC part, else (1) where `ret_pred` is the byte part 0, else -1. (2) is built on (1). Only (1) is a byte-identical replacement for the inline loop. Line 355's step 3 should read the head accessor, not the landmark one.

### PREMISE-2: TEXT FACTS' "both comments stay TRUE under PC1" quotes "may begin"; the run comment the exact and masked runs print says "begins", plus "one compare of the whole run per hit"
- CONFIRMED (emitted text). Severity: doc / abi accounting (D76/D94/D207: whether a reword is owed decides whether unit 4 or a kit unit carries an `abi` step). Effort: S. Blast radius: every run landmark at PC1.
- Subject: lines 500-505 ("A run occurrence whose context fails is a position where no match's run begins, so 'the first position at which the run ... may begin' still describes the return").
- Code: precheck.c `run_comment` :164-244. "may begin" is printed only by the scan-less branch (:169-183), the `nterm > 1` branch (:188-204) and the stretch branch (:205-218). The whole-run exact branch (:219-227) and the masked branch (:228-242) print "begins".
- Repro: `build/pcrec --features all -fcomments -p rx -o X.c --pattern '(?<=item )done'` (header "Pattern: (?<=item )done"), X.c:183-188: "the first position >= `pos` at which the 4-byte run every match contains begins inside [pos, n), or `n` when there is none -- one memchr for its byte 100 at offset 0, one compare of the whole run per hit." `(?<=foo)(?i)bar`, X.c:186-192: "the 3-position MASKED run every match contains begins ... one masked compare of the whole run per hit."
- Under PC1 on "xdone item done" the function returns 11, not 1, although the run's bytes begin at 1. The text also states the per-hit work exactly ("one compare ... per hit"), and PC1 adds a context test per hit. Rev 1's own argument ("no match's run begins there") may rescue "begins" on a charitable reading. It does not rescue the per-hit description, and the cited wording is not the wording the representative K3 run sites carry.
- Expected: argue the claim against the "begins" branches as they read, or rule them a completeness gap explicitly (and say "one compare ... per hit" is one). Otherwise own the reword and its abi step.

### PREMISE-3: `pres_run_check`'s existing position rules read the WIDENED span; the run's own-length floor (2) is lost, the cap becomes w + L, and two "NEW" run refusals already exist
- CONFIRMED (code reading). Severity: design (a refusal hole in the seam) + doc. Effort: S. Blast radius: LC-1a's validator and G2's refusal table.
- Subject: lines 290-292 (RUN widened: `len` = w + L, core `core_len` w + L) and 295-302 ("Refusals added, each a NEW check").
- Code: compose.c `pres_run_check` :581-619 checks the span itself, not the own-positions view:
  - :606 `if (w->len < 2 || w->len > MF_WSPAN_POS)` "the run presence span is 2..MF_WSPAN_POS positions". Widened, it reads w + L. So w = 1 with a ONE-position run (L = 1) passes: the run's "2 positions" floor, which `kit_run_decide` and `run_part_terms` rely on, is no longer held. The cap becomes w + L <= 4095 (MF_WSPAN_POS, memfn.h:666), so a run pcrec may state today at L > 4095 - w (known.c:366 ties PCREC_ANCHORED_MAX_STATES - 1 <= MF_WSPAN_POS) is refused once a context is added, and pcrec's `mf_ask` refusal is an internal error (emit_dfa.c "the memfn kit refuses the pre-check's presence spans").
  - :612-618 already refuse an EMPTY set and a `table_ref` at EVERY span index j < len, context indexes included. :610 already refuses `core_lo != 0 || core_len != len`, which is "a CORE that does not cover the context". Rev 1 lists both as NEW (lines 296 and 302). For the run they are kept checks that change their domain; only the member's are new.
- Expected: LC-1a restates the run's `len` rule over the OWN positions (L = len - w, 2 <= L) and states the cap (w + L <= MF_WSPAN_POS, or the context cut where it would exceed it, a pcrec-side rule for unit 4). The refusal list names which run checks are kept-with-new-domain and which are new, so G2's refusal table pins the right witnesses.

### PREMISE-4: PC1's `[FLD_floor] = 0` cell has its inputs but can never decline; the real guard is the KEPT render-row cells, whose comments rev 1 rewords (and it misses two)
- CONFIRMED (code reading). Severity: design (one home, G4) + doc. Effort: S. Blast radius: the `pc` contract, PCTX's `why` vocabulary, the LC-1b comment rewording.
- Subject: lines 382-385 ("Its `serves` holds `[FLD_floor] = 0` (a stated floor is declined)"), 411-413, 427-431 ("If pcrec ever stated a floor at PRE, PC1's contract would decline it (PC2)"), 147-150 (two comments reworded).
- The brief's question: do the gate's inputs exist where `pc` is asked? YES. `floor` is an `MF_PH_DEFINE | MF_PH_USE` HOOK field (fields.def:316), classed by gate.c `cl_floor` :667-671 from `in->h->floor`. `precheck_define` (precheck.c:250) and `fn_define` (ofsskip.c:790) both hold the define hooks `h`, so a `kit_walk` of `pc` with `gate_in{.s, .h = h}` sees it.
- But the cell is UNREACHABLE as a decliner. Both render rows P3 admits carry the same `[FLD_floor] = 0` (precheck.c:457, PRECHECK_SERVES, in `precheck_assign_ct` and `precheck_assign_byte_ct`). The FUNC's BODY rows carry it too (ofsskip.c:1106, FN_BODY_SERVES). The arms walk (compose.c `select_arm`, :1209) checks it at define BEFORE `row->define`, and `mf_use` re-checks it at the use. So a stated floor sends the site to `generic` first, `pc` sees render=generic, and P3 fails (`why=render`). PCTX's `why` list (line 458) has no gate token, consistent with the cell never firing. A sabotage deleting the PC1 cell moves nothing.
- The consequence: the guard on "PC1 never reads below a stated floor" is the KEPT cells whose comment rev 1 rewords as merely "incomplete". After the reword they are the load-bearing statement. The reword list (lines 147-150) names precheck.c:457 and "ofsskip.c's header sentence ('the function bounds its reads by `pos` and `n` only')". That quoted sentence is ofsskip.c:90 (the `ofs_fn_applies` comment), not the header. The header's own sentence is :47 ("its reads are bounded by `pos` and `n`"). The BODY rows' cell comment :1106 ("the body reads nothing below `pos`") is the one cell on the PC1 run path, and it is not listed. ofsskip.c:1020 (`ofsskip_ct`, the OFS FIND site's) stays true: that arm never gets a context.
- Expected: say the floor decline is held by the render rows' and BODY rows' kept cells (precheck.c:457, ofsskip.c:1106), and reword those to "nothing below 0 / no stated floor". Then either drop PC1's duplicate cell or keep it as an explicit belt with no claim that it declines. List all four sentences (precheck.c:457; ofsskip.c:47, :90, :1106).

## PROBED-AND-HELD

- Header TREE: the review tree is at 6c24738224 and clean.
- Every command (a) asks for, re-run in the review tree, reproduces:
  - `kit_pres_run_span` grep: 4 callers + the definition at the lines given.
  - The 10-read command: 10. The precheck.c `term[0]` grep: 55, 61, 63, 124, 273.
  - gate.c:316 CL_BACK.
  - The `verify_chain(` callers.
  - MF_SITE_ABI 30 on main and lane/memfn-r51; MF_MAX_BACK 8, MF_MAX_TERM 32, MF_CLASS_V 11.
  - abi 116 (header line).
  - 15 `MF_OPT_DENY,` rows; window_check.c:61.
  - The bound-writer grep (generic.c:162, window_text.c:160, pffind.c:224); `wf_lower` at window_text.c:131.
  - The Owed grep: memfn/CLAUDE.md:9, NOTES.md:55/:73/:154, SKILL.md:19/:83/:85.
- The premise probe (kit/premise_probe) reproduces 6 of 6 arms with the quoted texts.
- Premise test 2, the SIMD fact, and the `(?<=item )done` contrast reproduce exactly (6 compiles).
- MEMBER path traced at the build tree:
  - WRITER: pcrec emit_dfa.c:1759-1763, `gate = req_pres_byte(s, head)`, head = `req_pres_head` (first verified order-0 non-run entry).
  - TERM SOURCE: `pspans[head].term[0]` (req_pres_byte :1614-1618; becomes `term[w]` at unit 4, as "Notes to main" says).
  - Render: precheck.c `precheck_use` :377-381 -> `landmark()` :302-314 with hooks s, n, lo, result, result_decl, indent, on_miss. All are in `precheck_assign_uses` and serve CM(IDENT) for s/n/lo.
  - Admission `byte_landmark` :120-125 reads only `preds[0]`.
- RUN path traced:
  - WRITER: pcrec emit_dfa.c:1765-1767 writes the FUNC part's name only (`fn_ref = 1`). The kit's `window_route` -> `wf_parts_prepare` writes the terms from `kit_pres_run_span`.
  - Render: precheck.c `precheck_define` :271-274 -> `ofs_fn_define` -> `fn_define` :790-828 (BODY select :804, PREFIX :811, rungs :814, then `body->render`; the point rev 1 names exists).
  - Call: `run_line` :340-361 at `kit_run_floor`'s `pos`.
  - The FUNC's reads use its own `subject` parameter, which pcrec passes as the subject base, so `subject[cand - d]` with cand >= w stays in [0, n).
  - Gate cells on the path: precheck rows (PRECHECK_SERVES) and FN_BODY_SERVES (`preds`/`pred` MF_ANY at the body, NONNEG at the arm, floor 0).
- `fn_define`'s two other callers have no landmark entry, so no PC1 ask can reach them:
  - ofsskip_arm (ofsskip.c:962) is a FIND site, and `kit_presence_check` refuses `pspans` off ALL_PRESENT.
  - window_find.c:289 is a window FIND site; `fd_pres` is skipped where `wplan` is set.
- `kit_pres_landmark`'s rule agrees with pcrec's layout writer for the two LANDMARK cases: `ret_pred` = FUNC iff a run is tested under handoff (emit_dfa.c:1766), and `ret_pred` = byte part 0 iff no run is tested (:1760) with head = `req_pres_head` (:9983-9993). The finder writes exactly one verified order-0 non-run entry (finder.c:924-934).
- The `[OPT-REQBYTE]` member note at -fcomments ("every match of this pattern contains the byte 122, so a window without it holds no match at all") and the re-entry note stay true under PC1, as line 504 says.
- Witness range: compile-level probes only (no subject runs; soundness is the sound lens's). Patterns reached member w 3, run L 3-4. 21 compiles used of 80.

## End

CRITIC COMPLETE
