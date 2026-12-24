# CRITIC sitemap: caretarch (r329)

## Independent site list (written before opening the note)

Independent list (from requirements + grep over T/src, cli, lib, memfn/src, T/tests, T/docs/spec), BEFORE opening the note. Paths under T.
Routing / the BOT question
 I1 core/internal.h:1871 pcrec_bot_node (the one predicate); ctxfn.def MLINE_BOL, SUBJECT_START rows; ctxfn_reads_absent_prev
 I2 ir/nfa.c:1703 pcrec_nfa_has_bot; core/compile.c:4088-4190 (UNANCH vs ATTEMPT arm: rnfa, reverse DFA, scanedge, anchored DFA, revend, lmwalk built only in UNANCH arm; attempt arm has island internal error)
 I3 ir/nfa.c:1420 start_anchor_visit / pcrec_start_anchor_of; opt/select_engine.c:459-475 island `ix_start_anchor` row
 I4 opt/select_engine.c:499-586 bot_outside_looks / attempt-look admission row; :706
 I5 facts/startanch.c (PCREC_SANCH_*), facts.c:461/728, facts.def START_ANCHOR
Reverse / forward machine
 I6 ir/dfa.c:3372-3383 left_abs = reverse?false:bot_ok; :4094-4103 DFA_INVARIANT reverse must not read absent prev; make_state start states s0/s1u/s1g (:4306)
 I7 ir/dfa.c:4625-4640 boundary_start / start_beyond_seed; ir/nfa.c wrap_unanchored (self-loop, K50 gate)
 I8 ir/dfa.c island chr_bots (bytes, unrelated name)
Attempt-route readers (switch/==)
 I9 gen/emit_dfa.c cand_route_of:4354; emit_attempt:17402; emit_empty_attempt; locate rows needs ATTEMPT:12017-12110; match rows :12517-12548; BOUND rows :12405-12435; mline_find_of :9828/9893; req one-attempt :9976-10051; pcrec_emit_one_attempt (internal.h:10527, emit_vm 14861, emit_dfa 11908/11923/19079); site-kind attempt :1544; comp_shell :2252; :5458 (never-match on attempt); stamps :18307/18344/18841/18924; hyb-reseed anchored row :12375
 I10 facts/kset.c:708 (engine==ATTEMPT: never_matches from one DFA)
 I11 core/compound.c:240-248 compound driver's attempt conditions; gen/emit_compound.c:95 search_from==0
 I12 memfn: MF_SK_DFA_ATTEMPT / CL_DFA_ATTEMPT (finder.c, fields.def:166), memfn_sites.c:815
 I13 dump/axes_dump.c:410,435,1250 (ENG_ATTEMPT prose)
Walks treating BOT specially
 I14 facts/endwin.c:154,326; facts/widths.c:132 (CTX_PIN_START → EM_S); facts/startset.c:155; facts/landctx.c (137..810); facts/req.c:1709
 I15 opt/possessify.c:297,332,735; opt/derive.c:259,346; opt/mrl.c (CTX cases); opt/span.c:37,439 (in_mline); opt/callout.c:428; parse/definitions.c:445; opt/revdet.c; gen/lmwalk.c
 I16 gen/known.c:380-398 (absent_before, s0 vs seed; boundary_start) 
VM
 I17 gen/emit_vm.c:9130-9215 (VMCTX_*, `scan_position > 0 &&`); :12330/:14298 vm bound/anchor; VM-BOUND rows emit_dfa :12405-12435; vm-anchor-bound :12415-12435
 I18 parse/parse.c:154-161, 1821 (node creation), mod_assertions.c:89 (lb_raise 1 for \A)
