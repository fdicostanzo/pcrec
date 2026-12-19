# CRITIC sound: memfn-landctx2-design (r252)

## Status of r251 findings

- A (SOUND-1, PREMISE-1, PREMISE-2, SLOTS-1, SLOTS-2, SLOTS-3), answer level: FIXED. Applied as written (member loop at 475-480 at entry and re-entry; the run tail "after its own chain", 484-489), the rule moved no answer and made no read outside [0, n) at either landmark kind: 0 diffs and 0 faults over 9 member sites and 16 scalar run sites (see PROBED-AND-HELD). The context never enters `preds` (lines 63-69, 133-146, 338-346), so the kept guards (`cand + maxk >= n`, `pos + maxk < n`, the empty test before `memchr`) stay in force unchanged.
- B (PREMISE-3), answers at SIMD levels: FIXED. Rule P4 (377-381) and THE SIMD LAYER (490-497) keep rung sites PC2. At `-fmemfn-simd=x86-64` (built x86_64, run under Rosetta): 3 rung sites (`vrun@w16`) answer like the oracle; 5 no-rung sites spliced PC1 (scalar body) answer like the oracle. The trace confirms `(?<=foo)(?i)bar` is fn-pair with PREFIX `chosen=none` at the default and `vrun-w16` at x86-64 (493).
- F (SLOTS-4), the bound's semantics: FIXED. 398-431 state one reading: reads bounded by the STATED floor, else 0; PRE states none; `omin` bounds c only (414); the compare is `kit_back_bound` extracted from `pred_test` (329-331, 420-425; `wf_lower` deferred to Q-7, said so). Re-checked that the reads below `lo` are REQUIRED: a `floor = lo` sabotage of M1 goes red (9 diffs, minimum witness "cAabcz" START 3: oracle `5 6`, sabotaged `end`).

## Findings

### SOUND-1 — `fn-every-pos` is admitted by P4 at a run landmark, but no pcrec artifact reaches it, and G2's space does not name the BODY row as an axis — test coverage (design) — SUSPECTED gap (the row is unreached, so it is not held)
- Subject: rule P4, lines 377-378 admits `fn-memchr`, `fn-pair`, `fn-every-pos`. THE GENERATED SPACE, lines 606-614, lists entry kind x w x set shape x mark x `omin`, plus run scans at k >= 1, but not the FUNC's BODY row. Code: ofsskip.c:417-427 `every_pos_body` (`for (; pos + %d < n; pos++) { size_t cand = pos; if (` chain `) return cand; }`).
- Reach: I searched 30 lookbehind + run patterns with the trace compiler (`PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx ...`, grep `END table=fn`). fn-memchr was reached (hint 0 and hint >= 1, e.g. `(?<=ab)x[yz]q` hint=2, and `(?<=ab)eeeeeqzjx` part offset 1). fn-pair was reached only through a caseless or one-bit-pair run (`(?<=foo)(?i)bar`, `(?<=ab)(?i)xyzq`, `(?<=ab)[xy]{4}`). fn-every-pos was reached by NONE: wide runs fall to `pf_memchr`, and a derived part always kept a scannable term. The repo's only every-pos witnesses are G2-generated sites (partd2_report.md S3125, "site 440") and a VM-route pattern (part_d.md:409).
- By hand, the text holds for every-pos: a rejected cand continues with `pos++` = c + 1, cand >= cfloor >= 0, and `c >= w` comes before every `subject[cand - d]` read. So I see no answer risk in the TEXT. But the row is unexercised by the corpus, by (b)1, and by any pattern a reviewer can build. If G2 does not draw it, nothing runs the PC1 tail on that body.
- Fix (small): add the BODY row (`fn-memchr` at k = 0 and k >= 1, `fn-pair`, `fn-every-pos`) as an axis of THE GENERATED SPACE, with a K35 reach floor per row (the driver's own count of rendered bodies, not PCTX's). Or drop `fn-every-pos` from P4 (PC2 `why=body`) until a site reaches it. Blast radius: G2's presence family only; no emitted byte.
- Effort: S. Severity: test coverage (an unexercised branch of an answer-bearing render).

### SOUND-2 — the helper signatures differ between "The readers raised" and "The render at the scalar layer" — doc — CONFIRMED (text)
- `kit_back_bound(kb, cand, d, fl)` (line 329) vs `kit_back_bound(cand, w)` (467). `set_at(o, subj, cand, d, set)` (332) vs `set_at(subj, cand, -d, S_-d)` (467-468). `kit_ctx_chain(o, subj, cand, ctx)` (466) vs `kit_ctx_chain(subject, cand, ctx)` (487). The meaning is recoverable: the floor text is NULL under PC1, since P-contract `[FLD_floor] = 0` (384), and d is negated at the call. But the builder has to guess which form is the interface, and the floor parameter's value at the context chain is never stated.
- Fix: one signature per helper, written once, and "fl = none (PC1 declines a floor)" stated at the `kit_ctx_chain` line. Effort: XS. Blast radius: text only.

