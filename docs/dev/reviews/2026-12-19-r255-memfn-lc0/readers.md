# CRITIC readers: memfn-lc0 (r255)

## Census (step 1, derived by git grep BEFORE the diff and the design's lists; memfn/src, denylist excluded)

(i) A presence MEMBER entry's own term (`pspans[..]`/`const mf_pred *` span reading `->term[0]`):
- BASE b35bbf85c: presence.c 77 (member_key), 268, 274, 292, 323 (kit_pres_picks); finder.c 850, 930, 945 (fd_pres);
  compose.c 721 (span_byte, called 739, 752 in pres_layout_check); compose.c 679 (kit_presence_check, the composer's own
  validation of the entry it admits). 5+3+1(+2 calls)+1 direct validation. Design's "10" = 5+3+2 span_byte calls (landctx_design.md:215-219); 679 is not in it.
- SUBJECT a4485c62e: presence.c 77->`kit_pres_member_term` (5 sites routed: 77, 331, 337, 355, 387), finder.c 855, 935, 950 routed,
  compose.c 721 routed (span_byte). Remaining direct `term[0]` on a pspans entry: compose.c:679 only (validation). All other
  `term[0]` hits are on RENDERED preds (precheck.c 55/61/63/124/278, vrun.c, pffind.c, compose.c part_is_byte 711/715/861), the design's KEPT readers.
(ii) The RUN span's positions (`pspans[].alts[0].spans[0]`, `kit_pres_run_span`):
- BASE: presence.c 97 (the definition, pointer), callers finder.c 815, presence.c 261, precheck.c 273, window_parts.c 143 (4 callers); raw reads: compose.c 599/603-610 (pres_run_check, validation).
- SUBJECT: definition presence.c 95 by value; the 4 callers finder.c 818, presence.c 322, precheck.c 278, window_parts.c 143 (3 via a local view + `&rv`, precheck by `.len`); raw reads: presence.c 99 and kit_pres_ctx 126 (inside the accessor family), compose.c pres_run_check 599-610 (validation, unchanged). gate.c 600-628 and compose.c 309-312 read `s->alts` / the weighed window alt, not pspans.
(iii) The HEAD question (loop over `pres[i].verify` and `order == 0`):
- BASE: compose.c 732-734 (pres_layout_check) only in memfn/src. finder.c 917-937 is the WRITER (head local, FD_ORDER_*). pcrec side (not edited): emit_dfa.c 9990 `req_pres_head`, 1387.
- SUBJECT: presence.c 139-145 `kit_pres_head` (moved loop); compose.c 727 reads it; compose.c 732 keeps `verify` (member flag) and 751 `order != 2` (REST, not head).
(iv) A context (terms before an entry's own; a run span's negative start):
- BASE: no reader (premise: composer refuses). SUBJECT: `kit_pres_ctx` (presence.c 121) is the one reader; its one caller is kit_pres_run_span (presence.c 98). `kit_pres_landmark`: no production reader (only plant S4650).
(v) Candidate index spelling (`cand + %d`, `subject[cand`, `wf_at`, generic.c `at`):
- BASE: ofsskip.c 202-218 (verify_chain: 5 hand-spelled `subject[cand]`/`[cand + %d]`/`tbl[subject[...]]` sites), generic.c `at` (static, long), window_text.c `wf_at` (decl in window.h 474/489), window_find.c 130/190, window_test.c 50, window_text.c 110/152, window_vform.c 249, vrun.c one-offs.
- SUBJECT: verify_chain's three set branches spell it through `set_index`->`wf_at` (ofsskip.c 188-199, 235-241); wf_at decl in kit.h 599-600 (window.h lines removed); generic.c `at` kept (design: folds with Q-7, not LC-0); kit_back_bound defined generic.c 94, one caller pred_test 168 (decl kit.h 606-607). Two `cand + %d >= n` text lines (ofsskip.c 392/422) are emitted-C literals, not the index family.

## Findings

READERS-1 (CONFIRMED by grep; doc; effort trivial; blast: comments only). kit.h comments claim "the ONLY reader of a member's own
byte" (kit.h:381, kit_pres_member_term) and "Every reader of the run's positions reads them here" (kit.h:363-369), but at SUBJECT
two composer readers stay direct: compose.c:679 (kit_presence_check: `const mf_term *t = &p->term[0]`, then t->offset/kind/set) reads a
member entry's own term, and compose.c:599-610 (pres_run_check: `a->spans[0]`, `w->start`, `core_lo`, `core_len`) reads the raw run
span. Both are the composer's VALIDATION of the statement before any accessor can be sound (and are LC-1a edit sites, flipcand_arch.md:912),
and the design's "10 reads" (landctx_design.md:215-219 = presence.c 5 + finder.c 3 + compose.c's two span_byte calls) excludes 679, so
the code agrees with the design's count; only the two header comments overstate it. Repro: `git grep -n 'term\[0\]' a4485c62e -- memfn/src/compose.c`
-> 679 (a pspans entry). Fix: say "bar the composer's own validation (kit_presence_check, pres_run_check)". Design section: "The readers raised".

