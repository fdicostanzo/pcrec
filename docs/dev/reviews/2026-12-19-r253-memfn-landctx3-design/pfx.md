# CRITIC pfx: memfn-landctx3-design (r253)

## Status of r252 findings

- F1 (PREMISE-1, FIXIND-1): FIXED — l.438-457, l.498-499: `kit_pres_head` is compose.c:730-735's loop moved; finder.c
  is the ONE writer of `cls->pres[].order` (finder.c:902, :924-933) and leaves at most one verified order-0 non-run
  entry, so the kit loop's LAST and pcrec `req_pres_head`'s FIRST (emit_dfa.c:9983-9992) agree; population held
  (PROBED-AND-HELD: 93 PRE sites, every handoff x layout the corpus reaches, 0 anomalies). `kit_pres_landmark`'s three
  cases match pcrec's two `ret_pred` writes (emit_dfa.c:1760, :1766). `cls` is reachable at define (`r->cls`,
  compose.c:1273).
- F2 (PREMISE-3, FIXIND-4): FIXED — l.387-395, l.405-421: every `pres_run_check` refusal (compose.c:583-621) re-derived:
  12 checks; `start != 0` relaxed (new domain), `len < 2` re-based to L (new), `len > MF_WSPAN_POS`, core, per-index
  table/empty kept-with-new-domain, the other 7 untouched; witnesses arithmetically right (3 of 4 discriminate the
  re-base; `start -1 len 1` fails both rules). Nit PFX-7 (the cut can never fire).
- F3 (FIXIND-3): PARTLY — l.550-557, l.507-512: the by-value record, zeroing (compose.c:1251) and regrowth hold; but
  the record is READ by `run_comment` before `fn_define` writes it (PFX-1, a fix-induced cycle with F5), and the
  close's ask population contradicts "once per site with a landmark" (PFX-2).
- F4 (PREMISE-4): FIXED — l.188-196, l.537-545: precheck.c:457, ofsskip.c:47, :90, :1020, :1106 quoted exactly at T;
  PC1's duplicate cell dropped. Nit PFX-8(a) (FN_BODY's cell is read inside `fn_define`, not by `select_arm`/`mf_use`).
- F5 (PREMISE-2): PARTLY — l.676-695: the branch analysis matches `run_comment` (precheck.c:163-241: "may begin" x3,
  "begins" x2) and the abi step is owned; but the PC1 form cannot be read off `site_rec.pc` where it is printed
  (PFX-1), and the scan-less branch has no per-hit clause (PFX-8(d)).
- F9 (FIXIND-2): FIXED — l.221-228, l.951, l.953, l.971-973: FD's keys (finder.c:939-947), `pres_record`
  (memfn_sites.c:823-838, one line per defined site, 1 per artifact on 4 witnesses), the declined path
  (emit_dfa.c:1704-1708), `<PREFIX>_REQ_WHY` (emit_dfa.c `req_why_name`) and `--emit-facts` (cli.md §2.11) all exist
  and can carry what is named; the LC row is unit 4's, said so.
- F14 (FIXIND-5): PARTLY — l.467-474: the index family is named and the byte identity for d >= 0 holds, but `wf_at`
  is not visible to ofsskip.c (PFX-4), verify_chain keeps a table-branch spelling (PFX-4), and `set_at` is a 4th
  writer of the MEMBERSHIP question (PFX-5).
- F15 (FIXIND-7): FIXED — l.585-596, l.1111-1123: the deferral rests on the site-map procedure, a register row is
  proposed, `wf_pos_test` named a non-member (its rule differs, held at window_text.c:144-164); line cite nit
  PFX-8(b); the procedure itself: PFX-3.
- F16(a) (SOUND-2): PARTLY — l.461-477, l.641-643: `kit_back_bound` is still called two ways (PFX-6).
- F16(b) (RULING-8): FIXED — l.1066-1067 lists Q-1..Q-4, Q-7, Q-9, Q-10 (main), Q-8 (owner), Q-5 withdrawn, Q-6
  RULED (l.1107-1110).
