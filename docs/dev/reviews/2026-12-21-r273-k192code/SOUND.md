# CRITIC SOUND: k192code

## Findings

### SOUND-1 CONFIRMED (size, low): each kept gate adds about 730 bytes of emitted C, so near the 1,000,000-byte cap a pattern BASE compiled is refused, or changes engine
Pattern (54 distinct bytes, 53 gates): `a.?b.?c.?d.?e.?f.?g.?h.?i.?j.?k.?l.?m.?n.?o.?p.?q.?r.?s.?t.?u.?v.?w.?x.?y.?z.?A.?B.?C.?D.?E.?F.?G.?H.?I.?J.?K.?L.?M.?N.?O.?P.?Q.?R.?S.?T.?U.?V.?W.?X.?Y.?Z.?0.?1`
Command: `python3 -I R/kit/kit.py SOUND emit base|subject '<pattern>' OUT -- --memfn=no-fd-pres-pick --engine=dfa`
Observed: BASE compiles (971,693 bytes); SUBJECT rc=1 `pattern too large: 1014686 bytes of emitted C source (limit 1000000 ...)`.
Without `--engine=dfa` (auto): BASE ships a DFA (971,701 bytes, handoff 102); SUBJECT ships a VM with `RX_VM_PREFILTER "none"` (81,181 bytes): no refusal, but a linear engine becomes a backtracking one.
Expected: same acceptance. Reach: MANY gates need the diagnostic deny `--memfn=no-fd-pres-pick`; on default flags the kit's pick gives at most one gate, so the window is a few hundred bytes under the cap (inferred from the code, no default-flags witness built).
Cause: each gate is its own site with its own two ASSIGN statements (entry and re-entry), where BASE had one table loop. Any growth in emitted text has this edge (limits.md 8 says figures move with length); not a defect in the gate logic.
Effort: none, or one sentence in the report. Blast radius: patterns within the added bytes of the cap. src/gen/emit_dfa.c emit_req_gates.

## PROBED-AND-HELD
(a) ANSWERS: no difference. 141 artifacts run against libpcre2 at every start offset (about 5.3 M cells), 70 of them holding 1 to 3 kept gates (67 on subject, 3 on merged); longest subject 65 bytes.
- Forms with a gate: gate before / after the run and both at once; run in a lookbehind on a primed machine at K < 0 (`(?<=te)\d*(?:z.|.z)`, `(?<=cat)(?:c|1)*(?:7.|.7)`, `(?<=é{2})...`); run in a lookahead (`z[ac]?(?=cde.?!)`); `\b` and `(?<!q)` seeded; VM hybrids (captures, lazy, `(?=..)`), shared prefilter part; utf8; `(?i)`; `--engine=dfa`; `-fno-offset-skip`; `--tune=-2`; `-fmemfn-simd`; denies fd-pres-pick, precheck-assign-byte (generic row), run-verify-wide, pres-ctx, fd-pres-g1, pres-set-lead.
- 31 of the 70 came from a seeded generator of 75 patterns (R/SOUND/b3.py); 72 ran, 3 were refused by `--engine=dfa` for captures, not by this change.
- Two shapes aimed at a gate byte that ALSO stands in a lookbehind or lookahead compiled with no gate, so that case is held by reading only (the member set holds consumed bytes alone).
- KIT NOTE: the kit does not pass caseless to PCRE2 when `-i` is a pcrec flag. My 7 `-i` runs printed DIFFs from that; they are not findings. The same pattern spelled `(?i)` ran clean 5 times. The `-i` flag itself is therefore not oracle-checked here.
By reading: a kept position is only ever a real hit or `search_from`; the test `gate < position` skips the ask only where a real hit lies at or after the position, or (hybrid prefilter's first use) skips a no-match proof, which cannot change an answer. The miss is BASE's own miss from the same position. The landmark part, its K and its context are BASE's. emit_dfa.c:1783, :2099, :15780.
(b) REFUSALS: neither new internal error is reachable by reading, and none fired in any compile.
- "is no stated member": the byte is always read back from an entry of the same statement (`req_pres_byte(s, i)`), never from another fact.
- "decides the necessary run differently": `kit_run_decide` reads the byte rates, the run's own positions, the stretch mode of the deciding row, one deny and one lever. The row comes from need, dominated, no-scan and denies. Clearing the start proof can only make `dominated` 0, and an admitted site either had it 0 or had P2 denied. Other entries feed only the set's pick and set-leads. `mf_run_reply` has no padding, so the memcmp is exact.
- 9 to 53 gates tried: they compile until the size cap (SOUND-1). The kit's site table grows, no count limit.
- NOT RUN: a findings bundle (it enters through .rxt files, which the kit does not take). By reading it changes the rates of the one art both asks use.

## End
CRITIC COMPLETE