READERS-2 (CONFIRMED; doc/maintenance; effort trivial; blast: the S24 addendum's authorization). The subject edits functions the S24 LC-0 row
(flipcand_arch.md:911, "a site-map row authorizes an edit to the sites it names") does not name: compose.c `span_byte` (edited at 719-722, the
function through which the design's two counted pres_layout_check reads go; the row names only `pres_layout_check`), presence.c `member_key`
(edited at 75-78, the counted presence.c:77 read; the row names `kit_pres_picks` only), and the new static `set_index` (ofsskip.c:188-199), a
helper no design sentence names (design: "one kb index temporary"; the table branch "reads the SAME index temporary"). Each is design-implied
(counted read / shared temporary) but not a named site; the row's count of 17 is therefore not the full list of edited functions (20 incl. these three;
set_at and kit_back_bound are design-named new functions hosted in verify_chain's / pred_test's files). Every NAMED site IS edited: presence.c
kit_pres_run_span/kit_pres_picks + 4 new, fd_pres, pres_layout_check, precheck_define, run_part_terms, pred_test, verify_chain, fn_define split,
ofs_fn_define, ofs_fn_define_at, kit.h, window.h (17/17). No file outside memfn/src's named set carries a source edit. Fix: amend the addendum row
(`span_byte`, `member_key`, `set_index`) or reroute (they are minimal). Design section: S24 addendum.

READERS-3 (CONFIRMED; doc; effort trivial; blast: a stale comment). memfn/src/kit.h:303 still says the BODY row is the one the last define chose
"(ofsskip.c fn_define)"; the split deleted `fn_define` (now ofs_fn_decide, which writes `art->fn_body`, ofsskip.c:~836). Repro:
`git grep -n -w fn_define a4485c62e -- memfn/src` -> kit.h:303 only. Also docs/design/memfn/block_span.md:853,1432,1798 and part_d.md:179,187,441
name `fn_define` (historical design prose; not an LC-0 site, noted only).

READERS-4 (SUSPECTED; design; latent, unreachable at LC-0; effort small). `kit_pres_ctx` FAILS OPEN on a too-long context: a run with start < -MF_MAX_BACK
(or a member with nterm - 1 > MF_MAX_BACK) reads w 0 (presence.c:127-134), and `kit_pres_run_span` then forces `start` 0 and keeps `len`, i.e. presents
the CONTEXT positions as the run's own (presence.c:99-105). The comment (presence.c:117-119) rests on "a longer statement is refused before any reader
asks", which holds today only because the composer refuses ANY nonzero start (compose.c:604). Confirm at LC-1a: pres_run_check/kit_presence_check must
refuse |start| > MF_MAX_BACK and nterm - 1 > MF_MAX_BACK, else the view silently misreads. No LC-0 byte or behaviour effect (interim premise holds).

## PROBED-AND-HELD

- (i) all 10 member-byte reads route through kit_pres_member_term (presence.c 5, finder.c 3, span_byte 1 feeding 2 calls); no `term[0]` on a pspans entry left but compose.c:679 (READERS-1). 11 sites checked at BASE and SUBJECT.
- (ii) the 4 kit_pres_run_span callers (finder.c, presence.c, precheck.c, window_parts.c) = the design's "4 callers"; all by-value local views (3 take `&rv`, precheck takes `.len`); no other kit reader of pspans' alts. No caller outside memfn/src (src/, cli/, lib/, tests grep: none).
- (iii) the HEAD loop exists once (kit_pres_head, same body as BASE compose.c 732-734: last verified non-run order-0). pres_layout_check reads it and its `member` flag loop + `order != 2` REST test are not head reads. finder.c fd_pres keeps its writer head rule. No landmark reader beyond plant S4650 (interim, ruled).
- (iv) kit_pres_ctx has one caller (kit_pres_run_span); w 0 on every composer-admitted entry; landmark defined on head.
- (v) verify_chain's three set branches spell the index once through set_index/wf_at (negative offsets never reach it: ofs_fn_applies refuses); wf_at decl moved window.h->kit.h (window_*.c still see it via window.h including kit.h; builds per COMMON); kit_back_bound sole caller pred_test, `PARAM_FL` use stays with the caller; generic.c `at` kept (design defers to Q-7).
- precheck_define passes `s` = &r->site = the old `ofs_fn_define`'s `&art->sites[handle-1].site`; decide is called after run_cmp_prepare/note and before run_comment, render after, as ruled; ofs_fn_define/ofs_fn_define_at = decide+render with `(a || b) ? -1 : 0`, signatures unchanged; their other callers (ofsskip.c:998, window_find.c:289) are untouched. fn_plan on caller's stack. Decide is called without `ask` (D77).
- Rulings: D77 (no ask param; landmark's only reader is the plant), BUILD GO's "byte-identical refactor"; no abi/spec hunk (no MF_SITE_ABI change in the diff); Q-10's edited-file set (compose, finder, generic, kit.h, ofsskip, precheck, presence, window.h, window_parts) matches the S24 addendum's files. Compile budget used: 0 (read-only; the coordinator's identity sweeps in kit/STATUS.md were not repeated). Witness sizes: none run.


## End

CRITIC COMPLETE
