# CRITIC statement: memfn-lc1a (r256)

## Findings

### STMT-1 CONFIRMED (answer-class robustness; r255 F10 sub-part (a) NOT closed on the define/ask path)
mf_define and mf_ask read the run's own view through kit_pres_run_span BEFORE kit_presence_check has run, and with
LC-1a's clamp removed a malformed run now faults instead of being refused. Path (backtrace): define_sel
(compose.c:1242) / ask_sel (compose.c:1136) -> window_route (compose.c:1107) -> wf_parts_prepare (window_parts.c:256)
-> run_part_terms -> fd_pres_run (finder.c:966) -> fd_pres (finder.c:813) -> kit_pres_picks (presence.c:351) ->
kit_run_decide (presence.c:274) -> kit_pos_shape (kit_pos.c:28): SIGBUS. site_check (and so kit_presence_check) runs
only AFTER window_route (compose.c:1244). Trigger: any ALL_PRESENT site with a DERIVED run part in `preds` (fn_ref,
nterm 0, no window; wf_has_parts) whose run span states `-start > len` (L < 0) or `start < -MF_MAX_BACK` with
`-start > len`. kit_pres_ctx sets w = -start (presence.c:136-137), kit_pres_run_span then does `v.len = (uint16_t)(len -
w)` (wraps to ~65530) and `v.set += w` (past the host's `len`-entry storage).
Repro: statement/drv2.c (ctx_base + a head byte part + a derived part, heap storage of exactly `len` entries),
`TREE=subject|base kit/kd drv2.c bin/drv2_<t>`; `bin/drv2_subject 'start -5'` (start -5, len 2) and `'start -20'`
(start -20, len 4): AddressSanitizer BUS in kit_pos_shape. SAME sites at BASE: clean refusals ("the run presence
span's positions are occurrence-relative (`start` 0)"), because BASE's kit_pres_ctx read w only where
`-start <= len` and <= MF_MAX_BACK. mf_pres_ports on the same sites refuses (presence.c:307 checks first).
Expected (design "The statement": the L-floor refusal is exactly what keeps "the by-value own view's `set`" from
pointing "past the host's `len`-entry storage"; F10 ruling: "the composer refuses a context deeper than MF_MAX_BACK";
presence.c:126-129's own comment: "Were the refusal ever bypassed, ... the run's own positions stay right") — the
refusal must run before the first reader on EVERY entry. It does on mf_pres_ports, not on mf_define/mf_ask/mf_emit
(window_route precedes site_check). Defect class: a guard on some entry points of an API (r103 C4); the presence.c
comment at :119-129 is also false as written (a bypass does not keep the own positions right: L wraps).
Fix shape: run kit_presence_check (or the run's span bounds) in window_route before wf_parts_prepare (or at the top of
fd_pres/kit_pres_run_span's callers), with a G2 refusal row whose site states a derived part (ctx_table's sites have
only a byte part, so G2 never drives this path). pcrec is not affected today (it states no context and its runs are
well formed): severity robustness/contract; effort small; blast radius kit define/ask on malformed host input.
Sites: compose.c:1099-1111, :1242-1244; presence.c:95-107, :130-140; design section "The statement" (run bullet) +
"The readers raised" (kit_pres_run_span).

### STMT-2 CONFIRMED (doc, D80-class for the kit contract; small)
memfn.h `mf_pred` THE PRESENCE CLASS's new MEMBER paragraph (review tree memfn.h:825-833) lists the context term's
"`table_ref` 0 (ppm_lo/ppm_hi 0/MF_PPM_FULL)" and ends "Each constant is refused where it is not true." The ppm
constant is not refused: no kit code checks a term's ppm anywhere (`grep -n 'ppm_lo\|ppm_hi' memfn/src/*.c`: writers
only), and pres_member_ctx (compose.c:647-673) has no ppm clause. Repro: statement/drv1.c cases "M w=2 ctx ppm 5/7"
and "M w=2 ctx ppm 0/0": mf_pres_ports rc 0 (ADMITTED) on SUBJECT. The design's admitted shape (landctx_design.md
"The statement", MEMBER bullet) also names "ppm_lo/ppm_hi 0/MF_PPM_FULL" while its refusal list omits it, so the code
follows the refusal list and the contract sentence over-claims. Fix: either re-word memfn.h (ppm on a context term is
unread, like every term's ppm) or add the clause + a G2 refusal row; the design text should say which. No reader of a
context's ppm exists (LC-1b's pc reads bits from the set), so no answer risk.

### STMT-3 CONFIRMED (doc/contract, D80-class; the gap itself pre-existing, the new sentence states it false)
memfn.h `ctx_exact` comment (review tree memfn.h:866-871): "0 on every predicate that is not a pspans entry (`pred`,
`preds[]`, a window site's `pred`), refused otherwise", and integration.md's `[R-55 LC-1a]` block ("the site's `pred`
and `preds[]` by `site_check`, a window site's `pred` by `wf_check`"). A WINDOW site's `preds[]` is a fourth
population the design's "three clear sites" (landctx_design.md "The statement", BOTH bullet, [r252 F16(c)]) never
counts: define_sel skips site_check where `wplan` is set (compose.c:1244), wf_old_fields reads only `s->pred`
(window_check.c:22-39), and wf_parts_check passes a non-FUNC, window-less part. Repro: statement/drv3.c, a
hand-built window FIND site (one span 'ab', start 0, verify YES), `preds[0].ctx_exact = 1`, npred 1: mf_emit OK
(ADMITTED, SUBJECT); `pred.ctx_exact = 1` on the same site is refused by wf_old_fields as designed. The same site with
`preds[0].span_class = MF_SPAN_PRESENCE` is also admitted, so the hole predates LC-1a (BASE's wf_old_fields has no
preds[] clause either; code reading); LC-1a's new sentence is what claims it closed. Either refuse `preds[]` on a
window site that is not a pre-check (a window FIND site's preds[] are, as far as I can see, unread: the emit renders
with them present), or narrow the sentence. Severity doc / robustness; effort small; blast radius hand-built host
sites only (pcrec never states preds[] on a window site, to my knowledge; not checked by grep of pcrec src).

### STMT-4 SUSPECTED (doc nit; trace FORMAT of record)
memfn/docs/trace_format.md "The landmark context (PCTX)": the record is `... bits=B pbits=b1,..,bw ...` but the gloss
reads "`bits`, `pbits`: the information bits, per position `8 - ceil(log2 |S|)` ... and their sum", which pairs
`bits` with per-position and `pbits` with the sum, the reverse of the record line. The writer lands at LC-1b; fixing
the gloss now (bits = the sum, pbits = per position) keeps LC-1b's writer and its census reader from choosing
differently. Confirm: the design's PCTX format text (landctx_design.md "The CHOICE table `pc`", ~791-826).

## PROBED-AND-HELD
### Probed and held (SUBJECT 9ace1f22d; drivers statement/drv1.c, drv2.c, drv3.c; 5 kd builds of 350)
- drv1 (59 cases, mf_pres_ports + mf_define + mf_ask each): every ADMITTED shape of my design list admitted by
  mf_pres_ports: member w = 0..8 (9 cases), ctx_exact 0xFF and 0x80 at w = 8, 0x7F at w = 7, a full-256 position at
  w = 8, all 8 positions full-256 + exact 0xFF; run w in {0,1,2,8} x L in {2,3} (8), run w = 8 exact 0xFF/0x80, w = 8
  all-full-256, w = 8 len = MF_WSPAN_POS (L 4087). (mf_define then refuses those at pres_layout_check because my base
  lays no run part; the same as G2's ctx_admit, which asks ports only.)
- Every REFUSED shape refused by its OWN rule, naming its field: member w = 9 and w = 31 (nterm 32, depth rule, not
  `nterm > MF_MAX_TERM`); ctx_exact 0x80 at w = 7 (member and run); member ctx need REQUIRED / 77 / UNSTATED
  (OPTIONAL rule), kind 99 (one-position rule), offset -9 at w = 8 (offsets rule), own term offset 1, own term two
  members, omin -1; run L = 0/1 at w = 0, 1, 2, 8 (8 cases, OWN-length rule, the four design witnesses included); run
  w = 9 (depth); len MF_WSPAN_POS + 1 at w = 8 (cap); core_len L (core rule); start +1.
- Two-way-wrong entries: REQUIRED + EMPTY -> the need rule; table + EMPTY -> the table rule; run w = 9 with L = 1 ->
  the depth rule. The design states no precedence; each named rule is one the design owns. Held.
- Check order: pres_member_ctx runs before pred_kinds, so pred_kinds sees only contexts already proven SET/OPTIONAL/
  in -8..-1; no admitted shape is refused or re-classified by pred_kinds (all 9 member widths admitted); the deleted
  `nterm != 1` rule is subsumed (BASE vs SUBJECT on nterm 200: BASE "nterm > MF_MAX_TERM", SUBJECT the depth rule).
- len is uint16_t, so `(int32_t)len + start` cannot wrap; `start < -MF_MAX_BACK` precedes `ctx_exact >> -start`, so
  the shift count is 0..8 (no UB). 
- Entry points taking an mf_site (memfn.h): mf_pres_ports checks first (presence.c:307) - held; mf_define/mf_emit/
  mf_ask - NOT before the parts path (STMT-1); mf_rows_need reads only alts and pred (compose.c:305-320), no pspans -
  held; mf_wdecide reads a window site, wf_check(site, 0) -> wf_old_fields refuses `pred.ctx_exact` - held by code;
  mf_emit on a window site with `pred.ctx_exact` 1 refused (drv3) - held; window site `preds[]` - STMT-3.
- Member-side bypass on the parts path (drv2, nterm 200; ctx offset 4000): no fault, refused after window_route at
  both trees (kit_pres_member_term reads inside mf_pred's term[32] for nterm <= 33 only; nterm 200 reads term[199],
  beyond the struct, which ASan did not flag here because c_ps is a 2-element global array: NOT proven safe, noted).
- Contract sentences checked true against code: MF_SITE_ABI 31 comment; mf_pred THE RUN paragraph; the member
  paragraph except ppm (STMT-2); mf_site.pspans gloss; kit.h kit_ctx comment (except its pointer to presence.c's
  bypass sentence, false per STMT-1); mf_run_reply's own-index/n = L paragraph by code (finder.c:818/presence.c:327
  pass the own view's `len` to kit_run_decide) - the G2 twin's cls.run equality is the run check (STATUS: pending).
- r255 F10: refusal at w = MF_MAX_BACK + 1 exists for both kinds in code and in G2's ctx_table (two rows) - held;
  "never clamps silently" - held (no clamp), but see STMT-1 for the reader that now runs unguarded.
- Stale readers of the changed refusal texts: git grep at SUBJECT finds only historical review/design citations.
Witness sizes reached: w 0..9 (member also 31), L 0..4087, nterm 1..32 (+200), len 1..4096.

### Design list (landctx_design.md rev 3.1 "The statement", lines 455-507 of the review tree), written before the probes
ADMITTED: (A1) member w=0 (nterm 1, today's rules byte for byte); (A2) member w=1..MF_MAX_BACK: nterm w+1, term[i<w]
SET, offset -w+i, OPTIONAL, non-empty, table_ref 0, ppm 0/FULL, term[w] own (offset 0, one byte, stated need), omin>=0;
(A3) run start=-w (w 0..8), len=w+L, L>=2, len<=MF_WSPAN_POS, core STATED 0/len, verify NO, every set non-empty and
table_ref 0 at j<len (context included); (A4) ctx_exact bits < w only (0xFF at w=8, 0x80 at w=8 legal); (A5) a full
(256) context position legal.
REFUSED, each by its own field: (R1) member ctx empty set; (R2) member ctx term not OPTIONAL / not one position / not
-w..-1 ascending contiguous / table_ref; (R3) run start < -MF_MAX_BACK; (R4) run L = len+start < 2 (witnesses s-1 l1,
s-1 l2, s-2 l2, s-2 l3); (R5) ctx_exact bit >= w both kinds (0x80 at w=7); (R6) ctx_exact != 0 on pred, preds[], a
window site's pred; omin/member_order on a window pred; (R7, F10) member w = MF_MAX_BACK+1; (K) kept: len > WSPAN,
core != 0/len, empty/table at any j < len; member offset < -MF_MAX_BACK by pred_kinds.


## End
CRITIC COMPLETE
