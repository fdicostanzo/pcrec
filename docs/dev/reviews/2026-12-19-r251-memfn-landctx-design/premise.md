# r251 memfn-landctx-design — lens premise

## Findings

### PREMISE-1 — "Both landmark renders call verify_chain" is false today; the member landmark has its own writer
- CONFIRMED (code reading at 6c2473822). Severity: design (G4's "ONE verify-chain writer" premise). Effort: M. Blast
  radius: KR-1b's member-landmark render, the PC1 render-admission row, the sabotage rows that assume one writer.
- Subject: lines 89-90 ((4): "ofsskip.c `verify_chain`, shared by both landmark renders") and 249-251 ("Both landmark
  renders call it").
- Code: verify_chain (memfn/src/ofsskip.c:188) is called only by ofsskip.c pair_body:372, memchr_body:402,
  every_pos_body:422, and through ofs_verify_chain (ofsskip.c:225) by vrun.c:617 and :647 (fn-mfind / mfind-w16/w32).
  The MEMBER landmark is precheck.c `landmark()` (:302), called at precheck.c:381 as `landmark(art, handle, h,
  only_byte(p), o)`: it prints its own `({ const void *<prefix>_mf<H>_q = n > lo ? memchr(s + lo, b, n - lo) : NULL;
  ... })` from the hooks `h->s`, `h->n`, `h->lo`, `h->result`; it never reaches verify_chain.
- What the new text needs that the kept function lacks: verify_chain takes an `fn_in` (the offset-skip function's
  frame) and HARD-CODES the FUNC's own parameter names (`subject[cand + %d]`, ofsskip.c:204-219). The member landmark
  is an inline STMT in pcrec's scope, whose subject is whatever `h->s` names and which has no `cand` variable. So
  "one writer" needs either a verify_chain parameterized by subject/candidate text (a signature change at 5 callers)
  or a landmark that declares `cand`/`subject` names in pcrec's scope. The subject's illustrative loop (lines 258-264,
  `rx_c`, `subject`) is not verify_chain's spelling either. The design should say which, and own the change.

### PREMISE-2 — the member landmark's context cannot "come from wf_parts_prepare": three kept readers of preds[0] break
- CONFIRMED (code reading). Severity: design, with an answer-path risk (define FAILURE, not a decline). Effort: M.
  Blast radius: every member-landmark site under PC1 (the `(?<=abc)z` shape: 145+123+... of the census's 388).
- Subject: lines 250-255 ("The terms come from ONE place, `wf_parts_prepare` ... under PC1 it also writes the
  landmark entry's context terms into the kit's copy of the landmark part"; the admission "widens" to w+1 terms).
- (a) wf_parts_prepare runs only where `wf_has_parts(site)` (compose.c:1058, window_parts.c:41): a part stating window
  facts or a DERIVED run part. A member-landmark site with no run (`(?<=abc)z`: MFPRES `1 0`, preds = one byte, no
  `fn_ref`) never reaches it. The call gate must widen.
- (b) define_sel replaces `s` with the prepared copy (compose.c:1193) and then runs `site_check(s)` (:1195) and
  `pres_layout_check(art, s, ...)` (:1299) ON THAT COPY. pres_layout_check's `part_is_byte(&s->preds[0], ...)`
  (compose.c:711) requires `p->nterm == 1`, so a head part carrying context terms returns "its first part is not the
  HEAD member its presence links lead with" and mf_define fails through kit_fail.
- (c) precheck.c reads the PART's `term[0]` five times: only_byte (:55), single_byte (:61, :63), byte_landmark (:124).
  single_byte is the admission of `precheck_parts` (:99), shared by ALL THREE precheck rows, not only
  precheck_assign_byte; and the landmark's memchr byte is `only_byte(p)` (:381) = `term[0]` = the outermost context
  byte once context is prepended. None of these is in the design's "10 reads" or behind `kit_pres_member_term` (a
  pspans accessor). Also circular as written: PC1 holds only if "the render row admits it" (line 57), while the
  render row's admission reads terms wf_parts_prepare writes only "under PC1" (line 252).
- What would settle it: the design names where the member's context lives for the render (a side field of the prepared
  copy, or the render reading the pspans entry via kit_pres_ctx), and lists pres_layout_check, precheck_parts and
  only_byte among the readers KR-0/KR-1b change.

### PREMISE-3 — prepending context to the derived run part DECLINES vrun-w16/w32: the SIMD layer and RX_MEMFN_FORMS move
- CONFIRMED (trace + code). Severity: speed (SIMD layer) + doc (a stated text fact is false). Effort: S to state, M to
  keep. Blast radius: every run-landmark site whose derived part is ONE RUN term today, at -fmemfn-simd.
- Subject: lines 269-276 ("The scanned term is unchanged, so the BODY rows ... are unchanged"; "Not rendered ...: the
  SIMD layer"; "`RX_MEMFN_LIBC` and `RX_MEMFN_FORMS` ... do not move"), and U-c (line 350).
- Code: vrun.c:233 `vrun_applies`: `if (p->nterm != 1 || p->plan_hint != 0) return 0;` (an admission keyed on ONE
  term). run_part_terms writes one RUN term where every extent position is spelled, so today the part qualifies.
- Repro (Mac, 2 compiles each):
  `PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -fmemfn-simd=x86-64 -o y.c --pattern '(?<=foo)(?i)bar'`
  -> `MFTRACE run_part_terms ... hint=0 terms=0:RUN:3`, `END table=fn ... chosen=vrun-w16`; and
  `build/pcrec --features all -p rx -fmemfn-simd=x86-64 --pattern '(?<=foo)(?i)bar'` -> `#define RX_MEMFN_FORMS
  "vrun@w16"`. Same for `(?<=item )(?i)done` (`terms=0:RUN:4`, vrun@w16). Under PC1 the part gains 3 (resp. 5)
  SET terms at negative offsets, nterm 4 (6): vrun_applies returns 0, the site falls to fn-pair, RX_MEMFN_FORMS
  becomes "none". `(?<=foo)(?i)bar` is the census control the design quotes (line 240).
- Second facet: the fn-mfind PREFIX rows (mfind-w16/w32, vrun.c:617/:647, lever-only) render through
  ofs_verify_chain, so the extended verify_chain WOULD render the context inside a SIMD helper there: "PC2 by
  construction" at the SIMD layer is not by construction.
- Expected: the design either keeps the context out of the vrun-admitted part (vrun reading the own-positions part) or
  states the SIMD move and reports it in its layer row (line 285).

### PREMISE-4 — precheck.c's run comment changes branch and text under PC1: "no new comment line" is false at -fcomments
- CONFIRMED (emitted text + code). Severity: doc / abi-accounting (D76/D94/D207: a comment byte is scaffolding).
  Effort: S. Blast radius: every run-landmark site at -fcomments.
- Subject: line 275 ("no new comment line"), lines 301-302 ("An `abi` step only if the render turned out to add
  scaffolding (a comment or declaration), which this design rules out").
- Code: precheck_define calls run_comment (precheck.c:272) with the PART's terms. run_comment (:164) picks its text by
  `p->nterm > 1` (:186); that branch lists every SET term's offset through set_positions (:157-161).
- Repro: `build/pcrec --features all -p rx -fcomments -o idc.c --pattern '(?<=item )done'` (Pattern header checked)
  -> lines 183-188, the nterm == 1 branch: "the 4-byte run every match contains begins inside [pos, n) ... one memchr
  for its byte 100 at offset 0, one compare of the whole run per hit" (6 lines). With 5 context SET terms prepended the
  same function takes the :186 branch and prints "... a set test at each of positions -5, -4, -3, -2, -1" (7 lines),
  calling lookbehind bytes positions of "the 4-position run every match contains" (also wrong wording).
- Expected: the design counts this comment as moved scaffolding (or re-words run_comment so the context is excluded)
  and says whether -fcomments output is under the (B) identity pin.

### PREMISE-5 — "w > MF_MAX_BACK already refused as `start` below -MF_MAX_BACK" is false for the RUN entry
- CONFIRMED (code reading). Severity: design (a refusal the design thinks exists would be omitted; then w = 9..
  passes, `ctx_exact`'s 8 bits cannot mark it, and the chain reads more than MF_MAX_BACK back). Effort: S.
- Subject: line 195 ("w > MF_MAX_BACK (already refused as `offset < -MF_MAX_BACK` and as `start` below
  `-MF_MAX_BACK`)").
- Code: the `start < -MF_MAX_BACK` refusal is window_check.c:61 inside `wf_check`, which compose.c calls on the SITE
  (`wf_check(site, 1)`, compose.c:1061; window_ask.c:209/:284), over `s->alts`. A pspans run is checked only by
  `pres_run_check` (compose.c:583), whose one `start` rule is `if (w->start != 0)` (:604), the refusal KR-1a relaxes.
  Nothing else bounds a pspans run's `start`. The member half of the claim holds (pred_kinds, compose.c:491).
- Expected: KR-1a's refusal list states the run's `start >= -MF_MAX_BACK` (and `ctx_exact` bits >= w) as NEW checks.

### PREMISE-6 — the "10 reads of term[0]" number has no command that prints it, and its filter leaves out precheck.c
- CONFIRMED. Severity: doc. Effort: S.
- Subject: lines 81-83 and 169-172.
- Repro: `grep -n 'term\[0\]' memfn/src/presence.c memfn/src/finder.c memfn/src/compose.c` prints 18 lines
  (presence.c 5, finder.c 4, compose.c 9). The 10 is a hand filter "on `s->pspans`/`sp`/`p` of a presence entry": the
  presence.c 5 (:77, :268, :274, :292, :323), finder.c 3 (:850, :930, :945; :609 is `site->pred`) and compose.c's two
  span_byte calls (:742, :755) are right, but `p` also names non-presence predicates in compose.c (:523/:525
  skip_check, :711 part_is_byte, :864/:866). The count is right; the command does not print it. Separately, the grep
  omits precheck.c, whose 5 `term[0]` reads of the head PART (:55, :61, :63, :124, and :273's run_len) become context
  readers under the design's own injection (PREMISE-2 (c)).
- Expected: a command whose output is the number (e.g. a grep for `pspans[`/`sp->term`), and precheck.c in the reader list.

### PREMISE-7 — two kept-function contracts KR-0/KR-1b must change that the design calls unchanged
- CONFIRMED (code reading). Severity: maintenance. Effort: S.
- (a) `kit_pres_run_span(const mf_site *s, int run)` (presence.c:95) takes no art; the design's raised form returns
  "a copy in the art's arena" (line 201), a signature change at all 4 callers (finder.c:815, presence.c:261, both
  holding `const mf_art *`; precheck.c:273; window_parts.c:143), and one arena allocation per call (kit_pres_picks runs
  per define AND per mf_ask). A by-value `mf_wspan` view (set/table_ref advanced by w) needs no arena.
- (b) run_part_terms counts its terms BEFORE writing (window_parts.c:161, `nterms > MF_MAX_TERM` at :167, a
  define-time ERROR via `*why`, not a decline). Prepending w context terms needs w in that count, or a part near 32 terms
  fails the define instead of falling to PC2. Today's witness is far from it (`(?<=abcdefgh)q[a-c]...` x15: 8 terms),
  so this is a contract the text must state, not a reachable failure I found.

## PROBED-AND-HELD
- Premise test: kit/premise_probe re-run: M0 ACCEPTED rc=0; M1 omin refusal; M2 "ONE term"; M3 "offset 0"; R0
  ACCEPTED; R1 "occurrence-relative (`start` 0)". Matches subject lines 144-148 (5/5 arms incl. the extra M3). Refusal
  order at compose.c:670-681 (pred_kinds, alts/wfloor, nterm != 1, omin < 0, offset != 0) as the subject states.
- Constants: MF_SITE_ABI 30 (memfn.h:39) on main, lane/memfn-r51, lane/memfn-fix1215, lane/memfn-spans,
  lane/memfn-neonv (5/5 via git show); MF_MAX_BACK 8 (:308); MF_CLASS_V 11 (:1217); comment "layout and meaning of
  every struct below" present.
- kit_pres_run_span: 4 callers (finder.c:815, precheck.c:273, presence.c:261, window_parts.c:143) + definition :95.
- Run recognizers by LAYOUT, both sides: kit_pres_run presence.c:88-93 and pcrec_memfn_pres_kind memfn_sites.c:690
  (`nalt == 1 && nterm == 0`), req_pres_run emit_dfa.c:1623; a widened member (nalt 0, nterm w+1) is never a run. Held.
- run_part_terms `t->offset = (int32_t)j` (window_parts.c:179); ofs_fn_applies refuses `offset < 0` (ofsskip.c:106);
  precheck.c run_part refuses it (:79); generic.c pred_test renders a negative offset with a `cand >= d` (or floor)
  bound (:155-166). verify_chain renders SET terms at any offset textually (`subject[cand + %d]`). kit_run_floor reads
  `omin` only (presence.c:100-111). byte_landmark/single_byte are as quoted (but see PREMISE-2 on WHAT they read).
- §14.5 "may test an OPTIONAL term or not" (integration.md ~7262) and the RETURN/ASSIGN rule; §14.7 floor default
  "0" (integration.md ~7397; memfn.h:1053 `"0" when NULL`). pcrec states `floor` only at MLINE (emit_dfa.c:9604) and
  through find_hooks' PcrecFind.floor: none at OFS/PRE. ofsskip.c:90 header sentence as quoted.
- MFPRES/MFROUTED (kit/trb/pcrec): `(?<=abc)z` -> `MFPRES PRE DFA_SCAN 1 0 OPTIONAL 0`, `P3 v1p0m1o0 v1p0m1o0`;
  `(?<=item )done` -> `4 4 OPTIONAL 0`, last route `P3 v1p0m0o1 v1p0m1o0` (columns members/runlen per
  memfn_sites.c:819). Held.
- Emitted `(?<=abc)z` (kit/t/abcz.c, Pattern header checked): memchr(subject + search_from, 122, ...) -> handoff_position
  (:131) and at re-entry from scan_position -> landmark_position (:173); RX_MEMFN_LIBC lists memchr, RX_MEMFN_FORMS
  "none" at default (but see PREMISE-3 at -fmemfn-simd).
- Firewall vs proof rows: kit_class builds per-offset proof only for `s->op == MF_OP_FIND` from `s->pred`
  (compose.c:402-418), so context terms in an ALL_PRESENT part would not enter proof[]/proven0. Held.
- Census numbers (flipcen_report.md:13, :48, :58-59): 388/860, 145/123/66/22/22/10, EXACT 5,876 HULL 812, 6 all-256,
  124 offsets cut. Held (its bits formula is `8 - ceil(log2|S|)`; the subject's line 59 drops the ceil).
- MF_OPT_DENY rows today: 15 (options.def), matching "the other 15".
- Compile budget used: 9 pcrec compiles (of 60). Witness lengths: patterns of 9 to 59 chars; no subject was run
  (this lens checks statements and texts, not answers), so subject length w = 0.

## End
CRITIC COMPLETE
