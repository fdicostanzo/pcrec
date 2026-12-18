# CRITIC equiv: flipref-code (r246)

## Findings

No answer, speed or size finding. Equivalence holds on every reachable input; argument below, then one maintenance note.

Argument, 2b (req_pres_byte / req_set_rest_members):
- Every mf_site handed to req_set_rest_members, req_pres_head and req_pres_byte is built by req_pres_site (emit_dfa.c:9952). All of req_site_define :1709, req_parts_in_whole :10092, req_landmark_k :10248, req_landmark_hit_ppm :10285, the DOMINATED record :12737, and the shadow's `site` (req_site_define's s, or req_pres_site :12755 for a declined pre-check) come through it. The shadow's `pp` is `*pp = *site`, which shares the pspans pointer. That makes req_pres_spans (:1567) the only writer of pspans on the pcrec side: grep finds no other assignment of `->pspans`/`.pspans` under src/. memfn/src/formhash.c:643 is the kit's own internal site and never reaches these functions. The kit takes `const mf_site *` and `const mf_pred *pspans` (memfn.h:969), so it cannot change entries.
- Members: one entry per SET bit of set->bits, looping b from 255 down. Each is written by pcrec_memfn_term_byte, which does a memset and sets exactly one bit, with nterm 1. So each member term holds exactly one byte, and no two members share a byte. That holds for any ReqSet, so the -fno-req-byte/-fno-req-run, utf8 and VM arms are covered too: those change only which facts are stated, never the shape of an entry.
- Run: pcrec_memfn_preds goes to pcrec_arena_alloc, which always does memset 0 (arena.c:311; the POISON variant changes only release, not allocation). The run entry's term[0] is therefore all zero, and the OLD mf_term_byte on it already returned -1, the same as the NEW kind-based -1. Old and new agree on EVERY index, the run included. pcrec_memfn_pres_kind is the same expression as the old inline `nalt==1 && nterm==0`, in req_pres_run and in pres_record.
- Index safety: req_pres_head skips `run` (:9988), so the gate (:1714), req_parts_in_whole (:10098), req_landmark_k's maxoff[] (:10252) and hit_ppm (:10291) always get a member, whose byte is >= 0. No -1 index is possible, and none was before. In the shadow, nm counts set members, and members sit at indices 0..nm-1 with the run at nm. So `(k.set_pick+1)%nm` and `(hd+1)%nm` (for x >= -1, nm >= 2) always name a member. k.set_pick itself as the run index would give -1 in old and new alike.
- Rest order: the old loop emitted bytes in ascending order, once per matching entry. Single-bit, distinct members mean once per byte, so the new mark-then-ascending loop gives the same list.

Argument, 2a (dfa_edge_stays): the function is `d->st[st].tr[cl] == st`, with int st and int cl. All three callers pass the same state expression (int idx/i/st) and the same class expression as before: clsmap[b] in stay_set and cand_from_escapes, and the loop's cl over 0..ncls-1 in pick_skip_states. cand_from_escapes' `!=` is exactly `!(==)`. The integer promotions are the same as in the old inline compare. A dead or -1 edge never equals a state index >= 0, in old or new. No caller hands it ncls+a or an EOS class (none did before).

### EQUIV-1 (maintenance, low; effort trivial; blast: req_set_rest_members only) emit_dfa.c:1382-1388
SUSPECTED latent, unreachable today. The new body hides two layout violations the old one exposed in the emitted text. (a) A member entry with no set bit is now silently dropped by the `>= 0` guard; the old code also dropped it. (b) Two members sharing a byte are now deduplicated, where the old code emitted the byte twice. Neither can arise from req_pres_spans, the one constructor. But the function's correctness now rests on an assumption it no longer states and that nothing checks. To confirm it matters, someone would have to add a second pspans writer, for example a multi-byte member term from the "other positions before offset 0" change the accessor's header anticipates. A one-line note, or a pcrec_ctx_fail on a member whose byte is -1, would make the precondition visible. This is not an answer defect.

## PROBED-AND-HELD

- BASE vs SUBJECT rx.c and rx.stderr were byte-compared on 37 patterns × 5 arms: `--features all`, plus `-e utf8`, `--engine=vm`, `-fno-req-run` and `-fno-req-byte` on top of it. 185 pairs, 0 differ. The patterns include the S459 REACH witness `(x?)([a-z]+)+Z.@#\1`, many-member sets (a 20-member chain), edge bytes \x00/\xff/\x80/\xfe, a case-insensitive pattern, utf8 literals, a lookahead, a lookbehind, `.*=.*` and runs with rest members.
- The trace pair (trace-base vs trace-subject, rx.c and rx.stderr) was compared on the same 37 patterns × 3 arms (default, vm, -fno-req-run). 111 pairs, 0 differ. The stderr includes MFPICK set/rhead/rrest records, among them rrest with a nonzero rest signature on VM_ATTEMPT, plus MFPRES and CANDTRACE.
- The VM arm emitted multi-memchr rest tests in 10+ artifacts, all identical.
- Total compiles: 592. Minimum witness size reached: 4-byte patterns (`.*=.*`, `a+b+c+`).
- Scripts: equiv/sweep.sh, pats.txt and pats2.txt; outputs are in equiv/probe/ (pats2 overwrote the slots for patterns 1-8).

## End
CRITIC COMPLETE
