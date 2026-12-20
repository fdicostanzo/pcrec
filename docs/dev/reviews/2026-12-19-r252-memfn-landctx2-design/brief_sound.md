# CRITIC soundness (opus): memfn-landctx2-design (r252, re-check)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design/COMMON.md first. Your dir: <round>/sound/.

ONE QUESTION: applied AS rev 1 WRITES IT (sections "The ASSIGN semantics and the read bound" and "The render at the
scalar layer", including the illustrative member loop at lines 475-480 and the run landmark's `verify_chain` tail at
lines 484-489), does the rule move any answer against libpcre2, or read outside [0, n), in the REAL emitted artifact,
with EVERY kept guard of the emitted code in force?
- Hand-execute the text LITERALLY at each landmark site class: member at entry and at re-entry; the run landmark in
  EACH scalar BODY row the subject admits (`fn-memchr`, `fn-pair`, `fn-every-pos`; rule P4, lines 377-381) with its
  upper guard (`maxk`/`max_reach`), table parameters and resume step. Find a pattern that reaches each BODY row (the
  trace compiler prints `END table=fn ... chosen=`); a row you cannot reach is reported as such, not as held.
- The kit/splice tools are r251's: diff splice.py's rewrite against rev 1's text FIRST (the run tail's position
  "after its own chain", the loop form, the `kit_back_bound` form, the order d = w..1). Where they differ, splice
  rev 1's text, not r251's.
- Sub-part: rule P4's claim (lines 377-381, 490-497) that at a SIMD level a run landmark with a rung answers like the
  scalar body (PC2 at every level). Check answers at `-fmemfn-simd=x86-64` for sites with and without a rung.

Status lines owed: A (answer level: does the rev 1 render answer correctly at both landmark kinds), B (answers at SIMD
levels), F (the bound's semantics: 0 vs `lo` vs a floor, `omin`).
Plants: you may run sabotage splices only as REACH CONTROLS for your own drill (to show it can go red); the checks lens
owns the design's sabotage rows. Compile cap: 450 (one mk.sh call = 1 compile + 2 gcc builds = 3).
Output: <round>/sound/findings.md (pre-created; APPEND only). Deliver: <round>/sound/deliver.txt.
