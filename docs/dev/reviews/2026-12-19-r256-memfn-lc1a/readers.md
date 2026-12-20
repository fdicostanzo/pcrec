# CRITIC readers: memfn-lc1a (r256)

## Findings

### READERS-1 — CONFIRMED — a member context term's `ppm_lo/ppm_hi` is stated as a refused constant but never checked
- Severity: doc/contract (no answer moves: no kit reader reads a context term's ppm before LC-1b). Effort: S (one clause
  in compose.c `pres_member_ctx` + one G2 ctx_table refusal row, OR drop the ppm phrase from memfn.h). Blast radius: the
  seam contract only.
- Where: memfn/include/memfn.h:826-833 (SUBJECT) says context terms are "`table_ref` 0 (ppm_lo/ppm_hi 0/MF_PPM_FULL)
  ... Each constant is refused where it is not true"; landctx_design.md "### The statement" MEMBER bullet (~line 460)
  states `ppm_lo/ppm_hi` 0/MF_PPM_FULL as a fact, but its NEW-checks list (~484) omits ppm. compose.c:648-672
  `pres_member_ctx` checks kind, offset, need, table_ref, empty set, ctx_exact bits; NOT ppm. G2 ctx_table has no ppm row.
- Repro: readers/d1/twin.c variant 6 (`kit/kd`, TREE=subject): member 'y' widened w=2, its context terms `ppm_lo`
  900000, `ppm_hi` 7 (an inverted range, neither 0 nor MF_PPM_FULL). `mf_pres_ports` rc=0 and `mf_ask` rc=0 in all 12
  configs, output identical to the plain site (readers/d1/o0.txt vs o6.txt). Expected per memfn.h: refused.
- Sibling: the own term's ppm is never checked on a pspans member either (pre-existing, never claimed refused); the
  header's "each constant is refused" sentence is the new overclaim. The run's context has no ppm field (holds).

