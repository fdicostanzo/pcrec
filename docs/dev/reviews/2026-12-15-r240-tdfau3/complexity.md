# complexity critic (tdfau3, r240)

## Findings

### COMPLEXITY-1 — go_visit's descent is a second kind switch, not `pcrec_live_arm`'s arms; the "by construction" claim holds only by two switches agreeing
CONFIRMED (by code). Severity: maintenance (latent answer risk: the kind bit `live_capture` vs `pcrec_has_live_capture`). Effort: small. Blast radius: src/facts/groups.c go_visit; the kinds bit; src/opt/callout.c's reader.
- src/facts/groups.c:320-332 asks `pcrec_live_arm(a)` but uses only GROUP/DELIVERS/PRUNE; `PCREC_LIVE_NONE/BODY/SPINE` all fall into `break` (330-331). Which children are walked is then decided by a SEPARATE `switch (a->k)` (333-380): A_CAP/A_ATOMIC/A_WCLASS/A_LOOK/A_REP descend, A_CALL/leaves return, A_CAT/A_ALT iterate — re-spelling the BODY/SPINE/NONE classification that `pcrec_live_arm` (src/opt/atomic.c, new) owns.
- The header (groups.c:14-21, 312-314: "the descent follows the same arms", "equals that predicate's whole-tree answer by construction") and atomic.c's own comment ("One function, never a copy") claim more than the code gives. Failure scenario: an edit making `pcrec_live_arm` answer NONE for some kind that go_visit's kind switch still descends (or BODY for one it returns on, e.g. a delivering A_CALL that later should descend) changes `pcrec_has_live_capture` but not the record, so the `live_capture` kind bit (derived from the record, kinds.c) and callout.c's per-body answer disagree with no compile error and no -Wswitch help (both switches stay exhaustive).
- Shared abstraction: drive the descent from the arm (BODY -> a->l, SPINE -> iterate the spine, NONE/DELIVERS -> return; PRUNE -> live=false then BODY), keeping only the OFFSET adjustments (A_LOOK, A_REP, A_CAT) as kind-specific. Then the arms really are the one walk.

### COMPLEXITY-2 — an encoding-id conditional and a direct UTF-8 encoder call inside a fact derivation (outside the encoding seam)
CONFIRMED (by code). Severity: design/maintenance. Effort: small-medium. Blast radius: groups.c go_cp_bytes; any third encoding.
- src/facts/groups.c:145-153 `go_cp_bytes`: `if (g->e->id != PCREC_ENC_UTF8) pcrec_ctx_fail(...)` then `pcrec_utf8_encode(cp, b)`; reads `e->id`, `e->name`, `e->max_char_bytes`. The comment says a third encoding "is an internal error until it states its rule here", i.e. adding an encoding requires editing a facts derivation.
- Against: src/CLAUDE.md enc/ ("The compiler and the emitter carry NO encoding conditionals"); patfacts design §4.2.2 (d) (design.md:471-477: the descriptor is a declared input, "The descriptor's structural fields ... remain the only encoding facts a derivation sees"). Carve-out (d) itself is honoured at the call (facts.c:360 resolves the descriptor once and passes it), but the derivation then branches on the descriptor's IDENTITY rather than reading a field. Only other `PCREC_ENC_UTF8` branches outside src/enc are emit_subst.c:1183/1231 and subst_template.c:579 (pre-existing); the lowering uses a per-encoding row table (`lower_ops`, src/opt/lower_enc.c:436-438). Grep count of sibling sites in src/facts/: 0 (this is the first).
- Also `e == NULL` doubles as "the lowered tree" (groups.c:85, 148) — a sentinel parameter where a descriptor of the lowered alphabet (every code unit 1 byte) would be one rule.
- Fix shape: the encoded length of a code point (or monotone length bands) as a descriptor field/hook beside `max_char_bytes`, which the backend states; groups.c reads it and carries no id test. Fails loud today (not silent), hence not answer severity.

