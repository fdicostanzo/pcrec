# r237 verify (inline, coordinator; every CONFIRMED item is a quote or grep claim)
- RULING-1: HOLDS. decisions_at_freeze.md D168 add. 4 (around :9902-9905): "Each term is an EXACT byte set ... absent cell: a SUPERSET form and an absent cell are not built until a reader needs them"; :9899 "the assembly moves into `desc.c` when a second reader of the item exists (D77)". Note :441/:484 state {set, includes-absent, exact} as existing.
- RULING-2: HOLDS. D161 addendum 16 at decisions_at_freeze.md:9569; its text: "Home:** [MATCH-KNOWN] (its trigger, [KIT-VERIFY]'s build, is this); nothing is built until the census ... context-span sites". `grep -c 'add. 16'` in the note = 0. Add. 7 (:9506): "Context checks ... are not spans: pcrec tries the edge itself"; note :78 says "context checks included".
- RULING-4: HOLDS. memfn.h MF_MAX_BACK comment (:299-308) has no TRIGGER; the only "TRIGGER: a pcrec statement past it, refused naming" is at :682 (MF_WREACH).
- RULING-5: HOLDS (parts checked). tests/memfn/site_manifest.tsv: 0 `reseed`; run_deleg_sites.sh:207 parses MFPRES.
- RULING-6: HOLDS. Note's question 1 has no lettered answers; question 2 says "under answer B of question 1"; lib/pcrec.h:1207 "Bit 55 is the kit's". Superseded in part by FREEZE DRIFT (flip-recovery-bar RULED mid-round), see review.
- AGG-3: HOLDS. dfa.c:4205 `pcrec_dfa_reseed_writes`; in the note only at :136 (vocabulary list).
- AGG-5: HOLDS. Note :4, :34, :70, :83 say S19 for the producer; S19 (:173) is scanedge.c `in_degrees`.
- SITEMAP-1 / AGG-2 / AGG-4: HOLDS. `grep -c dfa_seed_can_be_scan_head` in the note = 0.
- FIRSTUNIT-1: HOLDS. S463 SAB_COUNT=1; `long long k = kb.v;` at emit_dfa.c:1186 and :8946, the following line differs (1187 comment "the run is the landmark..." vs 8947 "the re-ask's condition"); critic's location claim (1186, `emit_req_handoff_rest`) consistent.
- FIRSTUNIT-3: HOLDS. emit_sweep.py:790-799 compile_stream_stderr argv has no `-e`; utf8 enters through `--bases` (variants) or `--extra`.
- FIRSTUNIT-4: HOLDS. dfamemo.c:218 getenv("PCREC_DFA_BUILD_TRACE"), :262 prints s0_fresh=.
- REGISTER-1: HOLDS. `grep -c CAND-SPAN` in the note = 2 (both inside quoted trigger lines).
- Not re-verified (reading claims of lower consequence, stated with file:line by the critic): REGISTER-2..9, FIRSTUNIT-2/5/6/7/8, SITEMAP-2/3/4, AGG-1/6, RULING-3/7.
VERIFY COMPLETE
