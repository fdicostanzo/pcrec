# r251 memfn-landctx-design — lens sound

## Findings

### SOUND-1 — the MEMBER landmark's context terms have no source on the path the design names (CONFIRMED by code + trace)
- Severity: design (maintenance; answer only if built literally, see below). Effort: small text change in the design
  (name the member path's term writer and its entry mapping). Blast radius: KR-1b member render, PCTX truthfulness,
  the "w is never stated twice" rule, G4 "one home".
- Subject: "The render at the scalar layer", lines 249-256 ("The terms come from ONE place, `wf_parts_prepare` ...
  under PC1 it also writes the landmark entry's context terms into the kit's copy of the landmark part, so every
  renderer sees ordinary OPTIONAL SET terms"; "Both landmark renders call it [verify_chain]"); line 47 ("w is never
  stated twice"); lines 254-255 (the member admission widens `single_byte`/`byte_landmark`).
- Code (review tree, 6c2473822):
  - The member landmark's render reads `preds[0]`, a part PCREC writes as ONE term from the gate byte
    (src/gen/emit_dfa.c:1759-1764: `pcrec_memfn_term_byte(&p[np].term[0], 0, gate, gate_need); p[np++].nterm = 1;`),
    not the pspans entry the design widens.
  - `wf_parts_prepare` runs only when `wf_has_parts(site)` (memfn/src/compose.c:1057-1059), which is 1 only for a part
    that STATES window facts or is the DERIVED run part (memfn/src/window_parts.c:26-46). A member-only PRE site
    (`(?<=abc)z`: MFPRES `1 0`, no run) has neither, so the design's ONE term writer never runs for it. Trace witness:
    `PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -o X.c --pattern '(?<=abc)z'` prints no
    `MFTRACE run_part_terms` record (every run pattern I traced prints one).
  - precheck.c's `landmark()` (memfn/src/precheck.c:302-313) writes the memchr line itself; it does not call
    `verify_chain`, which hard-codes the spellings `subject`/`cand` (memfn/src/ofsskip.c:188-221), while the design's
    illustrative loop (lines 258-264) uses `rx_c`.
  - `precheck_parts` applies `single_byte` to EVERY part, the set rest included (precheck.c:89-108); widening it as
    line 254 says would also admit a context-carrying REST byte unless scoped to `ret_pred` 0.
- Failure scenario: a builder following the text either (a) has pcrec write the context a second time into
  `preds[0]` (against line 47 and the "one span per entry" ruling's single statement), (b) adds a second term writer in
  the kit (against G4), or (c) leaves the member render unchanged while PCTX reports `checked` (the design's own
  `pctx-trace-lies` row). (c) moves no answer (PC2 bytes) but voids unit 4's (b)1 arm B on every member-landmark cell.
- Fix shape: state the member path explicitly: the kit maps `ret_pred` 0 to the pspans member it picked (its own P3
  `set_pick`, presence.c:269-274; the gate byte pcrec wrote IS that member's byte) and copies that entry's context terms
  into its copy of `preds[0]` in the same function that writes the derived run part's terms, with `wf_has_parts`'
  trigger (or a sibling) extended to "the landmark pspans entry states a context"; the chain writer takes the
  candidate's spelling as a parameter. Restrict the widened admission to part 0.

### SOUND-2 — the RUN landmark's render changes the derived part's comment text; the design's "no comment move" claim is false under `-fcomments` (CONFIRMED by reading; bytes not built)
- Severity: doc (abi-verdict wording). Effort: small (filter context terms in `run_comment`, or own the abi step).
  Blast radius: `-fcomments` artifacts of every run-landmark site with a stated context.
- Subject: lines 275-276 ("no new comment line") and 301-302 ("An `abi` step only if the render turned out to add
  scaffolding (a comment or declaration), which this design rules out").
- Code: the derived part's comment `run_comment` (memfn/src/precheck.c:164-235) picks its branch on `p->nterm > 1`
  and lists EVERY SET term's offset via `set_positions` (precheck.c:157-162). Prepending w context SET terms (line
  270) moves `(?<=item )done` (derived part today one RUN term, nterm 1: the "whole run" branch) into the nterm > 1
  branch, adding "a set test at each of positions -5, -4, -3, -2, -1" and a line; its first sentence "the first
  position >= `pos` at which the ... run every match contains may begin" no longer describes the return (the first
  position whose context also holds). Today's text: `build/pcrec --features all -p rx -fcomments --pattern
  '(?<=ab)eeeeeqzjx'` lines 181-187 (keyed on the part's terms as described).
- Failure scenario: KR-1b/unit 4 lands with "no abi step" and the `-fcomments` artifact's comment bytes move (a new
  line and new text), contrary to the root CLAUDE.md scaffolding rule (D76/D94) as the design itself reads it. Fix:
  add `run_comment` to the design's reader list and either skip negative-offset terms in it (keeping the text) or word
  the comment and own the step.

## PROBED-AND-HELD

THE ONE QUESTION, answered: applied AS WRITTEN (ASSIGN rule lines 209-215, reads 1-5 lines 217-228, the illustrative
loop lines 258-264 taken literally: its `from`, `rx_c++`, NOMATCH = `subject_length`), the rule moved NO answer and
read NOTHING outside [0, n) in the real emitted artifact, at every landmark site, START 0 and nonzero.

Method. Emitted by the review tree's build/pcrec (`--features all -p rx`; `Pattern:` header checked); the design's
check hand-spliced (scratch sound/bin/splice.py) at EVERY landmark computation: MEMBER = both memchr statement
expressions (entry `handoff_position` AND re-entry `landmark_position`, 2 sites each, every pattern); RUN = the
`rx_reqrun__body` verify (one function, called at entry and re-entry), `cand >= w &&` + context in front of today's
compare, resume at cand + 1. Driver sound/bin/fag.c runs every subject TWICE, flush against a PROT_NONE page at
index -1 and again at index n (a read outside [0, n) faults). Each pattern: UNSPLICED control `u` and SPLICED `s`,
both vs libpcre2 (kit/pcre2_fa, same find-all loop). Subjects: random over the pattern's alphabet (lengths
0,1,2,3,4,5,8,12,20,40) + concatenations of its literals + crafted edges; START in {0, random, n}.
Contexts (my unit-4 stand-in, LC by flipcand's union-over-alignments rule, left to right -w..-1):
- M1 `(?<=abc)z` a|b|c; M2 `(?<=ab|cd)z` ac|bd (hull); M3 `(?<=a[bc])z` a|bc (hull); M4 `(?<=ab)x?z` ab|bx (hull,
  head_max 1: handoff = landmark-1); M5 `(?<=ab)[xy]z` a|b|xy (landmark not the lookbehind's follower, head_max 1);
  M6 `(?<=abc)z+` abcz|bcz|cz (union over copies); M7 `(?<=abcdefghij)z` c..j (w = 8, cut at MF_MAX_BACK);
  M8 `(?<=(?i)abc)z` aA|bB|cC; M9 `[xy](?<=b[xy])z` b|xy (lookbehind not at pattern start, head_max 1);
  M11 `(?<=azz)z` a|z|z (overlapping occurrences: landmark byte inside its own context).
- R1 `(?<=item )done` (w 5); R2 `(?<=ab)xyzq` (scan at run offset 2: memchr at pos+2, cand = q-2); R3 `a(?<=ba)z`
  (run "az", w 1, lookbehind mid-pattern); R4 `(?<=ab)eeeeeqzjx` (WINDOW stretch: derived part verifies run positions
  1..8, position 0 UNVERIFIED, scan at offset 6); R5 `(?<=ab)zz`; R6 `(?<=ab)ab` (overlap: "ababab");
  R7 `(?<=ab|cd)xyzq` (hull); R8 `(?<=ab)[ace]{30 written out}zq` (derived part verifies run positions 24..31 only,
  multi-line chain; context inserted as a pure filter after the upper-bound line).
Counts: M1-M9 + M11 + R1-R7 = 17 patterns x ~2,250 runs (each run = both guard placements) = 38,288 runs, R8 1,070:
u_diff 0, s_diff 0, faults 0 on all 18. Subject length min 0, max 70 (R8), 40 elsewhere; w 1..8.

(b) THE RUN ORIGIN (the brief's question): the context's origin is right. In every emitted run finder the returned
`cand` is run POSITION 0 (span index w of the widened span), whatever the derived part verifies or scans:
R2 `cand = q - 2` (scan at 2), R4 `memcmp(subject + cand + 1, ..., 8)` (ver_lo 1), R8 tests cand+24..cand+31
(window 24..31). run_part_terms writes `t->offset = j` as the ABSOLUTE run index (window_parts.c:179), so
context terms at -w..-1 in the same predicate are relative to run position 0 = `cand`, as the design says. Held on
R2/R4/R8 with and without re-entry.

Point 4 (`omin`/`kit_run_floor`): kit_run_floor (presence.c:100-111) emits `(lo >= back ? lo - back : 0)` and
precheck.c:346 / generic.c:316 apply it to the function's `pos` (the candidate), never to a term read: held by
reading. A widened run with omin < 0 does not arise from pcrec (flipcand: a BACK run's LC is EMPTY); not drilled.

REACH CONTROLS (sabotage splices, same subjects; each must be RED): minimum witness length per drill:
- no `c >= w` (M1): 211 guard faults, min witness "z" (n 1, START 0); RUN R1 no-bound: 42 faults, min "done" (n 4).
- off-by-one s[c-d+1] (M1): 30 diffs, min "abcz" (n 4); R1: 4 diffs, min "item done" (n 9); R4: 8, min n 16
  ("jaabeeeeeqzjxbab"); R8: 9 diffs (crafted 30-class subjects, n >= 32); M11: 11, min "azzz" (n 4).
- floor = `lo` (context reads bounded by `from`) (M1): 3 diffs, min "abcz" START 3 (n 4): the reads between 0 and
  `lo` (design read 3) are REQUIRED, confirmed.
- wrong context at the RE-ENTRY site only (M4: 20 diffs, min n 7 "zzqabzx"; M6: 3 diffs, min n 8 "zabczxaz") and at
  the ENTRY site only (M4: 66, min n 4): both member sites are reached by the drill.
So the drill reaches the guard pages, both member sites, the run function, and nonzero START.

Also held (reading): reads above c (read 1): every context offset is negative and the upper guards (`cand + K >= n`,
`pos + K < n`) are untouched; max_reach (ofsskip.c:70-80) starts at 0, so negative terms do not move `maxk`.
The FIND-MINW guard (`subject_length - search_from < W`) is pcrec's minimum match width (emit_dfa.c:1044-1056), not
the run's span length, so the widened `len` cannot shrink it. The CORE `c >= w` with an all-256 position (line 196)
is sound under pcrec's LC CLAIM ("the index c+d is >= 0": flipcand_design.md, THE FACT; a free offset ENDS LC, so
an unequal-length alternation such as `(?<=a|bc)z` stops at w 1): not a finding, the obligation is pcrec's and stated.
Not reached: `(?<=aa)a`, `(?i)(?<=abc)z`, `x(?<=x)y`, `(?<=zz)z[qr]`, `(?<=ab)(?:z|q)`, `(?<=a)z|(?<=b)q` route
PF/COVER/MFPRESDROP at T (no PRE landmark to splice).
Compile budget used: ~105 of 400 (22 trace compiles, 20 pcrec emits, ~63 gcc builds incl. 9 failed header builds).

## End
CRITIC COMPLETE
