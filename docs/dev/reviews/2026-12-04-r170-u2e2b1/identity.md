# identity findings — round u2e2b1 (r170)

## Findings

(started 2026-12-04: reading the diff per remodel; identity + cost probes follow)

### IDENTITY-1 (SUSPECTED-as-design; severity design/maintenance; effort S; blast radius select_engine.c only; no answer or byte effect)
Standing question (i)/(ii), sibling family. After R2/R10 the question "which node is the first `product`-row
lookaround" is spelled as FOUR separate whole-AST walks, each calling `pcrec_look_is_product` per node:
`forces_product_unemitted` (select_engine.c ~634, `product_seen`), R10's `ix_product` (~515, the same `product_seen`
re-used), R2's `product_lb_seen` (~621, lookbehinds only, `forces_attempt_look`), and the ONE WHY WALK's
`or_product` arm of `earliest_dfa_excluding` (~289, run a SECOND time over the whole tree at ~1707 whenever a
node-derived row fired). `bot_outside_looks` (~596) is a fifth walk beside `pcrec_nfa_has_bot`'s NFA walk (ruled:
"one per-node helper shared", which it honours at the node level). On default all five are cheap (measured below:
+0.02%..+0.11% instructions), so this is NOT a cost finding. General form: one per-pattern record written where
the lowering row is recorded on each A_LOOK (the row judge), `{first product node, first product lookbehind}`,
read by the four askers (the island exclusion row, attempt-look, product-unemitted, the WHY walk's test becomes
`a == rec.first_product` or a per-node flag). Unlock: (f)'s deletion of `product-unemitted` then deletes a
reader, not a walk; a future island/attempt exclusion row (e.g. a `product` lookahead row) is a field read.
Trigger: the next row that asks "is there a product node" (already 3 askers + the walk = at the house's
~3-member unification threshold). Confirm by: grep `pcrec_look_is_product` in src/opt/select_engine.c (3 callers
+ 1 visitor callback shared by two rows).

## PROBED-AND-HELD

- (a) SWEEPS classified (coordinator's, read not repeated): bs_unique 6,120 SAME / 434 ERR-BOTH (every ERR-BOTH
  same message: sweep.sh marks ERR-BOTH-DIFFMSG otherwise; none); bs_look 1,593 SAME / 57 ERR-BOTH; bs_look_facts
  1,593 SAME / 57 ERR-BOTH; 0 DIFF, 0 ERR-A, 0 ERR-B in all three default sweeps. lever_look: 12 DIFF (rows 16 35
  380-385 388 389 568 569), every one ONLY the two WHY lines (`RX_ENGINE_WHY` + `.engine_why`, 4 lines/diff, 0
  non-WHY lines): 11 move "\K"/"(?>...)" -> "(?<=...) at 0" (R2's ONE WHY WALK naming the earlier `product` node,
  checkers.md (e)), row 35 `^(?<=\x{e9})a|b` utf8 moves "product hosted ... not built" -> "(?<=...) at 1" (R2
  attempt-look fires first: BOT `^` + product lookbehind). Engine unchanged on all 12. Permitted lever moves.