### COMPLEXITY-3 — a second hand-rolled pointer-keyed open-addressing table, the same hash as src/ir/nfa.c's chk_slot
CONFIRMED (by code); cost measured benign. Severity: maintenance (duplication). Effort: small. Blast radius: groups.c:114-139, src/ir/nfa.c:863-893.
- groups.c:117 `(((uintptr_t)a >> 4) * 0x9E3779B1u) & (cap - 1)` with linear probing and grow-at-half-load (123-139) is a copy of nfa.c:865 `chk_slot` + `chk_find`/`chk_map_add` (node -> index map). Shared abstraction: a node-keyed map ("Ast* -> value", scope/arena grown) in core base tier; two copies now, a third node memo would be the trigger if the house prefers D77.
- Note on the hash (both copies): masking the LOW bits of a multiplicative hash uses its weakest bits (low bits of the product depend only on the low bits of `a>>4`), so a fixed allocation stride that is a multiple of 32+ bytes puts homes on a lattice and linear probing clusters. Not observed: every family below shows no SUBJECT-over-BASE cost at 16,000 groups / ~50k nodes, so it is a latent quality point, not a measured cost.

### COMPLEXITY-4 — go_width's recursion depth follows spliced-call chains, not paren nesting (coding.md:214's third case)
SUSPECTED as a crash, CONFIRMED as a rule gap; unreachable at measured sizes. Severity: maintenance (nit). Effort: small. Blast radius: groups.c:205-207, 219-241.
- `go_width(A_CALL splice) -> go_width(body)` (205-207) and body's own calls recurse again: depth = call-chain length x ~3 frames, which the parser's nesting cap (~250, measured: depth 500 refused "parentheses are too deeply nested") does not bound. coding.md:214: a recursion whose depth is not bounded by the nesting goes on an explicit stack. The memo bounds WORK (each callee once), not depth.
- Reach measured: family callchain `(?1)(a(?2))(a(?3))...(a)` — the rest of the compiler fails first in BOTH trees (N=500: memory limit 4g, 70 s; N=1000: wall 120 s; same in BASE), and at N<=200 it compiles in 4 s with identical SUBJECT/BASE CPU, so no stack overflow is reachable today; it becomes reachable if splicing gets cheaper. Hold or fix by the explicit-stack pattern (`first_eval`/`FqFrame`).


## PROBED-AND-HELD

(a) BOUNDS FROM THE CODE (n = AST nodes of the tree walked, G = groups, I = class intervals, d = paren nesting depth, capped by the parser at <500, measured 240 ok / 500 refused):
- go_width (groups.c:219-241) + go_width_node (178-213): every compound node computed once (memo put at 239); spines iterate (PCREC_SPINE_EACH). Leaf classes are NOT memoised: go_class_width (159-170) is O(I_class) and is asked a constant number of times per class (go_cat's two passes 300/304, the parent's memoised width, the A_REP arm 362) -> O(sum I). Total O(n + I).
- go_memo_put (123-139): grow-at-half-load doubling, rehash amortised O(1); probing O(1) expected (see COMPLEXITY-3).
- go_cat (289-308): two linear passes over one spine, the running sums (299-305) never re-sum; scratch freed. O(spine length); over all spines O(n).
- go_visit (316-382): each node visited once (ALT branches 373, CAT elements 303, single child continue); no A_CALL descent (335-336). O(n). Recursion depth O(d).
- go_occurrence (257-268): O(1) + one memoised go_width. go_deliver (273-280): O(deliver_n). A_BREF arm: O(nrefs). Total O(size of pattern).
- Table pass (431-439): G x 10 rows, each test O(1) -> O(G). pcrec_group_offsets_live / _equal (444-462): O(G).
- Per compile: the walk runs at E1 (facts.c seal) and again on the lowered tree at E2 (pf_check_e1) -> 2 x O(n_lowered). pf_render_groups O(G) (listing only).
- atomic.c refactor: pcrec_live_arm O(1); pcrec_has_live_capture (iterative spines, recursion on a->r) O(subtree), unchanged from BASE; its one reader (callout.c, per lookaround body) gives O(n x lookaround nesting), pre-existing and nesting-capped.
- §2.1 COST claim "O(n), one memoised width per node, two running-sum passes": HOLDS by the code.

