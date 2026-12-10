| site (grep) | line | machine | restart / read | case (premise) |
|---|---|---|---|---|
| LOCATE `char-step` (CR_DFA) | 11325 | island machine | OUT: no NEXT rows (emit_island) | OUT (no restart) |
| LOCATE `empty` (CR_DFA | CR_ATTEMPT) | 11334 | - | no scan | OUT (no restart) |
| LOCATE `rev-end` (CR_DFA) | 11355 | reverse DFA, then a relocate | relocate: a forward entry at the walk's start (an ENTRY) | row `entry` (D6 from the reverse walk) |
| LOCATE `cover` (CR_DFA) | 11379 | - | no forward restart | OUT (no restart) |
| LOCATE `landmark-walk` (CR_DFA) | 11404 | reverse walk, then a relocate | relocate: forward entry at s* WITH its NEXT block | row `entry` (D6 from the walk) |
| LOCATE `composite` (CAND_ALL_ROUTES) | 11416 | forward DFA | the default forward scan (its NEXT rows above) | - |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11496 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11506 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11512 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `handoff` (CAND_ALL_ROUTES) | 11521 | forward DFA / VM | the ENTRY: FRESH at h, accept read (K >= 0 and K < 0) | row `entry`; Lemma D (b)/(c), Lemma G |
| FIRST `scan-from-startpos` (CAND_ALL_ROUTES) | 11526 | forward DFA | the entry at f (find-all re-enters here) | the plain scan (P0) |
| NEXT `run-pinned-bounded` (CR_DFA) | 11550 | forward DFA | as offset-set-bounded | Lemma D (a) |
| NEXT `run-pinned` (CR_DFA) | 11559 | forward DFA | as offset-set (run term) | Lemma D (a) |
| NEXT `offset-set-bounded` (CR_DFA) | 11566 | forward DFA | as offset-set; miss = the n-1 fall-back (always a move) | Lemma D (a); Thm 4 |
| NEXT `offset-set` (CR_DFA) | 11574 | forward DFA | FRESH on a move, KEEP on none (K182 land); NOMATCH miss | Lemma D (a); Thm 1 (a)/(b)/(e), Thm 4 |
| NEXT `handoff` (CR_DFA) | 11584 | forward DFA | FRESH at hit - K on a move (K >= 0 only: K < 0 fails loud) | Lemma D (b); Thm 4 |
| NEXT `first-memchr-bounded` (CR_DFA) | 11590 | forward DFA | the DFA hat: FRESH only where moved | Lemma D (a); Thm 4 |
| NEXT `first-class-bounded` (CR_DFA) | 11598 | forward DFA | the DFA hat: FRESH only where moved | Lemma D (a); Thm 4 |
| NEXT `first-class` (CR_VM) | 11608 | VM attempt loop | OUT: no forward_state; an attempt-start skip | OUT (not a DFA restart) |
| NEXT `memchr-bounded` (CR_DFA) | 11614 | forward DFA | PARKED; miss clamps to n-1 | Lemma D (e); row `parked` |
| NEXT `memchr` (CR_DFA) | 11620 | forward DFA | PARKED (state kept; WALK by self-loop at s0); unbounded miss = NOMATCH | Lemma D (e); row `parked` |
| NEXT `byte-class-bounded` (CR_DFA) | 11626 | forward DFA | PARKED; miss clamps to n-1 | Lemma D (e); row `parked` |
| NEXT `byte-class` (CR_DFA) | 11633 | forward DFA | PARKED; unbounded miss = NOMATCH | Lemma D (e); row `parked` |
| NEXT `pred-memchr` (CR_ATTEMPT) | 11644 | ATTEMPT per-start loop | OUT: no forward_state | OUT (not a DFA restart) |
| NEXT `none` (CAND_ALL_ROUTES) | 11646 | any | no restart | - |
| RECOVER `pinned` (CR_DFA) | 11766 | - | reads f | D4 |
| RECOVER `end-minus-width` (CR_DFA) | 11772 | - | reads (end) | D4 |
| RECOVER `landing` (CR_DFA) | 11779 | - | reads the LAST LANDING (written by every NEXT block) | D4 per form; ADMIT precondition `landing` (RS-3) |
| RECOVER `reverse-pass` (CR_DFA) | 11785 | reverse DFA | reads (end, f, s) | D4: a restart keeping the end keeps the start |
| emit_dfa.c /landing_position = %s;/ | 7354,14887 | forward DFA (pf_close) | every NEXT block records the landing | read only by RECOVER `landing` (RS-3) |
| emit_dfa.c /subject_length - %s < %s\) return 0\|< %sULL\) return 0\|minw/ | 6297,6301,7343,7350... | forward DFA (pf_close) | the minw NOMATCH exit after KEEP/FRESH | minw = the pattern's width fact, valid for EVERY cell (RS-6) |
| emit_dfa.c /^void pcrec_emit_start_zero\(/ | 926 | entry (START0 SEEK) | moves search_from on ill-formed text | an ENTRY; its D6 is libpcre2's ill-formed-start behaviour (K73), not a pattern fact |
| emit_dfa.c /^void pcrec_emit_end_window_clamp\(/ | 997 | entry (end window) | raises search_from | an ENTRY; D6 from the end window |
| emit_dfa.c /^void pcrec_emit_req_attempt_reentry\(/ | 8683 | VM attempt loop | attempt re-entry (K < 0 allowed) | OUT (not a DFA restart; erased-scope) |
| emit_dfa.c /pcrec_nfa_has_bot/ | 919,10566,17942 | routing | BOT / \G patterns routed to ENG_ATTEMPT | premise (ii) of D3 (RS-4) |
| emit_dfa.c /req_k_reentry_sound/ | 8603,8612,8642,10053... | forward DFA / VM hybrid | the K < 0 handoff NEXT refusal | Lemma D (c) has no emitted NEXT instance (RS-17) |
| emit_dfa.c /search_from = lmwalk_start;/ | 16185 | landmark walk relocate | forward entry at s* (scan with its NEXT block) | row `entry` |
| emit_dfa.c /search_from = revend_start;/ | 15531,16036 | rev-end relocate | forward entry at the walk's start | row `entry` |
== rssites VERDICT GREEN
