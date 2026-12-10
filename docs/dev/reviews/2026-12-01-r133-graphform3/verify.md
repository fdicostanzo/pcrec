# r133 verify (coordinator inline; every item a quote claim or a one-call repro)
- SEEDS-1 HOLDS: seeds.py (critic's model copy, re-run from .coord/v/m) `(?=ab)|a` site=nedfa ne=zero -> 2,005 cases 142 wrong, minwit `ab` from 0 model (0,0); ne=nonew -> 0 wrong. boracle2 `(?=ab)|a` AN on `ab` from 0 -> `0 1`. Design §3.9 :381 / Part 8 :616 describe noacc as "accept zeroed after the closure" and give the nedfa row only PRIME. Hang consequence (emit_iter.c) not re-run: SUSPECTED-consequence, the wrong answer HOLDS.
- SEEDS-2 HOLDS (site): emit_dfa.c:4379-4405, :4435-4442 quoted: dfa_seed_has_dead returns false unless dfa_needs_seed || s0 != s1u[PLAIN]; scans s1u only; dfa_premul reads it. boracle2 `(?<!ab)c` A on `abc` from 2 -> nomatch. Dead-primed-row claim from the critic's model (not re-run).
- SEEDS-3 HOLDS: today `\G(?<=ab)c` auto -> RX_ENGINE "vm", SEL "selected", WHY "(\?<=...) at pattern offset 2"; dfa -> R-1 message; overflow `^(?:[ab]*a[ab]{14})c` dfa -> C-61 "pattern too complex ...". The attempt-seed ruling text says "DECLINE ... in §6.1's table" (BOUNDS-10 verified the quote).
- SEEDS-4: not re-run (doc).
- BOUNDS-1 HOLDS (model): cnt.py fwd k=3 n=8 -> built 1,833 / min 623 / gtuples 621 (design quotes 622). Caveat: model alphabet, not pcrec's byte classes; the direction (built > minimized, cap counts built) holds by dfa.c:1480.
- BOUNDS-2 HOLDS: cnt.py rev `(?<=ab{16})b*` entR 969 = C(19,3); dfa.c:1548-1566 auto budget tested on subset_elems when !optional && engine==AUTO; limits.def:165-166.
- BOUNDS-5 HOLDS: compile.c:404-412 adfa built PCREC_ANCHORED_MAX_STATES, optional=true, overflow -> anchored_ok false.
- BOUNDS-6 HOLDS: out/growth_switch_all.out vs _tent.out: joint minimized identical at every n (13/24/58/174/598/2,214); built RESOLVE differs by 1.
- BOUNDS-8 HOLDS (site): emit_dfa.c:4962-4965 locate_rev_end_applies = end_pin only; row :10734. Design :416 "revend_choose_form reads the `primed` fact of the reverse build's upcoming checker list". Answer consequence SUSPECTED (if built as written).
- BOUNDS-9 HOLDS (reader list): known.c cc_width :316-327 takes exact_len from the walk depth at an accept; cc_anchored :260 tests nfa.erased; cc_unmarked :269 is B3's tagged guard; design's adist table (§3.2 item 5) lists no known.c row. Answer consequence SUSPECTED.
- BOUNDS-3, -4, -7: SUSPECTED as filed (text fixes; not re-run).
- BOUNDS-10: quote/cite claims, spot-checked via the adist table (:4094 cite) - not re-run individually.
VERIFY COMPLETE