Tests / spec
 I19 tests/codegen/{run_search_pinned,run_dfa_stamps,run_anchored_match,run_prechecks,run_codegen_tests,run_facts_checks,run_fallback_table,cand_rows_check.py,cand_oracle_witnesses.tsv}, tests/core/start_readers.tsv, tests/memfn/*manifest/census, tests/assertions/{wordb_engattempt,absolute,multiline}.rxt, tests/anchored/run_anchored_diff.sh, tests/mech sabotages (S1157, S235, S306, S307, S1701-S1713, S4022 ...), tests/startset, scripts/emit_sweep.py
 I20 docs/spec/{match_api,tuning,limits,facts_listing}.md


## Findings

### SITEMAP-1 — CONFIRMED — severity ANSWER (pre-existing on T and on main 2b6cfdbd6; not caused by the note) — a split's `<prefix>_match` reports a match that starts elsewhere
`(?:^|b)a$`, default options (`--features all`), subject `xxxxxba\n`: `rx_match` at pos 0, 1 and 2 returns 2; libpcre2 10.46 ANCHORED at those positions returns no match; `rx_search` is right. Same with `(?:^|b)a\z` on `xxxxxba`. Also `aba\n` pos 0 -> 2 (ANCHORED: -1). `ba$` (no split) and `\Gba$` alone are right.
Command: `R/kit/pc.sh T rx.c '(?:^|b)a$'` + a 6-line driver (`R/sitemap/a/m2.c`), and the same with /home/pcrec/projects/pcrec/build/pcrec (read-only use). Found by `R/kit/cmp2.sh T ROW2 NEW '(?:^|b)a$' byte fuzz 61620a 400 9` (5 different: ROW2 right, T wrong).
Cause as read in the artifact: `rx__match` calls `rx__f_search(..., ctx->pos, ...)` and returns its length with NO `start == ctx->pos` test (src/gen/emit_compound.c ~:120-160, comment "A's one bounded attempt at ctx->pos"); that part is `\G`-pinned but first clamps `search_from` up to the end window (`subject_length - 3`), so the pinned attempt moves. Contract: match_api.md §3.2¶1.
Effort S-M. Blast: every split artifact with an end window (population not counted). Note: S7/S8/RM-3 keep this client; §"Found on the way" should carry it, and it needs a known-issue entry (none found by grep of known_issues.md for split/_match).
Fix sentence: "A split's match-here must not take a window that moves its pinned start (or must reject a start that is not ctx->pos); filed as its own K entry, independent of this feature."

### SITEMAP-2 — CONFIRMED (readers) / SUSPECTED (harm) — design/speed — S5 lists two "all atoms" readers; the `present` row changes what atom 0 is, and more readers take atom 0 as "a plain byte"
With `present`, atom 0 (UPC_PLAIN, core/internal.h:3416, "keeps its name as atom 0") is "no character", mapped by no byte. Besides interior_dead (dfa.c:4669) and dfa_gstart_dead (emit_dfa.c:4975): `pcrec_dfa_needs_seed` (dfa.c:4573, s1u[u] against s1u[UPC_PLAIN]), `pcrec_dfa_gseed_varies` (:4611), `pcrec_dfa_boundary_start` (:4636, `s0 != s1u[UPC_PLAIN]`), dfa.c:4277-4282 (s1u[UPC_PLAIN] built as the interior start), emit_dfa.c:17781-17798 (s1g/s1u[UPC_PLAIN] emitted as the interior target), scanedge.c:415-427 (seed targets over all atoms), emit_dfa.c:15335. needs_seed is then true for every `^` machine whose byte atoms agree (`(?:^|b)x` on ROW2 emits 3-cell seed tables, as `(?<![\s\S])` does on T today), so this is conservative where I looked; no wrong answer shown. interior_patch.py changes only the two.
Fix sentence: "RM-2 names every reader of atom 0 as an ordinary byte's atom (grep UPC_PLAIN, natoms), not the two dead-start loops; the design says which must ask 'an atom a byte maps to'."

### SITEMAP-3 — CONFIRMED — maintenance/design — S4 "the flag goes": `left_abs` has a second reader the row does not name, and the trial did not remove it
`grep -n 'left_abs\|up_abs' src/ir/dfa.c`: :3383 `sd.up_abs = m->reverse ? sd.left_abs : sd.right_abs;` (the checkers' upcoming side, read at :3002/:3010/:3094 for payload ends), besides the closure arm :2963. Reverse up_abs is always false today; if it is re-derived from the atom it can become true at atom 0. row_patch.py rewrites only :2963, so deleting the flag is untried. Sabotage rows anchored on those lines: S1160 (SAB_BEFORE is `sd.left_abs = m->reverse ? false : bot_ok;`), S3794 and S4193 (`sd.up_abs = ...left_abs...`).
Fix sentence: "S4: the closure's read moves to the present bit; up_abs (reverse: never absent) keeps its own statement; S1160/S3794/S4193 are re-aimed."

### SITEMAP-4 — CONFIRMED — maintenance — S3's command (C-5 `ctx_rows\[`, 5 lines) misses the sites a new row has to visit
`grep -n 'CTXROW_' src/ir/dfa.c` = 11 lines: the enum :160, `r == CTXROW_CTX` :557/:581, knob mask :596 and :4245-4247, `d->clsctx` :709, :800, island vectors :863. row_patch.py itself has to edit the enum, the entry-dedup line and the clsctx test (`== CTXROW_CTX` -> `!= CTXROW_NOSTART`): a third row breaks a two-row assumption. S3 as "ROW" reads as a table entry only.
Fix sentence: "S3 is ROW plus the readers that assume two contributor kinds (grep CTXROW_)."

### SITEMAP-5 — CONFIRMED (by code) — design — the `pinned` row reads a fact that a VM-only harness lever empties, and the fact's other readers are not in the map
The note (table bullet): "`pinned` is known before any machine is built: the tree fact pcrec_fact_start_anchor". facts.def:52 gives START_ANCHOR `PCREC_XKEY(VM_ANCHOR_BOUND)`; facts.c:195-200 answers PCREC_SANCH_NONE when denied. So `--harness=no-vm-anchor-bound` would move `^abc` off `pinned` on a DFA artifact (different scan, different bytes; a VM-named axis moving the DFA form, seen by test-axes). Other readers with no row: hyb-reseed `anchored` and vm-anchor-bound rows (emit_dfa.c:11928-11930, :12375-12433), emit_attempt's two agreement checks :17608-17614, emit_vm.c:14298; its walk src/facts/startanch.c. They read the fact and are likely AS-IS.
Fix sentence: "`pinned` asks the property without the VM lever's denial (or the design says the lever now also denies the DFA's one attempt)."

### SITEMAP-6 — CONFIRMED — maintenance — the map has no test-tree row (S17 is spec text only)
tests/codegen/run_dfa_stamps.sh:476 (`witness attempt memchr '(?m)^ERROR'`) and cand_oracle_witnesses.tsv:106 (`pred-memchr - (?m)^ERROR`) go red at U-B; tests/memfn/site_manifest.tsv:63 is the MLINE site U-B deletes (row :55 names it too). tests/mech: S1160's SAB_EXPECT_REASON says it is unreached because `(?m)^` builds no reverse machine — the feature makes it reachable and its expected verdict flips; S3794/S4193 (SITEMAP-3); S223 (start_pinned_assert_routing, S15 deletes/restates); S4022 (attempt-look). No command of sites.sh looks outside src/ and docs/spec.
Fix sentence: "S18: tests that name these: stamp witnesses, memfn site manifest, sabotage rows anchored on S4/S15 text (scripts/anchor_map.py), S1160's verdict."

### SITEMAP-7 — CONFIRMED — doc — "17 site-map rows, 13 of them changed" does not count
AS-IS in the table: S6, S8, S10, S11, S12, S14, S16 (7). Changed: S1-S5, S7, S9, S13, S15, S17 = 10 (11 if S11's later deletion counts).

### SITEMAP-8 — CONFIRMED (route) — design — moving `^` to the UNANCH arm brings it to machinery no row names
compile.c:4088-4150 builds only on that arm: the reverse DFA, pcrec_scanedge_dfa (x2), build_anchored_dfa (S14, the only one listed), revend_choose_form, lmwalk_build, pcrec_facts_seal_e3; kset.c:708 (`engine == PCREC_ENG_ATTEMPT ? one DFA : the pair`, the second and last reader of the engine enum with emit_dfa.c:4356) switches to the pair proof. No sites.sh command greps PCREC_ENG_. `(?:^|b)a$` / `(?:^|b)[a-z]*x$` on ROW2 stamp RX_DFA_SCAN "rev-end": `^` in the reverse-from-end walk, evaluated at its floor by dir_rev_bound_accept (C-28 is run, no row cites it). Answers held where I fuzzed (see below), so AS-IS rows, but the design and its gate need them named.
Fix sentence: "A row: the ordinary arm's machines and walks (scan edge, rev-end, cover, landmark walk, E3 facts, never_matches' pair proof) now meet `^`; AS-IS, each needs a witness in U-A."

## PROBED-AND-HELD
- sites.sh re-run on T: output identical to results/sites.txt (31 commands). The commands the rows cite print what the rows claim, apart from the scope limits in SITEMAP-4/-6/-8.
- The two PCREC_ENG_/route sources (cand_route_of, the compile_driver fork) and the bot-predicate callers (nfa_has_bot, start_anchor_of, bot_outside_looks, island row) match my independent list: S1, S2, S13.
- `(?:^|b)x` on ROW2 takes the same form as the look-behind spelling on T (handoff, unwrapped).
- `(?:^|b)[a-c]*x$`, T vs ROW2, 400 texts / 8,278 questions: 0 different (rev-end with `^`).
- compound.c A1 (S7) and the walks reading the tree (possessify, widths, endwin, derive, span, callout, definitions): read the tree or CTX class, unaffected by a contributor row (S16 holds).

## End
CRITIC COMPLETE
