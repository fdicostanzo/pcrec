| site (grep) | line | machine | restart / read | case (premise) |
|---|---|---|---|---|
| LOCATE `char-step` (CR_DFA) | 11448 | island machine | OUT: no NEXT rows (emit_island) | OUT (no restart) |
| LOCATE `empty` (CR_DFA | CR_ATTEMPT) | 11457 | - | no scan | OUT (no restart) |
| LOCATE `rev-end` (CR_DFA) | 11478 | reverse DFA, then a relocate | relocate: a forward entry at the walk's start (an ENTRY) | row `entry` (D6 from the reverse walk) |
| LOCATE `cover` (CR_DFA) | 11502 | - | no forward restart | OUT (no restart) |
| LOCATE `landmark-walk` (CR_DFA) | 11527 | reverse walk, then a relocate | relocate: forward entry at s* WITH its NEXT block | row `entry` (D6 from the walk) |
| LOCATE `composite` (CAND_ALL_ROUTES) | 11539 | forward DFA | the default forward scan (its NEXT rows above) | - |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11619 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11629 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11635 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11644 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `scan-from-startpos` (CAND_ALL_ROUTES) | 11649 | forward DFA | the entry at f (find-all re-enters here) | the plain scan (P0) |
| NEXT `run-pinned-bounded` (CR_DFA) | 11673 | forward DFA | as offset-set-bounded | Lemma D (a) |
| NEXT `run-pinned` (CR_DFA) | 11682 | forward DFA | as offset-set (run term) | Lemma D (a) |
| NEXT `offset-set-bounded` (CR_DFA) | 11689 | forward DFA | as offset-set; miss = the n-1 fall-back (always a move) | Lemma D (a); Thm 4 |
| NEXT `offset-set` (CR_DFA) | 11697 | forward DFA | FRESH on a move, KEEP on none (K182 land); NOMATCH miss | Lemma D (a); Thm 1 (a)/(b)/(e), Thm 4 |
| NEXT `handoff` (CR_DFA) | 11707 | forward DFA | FRESH at hit - K on a move (K >= 0 only: K < 0 fails loud) | Lemma D (b); Thm 4 |
| NEXT `first-memchr-bounded` (CR_DFA) | 11713 | forward DFA | the DFA hat: FRESH only where moved | Lemma D (a); Thm 4 |
| NEXT `first-class-bounded` (CR_DFA) | 11721 | forward DFA | the DFA hat: FRESH only where moved | Lemma D (a); Thm 4 |
| NEXT `first-class` (CR_VM) | 11731 | VM attempt loop | OUT: no forward_state; an attempt-start skip | OUT (not a DFA restart) |
| NEXT `memchr-bounded` (CR_DFA) | 11737 | forward DFA | PARKED; miss clamps to n-1 | Lemma D (e); row `parked` |
| NEXT `memchr` (CR_DFA) | 11743 | forward DFA | PARKED (state kept; WALK by self-loop at s0); unbounded miss = NOMATCH | Lemma D (e); row `parked` |
| NEXT `byte-class-bounded` (CR_DFA) | 11749 | forward DFA | PARKED; miss clamps to n-1 | Lemma D (e); row `parked` |
| NEXT `byte-class` (CR_DFA) | 11756 | forward DFA | PARKED; unbounded miss = NOMATCH | Lemma D (e); row `parked` |
| NEXT `pred-memchr` (CR_ATTEMPT) | 11767 | ATTEMPT per-start loop | OUT: no forward_state | OUT (not a DFA restart) |
| NEXT `none` (CAND_ALL_ROUTES) | 11769 | any | no restart | - |
| RECOVER `pinned` (CR_DFA) | 11889 | - | reads f | D4 |
| RECOVER `end-minus-width` (CR_DFA) | 11895 | - | reads (end) | D4 |
| RECOVER `landing` (CR_DFA) | 11902 | - | reads the LAST LANDING (written by every NEXT block) | D4 per form; ADMIT precondition `landing` (RS-3) |
| RECOVER `reverse-pass` (CR_DFA) | 11908 | reverse DFA | reads (end, f, s) | D4: a restart keeping the end keeps the start |
| emit_dfa.c /landing_position = %s;/ | 7477,15010 | forward DFA (pf_close) | every NEXT block records the landing | read only by RECOVER `landing` (RS-3) |
| emit_dfa.c /subject_length - %s < %s\) return 0\|< %sULL\) return 0\|minw/ | 6349,6353,7466,7473... | forward DFA (pf_close) | the minw NOMATCH exit after KEEP/FRESH | minw = the pattern's width fact, valid for EVERY cell (RS-6) |
| emit_dfa.c /^void pcrec_emit_start_zero\(/ | 936 | entry (START0 SEEK) | moves search_from on ill-formed text | an ENTRY; its D6 is libpcre2's ill-formed-start behaviour (K73), not a pattern fact |
| emit_dfa.c /^void pcrec_emit_end_window_clamp\(/ | 1007 | entry (end window) | raises search_from | an ENTRY; D6 from the end window |
| emit_dfa.c /^void pcrec_emit_req_attempt_reentry\(/ | 8806 | VM attempt loop | attempt re-entry (K < 0 allowed) | OUT (not a DFA restart; erased-scope) |
| emit_dfa.c /pcrec_nfa_has_bot/ | 929,10689,18065 | routing | BOT / \G patterns routed to ENG_ATTEMPT | premise (ii) of D3 (RS-4) |
| emit_dfa.c /req_k_reentry_sound/ | 8726,8735,8765,10176... | forward DFA / VM hybrid | the K < 0 handoff NEXT refusal | Lemma D (c) has no emitted NEXT instance (RS-17) |
| emit_dfa.c /search_from = lmwalk_start;/ | 16308 | landmark walk relocate | forward entry at s* (scan with its NEXT block) | row `entry` |
| emit_dfa.c /search_from = revend_start;/ | 15654,16159 | rev-end relocate | forward entry at the walk's start | row `entry` |
== rssites VERDICT GREEN
