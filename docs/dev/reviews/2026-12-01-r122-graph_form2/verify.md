# verify.md, round graph_form2 (r122): INLINE verification by the coordinator

Every CONFIRMED finding is a code/quote claim or a one-call probe, so the coordinator verified inline (skill §6.2),
binary = R0/tree/build/pcrec at T f90cb23b7. Calls recorded; outputs in R0/.coord/v/.

## FIRSTUNIT-2 — HOLDS
`pcrec -p rx --features all [--no-captures] --pattern 'a(?=(b))'`: default vm "capture group at pattern offset 4";
`--no-captures` vm "(\?=...) at pattern offset 1"; `a(?=b)` `--no-captures` dfa. `br_strip_caps` (mod_backrefs.c:607)
descends `case A_LOOK` (:649-652). note:231 lists `br_strip_caps` under AGREE.
## FIRSTUNIT-4 — HOLDS (code part)
minimize.c:197-207 drops `nlist`/`list` ("dead after minimization (nothing downstream reads them)").
## FIRSTUNIT-5 — HOLDS (code part)
dfa.c:1246 `if (cl->prune) { cl->ks->n = 0; return; }`; kset.c:112 `wdrain(Walk *w, bool pass, int *ndefer)`.
## FIRSTUNIT-1, -3, -6 — not re-run (line-cite claims; consistent with the kit's anchor_map_pr.tsv).
## RULING-1 — HOLDS
endmark.md:160-161 "(Multi-character trailing lookaheads, E2, stay an AST rewrite: they have no "today's machine" to
keep.)"; `grep -rn A_ENDMARK tree/src` = 0; compile.c:585 `if (job->revend_form != RF_TAGGED) return;`.
## RULING-2 — HOLDS
note:265 (b) holds "explicit `-i` narrows them, back to S4's as-written set" and no "minus-i-over-result" (0 hits on
that line; 3 elsewhere in the note).
## RULING-3 — HOLDS
`(?:a|b)*a(?:a|b){20}`: vm, WHY "dfa overflowed: >32000 states at pattern offset 0"; `--engine=dfa` rc 1 "pattern too
complex for the DFA engine (>32000 states; try --engine=vm)".
## RULING-4 — HOLDS
freeze plan.md: [NEVER-MATCH] :788, NOTE "the L1 half of this trigger FIRED" :794, [NEVER-DEAD] :1237;
`--emit-facts 'ab(?<=cb)'`: `req_whole_run ... dead` beside `never_matches ... no`.
## RULING-5..8 — quote claims, not re-run (RULING-5 is SUSPECTED by the critic and routed).
## FAMILY-1 — PARTLY
Site claim HOLDS: 12 `lb_raise` lines in tree/src, emit_dfa.c:3720 emits `_VALID_LB`, 0 hits for
lb_max/lb_raise/VALID_LB/max_lookbehind in the note. The CONSEQUENCE (an under-sized `_VALID_LB` lets an ill-formed
byte inside the reach through `-futf-check`) is the critic's reasoning, not probed (needs a built product row).
## FAMILY-2 — HOLDS
select_engine.c:466-468 the `island` row; note:102 lists four members.
## FAMILY-3 — HOLDS
roadmap.md:537-539 (interim shape; no storage named); internal.h:3756-3757 `lmnfa`/`lmdfa`; arev.md:381-388 (§2.4:
"two identity mechanisms"; "argued here as H-FLAGS's TRIGGER (its machine half)").
## FAMILY-4 — HOLDS (refusal reproduced)
`-e utf8 '(*UCP)(foo)\b'` refused "a word boundary over the Unicode word set needs the character-stepped DFA, which has
no captures ...". Whether the per-node host lifts it is the critic's design reading.
## FAMILY-5 — HOLDS
0 hits for GSTART/`\G` in the note; A_GSTART in 30 src files.

VERIFY COMPLETE