### READERS-2 — CONFIRMED — the subject's landctx_design.md re-count cites a commit that does not exist and contradicts the S24 addendum of record
- Severity: doc (site-authorization record). Effort: S (revert the two re-count edits, or land main's amendment first).
  Blast radius: the site list of record the next unit's critics diff against.
- Where: docs/design/memfn/landctx_design.md:1485 and :1498 (SUBJECT, the subject's only hunks in that file) now say
  "45 site edits (41 distinct sites, [lc1a R1] as main 1852c5f75's S24 addendum amendment counts them, r255 F5, LC-0's
  row 20 sites" and "the 45 sites ([lc1a R1], main 1852c5f75)". But (a) `git cat-file -t 1852c5f75` -> "Not a valid
  object name"; `git log --all` has no 1852c5f*; it is in neither SUBJECT's history nor the rulings freeze 0065bc7e6;
  (b) the addendum of record in the SAME tree (docs/design/dfa_engine/flipcand_arch.md:911-913, and identically at
  0065bc7e6) still reads LC-0 17, LC-1a 10, LC-1b 15 = 42. The design now disagrees with the site map it claims to
  quote; a reader checking authorization can't resolve which count binds.
- Expected: the design's count equals the addendum's in the same tree, citing a reachable commit; or the amendment
  lands in flipcand_arch.md (main's file) first and is cited by a hash that exists.

### READERS-3 — CONFIRMED (by diff) — LC-1a edits kit sites its S24 row does not name
- Severity: maintenance/process (no behaviour wrong: every one is correct and needed). Effort: S (main adds the sites to
  the addendum's LC-1a row, or rules them covered). Blast radius: the "function granularity" rule's record.
- The LC-1a row (flipcand_arch.md:912) names 10 sites: memfn.h `mf_pred`, `mf_run_reply`, `MF_SITE_ABI`; compose.c
  `kit_presence_check`, `pres_run_check`, `pres_pred_clear`, `pres_span0_clear`; window_check.c `wf_old_fields`;
  trace_format.md; integration.md §14. All 10 ARE edited (integration.md hunk at line 6977, inside §14 from 6856).
  Edited but NOT named in the row:
  1. presence.c `kit_pres_ctx` (CODE: clamp removed, `exact = ctx_exact` added) — authority: r255 F10 "Manager's
     ruling" (review line 226: "the accessor never clamps silently once contexts are admitted") assigns the behaviour
     to LC-1a, but the site map was not amended; it is an LC-0 site in the row of record.
  2. presence.c `kit_pres_member_term` (comment only) — same F10 authority ("its comment states the choice").
  3. kit.h (the `kit_ctx` comment, kit.h:386-393) — kit.h is named for LC-0 and LC-1b, not LC-1a.
  4. compose.c NEW function `pres_member_ctx` (compose.c:641-673) — a new site; the design's statement lists its
     refusals but names no function; arguably covered as `kit_presence_check`'s rule moved out, but by the addendum's
     own words "a site-map row authorizes an edit to the sites it names" it is unnamed.
  5. memfn.h `mf_site`'s `pspans` comment (memfn.h:968-971, "after the context terms it may state since MF_SITE_ABI
     31") — the row names `mf_pred` and `mf_run_reply` only; design "The statement" says only mf_pred's two paragraphs
     are re-worded.
  Named sites left unedited: none.

### READERS-4 — CONFIRMED — sibling of the closed gap: a WINDOW site's mf_site-level presence facts (`pspans`, `head_max`, `pres_proof`) are silently dropped, so a widened entry (and any `ctx_exact`) rides past every check
- Severity: design/maintenance (latent: pcrec states pspans only on DELEG_PRE, never on a window site; no answer moves
  on pcrec's corpus). Effort: S (wf_old_fields gains the site-level clause kit_presence_check's non-ALL_PRESENT branch
  already has: `npspan || pspans || head_max || pres_proof` refused, + one G2-W refusal row). Blast radius: the window
  route's admission; pre-existing since D172 S2, but it is the EXACT family the subject closed one half of.
- The family: "a presence fact is stated only where it belongs". LC-1a's statement (landctx_design.md "The statement",
  BOTH bullet, r252 F16(c)) found that a window site's host `pred` never reaches `site_check` and closed the mf_pred
  half in window_check.c:32-37 (`omin`, `member_order`, `ctx_exact`). The mf_site half lives in compose.c:683-688
  (`kit_presence_check`: "`pspans` is for an ALL_PRESENT site only", `head_max`, `pres_proof`), which is likewise only
  on the site_check path; window_route (compose.c:1099-1110) runs `wf_check` instead, and wf_check (window_check.c:
  42-120) never reads `npspan`/`pspans`/`head_max`/`pres_proof`; window_legacy.c:121-142 memsets the translated site
  and copies only frame fields, so the statement vanishes.
- Repro: readers/d2/win.c (`kit/kd`, TREE=subject): a window site STMT/FIND/ASSIGN, one alt, one span 'a','b'. v0
  plain; v1 the same plus `npspan` 1, `pspans` = a member widened w=2 with `ctx_exact` 0xFF (bits at and above w, which
  pres_member_ctx refuses), `head_max` 7, `pres_proof` {'x',1,1,1}. Observed: both `mf_emit` rc=0, form `generic`, text
  byte-identical (382 bytes). Expected (by the rule the subject applied to `pred`): refused, naming the field, as the
  non-window path does.

## PROBED-AND-HELD

THE READER CENSUS (grep at SUBJECT over memfn/src/*.c *.h and src/gen for pspans, nterm, term[, term[0], alts[0],
spans[0], kit_pres_run/_span/_member_term/_ctx, ctx_exact, pres[, mf_run_reply; derived before reading "The readers
raised"; it matches that list plus the r251 J pcrec notes):
- (i) through an accessor: presence.c `member_key`, `kit_pres_picks` (P3/P4/P2/landmark masses: member_term, run_span);
  finder.c `fd_pres` (members count, run decide over the view, covered[], head/rest byte, MFTRACE FD `members=`);
  compose.c `span_byte` -> `pres_layout_check`; precheck.c `precheck_define` (`run_comment` len = view len);
  window_parts.c `run_part_terms` (reply indexes over the view, run_bytes/run_rank over view sets) and `wf_parts_check`
  (kit_pres_run only); presence.c `kit_run_floor` (run `omin` = position 0's, per the statement: correct unchanged).
- (ii) raw but sees only what it may: compose.c `pres_run_check`, `pres_member_ctx`, `kit_presence_check` (the
  validators; own term read at term[nterm-1]); presence.c `kit_pres_run`, `kit_pres_ctx` (the accessors themselves);
  finder.c `fd_pres`'s `q.span` -> only `need` (entry level); gate.c `pred_dir`/`pred_tabled`, compose.c `site_tabled`,
  `kit_last_stated`, `mf_rows_need`, precheck.c `single_byte`/`run_part`/`byte_landmark`, part_is_byte: read
  `pred`/`preds[]` only, never pspans; `kit_class_same` compares mf_class (no pspans). pcrec side: emit_dfa.c
  `req_pres_byte` (term[0]), memfn_sites.c `pres_record` (MFPRES runlen = raw spans[0].len), `stmt_record` (MFWSTMT raw
  start/len): pcrec builds only unwidened entries (req_pres_spans, emit_dfa.c:1570, nterm 1 / start 0) until unit 4,
  and all three are booked in landctx_design.md "Notes to main" (~1262-1285). pcrec readers of `mf_run_reply`
  (emit_dfa.c 1270-1300, 8522, 17908) index own positions: consistent with the new memfn.h wording.
- (iii) none found.
WRITERS of mf_pred / mf_site, ctx_exact left 0: pcrec's every builder goes through `pcrec_memfn_preds`/
`pcrec_memfn_site`/`pcrec_arena_alloc` (src/core/arena.c:280: "the returned memory is zeroed"); no stack mf_pred/mf_site
in src/ (grep: 0). Kit translations: window_legacy.c:122 memset; formhash.c fh_render calloc; window_parts.c
`wf_part_site` copies a `preds[]` part (cleared by pres_pred_clear, and wf_old_fields refuses it anyway);
`wf_parts_prepare` copies preds. G2: ctx_twin copies plain entries (ctx_exact 0) then widens; ctx_base memsets.
KIT-LEVEL TWIN beyond G2's (readers/d1/twin.c, kit/kd TREE=subject AND a copy linked to trs/build/libpcrec.a for
MFTRACE): 3-entry site (members 'y','x', run "abqc" L=4, omin -2), 5 widened variants (member w=1; both members w=8 with
full positions; run w=1 rare byte; run w=8; members w=8 and 3 + run w=8; ctx_exact patterns) x 12 configs (DFA-scan
OPTIONAL / VM REQUIRED x ON_MISS / ASSIGN head_max 3 x 3 proofs): `mf_pres_ports` picks (set_pick, set_leads,
dominated, landmark), the preds-less `mf_ask` class (npres, every link, pres_row, pres_led, run reply) and the 184
MFTRACE records: ALL byte-identical to the plain site (72 widened cases). Witness range: w 0..8, L 4, nterm 1..9.
The G2 twin does not compare ports, ask or trace; this covers them. Compiles used: 6 of 150.
SITE AUTHORIZATION: all 10 LC-1a-named sites edited (READERS-3 lists the 5 unnamed).
`kit_pres_member_term`'s nterm-0 fallback: reads zeroed term[0] of the run (empty set) — holds as its comment says.

## End

CRITIC COMPLETE