- F16(c) (FIXIND-6): FIXED — l.396-404: window_check.c:22-34 `wf_old_fields` checks `nterm`, `need`, `plan_hint`,
  `plan_pos`, `rank_n`, `span_class`, `end_back`, not `omin`/`member_order`; `define_sel` skips `site_check` under
  `wplan` (compose.c:1195); host `preds[]` reach `site_check` through `wf_parts_prepare`'s memcpy (window_parts.c:248-
  250), so three clear sites are the complete set.
- F16(d) (premise/fixind E notes): FIXED — l.427-432 (finder.c:815, presence.c:261, window_parts.c:143 hold a pointer;
  precheck.c:273 `->len`); nit PFX-8(c).

## Findings

### PFX-1 CONFIRMED — READ CYCLE from the F3 + F5 pair: `run_comment` reads `site_rec.pc` BEFORE `fn_define` writes it
- Severity: design (LC-1b ordering: the PC1 run comment cannot be printed as specified). Effort: S (a design choice).
  Blast radius: precheck.c `precheck_define`/`run_comment`, ofsskip.c `fn_define` (3 callers), THE EVALUATION ORDER,
  the PC2 identity gate, plant `pctx-comment-pc2`, unit 4's `abi` step (F5).
- Subject: rev 2 l.502-506 (`fn_define` "asks `pc` after `fn_select(..., FN_BODY)` and ... `fn_rungs` and BEFORE
  `body->render`"; "Each of the two writes its decision into `site_rec.pc` BEFORE its render reads it") and l.685-686
  (`run_comment` "gains ONE PC1 form, read off `site_rec.pc` (never re-derived)").
- Code (T): precheck.c:270-274, `precheck_define`'s per-part loop, writes `run_comment(h, p, i, ...)` to the sink `o`
  and only THEN calls `ofs_fn_define(art, handle, h, p, r->fns[i], o)`. The BODY walk, PREFIX walk and `fn_rungs` (P4's
  inputs, so the run landmark's `pc` ask) live inside `fn_define` (ofsskip.c:790-830). When `run_comment` runs,
  `site_rec.pc.decided` is still 0 at a run landmark.
- Repro: `build/pcrec --features all -fcomments -p rx -o item.c --pattern '(?<=item )done'` (header `Pattern: (?<=item
  )done`, abi 116): item.c:183 is `[OPT-REQPOS] THE NECESSARY-RUN SEARCH` (run_comment), item.c:189
  `rx_reqrun__body` and :203 the selector (both fn_define's). The comment's bytes precede everything fn_define writes,
  on the same sink. Expected by rev 2: the decision exists when the comment is written. Observed: it cannot.
- Consequence: as written, the PC1 run comment can only print the PC2 (FALSE under PC1) sentence F5 removes, while unit
  4 still takes an `abi` step for it (l.691-693, l.736-738); or the build lane re-derives in `run_comment` (forbidden,
  and the F3 hazard: P4's `why=rung` needs `nr`, a local of `fn_define`).
- Fix shapes (the design picks one): (i) split `fn_define` into a decide half (BODY/PREFIX/rungs walks + the `pc`
  ask) called before `run_comment`, and a render half after; it is shared by the OFS FIND arm (ofsskip.c:962) and the
  window `b_fn_define` (window_find.c:289), so it needs its own byte-identity statement; (ii) emit the comment after
  the function text (moves PC2 bytes: breaks "PC2 = today's bytes"); (iii) buffer the comment and emit it after the
  decision. THE EVALUATION ORDER (l.492-514) must list `run_comment` as a reader in step 4.

### PFX-2 CONFIRMED (text) — F3's close asks `pc` on sites with NO landmark, contradicting "asked once per site with a landmark"; its population is unstated
- Severity: maintenance/trace (REACH counts, the `pctx-pc-reask` detector). Effort: XS. Blast radius: `kit_pc_close`,
  rows.tsv PC1/PC2 reach, check (d), the trace pass's "exactly ONE `SEL table=pc`".
- Subject: l.507-512 ("It asks `pc` ONLY where `site_rec.pc.decided` is 0 (... `generic`, the ON_MISS `precheck`, a
  window-family plan) ... So `pc` is asked exactly once per site with a landmark") vs l.606-607 ("asked once per site
  with a landmark at define") and l.448-455 (`kit_pres_landmark` is -1 on every ON_MISS site and every site with no
  pspans). An ON_MISS precheck site and a window-family plan have NO landmark by rev 2's own accessor, yet the close
  asks `pc` there. `site_rec` is zeroed on EVERY define (compose.c:1251 `memset(r, 0, sizeof *r)`), so "where
  undecided" is also every OFS FIND, `pf_*`, `runcmp`, `generic` and window site of every art (the sweep below: 220
  patterns, 93 PRE sites among many more defined sites).
- Code (T): kit-side the only landmark-bearing sites are ALL_PRESENT with `npspan` (kit_presence_check refuses pspans
  elsewhere, compose.c:633).
- What is unstated: is the close's `pc` ask (and its `SEL/ROW/END table=pc` records and REACH) made on (a) every
  defined site, (b) every ALL_PRESENT site with pspans, or (c) only where `kit_pres_landmark >= 0`? Under (a) every
  art's trace grows by a `table=pc` walk per site and rows.tsv's PC2 reach is dominated by sites that cannot state a
  context; under (c) the ON_MISS/window examples in l.508-509 are wrong. Fix: state the population (recommended: ask
  only where `npspan` and some entry has w >= 1; PCTX for the rest needs no ask: `why=role` is read off the class).

### PFX-3 CONFIRMED — Q-10's "sites neither accepted architecture note maps" is not what its own procedure yields
- Severity: design/process (the site-map procedure Q-7 rests on). Effort: S (re-derive the list). Blast radius: Q-10,
  Q-7, the LC-0/LC-1a/LC-1b briefs.
- Subject: l.1135-1140 (Q-10: by `grep -n 'reach_print\|wf_old_fields'` over both notes, the unmapped sites are gate.c
  `reach_print`, window_check.c `wf_old_fields`, trace_format.md; recommendation: three named ride-alongs).
- Repro (the same grep, function names, over the notes' `## Site map` sections: spans_arch.md rev 3 lines 315-494 from
  `git show lane/memfn-spans:docs/design/spans_arch.md`, flipcand_arch.md rev 3 lines 258-407 at T): 0 hits in BOTH
  maps for `verify_chain`, `run_comment`, `precheck_define`, `pres_layout_check`, `pres_run_check`, `define_sel`,
  `fd_pres`, `kit_pres_picks`, `wf_at`, `IDENT_MEMFN`, `memfn_arm`, `rows.tsv`; `ofsskip` and `finder.c` occur 0 times
  in flipcand_arch.md at all (the R-55 note), only in spans_arch's R-53 rows (`fn_rows[]`, `fd_rows[]`).
- At FILE granularity the answer differs the other way: window_check.c IS in flipcand's map (S24: "window spans DO
  accept `start >= -MF_MAX_BACK` (window_check.c)") and gate.c is in spans_arch's map (KS6, `fields[FLD_N]`, :830).
- So Q-10's list of three is neither the function-level list (at least 12 more R-55 sites, among them every LC-1b
  render site: ofsskip.c `verify_chain` tail, `kit_ctx_chain`'s home, `fn_define`'s ask, the :47/:90/:1106 comments;
  precheck.c `run_comment`/`landmark`; compose.c `define_sel` step 5) nor the file-level list (where two of its three
  are mapped). The recommendation "three NAMED ride-alongs ... rather than an architecture note revision" rests on the
  count. Fix: state the granularity, re-derive by it, and size the recommendation on the full list (at function level
  it is most of LC-1b, which argues for an addendum to flipcand_arch's S24 row rather than ride-alongs).

### PFX-4 CONFIRMED — F14's fix: `wf_at` is declared only in window.h, which ofsskip.c (and generic.c) do not include
- Severity: maintenance (layering; an unmapped edit). Effort: XS. Blast radius: `set_at`, Q-7's register row (generic.c
  `at` onto `wf_at`), Q-10.
- Subject: l.467-474 ("The index is spelled through window_text.c `wf_at(kb, cand, d)` (already non-static)"); l.1123
  (Q-7 row: "generic.c `at` onto window_text.c `wf_at`").
- Code (T): `wf_at` is defined window_text.c:79 and declared ONLY in window.h:489 (`#define wf_at MF_NS(wf_at)` :474);
  `grep -l 'include "window.h"' memfn/src/*.c` lists 19 files, all `window_*.c`; ofsskip.c:57-61 and generic.c:36-40
  include only kit.h. So `set_at` (ofsskip.c) "through `wf_at`" needs either ofsskip.c to include the window
  family's private header or `wf_at`'s declaration moved to kit.h (a window.h edit; window.h/window_text.c are in
  neither site map, see PFX-3). "Already non-static" is true but not sufficient. Also `wf_at` writes a `kb`, while
  `set_at` writes an `mf_sink` (l.467): a `kb` temporary per position is implied (verify_chain already does this for its
  `kit_set_test` branch, ofsskip.c:207-213), worth one sentence.
- Sibling left unstated: verify_chain KEEPS a third index spelling after the extraction, its table branch
  (`%s[subject[cand + %d]]`, ofsskip.c:218), and its RUN branch passes `"subject + cand"` + offset to
  `run_cmp_render` (:199). "JOINS it ... rather than becoming a third writer" (l.472) holds for `set_at` only; say
  whether the table branch moves onto `set_at`/`wf_at` too (byte-identical for d >= 0) or stays a named one-off.

### PFX-5 CONFIRMED — SIBLING OF A FAMILY: `set_at` as a whole is the 4th per-position MEMBERSHIP writer; rev 2 names only the INDEX family
- Severity: maintenance (G4 "one home per question"). Effort: XS (name it; or build `set_at` on `wf_member_of`'s shape).
  Blast radius: `set_at`, Q-7's register row.
- Subject: l.467-474, l.594-596 (F14: "The INDEX spelling ... is a separate family, `wf_at`/generic.c `at`, which
  `set_at` joins").
- Code (T): the question "is the byte at candidate + d in set S" (index + membership) already has writers:
  window_text.c `wf_member` (:105-113: `S[` + `wf_at(C, off)` + `]`, then `wf_member_of` = table or `kit_set_test`,
  :87-101), generic.c `pred_test`'s per-byte loop (`S[` + `at(cand, off + j)` + `]`, then `member_test` = pcrec's
  member hook or `kit_set_test`), and ofsskip.c `verify_chain` (`== b` / `kit_set_test` / table, :201-220). `set_at`
  (`subj[` + index + `]`, then `== b` or `kit_set_test`) is a FOURTH writer of the same membership question, differing
  only in the one-member spelling (`x == b` vs `kit_set_test`'s `(x == b)`). Spelling the index through `wf_at` makes
  it share one sub-helper, not the question.
- Fix: name the membership family beside the index family in THE BOUND'S HOMES / Q-7, and say why `set_at` is not
  `wf_member` (it takes a `wf_rc`/plan; a context has no plan) — or add it to Q-7's register row.

### PFX-6 CONFIRMED (text) — F16(a) PARTLY: `kit_back_bound`'s call is still spelled two ways, neither matching the declared signature's sink
- Severity: doc. Effort: XS.
- Subject: l.462 declares `kit_back_bound(kb *b, const char *cand, unsigned d, const char *fl)`; l.476 (inside
  `kit_ctx_chain`) calls it `kit_back_bound(cand, ctx->w, fl = NULL)` (3 arguments, no `b`); l.642 calls it
  `kit_back_bound(b, cand, w, NULL)` with a `b` that `kit_ctx_chain(mf_sink *o, ...)` does not have. `kit_back_bound`
  and `wf_at` write a `kb`, `set_at` and `kit_ctx_chain` an `mf_sink`: one sentence on the `kb` temporary (as
  verify_chain's `kit_set_test` branch does, ofsskip.c:207-213) closes it.

### PFX-7 CONFIRMED (doc/design) — F2's context-CUT rule for unit 4 can never fire, and mf_run_reply's `n` is not re-worded
- Severity: doc/design (D77: a branch built ahead of need, no witness). Effort: XS.
- Subject: l.393-395 and l.974-975 ("pcrec CUTS the context ... where w + L would exceed MF_WSPAN_POS", "a statement
  rule of unit 4's builder").
- Code (T): memfn.h:666 `#define MF_WSPAN_POS 4095`; memfn.h:661-665: "pcrec's pre-check run is 32 or fewer today".
  So w + L <= 8 + 32 = 40, four thousand below the cap: the cut is an unreachable branch in unit 4's builder (no
  witness, [MECH-REACH]). The real ceilings of a widened run are MF_MAX_BACK (w) and pcrec's run cap (L); the cap
  rule is correct but should read "cannot fire today; the `len > MF_WSPAN_POS` refusal (kept) is the guard" rather
  than ask unit 4 for a cut.
- Same seam, unstated: memfn.h `mf_run_reply`'s invariants ("scan < n ...; ver_lo + ver_len <= n; n <= MF_WSPAN_POS",
  memfn.h:1290-1310, the invariant at :1305) read `n` as the run span's length; after LC-1a the reply's indexes are OWN positions (the by-value
  view, l.427-432) and `n` is L, not `len`. LC-1a re-words mf_pred's PRESENCE CLASS and THE RUN paragraphs only
  (l.381-382). Every host reader of the reply indexes own positions today (emit_dfa.c:8526, :10300 over `ReqRun`; G2
  g2_pres_run.c:384-386 over `pt->at + j`), so the meaning holds if the sentence says so; a G2 widened-run generator
  that sets `pt->at` to the span's index 0 instead of index w would be off by w. Add the sentence to LC-1a's memfn.h
  hunk.

### PFX-8 CONFIRMED (doc nits, each XS)
- (a) THE FLOOR l.538-542: "compose.c `select_arm` checks them at define BEFORE `row->define`, and `mf_use` re-checks
  them at the use" holds for the precheck rows' cell (precheck.c:457) only. FN_BODY_SERVES' cell (ofsskip.c:1106) is
  read by `fn_select`'s walk INSIDE `fn_define` (ofsskip.c:804, i.e. inside `row->define`), and `mf_use`'s re-check is
  `gate_check(r->arm->ct, ...)` (compose.c:1382), the precheck row only. The conclusion (a floored site reaches `pc`
  only as `render=generic`) holds, because the precheck cell declines first.
- (b) Q-7/THE BOUND'S HOMES cite `wf_pos_test`'s floor half as window_text.c:155-158; at T :155 is the `d >= 0`
  branch's `kb_puts(t, ")")`, the guard is :158 (`(C < d || `) and the floor half :160 (`(C >= FL + d && `). The
  proposed register-row text inherits the citation.
- (c) F16(d) l.429-431: finder.c:815's `rs` is ALSO passed on as `kit_wspan_at`'s source (finder.c:880,
  `kit_run_decide(..., kit_wspan_at, rs, rs->len, NULL)`), not only presence.c:261's.
- (d) TEXT FACTS l.685-687: "applied to EVERY branch alike ... the per-hit clause gains 'and of the W context
  positions'": `run_comment`'s scan-less branch (precheck.c:169-182, P0's `fn-every-pos`, which P4 admits) has no
  per-hit clause ("every position from `pos` is tested, a set test at each of positions ..."). Say what the PC1 form
  writes there.

## PROBED-AND-HELD

- F1 POPULATION (compile budget: 220 patterns x 1 trace tree = 220 + 4 MFPRES + 1 -fcomments = 225 of cap 400): 220
  corpus patterns (160 lookbehind + 60 others, from tests/{litscan,lookaround,offsetskip,memfn,findall}/*.rxt, under
  scripts/watchdog -s 600 -m 4g) through kit/trb/pcrec; 204 compile, 16 refused (rc 1, pattern-level refusals, no
  PRE site). 93 defined PRE sites: assign/byte/byte 58 (row precheck_assign_byte), assign/none/run 21
  (precheck_assign), assign/lead-optional/run 2, assign/lead-required/run 1, on-miss/byte/byte 7, on-miss/none/run 4.
  Per site from FD slot=PRES (define): today's HEAD (non-run, v1, o0) count 0 or 1 on every site (0 multi-head, so
  first = last: `req_pres_head` mirrors `kit_pres_head`); every ASSIGN site has a `kit_pres_landmark` by rev 2's rule
  (byte site -> the head, run site -> the tested run); 0 byte sites with a tested run, 0 run sites with an untested
  run. Not reached by the corpus sample: ON_MISS with a LEAD (G2's).
- The ONE writer of `mf_link.order`/`verify` after the rows: finder.c:902/924-933 (grep of `pres[` writes: finder.c
  only), so "the finder writes one" is a code fact.
- THE EVALUATION ORDER steps 1-4 against compose.c `define_sel` (:1186-1330): window_route -> site_check -> select_arm
  -> kit_class -> site_rec alloc (memset) -> fd_pres(DEFINE) -> pres_layout_check -> [trace re-ask] -> row->define:
  matches; `r->cls` is stored before row->define, so `kit_pres_landmark` has its class at define and close.
- `byte_landmark` (precheck.c:120-125) <=> `kit_pres_landmark` = head on pcrec's layout (ret_pred 0, a REQUIRED
  byte part only when no run is tested: emit_dfa.c:1724-1760); P3's "kept part is part 0" holds.
- F5's text facts: `(?<=item )done` -fcomments at T prints "begins inside [pos, n) ... one compare of the whole run per
  hit" (item.c:183-188); 11 on "xdone item done" is right arithmetic.
- F9: one MFPRES line and one FD define site per artifact on `(?<=abc)z`, `(?<=item )done`, `[a-c]z.{0,3}done`, `a.*z`.
- Constants: MF_SITE_ABI 30, MF_MAX_BACK 8, MF_MAX_TERM 32, MF_CLASS_V 11, MF_WSPAN_POS 4095 (memfn.h); MF_OPT_DENY
  rows 15; abi 116 (item.c header); window_check.c:61 the only `start < -MF_MAX_BACK` check; compose.c:491 the member
  offset check.
- Q-7's "byte-identical three-line edit": `pred_test` (generic.c, `cand >= FL + d` / `cand >= d`) and `wf_lower`
  (window_text.c:131-139, `C >= F + |clo|` / `C >= |clo|`) print the same text; only `used |= PARAM_FL` is the caller's.
- No read cycle in `kit_pc_close` itself (after row->define, before `*handle`); the trace re-ask (`ask_sel`) never asks
  `pc` (`mf_ask` path, compose.c:1068-1133 has no define).
- General form + unlocks: unchanged from rev 1 except D198 FIRES (l.1027-1039); each unlock names a trigger and a
  producer (U-a census + handoff column, U-b `--emit-facts` + REQ_WHY, U-c PCTX `why=rung` from `site_rec.pc`); held.
- Witness reach: subject lengths up to 15 bytes ("xdone item done"); widened-entry witnesses w = 1, 2 (F2) by
  arithmetic only (no LC-1a code exists to run them against); no splice/G2/sabotage run (checks lens's scope).

## End

CRITIC COMPLETE
