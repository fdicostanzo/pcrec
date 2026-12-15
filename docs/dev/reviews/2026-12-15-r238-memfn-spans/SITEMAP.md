# SITEMAP findings: r238 memfn-spans

## Findings

### SITEMAP-1 (CONFIRMED; design/doc; effort S; blast: the kit's fold of [MEMFN-PAIRSTOP]/[MEMFN-PAIRSIMD] and R-53's k>=2 row)
The note's "Kit-side sites, named and NOT classed" paragraph (and S10-S12, "the kit's to say" at ~351) omits the kit's
ALREADY-BUILT members of R-53's family, and the C20 premise ("[MEMFN-PAIRSTOP] none") reads as "unbuilt" because it greps the TAG, not the names.
Evidence at T (export): memfn/src/finder.c:283-296 row `PAIR` (`SF_TWO_MEMBER`, "a window site's stop of two bytes, any two, at or past
the candidate: two memchr streams", Frank 2026-10-23; introduced bc675b020 2026-10-23); memfn/src/ofsskip.c `fn-pair` (fn_rows[] BODY, NOTES.md:176) with
kit.h:1128-1140 `ofs_pair_decl`/`ofs_pair_text`; memfn/src/vany.c (header: "find ... any of K arbitrary bytes, K 2..3 ... generalizes plan row
[MEMFN-PAIRSIMD], the K = 2 case"; NOT ROUTED; entry `mf_kernel_find_any`, memfn.h:2266; commit 37088db76 2026-10-29 lane simdset); vrun.c `fn-mfind`.
`grep -n 'vany|fn-pair|two-stream|finder\.c|ofsskip|vrun' spans_arch.md`: 0 hits for vany/fn-pair/ofsskip/vrun/two-stream outside the plan-row title list.
Observed vs claimed: plan rows say STATE:not-started / "filed, not built"; the any-two-byte window-site stop (PAIRSTOP's charter text) and the
SIMD any-of-2..3 kernel (PAIRSIMD's charter) exist, scalar-routed only for the window site (PAIR) and unrouted for vany. fn-pair's own applicability
is still "a two-member cube" (integration.md:934), so PAIRSTOP is PARTLY built (finder row yes, fn-pair body contract no) - SUSPECTED on that last point.
Why it matters for an arch note: k=2 is "where the existing PAIR row/fn-pair/vany live", a site fact the design step needs (R-53 asks "what a portable composition reaches").
Fix: add these four to the kit-side paragraph with a class (NEW-SEAM none; SHARED: the k>=2 row composes/absorbs PAIR, fn-pair, vany) and say which plan rows' STATE is stale.

### SITEMAP-2 (CONFIRMED; doc; effort S) [OPT-3-RUNEND] (a) is partly BUILT as the [OPT-5]/[SCANEDGE-SET] scan edge, which the note's S7 does not say
src/opt/scanedge.c:1-80: a scan chain includes the UNBOUNDED one-state chain ("`[a-z]*` ... F == u_0 ... what `*` and `+` are"), set-shaped (several classes, one
target) since [SCANEDGE-SET]; its precondition (2) is `pick_skip_states`' own accept rule. So "the skip loop generalised to EVERY self-looping state, scan the run
with the stay-set, transition once at the boundary" exists for scan-shaped self-loops (pins tests/memfn/pins/r4h_target/adv-edge-unbounded.c; emitted:
`.*=.*` w3 forward machine line 210 `while (... rx_forward_scan1[subject[scan_position]])`). Plan row STATE:not-started (2026-09-30 text) predates it. S7 classes the site
AS-IS "for the choice" which is right, but the note never tells the reader that the self-looping-state run-end skip of [OPT-3-RUNEND] (a) is EDGE's unbounded
form, so R-54's "every walker" and the "fifth state" WIDEN in S2 overlap S7's unbounded edge: which of the two a high-density self-loop state belongs to is decided by scanedge.c
(scan_span != 0 declines pick_skip_states, emit_dfa.c:5555). Say so in S2/S7 (one sentence).

### SITEMAP-3 (CONFIRMED; doc; effort S) S15 maps the priming walk's SYNC scan only; the table-chain walk of [PRIME-SPAN]'s body is unmapped
emit_dfa.c:7151-7203 `prime_walk_emit`: besides the sync scans (7180/7185, S15) there are the row walk loops 7191-7196
(`for (; position < at; position++) row = next[row*ncls + cls[subject[position]]]` and the reverse `while (position > at)`) and the FOLD arm (7160-7168, no loop).
[PRIME-SPAN] (plan row, requirement text) says "priming, forward counter and reverse pass step the run as a table chain": the priming chain is 7191/7195 (a WALKER, one of R-54's four named kinds), not the sync scan (a FIND).
The note's S15 and its walker-kind enumeration never locate (a) the plain row walk, (b) the "forward counter" and "reverse pass" walkers of the U3 `(?<!x{300})c+` witness (these are product-DFA states, i.e. S1/S7's machine, not a separate emitter - say so; I found no separate emitter: grep -nE 'counter walk' emit_dfa.c gives only prose).
Also unlisted, runs <= 3 so presumably out of family, but they are undelegated one-set skips in the emitted text: UTF-8 continuation-byte skips (w6 lines 105, 123, 174, 241; enc_utf8.c:66, 276, 347) beside S16's VALID SWAR skip; one sentence "not a family member: run length <= 3" would close the question.

### SITEMAP-4 (CONFIRMED; doc; effort S) binding-test readers of the STAY/EDGE/VMSPAN bytes are under-listed
The note names only `tests/memfn/pins/m6_target/` (VMSTRIDE). At T: tests/memfn/pins/r4h_target/{adv-stay-fwd,adv-stay-rev,adv-stay-view,adv-edge-counted-fwd,adv-edge-counted-rev,adv-edge-unbounded,adv-vmspan,adv-vmspan-it}.c
(pinned by tests/memfn/run_arm_pins.sh + pins/arms.tsv) freeze exactly the STAY site's emitted bytes the delegation unit (RM-1) must reproduce byte-identically;
tests/codegen/run_codegen_tests.sh:96-115 asserts `rx_(forward|reverse)_stay[0-9]+\[256\]` and the skip loop text for `.*=.*` and its failure text names `pick_skip_states`.
`grep -n 'r4h_target|adv-stay|run_arm_pins|run_codegen' spans_arch.md`: 0 hits (the note's RM-1 "Checks that bind" lists S01, S78, S227, S72, S614, run_deleg_sites.sh, make test-codegen generally).
Not examined (grep hits on 'stay|pick_skip_states' only): tests/bench/run_bench.sh, tests/growth/run_growth.py, tests/assertions/run_mline_diff.sh.

### SITEMAP-5 (SUSPECTED; class; low) classes I would give differently
- S15 ROW "CONDITIONAL on [PRIME-SPAN]'s schedule": R-54 itself names the PRIMING WALK as a walker kind in the facts the kit is told (requests R-54 "walker kind (forward DFA state, hosted-DFA seed state, VM class loop, priming walk; direction)"), so the walker-kind enumeration (FU-1) must carry it now even if the site is not delegated; S15 as CONDITIONAL is right for the DELEG row, wrong for the enum. Split the row.
- S16 VALID: AS-IS; I would class SHARED-ON-TAKING (same op SKIP/ADVANCE one SET term, manifest says "the kit chooses the form"): it is the family's only non-DFA/VM instance and the manifest row already types it SKIP/ADVANCE. Cheap to restate.
- S1/S2/S4/S5 classes restate flipcand rev 3 (R1); flipcand S16/S29/H12/RM-5 do map them (grep counts in flipcand: pick_skip_states 17, stay_advance 5, dir_fwd_skip 5, stay_set 9, emit_stay_table 5, emit_scan_loop 5, nskip 3, skip[4] 3).
- Consumer-side sites NOT mapped by flipcand rev 3 and so by the note alone: vm_span_advance (0 hits), edge_advance (0), prime_walk_emit (0), u8_defs_valid_upto (0), is_stop (0). The note maps all of these (S7, S8, S15, S16, S3) - held.
- No class change proposed for S3, S6, S7, S8, S9, S10-S14, S17.


## PROBED-AND-HELD
- My independent list (SITEMAP/my_sites.txt, from R-53/R-54/plan vocabulary, before opening the note) vs the note S1-S17: every PCREC-side item matched a note row (a=S1, b=S4, c=S2, d=S5, e=S7, f=S8, g=S15, h=S10/S11/S12, i=S1/S2 + flipcand, j=S1); every item I derived that the note lacks is in SITEMAP-1..3. Second source (the note's VOCABULARY list) added nothing new.
- C1 9 hits (NOTES.md 1, emit_dfa 5, scanedge 3): HELD. C2 5505-5568 prints bestcnt=191/pass<4/state_acc_varies/scan_span/stay>bestcnt: HELD (read 5505-5570). C3 9 lines: HELD (6363,14568,14600,14602,14604,14862,14863,15078,15079). C3b 3 (15190,15879,16750): HELD. C4 12 rows; FIND 5 / SKIP 4 per .def: HELD. C5 advance_site( 5 call/def lines + decl; 3 builders: HELD. C5b 3: HELD. C6 6 PcrecFind builders + 4 direct pcrec_memfn_site (OFS 8585, PRE 9908, COVER known.c 664, N7 memfn_sites.c 1010): HELD. C9 14 delegated / 2 pending (VALID, PRIMESYNC): HELD. C10 `pcrec_memfn_advance_site` has 0 site_kind lines; find_site writes site_kind at 7869: HELD. C14 pcrec writes only cand_ppm_hi (memfn_sites.c:500): HELD. C20 per-tag commit counts reproduce (all=1/1/4/2/3/2/3/0, code(src memfn/src cli lib)=0 each): HELD literally (see SITEMAP-1 on what the premise hides). C7, C11-C13, C15-C19 not re-run (outside the site question; C15/C16 line anchors spot-read via memfn_sites.c 1046-1058: ok).
- Line anchors re-read at T: dfa_form_derive 14481, emit_scan_loop 14983, is_stop comment 6544, pf_comment_memchr 7605, pf_comment_bcls 7618, find_site 7837, pcrec_emit_find 7901, find_define 7915, find_use 7942, site_kinds 1486, site_kind_of 1508, emit_scan_edge 14340, edge_advance 14317, stay_advance 10519, known.c 660, cand_rows first-class 11948 / memchr 11960: all match.
- C8 witnesses re-compiled (5 of 40 compiles; Pattern: header checked): w1 vm, only span loop line 674 bitmap, no stay/memchr: HELD. w2 dfa, line 171 start scan `!rx_can_begin_match`: HELD. w3 `.*=.*` dfa, stay skips at 226 (reverse) and 337 (anchored): HELD (forward machine is a scan1 edge at 210). w4 dfa, no stay table: HELD. w6 (--features all -e utf8) dfa, line 88 sync loop: HELD.
- Sub-part (planned/pending rows, name grep in code at T + `git log --grep` bea851562 subject lines): R-53, R-54, [CLASS-RUN-SKIP], [CAND-SPAN], [OPT-NEG] (grep 'not-equal|not-in-small-set|opt-neg|NOT_EQUAL' in src+memfn/src: 0 hits; axis I has range+bitmap only), [PRIME-SPAN] as a span SCAN: NOT built. PARTLY built under other names: [OPT-3-RUNEND] (a) = scan edge unbounded chain (SITEMAP-2); [MEMFN-PAIRSTOP]/[MEMFN-PAIRSIMD] = finder.c PAIR row, fn-pair, vany.c (SITEMAP-1); PRIMESYNC = built and emitted, only the DELEG row is pending (manifest `pending`, accurate); VALID = built and emitted (u8_defs_valid_upto SWAR), delegation pending (accurate).


## End
CRITIC COMPLETE
