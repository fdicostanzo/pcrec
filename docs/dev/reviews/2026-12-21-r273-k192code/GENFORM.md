# CRITIC GENFORM: k192code

## Findings

GENFORM-1 | CONFIRMED | doc | effort XS | tuning.md 2.43¶3c (subject docs/spec/tuning.md:998)
  input: '(?<=ab)ab[a-z]*q' --engine=dfa, with and without --memfn=no-precheck-assign-byte (kit emit, diff).
  observed: the deny moves the artifact: gate_113_position at the entry and at the re-entry becomes the generic byte loop. It is a RUN-landmark pre-check.
  expected by the sentence: "pcrec's site of that shape is [REQ-HANDOFF-L1]'s byte landmark ... on a run-landmark pre-check (a different row) the deny is accepted and moves no artifact." Now false. registry.md:171 was updated to "Two pcrec sites" and cites this very paragraph, so the two specs contradict each other. Fix in 2.43¶3c.

GENFORM-2 | CONFIRMED (reading + emit) | doc | XS | tuning.md 2.41¶7a (:954)
  "Under --memfn=no-fd-pres-pick an emitted pre-check also tests every member and the whole run, after the landmark it keeps". Input '(?<=ab)ab[a-z]*q[a-z]*j' --engine=dfa --memfn=no-fd-pres-pick: subject asks gate_113 AND gate_106 before rx_reqrun (entry and re-entry); base asked j (rq_set) after the run. Members now precede the kept landmark on gated artifacts. "at the entry and at the re-entry alike" still holds only as "once passed" (¶8a).

GENFORM-3 | CONFIRMED (reading) | doc (comment false for a case) | XS | emit_dfa.c:1696-1710 comment vs :1918-1923
  req_gates_kept's comment says "A byte the landmark HOLDS needs none", and tuning ¶8a/registry describe gates for bytes "the landmark does not hold". The code is all-or-nothing: once ANY part is unheld, the head (`if (nrun && gate >= 0)`) and EVERY rest member become gates, held or not. Harmless to answers and cost (one extra local); the comment should say so (or gate only unheld parts and keep held ones in `site`).

GENFORM-4 | CONFIRMED (mechanism, read in emitted text) | doc | XS | tuning ¶8a, emitted comment in emit_req_gates, emit_dfa.c (prefilter locals comment ~:15784)
  "one search reads the subject at most once for each such byte" / "so a search reads the text once". In a VM hybrid the gate local is declared per PREFILTER CALL (`size_t gate_113_position = search_from;` in rx_prefilter; pattern '[a-z]{0,3}ab(?>x|xy)q'), and one rx_search calls the prefilter once per failed attempt (K195). The bound is per forward scan, not per search. No speed cliff shown (my loads probes on that shape stayed linear; for an exact prefilter the gate byte is near). Say "one forward scan". The K195 fix should carry gates and landmark in the same memory.

GENFORM-5 | SUSPECTED | maintenance | S | emit_dfa.c:1707-1718 vs req_whole_holds_byte (:10269)
  Second spelling of "does the landmark hold byte b": req_gates_kept loops cls->run.ver_lo..ver_len with pcrec_run_byte; req_whole_holds_byte loops 0..whole_len; req_parts_in_whole is the same question over head+rest. One `req_run_holds_byte(r, lo, len, b)` serves both (coding.md 2.3). Also the header `for (int i = nrun && gate >= 0 ? -1 : 0; nrun && i < nrest; i++)` hides two cases (-1 = head; !nrun = never loop) behind a loop condition; plain `if (!nrun) return nrest > 0 && ...;` reads better. (cube positions: pcrec_run_byte returns -1, so not "held": checked, correct.)

GENFORM-6 | SUSPECTED (architecture) | maintenance | row text XS; shared form S-M | architecture.md register
  "A hit kept and asked again only when passed" is now written twice: emit_req_gates (`if (gate_N < pos) { ask }`) and emit_req_landmark_move (same test, plus the K<0 variant), with separate local declarations at entry/prefilter (result_decl vs `= search_from`). The kit already has a third answer to the same class (ofs_pair's bounded doubling look-ahead, ofsskip.c:327), and K195 is a fourth. coding/architecture "Notice siblings: at about three members, propose the unified table"; rows 21 (where the search resumes) and 22 (asking cadence) are adjacent but neither names the MEMORY of a filter's hit. Owed: a register row (or a widening of row 21): "one kept-hit primitive: local, staleness test, ask; its owner is whoever outlives the re-ask". Event: the K195 fix. Also the gate split is a bool branch in req_site_define, not a row, and no stamp/listing says which bytes are kept (decision not observable); fold that into the same row.
  UNLOCK (trigger: a measured loss cell where handoff-attempts declines, D77): with kept hits, req_parts_in_whole stops being a decline reason. handoff-attempts and handoff-attempts-unbounded could admit VM patterns with an unheld set byte (today entry-only / none), since each gate then reads once per search. Same memory moved to the caller also covers K195's gate/landmark rescans.

## PROBED-AND-HELD

(a) Sibling survey, emitted sites that re-ask a search in a loop (subject tree):
  - forward-scan re-entry landmark (emit_dfa.c:9187 emit_req_landmark_move): remembers (landmark_position).
  - kept gates (emit_req_gates, ~:1780): remember (gate_N_position).
  - offset-set / run-pinned / memchr / byte-class / start-byte prefilter rows (cand_rows NEXT, emit_dfa.c:12160-12232): bounded, one search from scan_position and the scan moves to its hit.
  - kit two-stream finds (ofsskip.c:358 ofs_pair_text; window B-pair): bounded per call by doubling look-ahead. window_find.c:66 B-memchr: candidate advances to the hit.
  - precheck.c gate/landmark/set_rest (:300-400): once per search call.
  - landmark walk (emit_dfa.c:16845-16876, LMHIT): monotone, landmark_position++.
  - VM attempt re-ask (emit_vm.c:14015): remembers; declines where unheld (req_parts_in_whole). Start-set seek: monotone.
  - VM hybrid prefilter re-run (emit_vm.c retry): SAME DEFECT, already filed K195 (main), not re-reported; see GENFORM-4.
  - find-all across calls: probed 'a(?=[^!]*z)' on 'a '*n+'z' (loads 4.00x per doubling, n to 16k). Each match's lookahead itself reads to z, so it is semantic cost, not this class. Necessary consumed bytes lie within the match.
  - checker prime walks (emit_dfa.c:7390-7445): windowed by `before` (unbounded only when the side is whole; not a search-with-memory site, not probed).
  No new same-defect site found.
  Loads probes: 2 hybrid prefilter shapes linear (subject vs base identical on '[a-z]{0,3}ab(?>x|xy)(?=[0-9]*z)', which has no gate).
(b) registry.md `precheck-assign-byte` line agrees with what the compiler emits (deny moves entry and re-entry gates). 2.41¶8a re-entry sentence agrees with '(?<=ab)ab[a-z]*q' emitted text apart from GENFORM-4. struct MemfnPre, req_site_define, emit_req_reentry_use headers are current. docs/guide has no sentence on this; match_api.md re-ask text is VM-only and unaffected.
Compiles: ~32 of 150. Longest subject: n=16385 (loads).

## End

CRITIC COMPLETE