MEASURED (CPU user s, nice 10, one process at a time, watchdog -s 120 -m 4g, size limits raised via --max-emit-code-bytes/--max-emit-bytes so the facts run; SUBJECT vs BASE; group_offsets confirmed `derived` at the top size of each family). Fact share = SUBJECT - BASE: 0 within noise everywhere; whole-compile ratios per doubling given.
- `(a)`xN 2k/4k/8k/16k: S 0.19/0.41/0.78/1.31, B 0.20/0.42/0.78/1.32 (x2.1, x1.9, x1.7). §9's growth check passes.
- `(a|b)`xN 2k..16k: S 0.22/0.41/0.83/1.40, B 0.21/0.42/0.84/1.39.
- one group, N-branch alternation `(x0|x1|...)` 2k..16k: S=B 0.05/0.05/0.06/0.08.
- `(a?)`xN 2k..16k: S 0.17/0.26/0.49/0.94 = B within 0.01. `(a)?`xN: same shape. `a?`xN`(b)`: S 0.33/1.07/1.42/1.69, B 0.33/1.08/1.47/1.77.
- `(?:(a)b){3}`xN 1k..8k: S 0.30/0.84/1.24/(2.19,2.03,1.87), B 0.31/0.86/1.24/(1.87,1.84,1.94) (8k repeated 3x: noise).
- many groups under {*,+,{1,4}} repeats 2k..8k: S 0.43/1.21/2.01/1.95/2.06, B 0.43/1.11/1.94/1.96/2.06. 16k: argv limit (rc 126), not run.
- `(?>(a)|b)`xN 2k..8k: S 0.34/0.89/1.63, B 0.35/0.88/1.67.
- nesting `((((a))))` d=30/60/120/240, `(?:...(a)...)` d, `(?>...(a)|b)` d: all 0.04-0.05 S=B; d>=500 refused by the parser (so the cap binds; time at cap 0.05 s).
- utf8 `([\x{100}-\x{10FFFF}])`xN 1k/2k/4k: S 1.88/4.32/4.70, B 1.84/4.27/5.51; 8k argv limit.
- utf8 one class of N singleton intervals, mixed 1/3-byte (`mixiv`) 1k..8k: S=B 0.06/0.06/0.09/0.16; four groups each with an N-interval 2-byte class (`wideiv`) 1k..4k: S=B 0.06/0.07/0.14.
- lookahead `(?=(a)b)ab`xN 1k..8k: S 0.38/0.90/0.81(mem-limit)/2.11, B 0.35/0.89/0.77(mem-limit)/2.11 — the 4k memory-limit is BASE's too (pre-existing, outside this subject). nested lookaheads d=30..240: 0.04-0.05 S=B.
- DEFINE + N calls 1k..8k: S 0.22/0.39/0.81/2.16, B 0.21/0.38/0.83/2.13.
- call chain (spliced) N=25/50/100/200: S 0.08/0.37/1.17/3.98, B 0.07/0.35/1.19/3.97 — superlinear in BOTH trees (pre-existing splicing/codegen; the fact adds 0); N=500/1000/2000/4000 fail in both (mem/wall).
- Largest witness: 16,000 groups (~50k AST nodes, pattern up to ~128 KB argv). Compiles used: 140 (cap 600). All timing finished 18:06, before 19:55.

(b) HOUSE RULES HELD: no `default:` in go_visit (380), go_width (219-233), go_width_node (180-212), pf_render_groups, pcrec_live_arm (atomic.c) — all exhaustive under -Wswitch. Section 2.1's reason table is a declared first-match row table (`go_rows`, 404-415, walked by PCREC_FIRST_ROW), not an if-chain; row tests are pure reads of the walk (391-402), no side effects in predicates. Carve-out (d) honoured at the call site (facts.c:360 resolves the descriptor once; the derivation takes it as a parameter) — see COMPLEXITY-2 for what the derivation does with it. kinds.c's `live_capture` now arrives as a parameter along the facts.def DEPENDS-ON edge (facts.def:43) — the derived-fact shape, not a re-walk. atomic.c's has_live_capture rewrite is behaviour-preserving by reading (same arms; SPINE loop `while (a->k == k)` equals the two old loops).

## End

CRITIC COMPLETE