## PROBED-AND-HELD

Method. I diffed splice.py against rev 1's text first:
- MEMBER: the splice is rev 1's loop exactly (resume c + 1, `c = n` on a miss, the empty test kept, the bound first, then d = w..1).
- RUN: the splice wraps the own chain as `(chain) && ctx`. That equals rev 1's "append after its own chain" because every `kit_set_test` disjunction is already parenthesised (generic.c:106-130, and e.g. P5's `\w` term).
- RUN, multi-line chains (P5, P6, R-set): the splice inserts the test as a filter after the upper-bound line, which gives the same answer as a conjunction.
- No divergence needs a rev-1-specific splice.

Every build was emitted by the review tree, and `Pattern:` headers were checked by mk.sh. The fag driver runs each case twice: guard page below index 0, then above n. For short subjects (n <= 14) drill3.py ran every START in 0..n.

Counts:
- MEMBER landmark (`precheck_assign_byte`, 2 sites each = entry + re-entry), 14 patterns, 0 diffs, 0 faults:
  - M1-M9 (r251 plist: exact, hull, `(?i)`, w = 8, head_max 1, `[xy](?<=b[xy])z`): about 2,250 runs each.
  - Q1/Q2 `(?<=ab)z\w*(?<=cd)z` with an exact ctx and a hull ctx.
  - Q3 `(?<=ab)z.*(?<=cd)y` (two members, landmark z).
  - Q4 `(?<=a)b?c?z`.
  - Q5 `(?<=xa|yb)z`.
  - About 3,600 runs each for the Q patterns.
- RUN landmark (`precheck_assign` FUNC), 16 patterns, 0 diffs, 0 faults:
  - fn-memchr k = 0: R1, R2, R3, R5, R6, R7, P4, P5.
  - fn-memchr k >= 1: P6 (hint 3), P7 (hint 2), R4 (part offset 1), P8 (17-position run, part at offsets 8..15).
  - fn-pair: P1 `(?<=foo)(?i)bar`, P2, P3 `(?<=ab)[xy]{4}`, P9 `(?<=(?i)ab)(?i)xyzq`.
  - About 2,250 runs each (drill.py) or 3,300-3,950 (drill3.py).
- fn-every-pos: UNREACHED (SOUND-1); hand-executed only.
- SIMD (`-fmemfn-simd=x86-64`, clang -arch x86_64, Rosetta), 0 diffs, 0 faults:
  - no-rung PC1 splices XR1, XR2, XR4, XR8 and member XM1, about 3,600-4,100 runs each.
  - rung sites (PC2, unspliced, `vrun@w16`) XP1 `(?<=foo)(?i)bar`, XP2, XP3, about 3,550-4,130 runs each.
  - P4's "one answer per level" holds there.

Reach controls (the drill CAN go red):
- `nobound` faults on M1 (62), P1 (9), P7 (26), XR1 (x86, 8). Minimum: "z" START 0 for M1, "bar" for P1.
- `off1` diffs on P1 (4, e.g. "foobarf": oracle `3 6`, sabotaged `end`) and on P4 (12).
- `floorlo` diffs on M1 (9).

Held by reading:
- Rejection resumes at c + 1 in every body: pair leapfrog `pos = cand + 1`, memchr `pos = cand + 1`, every-pos `pos++`, member loop `c++`.
- The upper guard `cand + maxk >= n` precedes the chain unchanged.
- The context reads are all below c < n.
- The FUNC's cand IS the entry's position 0, including where the derived part drops leading positions (R4, P8: `memchr(... + k) - k`).
- `landmark()` has no non-memchr branch (precheck.c:302-313, 377-382), so the loop covers every member landmark at every level.
- No -Wtype-limits risk: `kit_set_test` never writes `>= 0` or `<= 255`, and the full set is "1".
- `-fmemfn-simd` default is off (cli.md §1.24¶1).

Witness range: w 1..8; subject length 0..65; START 0..n.

Not probed: pcrec's own statement correctness (unit 4, the CTX strings here are hand-derived). Also the generic/ON_MISS/window PC2 sites: the drill confirmed `a+(?<=ba)z`, `\w+(?<=ab)cd` and `[a-c]*(?<=bc)zz` are row `precheck` (ON_MISS), hence PC2 by P1/P3. Compile budget used: about 160 of 450.

## End
CRITIC COMPLETE