- (a) CRAFTED default pairs, C + header + stderr + rc + FULL `--emit-facts`, both trees (my probe.sh): 39 patterns
  (gate item 2's five rev-end pairs, `(a)(?<=ab)c`, `^(?=ab)a(?<=ab)`, `\G`, `(?m)`, `\z`, `\Z`, `$`, \K, atomic,
  K174's `ab(?=cd)$|abcd`, `z(?=ab)`, `a(?:|c(?<=xac))`, BOT+lookbehind shapes, capture beside lookaround) x 5 flag
  sets (`--engine=auto|dfa|vm`, `-i`, `-e utf8 --ucp`) = 195 cases, 195 SAME (172 rc=0, 23 rc=1 identical
  refusals). Island (R10 default path) 10 patterns x 3 flag sets (utf8 --ucp, +dfa, +-i) = 30 SAME (15 compiled, 15
  refused; ISLAND_ANCHOR_WHY text confirmed on `^\bé\w+`). Pattern lengths 3..40 bytes.
- (a) GROWTH at boundaries, C/header/stderr/rc both trees: `(?:a|b)*a(?:a|b){n}c\s*$` n=8..16 (the rev-end marked
  build R5 touches; --engine=dfa crosses its state cap at n=14: rc 0->1 on BOTH trees, same message), `x(?:ab){1,n}\s*$`
  n=4093..4097 (PCREC_ANCHORED_MAX_STATES 4096 neighbourhood), `a{1,n}` n=9997..10001 (GOTO cap 10000), each auto+dfa:
  38/38 SAME. Max witness 14 KB (alternation family below), all compiles SAME.
- (a) WHY each remodel cannot move a default byte (read, then the probes above): K174 `dist_accept_reachable`
  runs only under `sc.pr` (a consumed checker: `product` row, lever-only); R4 `pcrec_nfa_side_reach` is the same
  fold (-1 sticky, else max) as the deleted loop, product-only; R5 `revend_build_one(.., accepted)`: the marked
  builds lower lookarounds ERASE, the default `nfa`/`rnfa` lower ctx/none rows to NFA_ERASED_LOOK too
  (`pcrec_look_erased`: only the CHECKER host differs), atomic/count/callout bits come from the kind row in both
  builds, so `x*.erased & ~accepted` is 0 on every default compile; the landmark's `erased == 0` test became
  `accepted = 0`, the same predicate; `rev-end` +PRIMED and `landmark` PRIMED are product-only; `cover-accept`
  +TAGGED: base `cc_unmarked` returned false (why "C5"), subject declines with detail (why "C5/distance") on a
  tagged `adfa` -- a FACTS-listing text change, but unreachable: a tagged form is chosen only when LOCATE is
  `rev-end` (`pcrec_revend_form_asked`), and `cover` is LOCATE row 2, never asked then. R6 both live rows' cell
  rule is `v->accept` (identical). R7: the four moved declines are asked at the same point relative to `takes`,
  before a predicate with no default-visible side effect; `cand_select` is the only caller of `c.applies` (grep);
  `dm == NULL` reproduces the old `s->d` guard; selfcheck pins reseed rows. R8 twins are nonzero only on ADMIT
  states (`m.edge`, product): forward/default conjunct is 0 == 0. R9 every DfaForm comes from `dfa_form_derive`
  (copies at 14007/14696/15568 copy a derived form); no reader of `dir->at_bound`/`dir->scan_more` templates is
  left (grep: only the two `dfa_fragf` lines). R2/R10 default: no product node, so the walk names the registry
  row's own node (w is never NULL: `node_why_text` fails loud), attempt-look returns DFA|VM, ix_product NULL.
  R3: build/pcrec `--list-axes|--list-syntax|--help|--version|--list-features` byte-identical; `--harness=product`
  still refused by build/pcrec (unknown option).
- (b) COST, `taskset -c 7 perf stat -e instructions:u -r 5`, BASE vs SUBJECT build/pcrec: `a{1,4200}` +0.109%,
  `(?<=ab)c\s*$` +0.061%, `(?:[a-z]{2,8}\d){12}x\b` +0.043%, `(a)(?<=ab)c` +0.073%, 2,000-word alternation
  (14,985 B) +0.023%. All inside the design's 1% gate.
- (b) NESTED-LOOP families (default-reachable new walks), -r 3, n/2n/4n = 500/1000/2000 alternatives:
  WHY walk twice (`a\K(?:w0x|...)`, VM): delta subj-base 22k/34k/35k instr (+0.05/+0.04/+0.04%), totals x1.9/x1.2
  per doubling, delta sub-linear; attempt-look's `bot_outside_looks` + `pcrec_ast_visit` (`^\b(?:...)\b(?=z)`, DFA):
  delta 3.1k/4.0k/4.5k (+0.04/+0.03/+0.02%). Bounds from code: `earliest_dfa_excluding` O(AST) per call, called
  at most twice (select_engine.c 388, 1707); `bot_outside_looks` O(AST) with right-arm recursion only (left-deep
  spines iterate, D10); `ix_product` one visit; K174 walk O(3n x ncls + rows x atoms) (lever-only);
  side_reach O(nchk) once per prime walk (lever-only); R8 one int compare per member test; R7 one
  `pcrec_dfa_site_declines` (<=4 fact reads) per row ask. No superlinear term in a user-controlled size.
- Runs used: ~1,000 of 1,400 (195x4 + 30x4 + 38x2 + 50 perf x5/x3 + ~20 misc).

## End

CRITIC COMPLETE
