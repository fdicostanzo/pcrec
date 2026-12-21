# GENFORM: lmspine

## Findings

Verdict on the question: within src/gen/lmwalk.c the fix is the general form of both classes. I found no live recursion-per-spine-element anywhere and no new defect from the diff. What follows is one pre-existing memory sibling and three small items.

### GENFORM-1 (CONFIRMED, pre-existing, not caused by the subject) — altnf allocates a new head table on every (width, position) merge pass and never returns it
- file: src/opt/altnf.c:331-342 `anf_heads_init`, called from `anf_merge_pass` :387-388 inside `anf_merge`'s `for w / for p` loops; re-run per factored sublist (`anf_sublist`).
- input: `'|'.join('a'*i+'b' for i in range(1,N+1))` (`ab|aab|aaab|...`), `--features all`, default flags.
- command: `scripts/watchdog -s 60 -m 4g -S GENFORM -- /usr/bin/time -f '%M KB' R/subj/build/pcrec -p rx --features all -o o.c --pattern "$P"`
- observed: N=50 / 100 / 200 (pattern 1.4 / 5.2 / 20.5 KB) peaks 30 / 312 / 3,515 MB (x10, x11 per doubling, accepted, rc 0). N=400 and 800 and N=250 (gd_base and gd_subj) are killed at 4 GB. BASE is the same (gd_base/gd_subj rows at 100, 200, 250). `-fno-altcls-factor`: 56 MB at N=150 (default 1,330 MB) and 101 MB at N=200. massif at N=100: about 85% of live arena bytes are anf_heads_init (altnf.c:337-339).
- expected: about linear (or refused before the work), the K150 MEMORY arm's own rule.
- severity: speed/memory (compile-time). effort: small (allocate the table once per list and clear it, or an arena scope around the pass). blast: no emitted byte. Not in known_issues (K160 is the same function's TIME, char-list witness; K154 is linear). Suggest filing it or widening K160.

### GENFORM-2 (maintenance; SUSPECTED on equivalence) — lm_maxw remains a private copy of pcrec_cwmax
- file: src/gen/lmwalk.c:76-111 vs src/opt/mrl.c:~720-813 (`pcrec_cwmax`). Same question ("most units `a` can consume"; on the lowered tree one A_CLASS is one byte), same spine discipline, and cwmax saturates where lm_maxw's `l * rmax` and `w += l` do not. lm_maxw states no reason for being separate.
- differences by reading: cwmax answers 0 for an unbounded repeat of a zero-width body and uses a published acyclic-callee width for A_CALL; lm_maxw answers -1 for both; a consuming callout is 0 here, unbounded there. It feeds only `rarity`'s w, so swapping could move an admission (bytes) on those shapes.
- what would confirm: replace the call in lm_prefix_facts with pcrec_cwmax(e) (PCREC_W_UNBOUNDED -> -1) and run R/bin/rtrace.py over the corpus. Pre-existing function; the diff only rewrote it. Not a landing blocker; with "no byte moves" as the subject's promise, keeping it now is reasonable, but say why in the comment.
- `lm_flatten` private: justified. pcrec_spine_flatten does not open a nested A_CAT element (`a(?:bc)d`), and using it would change the candidate set. lm_cat -> pcrec_spine_build and lm_has_kind -> pcrec_ast_visit are the house forms.

### GENFORM-3 (CONFIRMED, doc) — stale name in the checkers design
- docs/design/checkers/checkers.md:316 still reads `lmwalk.c:113 lm_prefix_nfa` and "P's forward NFA"; the function is now `lm_prefix_facts` and lowers one element at a time.
- command: `grep -rn lm_prefix_nfa R/subj/docs/design`. severity: doc. effort: one line.
- Other greps (lm_cat, K148, K150, LM-SPINE-DEPTH, K150-LMCAT-QUADRATIC, nfa_done) found only current or historical text.

### GENFORM-4 (doc nuance, no crash found) — "with the pattern's parenthesis nesting and with nothing else"
- docs/spec/limits.md [3.10¶1]. The stack also grows a little with a call chain's length: `(?<g0>(?&g1))(?<g1>(?&g2))...(?<gN>a)` hw 41,440 at N=50, 58,840 at N=100 (about 350 B per link, gd_subj, RAISE 1); N=150 dies on memory at 4 GB first. Factoring depth and literal tries also add depth, under named caps (64, 256). None came near 442,368.
- The clause about concatenation / alternation / assertions costing no stack per element HELD (below). severity: doc; effort: at most a clause; SUSPECTED as worth changing.

### Class counts
- Class 1 (recursion per spine element). Commands: a call-graph SCC pass over `objdump -dr R/subj/build/libpcrec.a` (R/GENFORM/scc.py): 120 recursive components; then R/GENFORM/body.py: 110 source lines in them pass `->l` to a recursive function. Nearly all pass the child of a REP/CAP/ATOMIC/LOOK node (depth = nesting) or walk the spine in a loop. Lines that do recurse along a CAT/ALT spine: 4 functions, all safe: `pcrec_ast_all_core` (definitions.c:263, structural check only, not on the compile path), `eol_tail_plain` (:426, only over `\Z`'s own definition tree), `vm_det_seq` and `vm_cap_offsets` (emit_vm.c:1964, :2050, bounded by the det-run `cap`). LIVE: 0. In lmwalk the remaining recursions are into a nested A_CAT element or a non-spine child. Right-nested spines: every A_CAT/A_ALT constructor found (`grep -rnE '(ast_node|node)\([^;]*A_(CAT|ALT)' src`) builds left-nested.
- Class 2 (per-element copy of a prefix). `grep -rn pcrec_spine_build src`: lmwalk (once, safe); altcls ×2 and lower_enc (once per node); emit_vm ×1; altnf :554/:593 rebuild rests per factoring level, bounded by PCREC_MAX_ALTCLS_FACTOR_DEPTH = 64. The live superlinear allocation found is GENFORM-1 (a per-pass table, not a prefix copy).

### Standing questions
- Sibling of: the K150/K151/K154 family, "arena allocation inside a loop whose count is the pattern's, never returned". GENFORM-1 is another member.
- General form and trigger: a growth-sweep memory axis with distinct-width alternatives (the stair above), and per-pass scratch in an arena scope; trigger is filing GENFORM-1. For widths: one `pcrec_cwmax` fold per element, when the next reader of a prefix width appears or [LANDWALK-CARD] re-reads `rarity`.

## PROBED-AND-HELD
- gd_subj on the 442,368 B thread, about 68 long shallow shapes (concatenations, alternations, lookarounds, lookbehinds, calls, backrefs, callouts, `\G`/`\K`, repeats) at n=1,000/4,000, n=1,500 with engine 2 (VM), and most of them again at n=30,000: hw 24-46 KB, flat in n. No crash. (\R, \X, verbs refused by module.) The 30,000 pass stopped at cls_items on a harness surrogate error.
- lm-specific, gd_subj: `(a)a(?:…)z` with 8,000-way inner alternation, `\b` run n=30,000, `a[bc]×100,000 z` (400,002 B) all rc 0, hw <= 41,888; `b`×200,000 and `(?:bc)`×60,000 refused "VM exceeds 131072 emitted nodes", hw 24 KB.
- Stair alternations (prefix factoring, non-paren depth): hw 73-85 KB at N=100/200, BASE equal.
- Peak memory at n=1,000/2,000/4,000 over the same shapes: concatenations read about 13/27/82 MB; `'a'`×4,000 is 82 MB on SUBJECT vs 2,533 MB on BASE; at 8,000/16,000 137/144 MB on both (DFA budget fallback). No shape I ran shows a remaining per-candidate copy in lmwalk. Under-4,000 points that hit a size refusal were not extended.
- Not probed: utf8 long patterns on the small thread (gd driver has no encoding option); .rxt include/definition chains.

## End
CRITIC COMPLETE
